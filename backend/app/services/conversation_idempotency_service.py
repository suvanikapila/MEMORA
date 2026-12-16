import hashlib
import json
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from fastapi import HTTPException

from backend.app.models.conversation import (
    Conversation,
)

from backend.app.models.conversation_message import (
    ConversationMessage,
)

from backend.app.schemas.conversation import (
    ConversationMessageRequest,
    ConversationMessageResponse,
    ConversationResponse,
    ConversationTurnResponse,
)


logger = logging.getLogger(
    "memora.conversation_idempotency"
)


class ConversationIdempotencyService:


    # ==========================================
    # REQUEST FINGERPRINT
    # ==========================================

    def generate_request_hash(
        self,
        request: ConversationMessageRequest,
        mode: str,
    ) -> str:

        payload = request.model_dump(
            mode="json",
            exclude={"request_id"},
        )

        payload["conversation_mode"] = mode

        canonical_payload = json.dumps(
            payload,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        )

        return hashlib.sha256(
            canonical_payload.encode("utf-8")
        ).hexdigest()


    # ==========================================
    # FIND EXISTING REQUEST
    # ==========================================

    def find_existing_turn(
        self,
        db: Session,
        conversation: Conversation,
        request: ConversationMessageRequest,
    ) -> ConversationTurnResponse | None:

        """
        The caller must hold the parent
        conversation row lock.

        This method does not commit or rollback.
        """

        if request.request_id is None:

            return None

        request_hash = self.generate_request_hash(
            request=request,
            mode=conversation.mode,
        )

        user_message = db.execute(

            select(ConversationMessage)

            .where(

                ConversationMessage.conversation_id
                == conversation.conversation_id,

                ConversationMessage.request_id
                == request.request_id,

                ConversationMessage.role == "user",
            )

            .with_for_update()

            .execution_options(
                populate_existing=True
            )

        ).scalar_one_or_none()

        if user_message is None:

            return None


        # ======================================
        # PAYLOAD CONFLICT
        # ======================================

        if user_message.request_hash != request_hash:

            logger.warning(
                "Idempotency conflict | "
                "reason=payload_mismatch"
            )

            raise HTTPException(
                status_code=409,
                detail=(
                    "This request ID has already "
                    "been used with a different payload"
                ),
            )


        # ======================================
        # FIND MATCHING ASSISTANT MESSAGE
        # ======================================

        assistant_message = db.execute(

            select(ConversationMessage)

            .where(

                ConversationMessage.conversation_id
                == conversation.conversation_id,

                ConversationMessage.sequence_number
                == user_message.sequence_number + 1,

                ConversationMessage.role
                == "assistant",
            )

            .with_for_update()

            .execution_options(
                populate_existing=True
            )

        ).scalar_one_or_none()


        # ======================================
        # MESSAGE PAIR INTEGRITY
        # ======================================

        if assistant_message is None:

            logger.error(
                "Idempotency lookup failed | "
                "reason=assistant_message_missing"
            )

            raise HTTPException(
                status_code=409,
                detail=(
                    "The original request has an "
                    "incomplete message reservation"
                ),
            )


        # ======================================
        # REQUEST STILL PROCESSING
        # ======================================

        if assistant_message.status == "sending":

            logger.info(
                "Duplicate request blocked | "
                "reason=processing"
            )

            raise HTTPException(
                status_code=409,
                detail=(
                    "This request is already "
                    "being processed"
                ),
            )


        # ======================================
        # RETURN SAVED TERMINAL RESPONSE
        # ======================================

        if assistant_message.status not in {
            "completed",
            "failed",
        }:

            raise HTTPException(
                status_code=409,
                detail=(
                    "The original request has "
                    "an invalid processing status"
                ),
            )

        logger.info(
            "Idempotent response returned | status=%s",
            assistant_message.status,
        )

        return ConversationTurnResponse(

            conversation=(
                ConversationResponse.model_validate(
                    conversation
                )
            ),

            user_message=(
                ConversationMessageResponse.model_validate(
                    user_message
                )
            ),

            assistant_message=(
                ConversationMessageResponse.model_validate(
                    assistant_message
                )
            ),
        )


conversation_idempotency_service = (
    ConversationIdempotencyService()
)