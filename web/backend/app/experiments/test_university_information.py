from app.services.university_research import (
    research_university,
)

from app.ai.agents.university_information import (
    extract_university_information,
)


research = research_university(
    university_name="Texas A&M University",
    program_name="Biology",
    official_domain="tamu.edu",
    applicant_country="Nigeria",
    credential_type="WAEC",
    academic_year="2026-2027",
    include_scholarships=True,
)

print("\nRETRIEVED SOURCES")

for category, sources in research["sources"].items():
    print(f"{category}: {len(sources)}")

print("\nExtracting university information...")

information = extract_university_information(
    research
)

print("\nEXTRACTED UNIVERSITY INFORMATION")

print(
    information.model_dump_json(indent=2)
)

print("\nSUMMARY")

print(
    "Admission requirements:",
    len(information.admission_requirements),
)

print(
    "Tuition found:",
    information.tuition is not None,
)

print(
    "Scholarships found:",
    len(information.scholarships),
)

print(
    "Location found:",
    information.location is not None,
)