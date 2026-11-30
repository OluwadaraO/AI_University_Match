import re
import logging

from datetime import date
from types import SimpleNamespace

from app.ai.agents.financial_aid import (
    evaluate_financial_aid,
    build_financial_source
)

logger = logging.getLogger(__name__)

def normalize(text: str) -> str:
    return " ".join(text.casefold().split())


def contains_amount(
    evidence: str,
    amount: int,
) -> bool:

    pattern = (
        rf"\$\s*"
        rf"(?:{amount:,}|{amount})"
        rf"(?![\d,])"
    )

    return bool(
        re.search(pattern, evidence)
    )


def parse_deadline(value):

    if not value:
        return None

    try:
        return date.fromisoformat(value)

    except (ValueError, TypeError):
        return None


def build_source_fields(
    evidence,
    research,
    academic_year,
):

    title = research["university_name"]

    for sources in research["sources"].values():

        for source in sources:

            if source["url"] == evidence.source_url:
                title = source["title"]

    return {
        "source_title": title,
        "source_url": evidence.source_url,
        "evidence_text": evidence.evidence_text,
        "verified_date": None,
        "retrieved_date": research["retrieved_date"],
        "academic_year": academic_year,
        "source_origin": "discovery",
    }

def get_published_tuition(
    tuition,
    academic_year,
):

    if tuition is None:
        return None, None

    if (
        tuition.academic_year != academic_year
        or tuition.currency != "USD"
    ):
        return None, None

    evidence = normalize(
        tuition.evidence.evidence_text
    )

    normalized_year = (
        evidence.replace("–", "-")
        .replace("—", "-")
    )

    start_year, end_year = academic_year.split("-")

    if not any(
        year in normalized_year
        for year in [
            academic_year,
            f"{start_year}-{end_year[-2:]}",
        ]
    ):
        return None, None

    if (
        "tuition" not in evidence
        or "undergraduate" not in evidence
        or "per credit" in evidence
        or "per hour" in evidence
        or "tuition and fees" in evidence
        or "tuition & fees" in evidence
        or re.search(r"\bgraduate tuition\b", evidence)
    ):
        return None, None

    annual = tuition.annual_tuition
    semester = getattr(tuition, "semester_tuition", None)

    if annual is not None and semester is not None:
        return None, None

    amount = annual if annual is not None else semester

    if (
        amount is None
        or amount <= 0
        or not contains_amount(evidence, amount)
    ):
        return None, None

    # Confirm that the amount is associated with tuition,
    # rather than housing, meals or other expenses.
    amount_pattern = rf"\$\s*(?:{amount:,}|{amount})(?![\d,])"

    tuition_amount_supported = re.search(
        rf"\btuition\b\s*(?:\||:|is|of)?\s*{amount_pattern}",
        evidence,
    )

    if not tuition_amount_supported:
        return None, None

    period = "unknown"

    if semester is not None and any(
        term in evidence
        for term in [
            "per semester",
            "each semester",
            "semester tuition",
        ]
    ):
        period = "semester"

    elif annual is not None and any(
        term in evidence
        for term in [
            "annual tuition",
            "per year",
            "per academic year",
        ]
    ) and "per semester" not in evidence:
        period = "annual"

    return amount, period


def get_supported_annual_tuition(
    tuition,
    academic_year,
):

    if tuition is None:
        return None

    if (
        tuition.academic_year != academic_year
        or tuition.currency != "USD"
    ):
        return None

    evidence = normalize(
        tuition.evidence.evidence_text
    )

    normalized_year = (
        evidence.replace("–", "-")
        .replace("—", "-")
    )

    start_year, end_year = academic_year.split("-")

    year_supported = any(
        year in normalized_year
        for year in [
            academic_year,
            f"{start_year}-{end_year[-2:]}",
        ]
    )

    residency_supported = any(
        term in evidence
        for term in [
            "international",
            "nonresident",
            "non-resident",
            "nonresident",
            "out-of-state",
            "out of state",
        ]
    )

    # Support state-specific nonresident classifications.
    state_nonresident_supported = bool(
        re.search(
            r"\bnon[-\s][a-z]+(?:\s+[a-z]+){0,2}\s+residents?\b",
            evidence,
        )
    )

    general_tuition_supported = (
        getattr(
            tuition,
            "tuition_applicability",
            "unknown",
        ) == "general_undergraduate"
        and any(
            phrase in evidence
            for phrase in [
                "regardless of residency",
                "same tuition for all students",
                "same tuition rate for all undergraduate students",
                "all undergraduate students pay the same tuition",
                "no distinction between resident and nonresident",
            ]
        )
    )

    conflicting_terms = [
        "per credit",
        "per hour",
        "tuition and fees",
        "tuition & fees",
    ]

    if (
        not year_supported
        or "tuition" not in evidence
        or "undergraduate" not in evidence
        or not (
            residency_supported
            or state_nonresident_supported
            or general_tuition_supported
        )
        or any(
            term in evidence
            for term in conflicting_terms
        )
        or re.search(r"\bgraduate tuition\b", evidence)
    ):
        return None

    annual_tuition = tuition.annual_tuition

    semester_tuition = getattr(
        tuition, "semester_tuition", None
    )

    semesters_per_year = getattr(
        tuition, "semesters_per_year", None
    )

    # Reject ambiguous extraction.
    if (
        annual_tuition is not None
        and semester_tuition is not None
    ):
        return None

    # Case 1: Explicit annual tuition.
    if annual_tuition is not None:

        annual_supported = any(
            term in evidence
            for term in [
                "annual",
                "per year",
                "academic year",
                "two semesters",
                "fall and spring",
            ]
        )

        if (
            annual_tuition > 0
            and annual_supported
            and "per semester" not in evidence
            and contains_amount(
                evidence,
                annual_tuition,
            )
        ):
            return annual_tuition

    # Case 2: Semester tuition with a supported
    # two-semester academic year.
    if semester_tuition is not None:

        semester_supported = any(
            term in evidence
            for term in [
                "per semester",
                "each semester",
                "semester tuition",
            ]
        )

        two_semesters_supported = any(
            term in evidence
            for term in [
                "two semesters",
                "2 semesters",
                "fall and spring semesters",
            ]
        )

        if (
            semester_tuition > 0
            and semester_supported
            and semesters_per_year == 2
            and two_semesters_supported
            and contains_amount(
                evidence,
                semester_tuition,
            )
        ):
            return semester_tuition * 2

    return None


def has_supported_tuition(
    tuition,
    academic_year,
):

    return (
        get_supported_annual_tuition(
            tuition,
            academic_year,
        )
        is not None
    )


def build_discovered_scholarship(
    scholarship,
    research,
):

    evidence = normalize(
        scholarship.evidence.evidence_text
    )

    # The scholarship name must appear in the source.
    if normalize(scholarship.name) not in evidence:

        logger.warning(
            "SCHOLARSHIP REJECTED: Name not supported"
            "\nName: %s"
            "\nURL: %s"
            "\nEvidence: %s",
            scholarship.name,
            scholarship.evidence.source_url,
            scholarship.evidence.evidence_text,
        )

        return None

    annual_amount = scholarship.annual_amount

    explicit_full_tuition = (
        scholarship.coverage_type == "full_tuition"
        and (
            "full tuition" in evidence
            or "full-tuition" in evidence
        )
    )

    variable_award = (
        not explicit_full_tuition
        and (
            scholarship.coverage_type == "variable"
            or bool(
                re.search(
                    r"\bup to\s+\$",
                    evidence,
                )
            )
        )
    )

    if explicit_full_tuition:
        annual_amount = None

    if variable_award:
        annual_amount = None

    if annual_amount is not None:

        annual_supported = any(
            term in evidence
            for term in [
                "annual",
                "per year",
                "each year",
                "annually",
            ]
        )

        if (
            not contains_amount(
                evidence,
                annual_amount,
            )
            or not annual_supported
        ):
            annual_amount = None

    international_eligible = None

    negative_patterns = [
        r"\binternational (?:students|applicants) are not eligible\b",
        r"\binternational (?:students|applicants) are ineligible\b",
        r"\bnot available to international (?:students|applicants)\b",
        r"\binternational (?:students|applicants) are not considered\b",
    ]

    positive_patterns = [
        r"\binternational (?:students|applicants) are eligible\b",
        r"\binternational (?:students|applicants) may apply\b",
        r"\bopen to international (?:students|applicants)\b",
        r"\bavailable to international (?:students|applicants)\b",
        r"\binternational (?:first-year )?(?:students|applicants) "
        r"(?:are|will be|may be) considered\b",
        r"\binternational (?:first-year )?(?:students|applicants) "
        r"are automatically considered\b",
    ]

    negative_supported = any(
        re.search(pattern, evidence)
        for pattern in negative_patterns
    )

    positive_supported = any(
        re.search(pattern, evidence)
        for pattern in positive_patterns
    )

    if negative_supported and not positive_supported:
        international_eligible = False

    elif (
        positive_supported
        and not negative_supported
        and scholarship.international_eligible is True
    ):
        international_eligible = True

    coverage_type = (
        "variable"
        if variable_award
        else scholarship.coverage_type
    )

    if (
        coverage_type == "full_tuition"
        and "full tuition" not in evidence
        and "full-tuition" not in evidence
    ):
        coverage_type = "unknown"

    if (
        coverage_type == "full_cost"
        and "full cost of attendance" not in evidence
    ):
        coverage_type = "unknown"

    if (
        coverage_type == "partial"
        and "partial" not in evidence
    ):
        coverage_type = "unknown"

    scholarship_type = scholarship.scholarship_type

    type_keywords = {
        "merit": ["merit"],
        "need": ["financial need", "need-based"],
        "external": ["external scholarship"],
    }

    if scholarship_type in type_keywords:

        if not any(
            keyword in evidence
            for keyword in type_keywords[
                scholarship_type
            ]
        ):
            scholarship_type = "unknown"

    deadline = parse_deadline(
        scholarship.application_deadline
    )

    if deadline:

        deadline_formats = [
            deadline.isoformat(),
            deadline.strftime("%B %d, %Y"),
            deadline.strftime("%b %d, %Y"),
            (
                f"{deadline.strftime('%B')} "
                f"{deadline.day}, {deadline.year}"
            ),
        ]

        if not any(
            value.casefold() in evidence
            for value in deadline_formats
        ):
            deadline = None

    academic_year = (
        scholarship.academic_year
        or "UNSPECIFIED"
    )

    return SimpleNamespace(
        id=None,
        name=scholarship.name,
        scholarship_type=scholarship_type,
        coverage_type=coverage_type,
        annual_amount=annual_amount,
        international_eligible=international_eligible,

        # Preserve the actual supporting evidence
        # rather than relying on an unverified summary.
        eligibility_requirements=(
            scholarship.evidence.evidence_text
        ),

        application_required=None,
        renewable=None,
        application_deadline=deadline,

        **build_source_fields(
            scholarship.evidence,
            research,
            academic_year,
        ),
    )


def evaluate_discovered_finances(
    information,
    research,
    preferences,
    academic_year: str = "2026-2027",
):

    tuition_records = []

    tuition = information.tuition

    annual_tuition = get_supported_annual_tuition(
        tuition,
        academic_year,
    )

    if annual_tuition is not None:

        tuition_records.append(
            SimpleNamespace(
                annual_tuition=annual_tuition,
                currency=tuition.currency,

                **build_source_fields(
                    tuition.evidence,
                    research,
                    academic_year,
                ),
            )
        )

    scholarships = []

    seen_names = set()

    for scholarship in information.scholarships:

        if scholarship.academic_year not in {
            academic_year,
            None,
        }:

            logger.warning(
                "SCHOLARSHIP REJECTED: Academic year mismatch"
                " | Name: %s | Extracted year: %s"
                " | Requested year: %s",
                scholarship.name,
                scholarship.academic_year,
                academic_year,
            )

            continue

        record = build_discovered_scholarship(
            scholarship,
            research,
        )

        if record is None:
            continue

        key = normalize(record.name)

        if key in seen_names:
            continue

        seen_names.add(key)
        scholarships.append(record)

    university = SimpleNamespace(
        tuition_records=tuition_records,
        scholarships=scholarships,
        source_origin="discovery",
    )

    financial_aid = evaluate_financial_aid(
        university=university,
        preferences=preferences,
        academic_year=academic_year,
    )

    published_amount, published_period = get_published_tuition(
        tuition,
        academic_year,
    )

    if published_amount is not None:

        financial_aid.published_tuition = published_amount

        financial_aid.published_tuition_period = (
            published_period
        )

        financial_aid.published_tuition_applicability = (
            getattr(
                tuition,
                "tuition_applicability",
                "unknown",
            )
        )

        financial_aid.tuition_source = build_financial_source(
            SimpleNamespace(
                **build_source_fields(
                    tuition.evidence,
                    research,
                    academic_year,
                )
            )
        )

    financial_aid.explanation += (
        " Financial information was extracted from "
        "university web sources and requires confirmation."
    )

    if information.extraction_failed:

        financial_aid.explanation = (
            "University financial information extraction "
            "could not be completed. Consult the official "
            "university website for current information."
        )

    if (
        not information.extraction_failed
        and tuition is not None
        and annual_tuition is None
        and getattr(
            tuition,
            "tuition_applicability",
            "unknown",
        ) == "general_undergraduate"
    ):
        financial_aid.explanation += (
            " A general undergraduate tuition rate was "
            "retrieved, but its applicability to international "
            "students or its annual billing basis could not "
            "be confirmed. Review the published tuition "
            "source before making financial decisions."
        )

        financial_aid.tuition_source = build_financial_source(
            SimpleNamespace(
                **build_source_fields(
                    tuition.evidence,
                    research,
                    academic_year,
                ),
            )
        )
    return financial_aid