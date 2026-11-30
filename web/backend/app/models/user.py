from sqlalchemy import Column, Integer, String, Boolean, false
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    email = Column(
        String,
        unique=True,
        nullable=False,
        index=True,
    )

    password_hash = Column(
        String,
        nullable=False,
    )


    onboarding_completed = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )

    student = relationship(
        "Student",
        back_populates="user",
        uselist=False,
    )

    saved_searches = relationship(
        "SavedSearch",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )