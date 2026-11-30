from app.ai.agents.university_discovery import (
    discover_universities,
)


universities = discover_universities(
    intended_majors=["Biology"],
    preferred_regions=["South"],
    max_universities=3,
)

print(f"\nDiscovered {len(universities)} universities.\n")

for university in universities:

    print(
        "UNIVERSITY:",
        university.university_name,
    )

    print("PROGRAM:", university.program_name)
    print("STATE:", university.state)
    print("DOMAIN:", university.official_domain)
    print("SOURCE:", university.program_source_url)
    print("EVIDENCE:", university.evidence_text)

    print("-" * 70)