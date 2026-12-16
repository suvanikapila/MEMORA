import logging

from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database import SessionLocal
from backend.app.models.user import User
from backend.app.models.conversation import Conversation
from backend.app.models.conversation_message import ConversationMessage

from backend.app.schemas.conversation import (
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    ConversationDetailResponse,
    ConversationListResponse,
    ConversationMessageResponse,
    ConversationMessageRequest,
    ConversationTurnResponse,
)

from backend.app.services.conversation_engine import (
    conversation_engine,
)

from backend.app.services.title_service import (
    title_service,
)

from backend.app.services.conversation_recovery_service import (
    conversation_recovery_service,
)

from backend.app.services.conversation_idempotency_service import (
    conversation_idempotency_service,
)
from backend.app.services.title_prefetch import (
    title_prefetcher,
)

logger = logging.getLogger("memora.conversations")


class ConversationService:

    MAX_HISTORY_MESSAGES = 6
    MAX_HISTORY_CONTENT = 2000
    MAX_TITLE_LENGTH = 48
    DEFAULT_TITLE = "New conversation"

    # ==========================================
    # OWNERSHIP VALIDATION
    # ==========================================

    def send_message(self, db: Session, current_user: User, conversation_id: UUID, request: ConversationMessageRequest) -> ConversationTurnResponse:
        user_id = current_user.user_id

        reservation = self.reserve_turn(
            db=db,
            user_id=user_id,
            conversation_id=conversation_id,
            request=request,
        )

        # ======================================
        # IDEMPOTENT RESPONSE REPLAY
        # ======================================

        if reservation.get("replayed", False):

            logger.info(
                "Conversation response replayed | "
                "ai_processing_skipped=true"
            )

            return reservation["response"]

        # Reservation committed.
        # No conversation lock is held during AI.

        # ======================================
        # PARALLEL TITLE GENERATION
        # ======================================

        title_future = None

        should_generate_title = reservation.get(
            "should_generate_title",
            False,
        )

        if (
            should_generate_title
            and request.allow_external_processing
        ):

            title_future = title_prefetcher.start(

                generate=title_service.generate,

                message=request.message,

                mode=reservation["mode"],

                allow_external_processing=True,
            )

        # ======================================
        # MAIN CONVERSATION PROCESSING
        # ======================================

        try:

            with SessionLocal() as processing_db:

                outcome = conversation_engine.process(

                    db=processing_db,

                    current_user=current_user,

                    mode=reservation["mode"],

                    request=request,

                    history=reservation["history"],
                )

        except Exception as exc:

            logger.error(
                "Conversation processing failed | "
                "mode=%s | error_type=%s",
                reservation["mode"],
                type(exc).__name__,
            )

            outcome = {

                "content": (
                    "MEMORA could not complete "
                    "your request. Please try again."
                ),

                "status": "failed",

                "result": None,

                "error": (
                    "conversation_processing_failed"
                ),
            }

        # ======================================
        # COLLECT INTELLIGENT TITLE
        # ======================================

        if (
            should_generate_title
            and outcome.get("status") == "completed"
        ):

            try:

                generated_title = None

                if request.allow_external_processing:

                    generated_title = (
                        title_prefetcher.collect(
                            title_future
                        )
                    )

                else:

                    # Local fallback only.
                    # No external AI request.

                    generated_title = (
                        title_service.fallback(
                            request.message
                        )
                    )

                if generated_title:

                    outcome["generated_title"] = (
                        generated_title
                    )

            except Exception as exc:

                logger.warning(
                    "Automatic title generation failed | "
                    "error_type=%s",
                    type(exc).__name__,
                )

        else:

            title_prefetcher.discard(
                title_future
            )

        # ======================================
        # FINALIZE DATABASE STATE
        # ======================================

        return self.finalize_turn(

            db=db,

            user_id=user_id,

            conversation_id=conversation_id,

            reservation=reservation,

            outcome=outcome,
        )

    def find_owned(
        self,
        db: Session,
        user_id: int,
        conversation_id: UUID,
        lock: bool = False,
    ) -> Conversation:

        statement = select(Conversation).where(
            Conversation.conversation_id == conversation_id,
            Conversation.user_id == user_id,
        )

        if lock:

            statement = (
                statement.with_for_update()
                .execution_options(populate_existing=True)
            )

        conversation = db.execute(
            statement
        ).scalar_one_or_none()

        if conversation is None:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found",
            )

        return conversation

    # ==========================================
    # CREATE
    # ==========================================

    def create(
        self,
        db: Session,
        user_id: int,
        request: ConversationCreate,
    ) -> ConversationResponse:

        conversation = Conversation(
            user_id=user_id,
            title=request.title,
            mode=request.mode,
        )

        try:

            db.add(conversation)
            db.commit()
            db.refresh(conversation)

            return ConversationResponse.model_validate(
                conversation
            )

        except Exception:

            db.rollback()
            raise

    # ==========================================
    # LIST
    # ==========================================

    def list_conversations(
        self,
        db: Session,
        user_id: int,
        limit: int = 50,
        offset: int = 0,
    ) -> ConversationListResponse:

        total = db.execute(
            select(
                func.count(Conversation.conversation_id)
            ).where(
                Conversation.user_id == user_id
            )
        ).scalar_one()

        statement = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(
                Conversation.updated_at.desc(),
                Conversation.conversation_id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        conversations = db.execute(
            statement
        ).scalars().all()

        items = [
            ConversationResponse.model_validate(conversation)
            for conversation in conversations
        ]

        return ConversationListResponse(
            count=len(items),
            total=total,
            limit=limit,
            offset=offset,
            conversations=items,
        )

    # ==========================================
    # STALE MESSAGE RECOVERY
    # ==========================================

    def recover_stale_messages(
        self,
        db: Session,
        conversation: Conversation,
    ) -> int:

        """
        Caller must hold the parent conversation lock.

        Recovery never replays AI requests or
        executes external actions.
        """

        return (
            conversation_recovery_service
            .recover_locked_conversation(
                db=db,
                conversation=conversation,
            )
        )

    # ==========================================
    # RETRIEVE
    # ==========================================

    def get_conversation(
        self,
        db: Session,
        user_id: int,
        conversation_id: UUID,
    ) -> ConversationDetailResponse:

        try:

            conversation = self.find_owned(
                db=db,
                user_id=user_id,
                conversation_id=conversation_id,
                lock=True,
            )

            recovered_count = self.recover_stale_messages(
                db=db,
                conversation=conversation,
            )

            statement = (
                select(ConversationMessage)
                .where(
                    ConversationMessage.conversation_id
                    == conversation_id
                )
                .order_by(
                    ConversationMessage.sequence_number.asc()
                )
                .execution_options(populate_existing=True)
            )

            messages = db.execute(
                statement
            ).scalars().all()

            response = ConversationDetailResponse(
                **ConversationResponse.model_validate(
                    conversation
                ).model_dump(),
                messages=[
                    ConversationMessageResponse.model_validate(
                        message
                    )
                    for message in messages
                ],
            )

            if recovered_count:
                db.commit()
            else:
                db.rollback()

            return response

        except Exception:

            db.rollback()
            raise

    # ==========================================
    # ACTIVE REQUEST GUARD
    # ==========================================

    def ensure_not_processing(
        self,
        db: Session,
        conversation_id: UUID,
    ) -> None:

        active_message = db.execute(
            select(
                ConversationMessage.message_id
            ).where(
                ConversationMessage.conversation_id
                == conversation_id,

                ConversationMessage.status == "sending",
            ).limit(1)
        ).scalar_one_or_none()

        if active_message is not None:

            raise HTTPException(
                status_code=409,
                detail=(
                    "A message is currently being "
                    "processed in this conversation"
                ),
            )

    # ==========================================
    # RENAME
    # ==========================================

    def rename(
        self,
        db: Session,
        user_id: int,
        conversation_id: UUID,
        request: ConversationUpdate,
    ) -> ConversationResponse:

        try:

            conversation = self.find_owned(
                db=db,
                user_id=user_id,
                conversation_id=conversation_id,
                lock=True,
            )

            conversation.title = request.title
            conversation.updated_at = datetime.now(timezone.utc)

            db.commit()
            db.refresh(conversation)

            return ConversationResponse.model_validate(
                conversation
            )

        except Exception:

            db.rollback()
            raise

    # ==========================================
    # DELETE
    # ==========================================

    def delete(
        self,
        db: Session,
        user_id: int,
        conversation_id: UUID,
    ) -> None:

        try:

            conversation = self.find_owned(
                db=db,
                user_id=user_id,
                conversation_id=conversation_id,
                lock=True,
            )

            self.recover_stale_messages(
                db=db,
                conversation=conversation,
            )

            self.ensure_not_processing(
                db=db,
                conversation_id=conversation_id,
            )

            db.delete(conversation)
            db.commit()

        except Exception:

            db.rollback()
            raise

    # ==========================================
    # LOCAL TITLE GENERATION
    # ==========================================

    def generate_title(
        self,
        message: str,
    ) -> str:

        return title_service.fallback(message)

    # ==========================================
    # BOUNDED CONVERSATION HISTORY
    # ==========================================

    def build_history(
        self,
        db: Session,
        conversation_id: UUID,
    ) -> list[dict]:

        statement = (
            select(ConversationMessage)
            .where(
                ConversationMessage.conversation_id
                == conversation_id
            )
            .order_by(
                ConversationMessage.sequence_number.desc()
            )
            .limit(24)
        )

        recent_messages = list(
            db.execute(statement).scalars().all()
        )

        recent_messages.reverse()

        history = []
        index = 0

        while index + 1 < len(recent_messages):

            user_message = recent_messages[index]
            assistant_message = recent_messages[index + 1]

            valid_pair = (
                user_message.role == "user"

                and assistant_message.role == "assistant"

                and user_message.status == "completed"

                and assistant_message.status == "completed"

                and assistant_message.sequence_number
                == user_message.sequence_number + 1

                and bool(user_message.content.strip())

                and bool(assistant_message.content.strip())
            )

            if not valid_pair:

                index += 1
                continue

            history.extend([
                {
                    "role": "user",
                    "content": user_message.content[
                        :self.MAX_HISTORY_CONTENT
                    ],
                },
                {
                    "role": "assistant",
                    "content": assistant_message.content[
                        :self.MAX_HISTORY_CONTENT
                    ],
                },
            ])

            index += 2

        return history[-self.MAX_HISTORY_MESSAGES:]

    # ==========================================
    # VALIDATE MESSAGE REQUEST
    # ==========================================

    def validate_message(
        self,
        mode: str,
        request: ConversationMessageRequest,
    ) -> None:

        max_length = 4000 if mode == "agent" else 1000

        if len(request.message) > max_length:

            raise HTTPException(
                status_code=422,
                detail=(
                    f"Messages in {mode} mode "
                    f"cannot exceed {max_length} characters"
                ),
            )

        if not request.allow_external_processing:

            raise HTTPException(
                status_code=403,
                detail="External AI processing consent is required",
            )

    # ==========================================
    # RESERVE MESSAGE PAIR WITH IDEMPOTENCY
    # ==========================================

    def reserve_turn(
        self,
        db: Session,
        user_id: int,
        conversation_id: UUID,
        request: ConversationMessageRequest,
    ) -> dict:

        try:

            # 1. Acquire ownership-scoped parent lock.

            conversation = self.find_owned(
                db=db,
                user_id=user_id,
                conversation_id=conversation_id,
                lock=True,
            )

            # 2. Validate message and consent.

            self.validate_message(
                mode=conversation.mode,
                request=request,
            )

            # 3. Recover stale assistant messages.

            self.recover_stale_messages(
                db=db,
                conversation=conversation,
            )

            # 4. Check whether this logical request
            # has already been submitted.

            existing_turn = (
                conversation_idempotency_service
                .find_existing_turn(
                    db=db,
                    conversation=conversation,
                    request=request,
                )
            )

            if existing_turn is not None:

                # Commit any stale recovery changes
                # before returning the saved response.

                db.commit()

                return {
                    "replayed": True,
                    "response": existing_turn,
                }

            # 5. Only new requests need the active guard.

            self.ensure_not_processing(
                db=db,
                conversation_id=conversation_id,
            )

            # 6. Build bounded conversation history.

            history = self.build_history(
                db=db,
                conversation_id=conversation_id,
            )

            last_sequence = db.execute(
                select(
                    func.max(
                        ConversationMessage.sequence_number
                    )
                ).where(
                    ConversationMessage.conversation_id
                    == conversation_id
                )
            ).scalar_one()

            last_sequence = last_sequence or 0

            should_generate_title = (
                last_sequence == 0
                and conversation.title == self.DEFAULT_TITLE
            )

            # 7. Generate the request fingerprint.

            request_hash = None

            if request.request_id is not None:

                request_hash = (
                    conversation_idempotency_service
                    .generate_request_hash(
                        request=request,
                        mode=conversation.mode,
                    )
                )

            # 8. Persist the user-assistant message pair.

            user_message = ConversationMessage(
                conversation_id=conversation_id,
                sequence_number=last_sequence + 1,
                role="user",
                content=request.message,
                status="completed",
                request_id=request.request_id,
                request_hash=request_hash,
            )

            assistant_message = ConversationMessage(
                conversation_id=conversation_id,
                sequence_number=last_sequence + 2,
                role="assistant",
                content="",
                status="sending",
            )

            # 9. Preserve automatic title behaviour.

            if should_generate_title:

                conversation.title = self.generate_title(
                    request.message
                )

            conversation.updated_at = datetime.now(timezone.utc)

            db.add_all([
                user_message,
                assistant_message,
            ])

            db.flush()

            # 10. Capture reservation before releasing lock.

            reservation = {
                "replayed": False,

                "mode": conversation.mode,

                "history": history,

                "user_message_id": user_message.message_id,

                "assistant_message_id": assistant_message.message_id,

                "should_generate_title": should_generate_title,

                "reserved_title": conversation.title,

                "reserved_updated_at": conversation.updated_at,
            }

            db.commit()

            return reservation

        except Exception:

            db.rollback()
            raise

    # ==========================================
    # FINALIZE ASSISTANT RESPONSE
    # ==========================================

    def finalize_turn(
        self,
        db: Session,
        user_id: int,
        conversation_id: UUID,
        reservation: dict,
        outcome: dict,
    ) -> ConversationTurnResponse:

        try:

            conversation = self.find_owned(
                db=db,
                user_id=user_id,
                conversation_id=conversation_id,
                lock=True,
            )

            statement = (
                select(ConversationMessage)
                .where(
                    ConversationMessage.conversation_id
                    == conversation_id,

                    ConversationMessage.message_id.in_([
                        reservation["user_message_id"],
                        reservation["assistant_message_id"],
                    ]),
                )
                .with_for_update()
                .execution_options(populate_existing=True)
            )

            messages = db.execute(
                statement
            ).scalars().all()

            message_map = {
                message.message_id: message
                for message in messages
            }

            user_message = message_map.get(
                reservation["user_message_id"]
            )

            assistant_message = message_map.get(
                reservation["assistant_message_id"]
            )

            if user_message is None or assistant_message is None:

                raise HTTPException(
                    status_code=409,
                    detail="Message reservation missing",
                )

            # Prevent late responses from overwriting
            # completed or recovered messages.

            if assistant_message.status != "sending":

                logger.warning(
                    "Conversation finalization blocked | "
                    "reason=message_already_finalized"
                )

                raise HTTPException(
                    status_code=409,
                    detail="Message already finalized",
                )

            assistant_message.content = outcome["content"]
            assistant_message.status = outcome["status"]
            assistant_message.result = outcome.get("result")
            assistant_message.error = outcome.get("error")

            # Preserve manual rename protection.

            generated_title = outcome.get("generated_title")

            title_is_unchanged = (
                conversation.title
                == reservation.get("reserved_title")

                and conversation.updated_at
                == reservation.get("reserved_updated_at")
            )

            if (
                generated_title

                and reservation.get(
                    "should_generate_title",
                    False,
                )

                and title_is_unchanged
            ):

                conversation.title = generated_title

                logger.info("Conversation title applied")

            elif generated_title:

                logger.info(
                    "Generated title not applied | "
                    "reason=conversation_modified"
                )

            now = datetime.now(timezone.utc)

            assistant_message.updated_at = now
            conversation.updated_at = now

            db.flush()

            response = ConversationTurnResponse(
                conversation=ConversationResponse.model_validate(
                    conversation
                ),
                user_message=ConversationMessageResponse.model_validate(
                    user_message
                ),
                assistant_message=ConversationMessageResponse.model_validate(
                    assistant_message
                ),
            )

            db.commit()

            return response

        except Exception:

            db.rollback()
            raise


conversation_service = ConversationService()