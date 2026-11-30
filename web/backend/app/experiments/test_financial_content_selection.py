from app.ai.agents.university_information import (
    select_financial_content,
    compact_sources,
)


def test_tuition_selection():

    source = {
        "content": "University homepage",
        "raw_content": (
            "Welcome to our university. " * 200
            + "\n2026-2027 Academic Year\n"
            + "International undergraduate tuition "
            + "is $25,000 per academic year.\n"
            + "Campus news and events. " * 200
        ),
    }

    selected = select_financial_content(
        source=source,
        category="tuition",
    )

    assert "$25,000" in selected
    assert "undergraduate tuition" in selected
    assert len(selected) <= 1800
    assert selected in source["raw_content"]

    print("PASS: Relevant tuition content selected")


def test_scholarship_selection():

    source = {
        "content": "University homepage",
        "raw_content": (
            "Campus navigation and events. " * 200
            + "\nInternational Merit Scholarship\n"
            + "Incoming international undergraduate "
            + "students are eligible for awards "
            + "of $10,000 per year.\n"
            + "Campus information. " * 200
        ),
    }

    selected = select_financial_content(
        source=source,
        category="scholarships",
    )

    assert "International Merit Scholarship" in selected
    assert "$10,000" in selected
    assert selected in source["raw_content"]

    print("PASS: Relevant scholarship content selected")


def test_missing_raw_content():

    source = {
        "content": "Annual tuition is $18,000.",
        "raw_content": "",
    }

    selected = select_financial_content(
        source=source,
        category="tuition",
    )

    assert selected == source["content"]

    print("PASS: Search excerpt fallback")


def test_nonfinancial_content_unchanged():

    sources = {
        "admissions": [
            {
                "title": "Admission Requirements",
                "url": "https://example.edu/admissions",
                "content": "A" * 1000,
                "raw_content": "B" * 5000,
            }
        ]
    }

    compacted = compact_sources(sources)

    assert compacted["admissions"][0]["content"] == (
        "A" * 500
    )

    print("PASS: Nonfinancial content unchanged")

def test_financial_source_prioritization():

    sources = {
        "tuition": [
            {
                "title": "Online Tuition 2025-2026",
                "url": "https://example.edu/online-tuition",
                "content": (
                    "Online undergraduate tuition "
                    "for 2025-2026."
                ),
            },
            {
                "title": "Out-of-State Tuition Waivers",
                "url": "https://example.edu/tuition-waivers",
                "content": (
                    "International students may apply "
                    "for tuition waivers."
                ),
            },
            {
                "title": "Undergraduate Tuition and Fees",
                "url": "https://example.edu/tuition",
                "content": (
                    "2026-2027 international undergraduate "
                    "annual tuition is $25,000."
                ),
            },
        ]
    }

    compacted = compact_sources(
        sources,
        academic_year="2026-2027",
    )

    selected = compacted["tuition"]

    assert len(selected) == 2

    assert selected[0]["url"] == (
        "https://example.edu/tuition"
    )

    assert all(
        source["url"] !=
        "https://example.edu/online-tuition"
        for source in selected
    )

    print("PASS: Relevant tuition sources prioritized")

if __name__ == "__main__":

    test_tuition_selection()
    test_scholarship_selection()
    test_missing_raw_content()
    test_nonfinancial_content_unchanged()
    test_financial_source_prioritization()

    print("\nAll 5 financial content tests passed.")