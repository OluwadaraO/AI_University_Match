from types import SimpleNamespace

from app.ai.agents.university_fit import (
    evaluate_university_fit,
)


university = SimpleNamespace(
    name="University of Illinois Urbana-Champaign",
    region="Midwest",
)

program = SimpleNamespace(
    name="Computer Science",
)

preferences = SimpleNamespace(
    intended_majors=["Computer Science"],
    preferred_regions=["Midwest"],
)


# Test 1: Both preferences match.

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.major_match is True
assert result.region_match is True
assert result.fit_score == 100

print("PASS: Both preferences match")


# Test 2: Region mismatch.

preferences.preferred_regions = ["South"]

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.major_match is True
assert result.region_match is False
assert result.fit_score == 50

print("PASS: Region mismatch")


# Test 3: Major mismatch.

preferences.intended_majors = ["Biology"]

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.major_match is False
assert result.region_match is False
assert result.fit_score == 0

print("PASS: Major mismatch")


# Test 4: Missing university region.

university.region = None

preferences.intended_majors = ["Computer Science"]
preferences.preferred_regions = ["Midwest"]

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.major_match is True
assert result.region_match is None
assert result.evaluated_preferences == 1
assert result.matched_preferences == 1
assert result.fit_score is None

print("PASS: Missing university location prevents misleading score")


# Test 5: No student preferences.

result = evaluate_university_fit(
    university,
    program,
    None,
)

assert result.fit_score is None

print("PASS: No student preferences")


# Test 6: Case-insensitive major matching.

preferences.intended_majors = ["computer science"]
preferences.preferred_regions = []

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.major_match is True
assert result.fit_score == 100

print("PASS: Case-insensitive matching")


# Test 7: Empty preferences.

preferences.intended_majors = []

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.fit_score is None
assert result.evaluated_preferences == 0

print("PASS: Empty preferences")


# Test 8: Only region preference requested.

university.region = "Midwest"

preferences.intended_majors = []
preferences.preferred_regions = ["Midwest"]

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.major_match is None
assert result.region_match is True
assert result.fit_score == 100
assert result.evaluated_preferences == 1

print("PASS: Region-only preference")


# Test 9: Region-only preference with unknown location.

university.region = None

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.major_match is None
assert result.region_match is None
assert result.fit_score is None
assert result.evaluated_preferences == 0

print("PASS: Region-only preference with missing location")


# Test 10: Case-insensitive region matching.

university.region = "Midwest"

preferences.intended_majors = [" computer science "]
preferences.preferred_regions = [" MIDWEST "]

result = evaluate_university_fit(
    university,
    program,
    preferences,
)

assert result.major_match is True
assert result.region_match is True
assert result.fit_score == 100

print("PASS: Case-insensitive major and region matching")


print("\nAll 10 university fit tests passed!")