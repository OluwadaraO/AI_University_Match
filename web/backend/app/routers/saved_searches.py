from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)

from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.security.dependencies import get_current_user

from app.models import User, Student, SavedSearch

from app.schemas.saved_search import (
    SavedSearchCreate,
    SavedSearchSummary,
    SavedSearchResponse,
)


router = APIRouter(
    prefix="/saved-searches",
    tags=["Saved Searches"],
)


def build_summary(search: SavedSearch):

    return SavedSearchSummary(
        id=search.id,
        name=search.name,
        created_at=search.created_at,
        preferences_snapshot=search.preferences_snapshot,
        total_recommendations=len(
            search.recommendations_snapshot["recommendations"]
        ),
    )


def build_response(search: SavedSearch):

    return SavedSearchResponse(
        **build_summary(search).model_dump(),
        recommendations_snapshot=(
            search.recommendations_snapshot
        ),
    )


def get_owned_search(
    search_id: int,
    db: Session,
    current_user: User,
):

    search = (
        db.query(SavedSearch)
        .filter(
            SavedSearch.id == search_id,
            SavedSearch.user_id == current_user.id,
        )
        .first()
    )

    if search is None:
        raise HTTPException(
            status_code=404,
            detail="Saved search not found.",
        )

    return search


@router.post(
    "",
    response_model=SavedSearchResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_saved_search(
    payload: SavedSearchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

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

    snapshot = payload.recommendations_snapshot

    # Prevent saving a snapshot associated with
    # another student's profile.
    if snapshot.student_index != student.student_index:
        raise HTTPException(
            status_code=403,
            detail="This recommendation does not belong to your profile.",
        )

    if snapshot.student_country != student.country:
        raise HTTPException(
            status_code=400,
            detail="Student country does not match.",
        )

    if not snapshot.recommendations:
        raise HTTPException(
            status_code=400,
            detail="There are no recommendations to save.",
        )

    if snapshot.total_recommendations != len(
        snapshot.recommendations
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid recommendation count.",
        )

    search = SavedSearch(
        user_id=current_user.id,
        name=payload.name,

        preferences_snapshot=(
            snapshot.preferences_snapshot.model_dump(
                mode="json"
            )
        ),

        recommendations_snapshot=(
            snapshot.model_dump(mode="json")
        ),
    )

    try:
        db.add(search)
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(search)

    return build_response(search)


@router.get(
    "",
    response_model=list[SavedSearchSummary],
)
def list_saved_searches(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    searches = (
        db.query(SavedSearch)
        .filter(
            SavedSearch.user_id == current_user.id
        )
        .order_by(
            SavedSearch.created_at.desc(),
            SavedSearch.id.desc(),
        )
        .all()
    )

    return [
        build_summary(search)
        for search in searches
    ]


@router.get(
    "/{search_id}",
    response_model=SavedSearchResponse,
)
def get_saved_search(
    search_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    search = get_owned_search(
        search_id,
        db,
        current_user,
    )

    return build_response(search)


@router.delete(
    "/{search_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_saved_search(
    search_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    search = get_owned_search(
        search_id,
        db,
        current_user,
    )

    try:
        db.delete(search)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )