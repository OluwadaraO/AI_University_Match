from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.dependencies import get_db
from app.security.dependencies import get_current_user

from app.models.student import Student
from app.models.user import User
from app.models.student_preference import StudentPreference

from app.schemas.student_preference import (
    StudentPreferenceCreate,
    StudentPreferenceResponse,
)


router = APIRouter(
    prefix="/preferences",
    tags=["Student Preferences"],
)


def get_authenticated_student(
    db: Session,
    current_user: User,
) -> Student:

    student = (
        db.query(Student)
        .filter(Student.user_id == current_user.id)
        .first()
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found.",
        )

    return student


@router.get(
    "/me",
    response_model=StudentPreferenceResponse | None,
)
def get_my_preferences(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    student = get_authenticated_student(
        db,
        current_user,
    )

    return (
        db.query(StudentPreference)
        .filter(
            StudentPreference.student_id == student.id
        )
        .first()
    )


@router.put(
    "/me",
    response_model=StudentPreferenceResponse,
)
def save_my_preferences(
    payload: StudentPreferenceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    student = get_authenticated_student(
        db,
        current_user,
    )

    preference_data = payload.model_dump()

    statement = insert(StudentPreference).values(
        student_id=student.id,
        **preference_data,
    )

    statement = statement.on_conflict_do_update(
        index_elements=["student_id"],
        set_=preference_data,
    )

    try:
        db.execute(statement)
        db.commit()

    except Exception:
        db.rollback()
        raise

    preferences = (
        db.query(StudentPreference)
        .filter(
            StudentPreference.student_id == student.id
        )
        .one()
    )

    return preferences