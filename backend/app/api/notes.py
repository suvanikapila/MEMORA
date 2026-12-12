from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    Response,
)

from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.dependencies.auth import get_current_user
from backend.app.models.user import User
from backend.app.exceptions import DuplicateNoteError

from backend.app.schemas.information import (
    InformationInput,
    InformationUpdate,
    InformationResponse,
    IngestionResponse,
    InformationListResponse,
    CategoryCorrection,
)

from backend.app.utils.classification import (
    Category,
    ClassificationStatus,
)

from backend.app.services.note_service import (
    create_note,
    retrieve_note,
    list_notes,
    replace_note,
    patch_note,
    delete_note,
    reclassify_note,
    correct_category,
)


router = APIRouter(tags=["Information"])


@router.post(
    "/ingest",
    response_model=IngestionResponse,
    status_code=201,
)
def ingest_information(
    data: InformationInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        result = create_note(
            db,
            data.model_dump(),
            current_user.user_id,
        )

        return {
            "message": "Information ingested successfully",
            **result,
        }

    except DuplicateNoteError:

        raise HTTPException(
            status_code=409,
            detail="Information already exists",
        )


@router.get(
    "/notes",
    response_model=InformationListResponse,
)
def get_notes(
    source: Literal[
        "note", "email", "document", "calendar", "task"
    ] | None = None,

    limit: int = Query(default=10, ge=1, le=100),

    category: Category | None = None,

    classification_status: ClassificationStatus | None = None,

    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    notes = list_notes(
        db,
        current_user.user_id,
        source=source,
        limit=limit,
        category=category,
        classification_status=classification_status,
    )

    return {
        "count": len(notes),
        "data": notes,
    }


@router.get(
    "/notes/{note_id}",
    response_model=InformationResponse,
)
def get_note(
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    result = retrieve_note(
        db,
        note_id,
        current_user.user_id,
    )

    if result is None:
        raise HTTPException(404, "Information not found")

    return result


@router.put(
    "/notes/{note_id}",
    response_model=InformationResponse,
)
def update_note(
    data: InformationInput,
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        result = replace_note(
            db,
            note_id,
            data.model_dump(),
            current_user.user_id,
        )

    except DuplicateNoteError:
        raise HTTPException(409, "Information already exists")

    if result is None:
        raise HTTPException(404, "Information not found")

    return result


@router.patch(
    "/notes/{note_id}",
    response_model=InformationResponse,
)
def partially_update_note(
    data: InformationUpdate,
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        result = patch_note(
            db,
            note_id,
            data.model_dump(exclude_unset=True),
            current_user.user_id,
        )

    except DuplicateNoteError:
        raise HTTPException(409, "Information already exists")

    if result is None:
        raise HTTPException(404, "Information not found")

    return result


@router.delete(
    "/notes/{note_id}",
    status_code=204,
)
def remove_note(
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    deleted = delete_note(
        db,
        note_id,
        current_user.user_id,
    )

    if not deleted:
        raise HTTPException(404, "Information not found")

    return Response(status_code=204)


@router.post(
    "/notes/{note_id}/classify",
    response_model=InformationResponse,
)
def classify_note_again(
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    result = reclassify_note(
        db,
        note_id,
        current_user.user_id,
    )

    if result is None:
        raise HTTPException(404, "Information not found")

    return result


@router.patch(
    "/notes/{note_id}/category",
    response_model=InformationResponse,
)
def update_category(
    data: CategoryCorrection,
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    result = correct_category(
        db,
        note_id,
        current_user.user_id,
        data.category,
    )

    if result is None:
        raise HTTPException(404, "Information not found")

    return result