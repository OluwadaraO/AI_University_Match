from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.schemas.recommendation import RecommendationResponse
from app.schemas.student_preference import StudentPreferenceCreate


class SavedSearchCreate(BaseModel):

    name: str = Field(
        min_length=1,
        max_length=150,
    )

    recommendations_snapshot: RecommendationResponse

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError("Search name cannot be empty.")

        return value


class SavedSearchSummary(BaseModel):

    id: int
    name: str
    created_at: datetime

    preferences_snapshot: StudentPreferenceCreate

    total_recommendations: int


class SavedSearchResponse(SavedSearchSummary):

    recommendations_snapshot: RecommendationResponse