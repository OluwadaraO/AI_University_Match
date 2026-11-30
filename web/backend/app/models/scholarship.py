from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Boolean,
    Date,
    Text,
    UniqueConstraint,
    CheckConstraint,
)

from sqlalchemy.orm import relationship
from app.database import Base


class Scholarship(Base):

    __tablename__ = "scholarships"

    __table_args__ = (
        UniqueConstraint(
            "university_id",
            "name",
            "academic_year",
            name="uq_university_scholarship_year",
        ),
        CheckConstraint(
            "annual_amount IS NULL OR annual_amount >= 0",
            name="ck_scholarship_amount_positive",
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

    name = Column(
        String,
        nullable=False,
    )

    scholarship_type = Column(
        String,
        nullable=False,
    )

    coverage_type = Column(
        String,
        nullable=False,
    )

    annual_amount = Column(
        Integer,
        nullable=True,
    )

    currency = Column(
        String,
        nullable=False,
        default="USD",
    )

    international_eligible = Column(
        Boolean,
        nullable=True,
    )

    eligibility_requirements = Column(
        Text,
        nullable=False,
    )

    application_required = Column(
        Boolean,
        nullable=True,
    )

    renewable = Column(
        Boolean,
        nullable=True,
    )

    application_deadline = Column(
        Date,
        nullable=True,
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
        back_populates="scholarships",
    )