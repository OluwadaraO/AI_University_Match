from app.services.university_research import (
    research_university,
)


research = research_university(
    university_name="Texas A&M University",
    program_name="Biology",
    official_domain="artsci.tamu.edu",
    applicant_country="Nigeria",
    credential_type="WAEC",
    academic_year="2026-2027",
    include_scholarships=True,
)

print("\nUNIVERSITY:", research["university_name"])
print("PROGRAM:", research["program_name"])
print("DOMAIN:", research["official_domain"])

for category, sources in research["sources"].items():

    print("\n" + "=" * 70)
    print("CATEGORY:", category.upper())
    print("SOURCES FOUND:", len(sources))
    print("=" * 70)

    for source in sources:

        print("\nTITLE:", source["title"])
        print("URL:", source["url"])
        print("CONTENT:", source["content"])
        print("-" * 60)