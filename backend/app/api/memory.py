from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.dependencies.auth import get_current_user
from backend.app.models.user import User

from backend.app.schemas.memory import (
    MemoryIndexRequest,
    SemanticSearchRequest,
    SemanticSearchResponse,
)

from backend.app.services.memory_service import memory_service
from backend.app.services.search_service import search_service


router = APIRouter(tags=["Semantic Memory"])


@router.post("/notes/{note_id}/memory")
def index_memory(
    note_id: int,
    request: MemoryIndexRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = memory_service.index_note(
        db=db,
        user_id=current_user.user_id,
        note_id=note_id,
        allow_external_processing=request.allow_external_processing,
        force=request.force,
    )

    if result["status"] == "not_found":
        raise HTTPException(404, "Information not found")

    return result


@router.get("/notes/{note_id}/memory")
def memory_status(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = memory_service.get_status(
        db=db,
        user_id=current_user.user_id,
        note_id=note_id,
    )

    if result["status"] == "not_found":
        raise HTTPException(404, "Information not found")

    return result


@router.delete("/notes/{note_id}/memory")
def remove_memory(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    count = memory_service.delete_memory(
        db=db,
        user_id=current_user.user_id,
        note_id=note_id,
    )

    if count is None:
        raise HTTPException(404, "Information not found")

    return {
        "status": "deleted",
        "deleted_chunks": count,
    }


@router.post(
    "/search/semantic",
    response_model=SemanticSearchResponse,
)
def semantic_search(
    request: SemanticSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return search_service.search(
        db=db,
        user_id=current_user.user_id,
        query=request.query,
        top_k=request.top_k,
        min_similarity=request.min_similarity,
        source=request.source,
        allow_external_processing=request.allow_external_processing,
    )