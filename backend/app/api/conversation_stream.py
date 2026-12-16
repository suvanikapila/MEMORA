from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from fastapi.responses import StreamingResponse

from backend.app.database import SessionLocal
from backend.app.dependencies.auth import get_current_user
from backend.app.models.user import User

from backend.app.schemas.conversation import (
    ConversationMessageRequest,
)

from backend.app.services.conversation_service import (
    conversation_service,
)

from backend.app.services.conversation_stream_service import (
    conversation_stream_service,
)


router = APIRouter(
    prefix="/conversations",
    tags=["Conversation Streaming"],
)


@router.post(
    "/{conversation_id}/messages/stream",
    response_class=StreamingResponse,
)
def stream_conversation_message(
    conversation_id: UUID,
    request: ConversationMessageRequest,
    current_user: User = Depends(get_current_user),
):

    user_id = current_user.user_id

    if request.request_id is None:

        raise HTTPException(
            status_code=422,
            detail="A request ID is required for streaming.",
        )

    # Perform ownership and consent checks before
    # sending the streaming response headers.

    with SessionLocal() as db:

        conversation = conversation_service.find_owned(
            db=db,
            user_id=user_id,
            conversation_id=conversation_id,
        )

        conversation_service.validate_message(
            mode=conversation.mode,
            request=request,
        )

    return StreamingResponse(
        conversation_stream_service.stream(
            user_id=user_id,
            conversation_id=conversation_id,
            request=request,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-store",
            "X-Accel-Buffering": "no",
            "X-Content-Type-Options": "nosniff",
        },
    )