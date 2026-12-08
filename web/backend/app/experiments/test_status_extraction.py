from app.ai.verification import (
    extract_assessment_status,
)


def main():

    cases = [
        (
            "Evaluation Status: SATISFIED",
            "SATISFIED",
        ),
        (
            "Evaluation Status: NOT_SATISFIED",
            "NOT_SATISFIED",
        ),
        (
            "Evaluation Status: UNKNOWN",
            "UNKNOWN",
        ),
        (
            "**Evaluation Status:** UNKNOWN",
            "UNKNOWN",
        ),
        (
            "Status: satisfied",
            "SATISFIED",
        ),
        (
            "The student appears qualified.",
            None,
        ),
        (
            "Evaluation Status: INVALID",
            None,
        ),
        (
            "Evaluation Status: SATISFIED\n"
            "Evaluation Status: UNKNOWN",
            None,
        ),
    ]

    passed = 0

    print("ASSESSMENT STATUS EXTRACTION TEST")
    print("=" * 60)

    for index, (response, expected) in enumerate(
        cases,
        start=1,
    ):

        actual = extract_assessment_status(response)

        success = actual == expected

        if success:
            passed += 1

        print(
            f"Case {index}: "
            f"Expected={expected} | "
            f"Actual={actual} | "
            f"{'PASS' if success else 'FAIL'}"
        )

    print("=" * 60)
    print(f"Tests passed: {passed}/{len(cases)}")

    assert passed == len(cases)


if __name__ == "__main__":
    main()