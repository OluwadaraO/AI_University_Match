from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator,
)


Region = Literal[
    "Northeast",
    "South",
    "Midwest",
    "West",
]

ScholarshipPreference = Literal[
    "full",
    "partial",
    "preferred",
    "none",
    "unsure",
]

ScholarshipType = Literal[
    "merit",
    "need",
    "external",
]


class StudentPreferenceCreate(BaseModel):

    intended_majors: list[str] = Field(
        default_factory=list,
        max_length=6,
    )

    preferred_regions: list[Region] = Field(
        default_factory=list,
        max_length=4,
    )

    annual_tuition_budget: int | None = Field(
        default=None,
        ge=0,
        le=200000,
    )

    scholarship_preference: ScholarshipPreference = "unsure"

    scholarship_types: list[ScholarshipType] = Field(
        default_factory=list,
        max_length=3,
    )

    model_config = {
        "extra": "forbid",
    }

    @field_validator("intended_majors")
    @classmethod
    def validate_majors(cls, majors: list[str]):

        cleaned = []
        seen = set()

        for major in majors:

            major = major.strip()

            if not major:
                raise ValueError(
                    "Intended majors cannot be empty."
                )

            if len(major) > 100:
                raise ValueError(
                    "Major names cannot exceed 100 characters."
                )

            normalized = major.casefold()

            if normalized not in seen:
                seen.add(normalized)
                cleaned.append(major)

        return cleaned

    @field_validator(
        "preferred_regions",
        "scholarship_types",
    )
    @classmethod
    def remove_duplicates(cls, values):
        return list(dict.fromkeys(values))

    @model_validator(mode="after")
    def validate_scholarship_preferences(self):

        if self.scholarship_preference == "none":
            self.scholarship_types = []

        return self


class StudentPreferenceResponse(StudentPreferenceCreate):

    id: int
    student_id: int

    model_config = {
        "from_attributes": True,
    }