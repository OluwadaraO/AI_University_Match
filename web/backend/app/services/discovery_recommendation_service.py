import logging

from datetime import date
from types import SimpleNamespace

from app.ai.agents.university_discovery import (
    discover_universities,
)

from app.services.university_research import (
    research_university,
)

from app.ai.agents.university_information import (
    extract_university_information,
)

from app.ai.agents.university_fit import (
    evaluate_university_fit,
)

from app.schemas.recommendation import (
    ProgramRecommendationResponse,
    DiscoveredSourceResponse,
    DiscoveredRequirementResponse,
)

from app.services.discovery_academic_matcher import (
    evaluate_discovered_requirement,
    calculate_discovered_status,
    build_discovered_academic_explanation,
)

from app.services.cache import TTLCache

from app.services.discovery_financial_matcher import (
    evaluate_discovered_finances,
)

logger = logging.getLogger(__name__)
research_cache = TTLCache(
    ttl_seconds=86400,
    max_entries=200,
)

REGIONS = {
    "Northeast": {
        "Connecticut", "Maine", "Massachusetts",
        "New Hampshire", "Rhode Island", "Vermont",
        "New Jersey", "New York", "Pennsylvania",
    },
    "Midwest": {
        "Illinois", "Indiana", "Michigan",
        "Ohio", "Wisconsin", "Iowa", "Kansas",
        "Minnesota", "Missouri", "Nebraska",
        "North Dakota", "South Dakota",
    },
    "South": {
        "Delaware", "Florida", "Georgia",
        "Maryland", "North Carolina",
        "South Carolina", "Virginia",
        "West Virginia", "Alabama", "Kentucky",
        "Mississippi", "Tennessee", "Arkansas",
        "Louisiana", "Oklahoma", "Texas",
        "District of Columbia",
    },
    "West": {
        "Arizona", "Colorado", "Idaho",
        "Montana", "Nevada", "New Mexico",
        "Utah", "Wyoming", "Alaska",
        "California", "Hawaii", "Oregon",
        "Washington",
    },
}

STATE_ABBREVIATIONS = {
    "AL": "Alabama",
    "AK": "Alaska",
    "AZ": "Arizona",
    "AR": "Arkansas",
    "CA": "California",
    "CO": "Colorado",
    "CT": "Connecticut",
    "DE": "Delaware",
    "FL": "Florida",
    "GA": "Georgia",
    "HI": "Hawaii",
    "ID": "Idaho",
    "IL": "Illinois",
    "IN": "Indiana",
    "IA": "Iowa",
    "KS": "Kansas",
    "KY": "Kentucky",
    "LA": "Louisiana",
    "ME": "Maine",
    "MD": "Maryland",
    "MA": "Massachusetts",
    "MI": "Michigan",
    "MN": "Minnesota",
    "MS": "Mississippi",
    "MO": "Missouri",
    "MT": "Montana",
    "NE": "Nebraska",
    "NV": "Nevada",
    "NH": "New Hampshire",
    "NJ": "New Jersey",
    "NM": "New Mexico",
    "NY": "New York",
    "NC": "North Carolina",
    "ND": "North Dakota",
    "OH": "Ohio",
    "OK": "Oklahoma",
    "OR": "Oregon",
    "PA": "Pennsylvania",
    "RI": "Rhode Island",
    "SC": "South Carolina",
    "SD": "South Dakota",
    "TN": "Tennessee",
    "TX": "Texas",
    "UT": "Utah",
    "VT": "Vermont",
    "VA": "Virginia",
    "WA": "Washington",
    "WV": "West Virginia",
    "WI": "Wisconsin",
    "WY": "Wyoming",
    "DC": "District of Columbia",
}


def normalize_state(state: str | None) -> str | None:

    if not state:
        return None

    cleaned = " ".join(state.split())

    if not cleaned:
        return None

    abbreviation = cleaned.replace(".", "").upper()

    if abbreviation in STATE_ABBREVIATIONS:
        return STATE_ABBREVIATIONS[abbreviation]

    if cleaned.casefold() in {
        "washington dc",
        "washington, dc",
        "washington d.c.",
        "washington, d.c.",
    }:
        return "District of Columbia"

    for full_name in STATE_ABBREVIATIONS.values():

        if cleaned.casefold() == full_name.casefold():
            return full_name

    return None


def get_region(state: str | None) -> str | None:

    normalized_state = normalize_state(state)

    if normalized_state is None:
        return None

    for region, states in REGIONS.items():

        if normalized_state in states:
            return region

    return None


def build_source(evidence, research):

    title = research["university_name"]

    for sources in research["sources"].values():
        for source in sources:

            if source["url"] == evidence.source_url:
                title = source["title"]
                break

    return DiscoveredSourceResponse(
        title=title,
        url=evidence.source_url,
        evidence_text=evidence.evidence_text,
        retrieved_date=research["retrieved_date"],
    )

def get_university_information(
    candidate,
    student_country: str,
    academic_year: str,
):

    cache_key = (
        candidate.official_domain.casefold(),
        candidate.university_name.casefold(),
        candidate.program_name.casefold(),
        candidate.matched_major.casefold(),
        student_country.casefold(),
        "WAEC",
        academic_year,
        True,  # Include scholarships
    )

    cached = research_cache.get(cache_key)

    if cached is not None:

        logger.warning(
            "RESEARCH CACHE HIT: %s",
            candidate.university_name,
        )

        return cached

    logger.warning(
        "RESEARCH CACHE MISS: %s",
        candidate.university_name,
    )

    research = research_university(
        university_name=candidate.university_name,
        program_name=candidate.matched_major,
        official_domain=candidate.official_domain,
        applicant_country=student_country,
        credential_type="WAEC",
        academic_year=academic_year,
        include_scholarships=True,
    )

    research["retrieved_date"] = date.today()

    information = extract_university_information(
        research
    )

    has_information = bool(
        information.location
        or information.admission_requirements
        or information.tuition
        or information.scholarships
    )

    if (
        not information.extraction_failed
        and not information.extraction_partial
        and has_information
    ):

        research_cache.set(
            cache_key,
            (research, information),
        )

        logger.warning(
            "RESEARCH CACHE SAVED: %s",
            candidate.university_name,
        )

    else:

        logger.warning(
            "RESEARCH NOT CACHED: %s",
            candidate.university_name,
        )

    return research, information

def build_discovered_recommendation(
    candidate,
    preferences,
    student_country: str,
    student_results: dict,
    academic_year: str = "2026-2027",
):
    research, information = get_university_information(
        candidate=candidate,
        student_country=student_country,
        academic_year=academic_year,
    )
    logger.warning(
        "VERIFIED FINANCIAL INFORMATION: %s | "
        "Tuition: %s | Scholarships: %s",
        candidate.university_name,
        information.tuition is not None,
        len(information.scholarships),
    )
    state = normalize_state(
        information.location.state
        if information.location
        else None
    )

    region = get_region(state)

    # Lightweight objects compatible with the existing
    # university fit agent. These are not database records.
    university = SimpleNamespace(
        name=candidate.university_name,
        country="United States",
        state=state,
        region=region,
    )

    program = SimpleNamespace(
        name=candidate.matched_major,
    )

    university_fit = evaluate_university_fit(
        university=university,
        program=program,
        preferences=preferences,
    )

    discovered_requirements = [
        DiscoveredRequirementResponse(
            requirement_type=requirement.requirement_type,
            scope=requirement.scope,
            description=requirement.description,
            source=build_source(
                requirement.evidence,
                research,
            ),
            **evaluate_discovered_requirement(
                requirement=requirement,
                student_results=student_results,
            ),
        )
        for requirement in information.admission_requirements
    ]

    evaluated_status = calculate_discovered_status(
        discovered_requirements
    )

    academic_status = (
        "NOT_SATISFIED"
        if evaluated_status == "NOT_SATISFIED"
        else "UNKNOWN"
    )

    academic_explanation = (
        build_discovered_academic_explanation(
            discovered_requirements
        )
    )
    financial_sources = []

    if information.tuition:

        financial_sources.append(
            build_source(
                information.tuition.evidence,
                research,
            )
        )

    for scholarship in information.scholarships:

        financial_sources.append(
            build_source(
                scholarship.evidence,
                research,
            )
        )

    financial_aid = evaluate_discovered_finances(
        information=information,
        research=research,
        preferences=preferences,
        academic_year=academic_year,
    )
    logger.warning(
        "FINANCIAL MATCH RESULT: %s | %s",
        candidate.university_name,
        financial_aid.model_dump_json(indent=2),
    )
    return ProgramRecommendationResponse(
        university_id=None,
        program_id=None,
        university_name=candidate.university_name,
        university_country="United States",
        university_state=state,
        university_region=region,
        program_name=candidate.program_name,
        matched_major=candidate.matched_major,
        recommendation_origin="discovery",

        academic_status=academic_status,
        evaluated_requirements_status=evaluated_status,
        requirements_complete=False,

        explanation=(
            "Detailed admission information extraction "
            "could not be completed."
            if information.extraction_failed
            else academic_explanation
        ),
        

        subject_assessments=[],
        aggregate_assessments=[],

        program_source=DiscoveredSourceResponse(
            title=(
                f"{candidate.university_name} "
                f"undergraduate program"
            ),
            url=candidate.program_source_url,
            evidence_text=candidate.evidence_text,
            retrieved_date=candidate.retrieved_date,
        ),

        discovered_requirements=discovered_requirements,
        discovered_financial_sources=financial_sources,

        university_fit=university_fit,
        financial_aid=financial_aid,

        executed_agents=[
            "university_discovery",
            "university_research",
            "information_extraction",
            "academic_matching",
            "university_fit",
            "financial_aid",
        ],

        disclaimer=(
            "This university was dynamically discovered "
            "using university web sources. Extracted "
            "information requires confirmation and does "
            "not establish admission eligibility."
        ),
    )


def generate_discovered_recommendations(
    intended_majors: list[str],
    preferences,
    student_country: str,
    existing_recommendations: list[
        ProgramRecommendationResponse
    ],
    student_results: dict,
    max_universities: int = 3,
):

    preferred_regions = (
        preferences.preferred_regions
        if preferences
        else []
    )

    candidates = discover_universities(
        intended_majors=intended_majors,
        preferred_regions=preferred_regions,
        max_universities=max_universities,
    )

    existing_keys = {
        (
            recommendation.university_name.casefold(),
            (
                recommendation.matched_major
                or recommendation.program_name
            ).casefold(),
        )
        for recommendation in existing_recommendations
    }

    recommendations = []

    for candidate in candidates:

        key = (
            candidate.university_name.casefold(),
            candidate.matched_major.casefold(),
        )

        if key in existing_keys:
            continue

        try:
            recommendation = (
                build_discovered_recommendation(
                    candidate=candidate,
                    preferences=preferences,
                    student_country=student_country,
                    student_results=student_results,
                )
            )

            recommendations.append(recommendation)
            existing_keys.add(key)

        except Exception:
            logger.exception(
                "Failed to research %s",
                candidate.university_name,
            )

    return recommendations