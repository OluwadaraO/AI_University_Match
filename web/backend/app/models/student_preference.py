from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import relationship

from app.database import Base


class StudentPreference(Base):
    __tablename__ = "student_preferences"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    student_id = Column(
        Integer,
        ForeignKey("students.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    intended_majors = Column(
        JSON,
        nullable=False,
        default=list,
    )

    preferred_regions = Column(
        JSON,
        nullable=False,
        default=list,
    )

    annual_tuition_budget = Column(
        Integer,
        nullable=True,
    )

    scholarship_preference = Column(
        String,
        nullable=False,
        default="unsure",
    )

    scholarship_types = Column(
        JSON,
        nullable=False,
        default=list,
    )

    student = relationship(
        "Student",
        back_populates="preferences",
    )