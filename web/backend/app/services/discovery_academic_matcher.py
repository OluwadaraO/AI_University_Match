import re

from app.services.admission_matcher import (
    match_subject_requirement,
)

from app.services.aggregate_matcher import (
    evaluate_aggregate_requirements,
)


def unknown_assessment(reason: str, **details):

    return {
        "status": "UNKNOWN",
        "reason": reason,
        **details,
    }


def evaluate_discovered_requirement(
    requirement,
    student_results: dict,
):

    requirement_type = requirement.requirement_type

    subject = requirement.subject

    student_result = (
        student_results.get(subject.strip().casefold())
        if subject
        else None
    )

    details = {
        "subject": subject,
        "student_grade": (
            student_result.grade
            if student_result is not None
            else None
        ),
        "minimum_grade": (
            requirement.minimum_credit_grade
            if requirement_type == "minimum_credits"
            else requirement.minimum_grade
        ),
        "required_value": {
            "minimum_credits": requirement.minimum_credit_count,
            "minimum_gpa": requirement.minimum_gpa,
            "minimum_percentage": requirement.minimum_percentage,
            "subject_requirement": requirement.minimum_years,
        }.get(requirement_type),
        "student_value": None,
    }

    if requirement.applicability != "confirmed":

        return unknown_assessment(
            "The applicability of this requirement to the "
            "student's academic credential has not been "
            "fully established.",
            **details,
        )

    if requirement.requirement_level != "required":

        return unknown_assessment(
            "This requirement has not been established "
            "as a mandatory admission criterion.",
            **details,
        )

    evidence = requirement.evidence.evidence_text

    # Additional conservative checks before comparing
    # extracted WAEC thresholds with student grades.
    if requirement_type in {
        "minimum_credits",
        "subject_requirement",
    }:

        grade = details["minimum_grade"]

        if grade is not None:

            if (
                requirement.credential_type != "WAEC"
                or not re.search(
                    r"\b(?:WAEC|WASSCE)\b",
                    evidence,
                    re.IGNORECASE,
                )
                or not re.search(
                    rf"\b{re.escape(grade)}\b",
                    evidence,
                    re.IGNORECASE,
                )
            ):

                return unknown_assessment(
                    "The supporting evidence does not "
                    "explicitly establish the extracted "
                    "WAEC grade threshold.",
                    **details,
                )

    if requirement_type == "subject_requirement":

        if not subject:

            return unknown_assessment(
                "The required academic subject could "
                "not be established.",
                **details,
            )

        if subject.casefold() not in evidence.casefold():

            return unknown_assessment(
                "The required subject is not explicitly "
                "identified in the supporting excerpt.",
                **details,
            )

        result = match_subject_requirement(
            student_result=student_result,
            requirement=requirement,
        )

        return {
            **details,
            "status": result["status"],
            "reason": result["reason"],
        }

    if requirement_type in {
        "minimum_credits",
        "minimum_gpa",
        "minimum_percentage",
    }:

        if requirement_type == "minimum_credits":

            count = requirement.minimum_credit_count

            if count is None or not re.search(
                rf"\b{count}\b",
                evidence,
            ):

                return unknown_assessment(
                    "The required number of credits "
                    "could not be confirmed from the "
                    "supporting excerpt.",
                    **details,
                )

        assessments = evaluate_aggregate_requirements(
            requirement=requirement,
            student_results=student_results,
        )

        for assessment in assessments:

            if (
                assessment["requirement_type"]
                == requirement_type
            ):

                return {
                    **details,
                    "status": assessment["status"],
                    "reason": assessment["reason"],
                    "required_value": assessment.get(
                        "required_value"
                    ),
                    "student_value": assessment.get(
                        "student_value"
                    ),
                }

    return unknown_assessment(
        "This requirement cannot be evaluated using "
        "the student's available WAEC results.",
        **details,
    )


def calculate_discovered_status(assessments: list):

    if not assessments:
        return "UNKNOWN"

    statuses = [
        assessment.status
        for assessment in assessments
    ]

    if "NOT_SATISFIED" in statuses:
        return "NOT_SATISFIED"

    if "UNKNOWN" in statuses:
        return "UNKNOWN"

    return "SATISFIED"


def build_discovered_academic_explanation(
    assessments: list,
):

    if not assessments:

        return (
            "No sufficiently supported admission "
            "requirements were retrieved for evaluation."
        )

    satisfied = sum(
        assessment.status == "SATISFIED"
        for assessment in assessments
    )

    not_satisfied = sum(
        assessment.status == "NOT_SATISFIED"
        for assessment in assessments
    )

    unknown = sum(
        assessment.status == "UNKNOWN"
        for assessment in assessments
    )

    return (
        f"Based on your recorded WAEC results, "
        f"{satisfied} retrieved requirements are satisfied, "
        f"{not_satisfied} are not satisfied, and "
        f"{unknown} require additional information. "
        "Complete admission eligibility has not been established."
    )