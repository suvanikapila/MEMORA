from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    Query,
    Response,
    status,
)

from sqlalchemy.orm import Session

from backend.app.database import get_db

from backend.app.dependencies.auth import (
    get_current_user,
)

from backend.app.models.user import User

from backend.app.schemas.conversation import (
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    ConversationDetailResponse,
    ConversationListResponse,
    ConversationMessageRequest,
    ConversationTurnResponse,
)

from backend.app.services.conversation_service import (
    conversation_service,
)


router = APIRouter(

    prefix="/conversations",

    tags=["Conversations"],
)


# ==========================================
# CREATE
# ==========================================

@router.post(

    "",

    response_model=ConversationResponse,

    status_code=status.HTTP_201_CREATED,
)
def create_conversation(

    request: ConversationCreate,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    ),
):

    return conversation_service.create(

        db=db,

        user_id=current_user.user_id,

        request=request,
    )


# ==========================================
# LIST
# ==========================================

@router.get(

    "",

    response_model=ConversationListResponse,
)
def list_conversations(

    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),

    offset: int = Query(
        default=0,
        ge=0,
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    ),
):

    return conversation_service.list_conversations(

        db=db,

        user_id=current_user.user_id,

        limit=limit,

        offset=offset,
    )


# ==========================================
# RETRIEVE
# ==========================================

@router.get(

    "/{conversation_id}",

    response_model=ConversationDetailResponse,
)
def get_conversation(

    conversation_id: UUID,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    ),
):

    return conversation_service.get_conversation(

        db=db,

        user_id=current_user.user_id,

        conversation_id=conversation_id,
    )


# ==========================================
# RENAME
# ==========================================

@router.patch(

    "/{conversation_id}",

    response_model=ConversationResponse,
)
def rename_conversation(

    conversation_id: UUID,

    request: ConversationUpdate,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    ),
):

    return conversation_service.rename(

        db=db,

        user_id=current_user.user_id,

        conversation_id=conversation_id,

        request=request,
    )


# ==========================================
# DELETE
# ==========================================

@router.delete(

    "/{conversation_id}",

    status_code=status.HTTP_204_NO_CONTENT,

    response_class=Response,
)
def delete_conversation(

    conversation_id: UUID,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    ),
):

    conversation_service.delete(

        db=db,

        user_id=current_user.user_id,

        conversation_id=conversation_id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


# ==========================================
# SEND AND PERSIST MESSAGE
# ==========================================

@router.post(

    "/{conversation_id}/messages",

    response_model=ConversationTurnResponse,

    status_code=status.HTTP_201_CREATED,
)
def send_message(

    conversation_id: UUID,

    request: ConversationMessageRequest,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    ),
):

    return conversation_service.send_message(

        db=db,

        current_user=current_user,

        conversation_id=conversation_id,

        request=request,
    )