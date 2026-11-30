from datetime import date
from types import SimpleNamespace

from app.ai.agents.financial_aid import (
    evaluate_financial_aid,
    evaluate_scholarship,
)


tuition = SimpleNamespace(
    annual_tuition=25000,
    currency="USD",
    academic_year="2026-2027",
    source_title="Test tuition source",
    source_url="https://example.com/tuition",
    verified_date=date.today(),
    evidence_text="Synthetic tuition record for testing.",
)

scholarship = SimpleNamespace(
    id=1,
    name="Test Merit Scholarship",
    scholarship_type="merit",
    coverage_type="partial",
    annual_amount=10000,
    international_eligible=True,
    eligibility_requirements="Test academic requirements.",
    application_required=True,
    renewable=True,
    application_deadline=None,
    academic_year="2026-2027",
    source_title="Test scholarship source",
    source_url="https://example.com/scholarships",
    verified_date=date.today(),
    evidence_text="Synthetic scholarship record for testing.",
)

university = SimpleNamespace(
    name="Test University",
    tuition_records=[tuition],
    scholarships=[scholarship],
)

preferences = SimpleNamespace(
    annual_tuition_budget=10000,
    scholarship_preference="full",
    scholarship_types=["merit"],
)


# Test 1: Tuition exceeds budget.

result = evaluate_financial_aid(
    university,
    preferences,
)

assert result.affordability_status == "ABOVE_BUDGET"
assert result.funding_gap == 15000

print("PASS: Tuition exceeds budget")


# Test 2: Tuition within budget.

preferences.annual_tuition_budget = 30000

result = evaluate_financial_aid(
    university,
    preferences,
)

assert result.affordability_status == "WITHIN_BUDGET"
assert result.funding_gap == 0

print("PASS: Tuition within budget")


# Test 3: Tuition equals budget.

preferences.annual_tuition_budget = 25000

result = evaluate_financial_aid(
    university,
    preferences,
)

assert result.affordability_status == "WITHIN_BUDGET"
assert result.funding_gap == 0

print("PASS: Tuition equals budget")


# Test 4: Missing tuition information.

university.tuition_records = []

result = evaluate_financial_aid(
    university,
    preferences,
)

assert result.affordability_status == "UNKNOWN"
assert result.funding_gap is None

print("PASS: Missing tuition information")


# Test 5: No budget provided.

university.tuition_records = [tuition]
preferences.annual_tuition_budget = None

result = evaluate_financial_aid(
    university,
    preferences,
)

assert result.affordability_status == "UNKNOWN"
assert result.funding_gap is None

print("PASS: No budget provided")


# Test 6: Zero tuition budget.

preferences.annual_tuition_budget = 0

result = evaluate_financial_aid(
    university,
    preferences,
)

assert result.funding_gap == 25000

print("PASS: Zero tuition budget")


# Test 7: Partial scholarship does not meet full preference.

result = evaluate_scholarship(
    scholarship,
    preferences,
)

assert result.matches_preference is False

print("PASS: Partial scholarship mismatch")


# Test 8: Full tuition scholarship matches preference.

scholarship.coverage_type = "full_tuition"
scholarship.annual_amount = None

result = evaluate_scholarship(
    scholarship,
    preferences,
)

assert result.matches_preference is True
assert result.eligibility_status == "UNKNOWN"

print("PASS: Full tuition scholarship match")


# Test 9: International students are not eligible.

scholarship.international_eligible = False

result = evaluate_scholarship(
    scholarship,
    preferences,
)

assert result.eligibility_status == "NOT_SATISFIED"

print("PASS: International eligibility restriction")


# Test 10: Expired scholarship deadline.

scholarship.international_eligible = True
scholarship.application_deadline = date(2020, 1, 1)

result = evaluate_scholarship(
    scholarship,
    preferences,
)

assert result.eligibility_status == "UNKNOWN"
assert "deadline has passed" in result.explanation

print("PASS: Expired scholarship deadline")


# Test 11: Unconfirmed scholarship must not reduce tuition.

preferences.annual_tuition_budget = 10000

scholarship.coverage_type = "partial"
scholarship.annual_amount = 10000

result = evaluate_financial_aid(
    university,
    preferences,
)

assert result.funding_gap == 15000

print("PASS: Unconfirmed funding is not deducted")


# Test 12: No student preferences.

result = evaluate_financial_aid(
    university,
    None,
)

assert result.annual_budget is None
assert result.affordability_status == "UNKNOWN"

print("PASS: No student preferences")


print("\nAll 12 financial aid tests passed!")