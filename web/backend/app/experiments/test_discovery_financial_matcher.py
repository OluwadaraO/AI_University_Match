from datetime import date
from types import SimpleNamespace

from app.ai.agents.university_information import (
    UniversityInformation,
    ExtractedTuition,
    ExtractedScholarship,
    SourceEvidence,
)

from app.services.discovery_financial_matcher import (
    evaluate_discovered_finances,
)


ACADEMIC_YEAR = "2026-2027"

research = {
    "university_name": "Example University",
    "retrieved_date": date.today(),
    "sources": {},
}

preferences = SimpleNamespace(
    annual_tuition_budget=20000,
    scholarship_preference="full",
    scholarship_types=["merit"],
)


def make_information(
    tuition_amount=None,
    tuition_evidence=None,
    scholarships=None,
):

    tuition = None

    if tuition_amount is not None:

        tuition = ExtractedTuition(
            annual_tuition=tuition_amount,
            currency="USD",
            academic_year=ACADEMIC_YEAR,
            evidence=SourceEvidence(
                source_url="https://example.edu/tuition",
                evidence_text=(
                    tuition_evidence
                    or (
                        "2026-2027 international undergraduate "
                        f"annual tuition is ${tuition_amount:,}."
                    )
                ),
            ),
        )

    return UniversityInformation(
        university_name="Example University",
        program_name="Computer Science",
        tuition=tuition,
        scholarships=scholarships or [],
    )


def evaluate(information, prefs=preferences):

    return evaluate_discovered_finances(
        information=information,
        research=research,
        preferences=prefs,
        academic_year=ACADEMIC_YEAR,
    )


def test_financial_matching():

    result = evaluate(
        make_information(25000)
    )

    assert result.annual_tuition == 25000
    assert result.affordability_status == "ABOVE_BUDGET"
    assert result.funding_gap == 5000

    print("PASS: Tuition above budget")

    result = evaluate(
        make_information(15000)
    )

    assert result.affordability_status == "WITHIN_BUDGET"
    assert result.funding_gap == 0

    print("PASS: Tuition within budget")

    result = evaluate(
        make_information(20000)
    )

    assert result.affordability_status == "WITHIN_BUDGET"
    assert result.funding_gap == 0

    print("PASS: Tuition equals budget")

    result = evaluate(
        make_information()
    )

    assert result.affordability_status == "UNKNOWN"
    assert result.funding_gap is None

    print("PASS: Missing tuition")

    result = evaluate(
        make_information(
            12000,
            "2026-2027 international undergraduate "
            "tuition is $12,000 per semester.",
        )
    )

    assert result.annual_tuition is None

    print("PASS: Reject semester tuition as annual tuition")

    result = evaluate(
        make_information(
            15000,
            "2026-2027 undergraduate resident "
            "annual tuition is $15,000.",
        )
    )

    assert result.annual_tuition is None

    print("PASS: Reject resident tuition")

    result = evaluate(
        make_information(
            15000,
            "2025-2026 international undergraduate "
            "annual tuition is $15,000.",
        )
    )

    assert result.annual_tuition is None

    print("PASS: Reject outdated tuition")

    result = evaluate(
        make_information(25000),
        prefs=None,
    )

    assert result.annual_tuition == 25000
    assert result.affordability_status == "UNKNOWN"
    assert result.funding_gap is None

    print("PASS: Missing student budget")

    scholarship = ExtractedScholarship(
        name="Presidential Scholarship",
        scholarship_type="merit",
        coverage_type="full_tuition",
        annual_amount=25000,
        international_eligible=True,
        eligibility_requirements="Academic merit",
        academic_year=ACADEMIC_YEAR,
        evidence=SourceEvidence(
            source_url=(
                "https://example.edu/scholarships"
            ),
            evidence_text=(
                "Presidential Scholarship is a merit-based "
                "full tuition award of $25,000 per year. "
                "International students are eligible."
            ),
        ),
    )

    result = evaluate(
        make_information(
            25000,
            scholarships=[scholarship],
        )
    )

    assessment = result.scholarships[0]

    assert assessment.matches_preference is True
    assert assessment.international_eligible is True
    assert assessment.eligibility_status == "UNKNOWN"

    print("PASS: Full tuition scholarship preference")

    assert result.funding_gap == 5000

    print("PASS: Unconfirmed scholarship not deducted")

    assert assessment.scholarship_id is None
    assert assessment.source.verified_date is None
    assert assessment.source.retrieved_date == date.today()

    print("PASS: Accurate source provenance")

    unsupported = scholarship.model_copy(
        update={
            "evidence": SourceEvidence(
                source_url=(
                    "https://example.edu/scholarships"
                ),
                evidence_text=(
                    "Presidential Scholarship: $25,000."
                ),
            )
        }
    )

    result = evaluate(
        make_information(
            25000,
            scholarships=[unsupported],
        )
    )

    assessment = result.scholarships[0]

    assert assessment.international_eligible is None
    assert assessment.annual_amount is None
    assert assessment.coverage_type == "unknown"
    assert assessment.matches_preference is None

    print("PASS: Unsupported scholarship claims")

    print("\nAll 12 financial tests passed.")

def test_financial_regressions():

    # 1. Undergraduate tuition substring regression.
    result = evaluate(
        make_information(
            25000,
            "2026-2027 international undergraduate "
            "tuition is $25,000 per year.",
        )
    )

    assert result.annual_tuition == 25000

    print("PASS: Undergraduate tuition accepted")

    # 2. Supported semester tuition.
    information = make_information()

    information.tuition = ExtractedTuition(
        semester_tuition=18300,
        semesters_per_year=2,
        currency="USD",
        academic_year=ACADEMIC_YEAR,
        evidence=SourceEvidence(
            source_url="https://example.edu/tuition",
            evidence_text=(
                "2026-2027 undergraduate tuition for "
                "non-Pennsylvania residents is $18,300 "
                "per semester. The academic year consists "
                "of two semesters."
            ),
        ),
    )

    result = evaluate(information)

    assert result.annual_tuition == 36600
    assert result.affordability_status == "ABOVE_BUDGET"
    assert result.funding_gap == 16600

    print("PASS: Semester tuition annualized")
    print("PASS: Correct annual funding gap")

    # 3. Unsupported semester count.
    information.tuition.evidence.evidence_text = (
        "2026-2027 international undergraduate tuition "
        "is $18,300 per semester."
    )

    result = evaluate(information)

    assert result.annual_tuition is None
    assert result.affordability_status == "UNKNOWN"
    assert result.funding_gap is None

    print("PASS: Unsupported annualization rejected")

    # 4. State-specific nonresident tuition.
    result = evaluate(
        make_information(
            30000,
            "2026-2027 undergraduate annual tuition "
            "for non-Pennsylvania residents is $30,000.",
        )
    )

    assert result.annual_tuition == 30000
    assert result.funding_gap == 10000

    print("PASS: State-specific nonresident tuition")

    # 5. Graduate tuition must still be rejected.
    result = evaluate(
        make_information(
            30000,
            "2026-2027 international undergraduate and "
            "graduate tuition information. "
            "Graduate tuition is $30,000 per year.",
        )
    )

    assert result.annual_tuition is None

    print("PASS: Graduate tuition rejected")

    # 6. Variable scholarship opportunity.
    scholarship = ExtractedScholarship(
        name="International Merit Scholarships",
        scholarship_type="merit",
        coverage_type="variable",
        annual_amount=20000,
        international_eligible=True,
        eligibility_requirements="Academic merit",
        academic_year=None,
        evidence=SourceEvidence(
            source_url="https://example.edu/scholarships",
            evidence_text=(
                "International Merit Scholarships offer "
                "awards of up to $20,000 per year. "
                "International first-year applicants "
                "are automatically considered."
            ),
        ),
    )

    result = evaluate(
        make_information(
            36600,
            scholarships=[scholarship],
        )
    )

    assert len(result.scholarships) == 1

    assessment = result.scholarships[0]

    assert assessment.coverage_type == "variable"
    assert assessment.annual_amount is None
    assert "$20,000" in assessment.source.evidence_text

    print("PASS: Variable scholarship amount preserved as evidence")

    # 7. International applicants may be considered.
    assert assessment.international_eligible is True
    assert assessment.eligibility_status == "UNKNOWN"

    print("PASS: International scholarship consideration")

    # 8. Variable funding must not reduce tuition.
    assert result.funding_gap == 16600

    print("PASS: Variable scholarship not deducted")

    # 9. Partial scholarships remain visible.
    partial = scholarship.model_copy(
        update={
            "name": "Merit Scholarship",
            "coverage_type": "partial",
            "annual_amount": 5000,
            "evidence": SourceEvidence(
                source_url="https://example.edu/scholarships",
                evidence_text=(
                    "Merit Scholarship is a partial "
                    "award of $5,000 per year. "
                    "International students are eligible."
                ),
            ),
        }
    )

    result = evaluate(
        make_information(
            36600,
            scholarships=[partial],
        )
    )

    assert len(result.scholarships) == 1
    assert result.scholarships[0].matches_preference is False
    assert result.scholarships[0].annual_amount == 5000

    print("PASS: Partial scholarship retained despite full preference")

    print("\nAll financial regression checks passed.")

def test_published_financial_information():

    # 1. General undergraduate tuition with an
    # unconfirmed billing period and applicability.
    information = make_information(
        33990,
        (
            "2026-2027 Tuition Rates\n"
            "## Undergraduate Charleston Campus\n"
            "### Living On Campus\n"
            "| Direct Costs |\n"
            "| Tuition | $33,990 |\n"
            "| Housing | $8,506 |\n"
            "| Meals | $5,300 |\n"
            "| Fees | $500 |\n"
            "| Total fixed charges | $47,796 |"
        ),
    )

    information.tuition.tuition_applicability = (
        "general_undergraduate"
    )

    result = evaluate(information)

    assert result.published_tuition == 33990
    assert result.published_tuition_period == "unknown"

    assert (
        result.published_tuition_applicability
        == "general_undergraduate"
    )

    assert result.annual_tuition is None
    assert result.affordability_status == "UNKNOWN"
    assert result.funding_gap is None
    assert result.tuition_source is not None

    print("PASS: Published undergraduate tuition preserved")

    # 2. General annual tuition with unconfirmed
    # international applicability.
    information.tuition.evidence.evidence_text = (
        "2026-2027 undergraduate annual tuition "
        "is $33,990."
    )

    result = evaluate(information)

    assert result.published_tuition == 33990
    assert result.published_tuition_period == "annual"
    assert result.annual_tuition is None
    assert result.affordability_status == "UNKNOWN"

    print("PASS: General annual tuition remains unconfirmed")

    # 3. Universal undergraduate tuition.
    information.tuition.evidence.evidence_text = (
        "2026-2027 undergraduate annual tuition "
        "is $33,990. All undergraduate students "
        "pay the same tuition regardless of residency."
    )

    result = evaluate(information)

    assert result.annual_tuition == 33990
    assert result.affordability_status == "ABOVE_BUDGET"
    assert result.funding_gap == 13990

    print("PASS: Universal tuition affordability calculated")

    # 4. Reject an amount belonging to housing.
    information.tuition.evidence.evidence_text = (
        "2026-2027 undergraduate tuition rates. "
        "| Tuition | $25,000 | "
        "| Housing | $33,990 |"
    )

    result = evaluate(information)

    assert result.published_tuition is None
    assert result.annual_tuition is None

    print("PASS: Housing amount not mistaken for tuition")

    # 5. Full tuition scholarship with an additional
    # variable housing and meal allowance.
    scholarship = ExtractedScholarship(
        name="Presidential Scholarship",
        scholarship_type="merit",
        coverage_type="full_tuition",
        annual_amount=13700,
        international_eligible=None,
        eligibility_requirements=(
            "High school GPA of 3.75 or higher. "
            "Successful interview required."
        ),
        academic_year=None,
        evidence=SourceEvidence(
            source_url=(
                "https://example.edu/scholarships"
            ),
            evidence_text=(
                "Presidential Scholarship. "
                "High school GPA of 3.75 or higher. "
                "Successful interview required. "
                "Full tuition and comprehensive fee. "
                "Housing and meal plan award of "
                "up to $13,700."
            ),
        ),
    )

    result = evaluate(
        make_information(
            33990,
            scholarships=[scholarship],
        )
    )

    assert len(result.scholarships) == 1

    assessment = result.scholarships[0]

    assert assessment.coverage_type == "full_tuition"
    assert assessment.annual_amount is None
    assert assessment.scholarship_type == "unknown"
    assert assessment.matches_preference is None

    print("PASS: Full tuition classification preserved")

    # 6. Unknown international eligibility should
    # not remove a published scholarship.
    assert assessment.international_eligible is None
    assert assessment.eligibility_status == "UNKNOWN"

    print("PASS: Scholarship with unknown eligibility retained")

    # 7. Unconfirmed scholarship funding must not
    # reduce the funding gap.
    assert result.funding_gap == 13990

    print("PASS: Unconfirmed full tuition award not deducted")
    # 8. Full tuition preference without a specific
    # scholarship type restriction.
    coverage_only_preferences = SimpleNamespace(
        annual_tuition_budget=20000,
        scholarship_preference="full",
        scholarship_types=[],
    )

    result = evaluate(
        make_information(
            33990,
            scholarships=[scholarship],
        ),
        prefs=coverage_only_preferences,
    )

    assessment = result.scholarships[0]

    assert assessment.matches_preference is True
    assert assessment.international_eligible is None
    assert assessment.eligibility_status == "UNKNOWN"
    assert result.funding_gap == 13990

    print("PASS: Coverage preference independent of eligibility")
    print("\nAll 8 published financial information checks passed.")


if __name__ == "__main__":
    test_financial_matching()
    test_financial_regressions()
    test_published_financial_information()