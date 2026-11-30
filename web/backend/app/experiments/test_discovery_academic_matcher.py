from types import SimpleNamespace

from app.ai.agents.university_information import (
    ExtractedAdmissionRequirement,
    SourceEvidence,
)

from app.services.discovery_academic_matcher import (
    evaluate_discovered_requirement,
)


student_results = {
    "mathematics": SimpleNamespace(grade="A1"),
    "english language": SimpleNamespace(grade="B2"),
    "biology": SimpleNamespace(grade="B3"),
    "chemistry": SimpleNamespace(grade="C4"),
    "physics": SimpleNamespace(grade="B3"),
}


def make_requirement(requirement_type, evidence, **kwargs):

    values = {
        "requirement_type": requirement_type,
        "scope": "university",
        "applicability": "confirmed",
        "requirement_level": "required",
        "credential_type": "WAEC",
        "description": "Synthetic test requirement",
        "evidence": SourceEvidence(
            source_url="https://example.edu/admissions",
            evidence_text=evidence,
        ),
    }

    values.update(kwargs)

    return ExtractedAdmissionRequirement(**values)


def test_discovered_matching():

    cases = [
        (
            "Mathematics minimum grade",
            make_requirement(
                "subject_requirement",
                "WAEC Mathematics minimum grade C6.",
                subject="Mathematics",
                minimum_grade="C6",
            ),
            "SATISFIED",
        ),
        (
            "Biology minimum grade",
            make_requirement(
                "subject_requirement",
                "WAEC Biology minimum grade B2.",
                subject="Biology",
                minimum_grade="B2",
            ),
            "NOT_SATISFIED",
        ),
        (
            "Five WAEC credits",
            make_requirement(
                "minimum_credits",
                "Applicants need 5 WAEC subjects at C6 or better.",
                minimum_credit_count=5,
                minimum_credit_grade="C6",
            ),
            "SATISFIED",
        ),
        (
            "Insufficient recorded credits",
            make_requirement(
                "minimum_credits",
                "Applicants need 6 WAEC subjects at C6 or better.",
                minimum_credit_count=6,
                minimum_credit_grade="C6",
            ),
            "UNKNOWN",
        ),
        (
            "Minimum GPA",
            make_requirement(
                "minimum_gpa",
                "Applicants must have a GPA of 2.0 on a 4.0 scale.",
                minimum_gpa=2.0,
                gpa_scale=4.0,
            ),
            "UNKNOWN",
        ),
        (
            "Coursework duration",
            make_requirement(
                "subject_requirement",
                "Applicants must complete 3 years of Mathematics.",
                subject="Mathematics",
                minimum_years=3,
            ),
            "UNKNOWN",
        ),
        (
            "Unconfirmed applicability",
            make_requirement(
                "subject_requirement",
                "WAEC Mathematics minimum grade C6.",
                subject="Mathematics",
                minimum_grade="C6",
                applicability="unconfirmed",
            ),
            "UNKNOWN",
        ),
        (
            "Conditional requirement",
            make_requirement(
                "subject_requirement",
                "WAEC Biology minimum grade B2 unless exempt.",
                subject="Biology",
                minimum_grade="B2",
                applicability="conditional",
            ),
            "UNKNOWN",
        ),
        (
            "Unsupported grade threshold",
            make_requirement(
                "subject_requirement",
                "Applicants must study Mathematics.",
                subject="Mathematics",
                minimum_grade="C6",
            ),
            "UNKNOWN",
        ),
        (
            "Recommended grade",
            make_requirement(
                "subject_requirement",
                "WAEC Biology grade B2 is recommended.",
                subject="Biology",
                minimum_grade="B2",
                requirement_level="recommended",
            ),
            "UNKNOWN",
        ),
    ]

    for name, requirement, expected in cases:

        result = evaluate_discovered_requirement(
            requirement=requirement,
            student_results=student_results,
        )

        actual = result["status"]

        assert actual == expected, (
            f"{name}: expected {expected}, got {actual}"
        )

        print(f"PASS: {name} -> {actual}")

    print(f"\nAll {len(cases)} tests passed.")


if __name__ == "__main__":
    test_discovered_matching()