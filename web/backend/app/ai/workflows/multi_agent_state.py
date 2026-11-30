from typing import TypedDict

from app.models.university import University
from app.models.program import Program
from app.models.student_preference import StudentPreference

from app.schemas.recommendation import (
    ProgramRecommendationResponse,
)


class MultiAgentState(TypedDict):

    university: University
    program: Program

    student_country: str
    academic_results: list[str]

    preferences: StudentPreference | None

    recommendation: ProgramRecommendationResponse

    use_ai: bool

    executed_agents: list[str]