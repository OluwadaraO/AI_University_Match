from app.ai.agents.university_discovery import (
    university_name_supported,
)


source = {
    "title": "USC Viterbi School of Engineering",
    "domain": "viterbischool.usc.edu",
    "content": (
        "USC offers an undergraduate "
        "degree in Computer Engineering."
    ),
}


assert university_name_supported(
    "University of Southern California",
    source,
)

print("PASS: University abbreviation supported")


assert university_name_supported(
    "USC",
    source,
)

print("PASS: Abbreviated institution name")


assert not university_name_supported(
    "University of California Los Angeles",
    source,
)

print("PASS: Unsupported university rejected")


incorrect_domain = {
    **source,
    "domain": "example.edu",
}


assert not university_name_supported(
    "University of Southern California",
    incorrect_domain,
)

print("PASS: Unrelated domain rejected")


full_name_source = {
    "title": "University of Southern California",
    "domain": "usc.edu",
    "content": "Undergraduate Computer Engineering",
}


assert university_name_supported(
    "University of Southern California",
    full_name_source,
)

print("PASS: Full university name supported")


print("\nAll 5 university name tests passed.")