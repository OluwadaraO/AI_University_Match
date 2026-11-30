from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.student_preference import (
    StudentPreferenceCreate,
)

AssessmentStatus = Literal[
    "SATISFIED",
    "NOT_SATISFIED",
    "UNKNOWN",
]


class AdmissionSourceResponse(BaseModel):
    id: int
    title: str
    url: str
    verified_date: date
    evidence_text: str | None = None
    admission_cycle: str | None = None

class SubjectAssessmentResponse(BaseModel):
    requirement_id: int
    subject_requirement_id: int
    subject: str
    requirement_level: str
    student_grade: str | None = None
    minimum_grade: str | None = None
    minimum_years: float | None = None
    minimum_course_level: str | None = None
    status: AssessmentStatus
    reason: str
    sources: list[AdmissionSourceResponse]

class AggregateAssessmentResponse(BaseModel):
    requirement_id: int
    requirement_type: str
    requirement_level: str = "required"

    required_value: float | None = None
    student_value: float | None = None

    minimum_grade: str | None = None
    gpa_scale: float | None = None

    status: AssessmentStatus
    reason: str

    sources: list[AdmissionSourceResponse]

class UniversityFitResponse(BaseModel):

    major_match: bool | None = None
    region_match: bool | None = None

    matched_preferences: int = 0
    evaluated_preferences: int = 0

    fit_score: float | None = None

    explanation: str

class FinancialSourceResponse(BaseModel):

    title: str
    url: str

    verified_date: date | None = None
    retrieved_date: date | None = None

    evidence_text: str
    academic_year: str

    source_origin: Literal[
        "database",
        "discovery",
    ] = "database"


class ScholarshipAssessmentResponse(BaseModel):

    scholarship_id: int | None = None
    name: str
    scholarship_type: str
    coverage_type: str

    annual_amount: int | None = None

    international_eligible: bool | None = None

    eligibility_status: AssessmentStatus = "UNKNOWN"

    eligibility_requirements: str

    application_required: bool | None = None
    renewable: bool | None = None
    application_deadline: date | None = None

    matches_preference: bool | None = None

    explanation: str

    source: FinancialSourceResponse


class FinancialAidResponse(BaseModel):

    annual_tuition: int | None = None

    published_tuition: int | None = None

    published_tuition_period: Literal[
        "annual",
        "semester",
        "unknown",
    ] | None = None

    published_tuition_applicability: Literal[
        "international",
        "nonresident",
        "general_undergraduate",
        "unknown",
    ] | None = None
    annual_budget: int | None = None

    currency: str = "USD"
    academic_year: str | None = None

    affordability_status: Literal[
        "WITHIN_BUDGET",
        "ABOVE_BUDGET",
        "UNKNOWN",
    ] = "UNKNOWN"

    funding_gap: int | None = None

    scholarship_preference: str = "unsure"

    scholarships: list[
        ScholarshipAssessmentResponse
    ] = Field(default_factory=list)

    source_origin: Literal[
        "database",
        "discovery",
    ] = "database"
    
    tuition_source: FinancialSourceResponse | None = None

    explanation: str

    ai_generated: bool = False
    ai_assessment: str | None = None

    disclaimer: str = (
        "Scholarship eligibility and funding are not guaranteed. "
        "Tuition estimates exclude living expenses."
    )

class DiscoveredSourceResponse(BaseModel):
    title: str
    url: str
    evidence_text: str
    retrieved_date: date


class DiscoveredRequirementResponse(BaseModel):
    requirement_type: str
    scope: str
    description: str
    source: DiscoveredSourceResponse

    subject: str | None = None
    student_grade: str | None = None
    minimum_grade: str | None = None

    required_value: float | None = None
    student_value: float | None = None

    status: AssessmentStatus = "UNKNOWN"
    reason: str = ""

class ProgramRecommendationResponse(BaseModel):
    university_id: int | None = None
    university_name: str
    university_country: str
    program_id: int | None = None
    program_name: str

    academic_status: AssessmentStatus
    evaluated_requirements_status: AssessmentStatus

    explanation: str
    subject_assessments: list[SubjectAssessmentResponse]
    aggregate_assessments: list[AggregateAssessmentResponse] = Field(
        default_factory=list
    )
    university_state: str | None = None
    university_region: str | None = None
    financial_aid: FinancialAidResponse | None = None
    university_fit: UniversityFitResponse | None = None
    executed_agents: list[str] = Field(
        default_factory=list
    )
    requirements_complete: bool = False
    ai_generated: bool = False
    ai_verified: bool = False
    ai_assessment: str | None = None
    ai_revisions: int = 0

    recommendation_origin: Literal[
        "database",
        "discovery",
    ] = "database"

    matched_major: str | None = None

    program_source: DiscoveredSourceResponse | None = None

    discovered_requirements: list[
        DiscoveredRequirementResponse
    ] = Field(default_factory=list)

    discovered_financial_sources: list[
        DiscoveredSourceResponse
    ] = Field(default_factory=list)

    disclaimer: str = (
        "This assessment is based on available academic "
        "evidence and does not guarantee admission."
    )


class RecommendationResponse(BaseModel):

    student_index: str
    student_country: str
    credential_type: str

    preferences_snapshot: StudentPreferenceCreate = Field(
        default_factory=StudentPreferenceCreate
    )

    total_recommendations: int
    discovery_warning: str | None = None

    recommendations: list[ProgramRecommendationResponse]