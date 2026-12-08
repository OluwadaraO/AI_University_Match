import re
from dataclasses import dataclass, field


ALLOWED_STATUSES = {
    "SATISFIED",
    "NOT_SATISFIED",
    "UNKNOWN",
}


@dataclass
class VerificationResult:
    is_valid: bool
    issues: list[str] = field(default_factory=list)


def extract_assessment_status(
    assessment: str,
) -> str | None:

    # Remove Markdown bold formatting before parsing.
    normalized = assessment.replace("**", "")

    matches = re.findall(
        r"(?im)^[ \t]*(?:Evaluation Status|Status)"
        r"[ \t]*:[ \t]*"
        r"(SATISFIED|NOT_SATISFIED|UNKNOWN)[ \t]*$",
        normalized,
    )

    if len(matches) != 1:
        return None

    return matches[0].upper()


def verify_assessment(
    assessment: str,
    expected_status: str,
) -> VerificationResult:

    if expected_status not in ALLOWED_STATUSES:
        raise ValueError(
            f"Unexpected status: {expected_status}"
        )

    actual_status = extract_assessment_status(
        assessment
    )

    issues = []

    if actual_status is None:
        issues.append(
            "Missing or ambiguous evaluation status. "
            "Return exactly one evaluation status: "
            "SATISFIED, NOT_SATISFIED, or UNKNOWN."
        )

    elif actual_status != expected_status:
        issues.append(
            f"Status mismatch: expected {expected_status}, "
            f"but AI returned {actual_status}."
        )

    return VerificationResult(
        is_valid=len(issues) == 0,
        issues=issues,
    )