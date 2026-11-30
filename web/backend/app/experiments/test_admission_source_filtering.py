from app.services.university_research import (
    is_relevant_admission_source,
)


def test_admission_source_filtering():

    cases = [
        (
            "https://example.edu/admissions/undergraduate",
            "Undergraduate Admissions",
            True,
        ),
        (
            "https://example.edu/admissions/international",
            "International First-Year Applicants",
            True,
        ),
        (
            "https://example.edu/admissions/nigeria",
            "Admission Requirements for Nigeria",
            True,
        ),
        (
            "https://engineering.example.edu/admissions",
            "First-Year Engineering Requirements",
            True,
        ),
        (
            "https://graduate.example.edu/admissions",
            "Admission Requirements",
            False,
        ),
        (
            "https://example.edu/admissions/graduate",
            "Graduate Admissions",
            False,
        ),
        (
            "https://example.edu/graduate-school/faq",
            "Frequently Asked Questions",
            False,
        ),
        (
            "https://example.edu/admissions/masters",
            "Application Requirements",
            False,
        ),
        (
            "https://example.edu/admissions/transfer-students",
            "Transfer Student Admissions",
            False,
        ),
        (
            "https://law.example.edu/admissions",
            "Admission Requirements",
            False,
        ),
        (
            "https://example.edu/faq",
            "Graduate Admissions FAQ",
            False,
        ),
        (
            "https://example.edu/admissions",
            "Undergraduate and Graduate Admissions",
            True,
        ),
        (
            "https://example.edu/admissions/requirements",
            "Requirements for High School Graduates",
            True,
        ),
        (
            "https://example.edu/programs/computer-science",
            "Undergraduate Computer Science Program",
            True,
        ),
        (
            "https://example.edu/faq",
            "Transfer Students FAQ",
            False,
        ),
    ]

    for url, title, expected in cases:

        source = {
            "url": url,
            "title": title,
        }

        actual = is_relevant_admission_source(source)

        assert actual == expected, (
            f"Unexpected filtering result for {url}: "
            f"expected {expected}, got {actual}"
        )

        print(
            f"PASS: {'Accepted' if actual else 'Rejected'}"
            f" | {title}"
        )

    print(
        f"\nAll {len(cases)} admission source "
        "filtering tests passed."
    )


if __name__ == "__main__":
    test_admission_source_filtering()