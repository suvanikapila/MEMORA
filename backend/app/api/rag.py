from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from backend.app.database import get_db

from backend.app.dependencies.auth import (
    get_current_user,
)

from backend.app.models.user import User

from backend.app.schemas.rag import (
    RAGRequest,
    RAGResponse,
)

from backend.app.services.rag_service import (
    rag_service,
)


router = APIRouter(tags=["RAG Assistant"])


@router.post(
    "/rag/ask",
    response_model=RAGResponse,
)
def ask_question(

    request: RAGRequest,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    ),

):

    return rag_service.answer(

        db=db,

        user_id=current_user.user_id,

        question=request.question,

        top_k=request.top_k,

        min_similarity=request.min_similarity,

        source=request.source,

        allow_external_processing=(
            request.allow_external_processing
        ),
                history=[
            message.model_dump()
            for message in request.history
        ],

        retrieval_mode=request.retrieval_mode,

        use_reranking=request.use_reranking,
    )