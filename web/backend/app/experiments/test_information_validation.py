import json

from unittest.mock import patch
from types import SimpleNamespace

from app.ai.agents.university_information import (
    parse_university_information,
    extract_university_information,
    validate_information,
    UniversityInformation,
)

from app.services import discovery_recommendation_service as service


ACADEMIC_YEAR = "2026-2027"

ADMISSION_URL = "https://example.edu/admissions"
TUITION_URL = "https://example.edu/tuition"
SCHOLARSHIP_URL = "https://example.edu/scholarships"

ADMISSION_EVIDENCE = (
    "WAEC applicants must have a minimum grade "
    "of C6 in Mathematics."
)

TUITION_EVIDENCE = (
    "Annual undergraduate nonresident tuition "
    "for 2026-2027 is $18,000."
)

SCHOLARSHIP_EVIDENCE = (
    "International undergraduate students are eligible "
    "for an annual merit scholarship of $5,000."
)


def make_evidence(url, text):

    return {
        "source_url": url,
        "evidence_text": text,
    }


def make_requirement():

    return {
        "requirement_type": "subject_requirement",
        "scope": "university",
        "applicability": "confirmed",
        "requirement_level": "required",
        "credential_type": "WAEC",
        "subject": "Mathematics",
        "minimum_grade": "C6",
        "description": "Minimum Mathematics grade of C6.",
        "evidence": make_evidence(
            ADMISSION_URL,
            ADMISSION_EVIDENCE,
        ),
    }


def make_tuition():

    return {
        "annual_tuition": 18000,
        "currency": "USD",
        "academic_year": ACADEMIC_YEAR,
        "evidence": make_evidence(
            TUITION_URL,
            TUITION_EVIDENCE,
        ),
    }


def make_scholarship():

    return {
        "name": "International Merit Scholarship",
        "scholarship_type": "merit",
        "coverage_type": "partial",
        "annual_amount": 5000,
        "international_eligible": True,
        "eligibility_requirements": (
            "International undergraduate student."
        ),
        "academic_year": ACADEMIC_YEAR,
        "evidence": make_evidence(
            SCHOLARSHIP_URL,
            SCHOLARSHIP_EVIDENCE,
        ),
    }


def make_payload():

    return {
        "university_name": "Example University",
        "program_name": "Computer Engineering",
        "admission_requirements": [
            make_requirement()
        ],
        "tuition": make_tuition(),
        "scholarships": [
            make_scholarship()
        ],
    }


def make_research():

    return {
        "university_name": "Example University",
        "program_name": "Computer Engineering",
        "applicant_country": "Nigeria",
        "credential_type": "WAEC",
        "academic_year": ACADEMIC_YEAR,
        "sources": {
            "admissions": [
                {
                    "title": "Admission Requirements",
                    "url": ADMISSION_URL,
                    "content": ADMISSION_EVIDENCE,
                }
            ],
            "tuition": [
                {
                    "title": "Undergraduate Tuition",
                    "url": TUITION_URL,
                    "content": TUITION_EVIDENCE,
                }
            ],
            "scholarships": [
                {
                    "title": "International Scholarships",
                    "url": SCHOLARSHIP_URL,
                    "content": SCHOLARSHIP_EVIDENCE,
                }
            ],
        },
    }


def parse(payload):

    return parse_university_information(
        response=json.dumps(payload),
        university_name="Example University",
        program_name="Computer Engineering",
    )


def test_valid_extraction():

    information = parse(make_payload())

    assert len(information.admission_requirements) == 1
    assert information.tuition.annual_tuition == 18000
    assert len(information.scholarships) == 1

    assert information.extraction_failed is False
    assert information.extraction_partial is False

    print("PASS: Valid extraction")


def test_invalid_requirement():

    payload = make_payload()

    invalid_requirement = make_requirement()
    invalid_requirement["requirement_type"] = "minimum_grade"

    payload["admission_requirements"].append(
        invalid_requirement
    )

    information = parse(payload)

    assert len(information.admission_requirements) == 1
    assert information.tuition.annual_tuition == 18000
    assert len(information.scholarships) == 1

    assert information.extraction_failed is False
    assert information.extraction_partial is True

    print("PASS: Invalid admission requirement isolated")


def test_invalid_tuition():

    payload = make_payload()

    payload["tuition"]["annual_tuition"] = -18000

    information = parse(payload)

    assert information.tuition is None
    assert len(information.admission_requirements) == 1
    assert len(information.scholarships) == 1

    assert information.extraction_partial is True

    print("PASS: Invalid tuition isolated")


def test_invalid_scholarship():

    payload = make_payload()

    invalid_scholarship = make_scholarship()
    invalid_scholarship["coverage_type"] = "unsupported"

    payload["scholarships"].append(
        invalid_scholarship
    )

    information = parse(payload)

    assert len(information.scholarships) == 1
    assert information.tuition is not None
    assert len(information.admission_requirements) == 1

    assert information.extraction_partial is True

    print("PASS: Invalid scholarship isolated")


def test_invalid_json():

    with patch(
        "app.ai.agents.university_information.generate_text",
        return_value="This is not valid JSON",
    ):

        information = extract_university_information(
            make_research()
        )

    assert information.extraction_failed is True
    assert information.tuition is None
    assert information.admission_requirements == []
    assert information.scholarships == []

    print("PASS: Invalid JSON handled safely")


def test_unsupported_evidence():

    payload = make_payload()

    payload["tuition"]["evidence"]["evidence_text"] = (
        "Unsupported tuition evidence."
    )

    information = parse(payload)

    information = validate_information(
        information=information,
        sources=make_research()["sources"],
        academic_year=ACADEMIC_YEAR,
    )

    assert information.tuition is None
    assert len(information.admission_requirements) == 1
    assert len(information.scholarships) == 1

    print("PASS: Unsupported evidence rejected")


def test_missing_information():

    payload = {
        "university_name": "Example University",
        "program_name": "Computer Engineering",
        "location": None,
        "admission_requirements": [],
        "tuition": None,
        "scholarships": [],
    }

    information = parse(payload)

    assert information.extraction_failed is False
    assert information.extraction_partial is False

    assert information.tuition is None
    assert information.scholarships == []

    print("PASS: Missing information handled safely")


def test_partial_extraction_not_cached():

    payload = make_payload()

    payload["admission_requirements"][0][
        "requirement_type"
    ] = "minimum_grade"

    information = parse(payload)

    candidate = SimpleNamespace(
        university_name="Example University",
        official_domain="example.edu",
        program_name="Computer Engineering",
        matched_major="Computer Engineering",
    )

    with (
        patch.object(
            service,
            "research_cache",
        ) as cache,
        patch.object(
            service,
            "research_university",
            return_value=make_research(),
        ),
        patch.object(
            service,
            "extract_university_information",
            return_value=information,
        ),
    ):

        cache.get.return_value = None

        _, result = service.get_university_information(
            candidate=candidate,
            student_country="Nigeria",
            academic_year=ACADEMIC_YEAR,
        )

        assert result.extraction_partial is True
        assert result.tuition.annual_tuition == 18000
        assert len(result.scholarships) == 1

        cache.set.assert_not_called()

    print("PASS: Partial extraction preserved without caching")


def test_complete_extraction_cached():

    information = parse(make_payload())

    candidate = SimpleNamespace(
        university_name="Example University",
        official_domain="example.edu",
        program_name="Computer Engineering",
        matched_major="Computer Engineering",
    )

    with (
        patch.object(
            service,
            "research_cache",
        ) as cache,
        patch.object(
            service,
            "research_university",
            return_value=make_research(),
        ),
        patch.object(
            service,
            "extract_university_information",
            return_value=information,
        ),
    ):

        cache.get.return_value = None

        service.get_university_information(
            candidate=candidate,
            student_country="Nigeria",
            academic_year=ACADEMIC_YEAR,
        )

        cache.set.assert_called_once()

    print("PASS: Successful extraction cached")


def test_partial_response_end_to_end():

    payload = make_payload()

    payload["admission_requirements"][0][
        "requirement_type"
    ] = "minimum_grade"

    with patch(
        "app.ai.agents.university_information.generate_text",
        return_value=json.dumps(payload),
    ):

        information = extract_university_information(
            make_research()
        )

    assert information.extraction_failed is False
    assert information.extraction_partial is True

    assert information.admission_requirements == []
    assert information.tuition.annual_tuition == 18000
    assert len(information.scholarships) == 1

    print("PASS: Partial response survives extraction pipeline")

def test_markdown_evidence_normalization():
    from app.ai.agents.university_information import (
        normalize_text,
    )

    source = (
        r"Undergraduate Programs Tuition\*\*"
        "$593$1,779$17,790"
    )

    extracted = (
        "Undergraduate Programs Tuition**"
        "$593$1,779$17,790"
    )

    assert normalize_text(extracted) in normalize_text(source)

    print("PASS: Escaped Markdown evidence accepted")

    # Incorrect tuition must still be rejected.
    incorrect = extracted.replace("$17,790", "$12,000")

    assert normalize_text(incorrect) not in normalize_text(source)

    print("PASS: Modified tuition evidence rejected")

    # Fabricated information must still be rejected.
    fabricated = extracted + " International students pay no tuition."

    assert normalize_text(fabricated) not in normalize_text(source)

    print("PASS: Fabricated evidence rejected")

    # Missing intermediate content must still be rejected.
    incomplete = extracted.replace("$1,779", "")

    assert normalize_text(incomplete) not in normalize_text(source)

    print("PASS: Noncontinuous evidence rejected")


def test_cross_category_financial_evidence():

    payload = make_payload()
    research = make_research()

    scholarship_source = research["sources"][
        "scholarships"
    ].pop()

    research["sources"]["tuition"].append(
        scholarship_source
    )

    information = validate_information(
        information=parse(payload),
        sources=research["sources"],
        academic_year=ACADEMIC_YEAR,
    )

    assert len(information.scholarships) == 1
    assert information.tuition is not None
    assert information.extraction_partial is False

    assert (
        information.scholarships[0].evidence.source_url
        == SCHOLARSHIP_URL
    )

    print("PASS: Scholarship evidence from tuition source accepted")

def test_reverse_cross_category_evidence():

    payload = make_payload()
    research = make_research()

    tuition_source = research["sources"][
        "tuition"
    ].pop()

    research["sources"]["scholarships"].append(
        tuition_source
    )

    information = validate_information(
        information=parse(payload),
        sources=research["sources"],
        academic_year=ACADEMIC_YEAR,
    )

    assert information.tuition is not None
    assert information.tuition.annual_tuition == 18000
    assert len(information.scholarships) == 1
    assert information.extraction_partial is False

    print("PASS: Tuition evidence from scholarship source accepted")

def test_unsupported_cross_category_evidence():

    payload = make_payload()
    research = make_research()

    scholarship_source = research["sources"][
        "scholarships"
    ].pop()

    research["sources"]["tuition"].append(
        scholarship_source
    )

    payload["scholarships"][0]["evidence"][
        "evidence_text"
    ] = SCHOLARSHIP_EVIDENCE.replace(
        "$5,000",
        "$50,000",
    )

    payload["scholarships"][0]["annual_amount"] = 50000

    information = validate_information(
        information=parse(payload),
        sources=research["sources"],
        academic_year=ACADEMIC_YEAR,
    )

    assert information.scholarships == []
    assert information.tuition is not None
    assert information.extraction_partial is True

    print("PASS: Fabricated cross-category evidence rejected")


def test_incorrect_financial_source_url():

    payload = make_payload()
    research = make_research()

    payload["scholarships"][0]["evidence"][
        "source_url"
    ] = TUITION_URL

    information = validate_information(
        information=parse(payload),
        sources=research["sources"],
        academic_year=ACADEMIC_YEAR,
    )

    assert information.scholarships == []
    assert information.tuition is not None
    assert information.extraction_partial is True

    print("PASS: Incorrect financial source URL rejected") 

if __name__ == "__main__":

    test_valid_extraction()
    test_invalid_requirement()
    test_invalid_tuition()
    test_invalid_scholarship()
    test_invalid_json()
    test_unsupported_evidence()
    test_missing_information()
    test_partial_extraction_not_cached()
    test_complete_extraction_cached()
    test_partial_response_end_to_end()
    test_markdown_evidence_normalization()
    test_cross_category_financial_evidence()
    test_reverse_cross_category_evidence()
    test_unsupported_cross_category_evidence()
    test_incorrect_financial_source_url()

    print("\nAll 15 information extraction tests passed.")