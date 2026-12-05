
from typing import Literal

from fastapi import (
    APIRouter,
    Path,
    Query,
    HTTPException,
    Response,
    Depends
)

from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user
from backend.app.exceptions import DuplicateNoteError

from backend.app.schemas.information import (
    InformationInput,
    InformationResponse,
    IngestionResponse,
    InformationListResponse,
    InformationUpdate
)

from backend.app.services.note_service import (
    create_note,
    retrieve_note,
    list_notes,
    replace_note,
    patch_note,
    delete_note
)


router = APIRouter(tags=["Information"])


@router.post(
    "/ingest",
    status_code=201,
    response_model=IngestionResponse
)
def ingest_information(
    info: InformationInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        result = create_note(
            db,
            info.model_dump(),
            current_user.user_id
        )

    except DuplicateNoteError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error

    return {
        "message": "Information stored successfully",
        **result
    }


@router.get(
    "/notes/{note_id}",
    response_model=InformationResponse
)
def get_note(
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    result = retrieve_note(
        db,
        note_id,
        current_user.user_id
    )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return result


@router.get(
    "/notes",
    response_model=InformationListResponse
)
def get_notes(
    source: Literal[
        "note", "email", "document", "calendar"
    ] | None = None,

    limit: int = Query(default=10, ge=1, le=100),

    db: Session = Depends(get_db),

    current_user: User = Depends(get_current_user)
):

    results = list_notes(
        db,
        current_user.user_id,
        source,
        limit
    )

    return {
        "count": len(results),
        "data": results
    }


@router.put(
    "/notes/{note_id}",
    response_model=InformationResponse
)
def update_note(
    info: InformationInput,
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        result = replace_note(
            db,
            note_id,
            info.model_dump(),
            current_user.user_id
        )

    except DuplicateNoteError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return result


@router.patch(
    "/notes/{note_id}",
    response_model=InformationResponse
)
def partially_update_note(
    info: InformationUpdate,
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        result = patch_note(
            db,
            note_id,
            info.model_dump(exclude_unset=True),
            current_user.user_id
        )

    except DuplicateNoteError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return result


@router.delete(
    "/notes/{note_id}",
    status_code=204
)
def remove_note(
    note_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    deleted = delete_note(
        db,
        note_id,
        current_user.user_id
    )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return Response(status_code=204)
