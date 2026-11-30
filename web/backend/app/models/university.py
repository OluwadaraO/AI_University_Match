from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class University(Base):
    __tablename__ = "universities"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    name = Column(
        String,
        nullable=False,
        index=True,
    )

    country = Column(
        String,
        nullable=False,
        index=True,
    )
    state = Column(
        String,
        nullable=True,
    )

    region = Column(
        String,
        nullable=True,
    )

    programs = relationship(
        "Program",
        back_populates="university",
        cascade="all, delete-orphan",
    )

    admission_requirements = relationship(
        "AdmissionRequirement",
        back_populates="university",
        cascade="all, delete-orphan",
    )

    tuition_records = relationship(
        "UniversityTuition",
        back_populates="university",
        cascade="all, delete-orphan",
    )

    scholarships = relationship(
        "Scholarship",
        back_populates="university",
        cascade="all, delete-orphan",
    )