import logging
import re
from app.services.web_search import search_university_sources

from urllib.parse import urlparse
logger = logging.getLogger(__name__)

def is_relevant_admission_source(source: dict) -> bool:

    parsed_url = urlparse(source["url"])

    domain = (parsed_url.hostname or "").casefold()
    path = parsed_url.path.casefold()
    title = (source.get("title") or "").casefold()

    domain_parts = domain.split(".")

    excluded_subdomains = {
        "graduate",
        "grad",
        "gradschool",
        "graduateschool",
        "law",
    }

    if any(
        part in excluded_subdomains
        for part in domain_parts[:-2]
    ):
        return False

    excluded_path_pattern = (
        r"(?:^|[/_-])"
        r"(?:graduate|graduates|gradschool|"
        r"phd|doctoral|masters|master|"
        r"transfer|transfers|law)"
        r"(?:$|[/_.-])"
    )

    if re.search(excluded_path_pattern, path):
        return False

    undergraduate_pattern = (
        r"\b(?:undergraduate|freshman|first[- ]year)\b"
    )

    excluded_title_pattern = (
        r"\b(?:graduate admissions?|"
        r"graduate school|graduate programs?|"
        r"graduate students?|"
        r"doctoral admissions?|"
        r"phd admissions?|"
        r"master'?s admissions?|"
        r"transfer admissions?|"
        r"transfer students?|"
        r"school of law|law school)\b"
    )

    has_undergraduate_context = bool(
        re.search(undergraduate_pattern, title)
    )

    if (
        re.search(excluded_title_pattern, title)
        and not has_undergraduate_context
    ):
        return False

    return True

def research_university(
    university_name: str,
    program_name: str,
    official_domain: str,
    applicant_country: str = "Nigeria",
    credential_type: str = "WAEC",
    academic_year: str = "2026-2027",
    include_scholarships: bool = True,
) -> dict:

    # Restrict searches to the institution's domain.
    # This handles common US university .edu domains.
    parts = official_domain.lower().split(".")
    root_domain = ".".join(parts[-2:])

    queries = {
        "admissions": (
            f"{university_name} international freshman "
            f"first-year undergraduate admissions "
            f"high school academic requirements"
        ),

        "country_requirements": (
            f"{university_name} undergraduate international "
            f"applicants from {applicant_country} "
            f"{credential_type} secondary school qualifications"
        ),

        "program_requirements": (
            f"{university_name} {program_name} "
            f"first-year freshman admission requirements "
            f"high school applicants"
        ),

        "tuition": (
            f"{university_name} {program_name} "
            f"undergraduate tuition rates {academic_year} "
            f"international nonresident students "
            f"annual or per semester tuition"
        ),

        "location": (
            f"{university_name} main campus city state"
        ),
    }

    if include_scholarships:
        queries["scholarships"] = (
            f"{university_name} international undergraduate "
            f"first-year freshman scholarships "
            f"merit need-based awards "
            f"scholarship amounts eligibility"
        )

    research = {}

    for category, query in queries.items():

        try:
            is_financial = category in {
                "tuition",
                "scholarships",
            }

            sources = search_university_sources(
                query=query,
                max_results=3,
                domains=[root_domain],
                include_raw_content=is_financial,
                search_depth="basic",
            )

            # Independently enforce the domain restriction.
            sources = [
                source
                for source in sources
                if (
                    source["domain"] == root_domain
                    or source["domain"].endswith(
                        "." + root_domain
                    )
                )
            ]

            sources = [
                source
                for source in sources
                if not any(
                    part in {"staging", "dev", "test", "preview"}
                    for part in source["domain"].lower().split(".")
                )
            ]

            if category in {
                "admissions",
                "country_requirements",
                "program_requirements",
                "tuition",
                "scholarships",
            }:
                excluded_paths = (
                    "/graduate/",
                    "/graduate-",
                    "/phd/",
                    "/masters/",
                    "/law/",
                )

                sources = [
                    source
                    for source in sources
                    if not any(
                        path in source["url"].lower()
                        for path in excluded_paths
                    )
                    and not source["domain"].startswith("law.")
                ]
            if category in {
                "admissions",
                "country_requirements",
                "program_requirements",
            }:

                relevant_sources = []

                for source in sources:

                    if is_relevant_admission_source(source):

                        relevant_sources.append(source)

                    else:

                        logger.warning(
                            "ADMISSION SOURCE EXCLUDED: %s | %s | %s",
                            category,
                            source["title"],
                            source["url"],
                        )

                sources = relevant_sources
            research[category] = sources

            if category in {"tuition", "scholarships"}:

                logger.warning(
                    "FINANCIAL RESEARCH: %s | %s | %s sources",
                    university_name,
                    category,
                    len(sources),
                )

            

                for index, source in enumerate(sources, start=1):

                    logger.warning(
                        "\nFINANCIAL SOURCE %s"
                        "\nCategory: %s"
                        "\nTitle: %s"
                        "\nURL: %s"
                        "\nContent: %s\n",
                        index,
                        category,
                        source["title"],
                        source["url"],
                        source["content"],
                    )

                    logger.warning(
                        "SOURCE CONTENT LENGTH: %s | "
                        "Search excerpt: %s characters | "
                        "Raw content: %s characters",
                        source["title"],
                        len(source.get("content") or ""),
                        len(source.get("raw_content") or ""),
                    )

            logger.info(
                "%s | %s | %s sources",
                university_name,
                category,
                len(sources),
            )

        except Exception:
            logger.exception(
                "Research failed for %s: %s",
                university_name,
                category,
            )

            research[category] = []

    return {
        "university_name": university_name,
        "program_name": program_name,
        "official_domain": root_domain,
        "applicant_country": applicant_country,
        "credential_type": credential_type,
        "academic_year": academic_year,
        "sources": research,
    }