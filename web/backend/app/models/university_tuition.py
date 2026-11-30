from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Date,
    Text,
    UniqueConstraint,
    CheckConstraint,
)

from sqlalchemy.orm import relationship
from app.database import Base


class UniversityTuition(Base):

    __tablename__ = "university_tuitions"

    __table_args__ = (
        UniqueConstraint(
            "university_id",
            "academic_year",
            name="uq_university_tuition_year",
        ),
        CheckConstraint(
            "annual_tuition >= 0",
            name="ck_annual_tuition_positive",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
    )

    annual_tuition = Column(
        Integer,
        nullable=False,
    )

    currency = Column(
        String,
        nullable=False,
        default="USD",
    )

    academic_year = Column(
        String,
        nullable=False,
    )

    source_title = Column(String, nullable=False)

    source_url = Column(String, nullable=False)

    verified_date = Column(Date, nullable=False)

    evidence_text = Column(Text, nullable=False)

    university = relationship(
        "University",
        back_populates="tuition_records",
    )