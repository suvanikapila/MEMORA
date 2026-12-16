import logging

from datetime import (
    datetime,
    timedelta,
    timezone,
)

from uuid import UUID

from sqlalchemy import select

from sqlalchemy.orm import Session

from backend.app.models.conversation import (
    Conversation,
)

from backend.app.models.conversation_message import (
    ConversationMessage,
)


logger = logging.getLogger(
    "memora.conversation.recovery"
)


class ConversationRecoveryService:

    STALE_AFTER_SECONDS = 600

    RECOVERY_ERROR = (
        "conversation_processing_interrupted"
    )

    RECOVERY_MESSAGE = (
        "This request was interrupted or took "
        "too long to complete. You can continue "
        "the conversation. If you requested an "
        "action, check your pending actions "
        "before submitting it again."
    )


    def get_cutoff(self) -> datetime:

        return (
            datetime.now(timezone.utc)

            - timedelta(
                seconds=self.STALE_AFTER_SECONDS
            )
        )


    def recover_locked_conversation(
        self,
        db: Session,
        conversation: Conversation,
    ) -> int:

        """
        Recover stale assistant messages.

        The caller must already hold a row lock
        on the owned conversation.

        The caller is responsible for committing
        or rolling back the transaction.
        """

        cutoff = self.get_cutoff()

        statement = (

            select(ConversationMessage)

            .where(

                ConversationMessage.conversation_id
                == conversation.conversation_id,

                ConversationMessage.role
                == "assistant",

                ConversationMessage.status
                == "sending",

                ConversationMessage.updated_at
                <= cutoff,
            )

            .with_for_update()

            .execution_options(
                populate_existing=True
            )
        )

        stale_messages = (

            db.execute(statement)

            .scalars()

            .all()
        )

        if not stale_messages:

            return 0

        now = datetime.now(timezone.utc)

        recovered_count = 0

        for message in stale_messages:

            message.status = "failed"

            message.content = (
                self.RECOVERY_MESSAGE
            )

            message.error = (
                self.RECOVERY_ERROR
            )

            message.result = None

            message.updated_at = now

            recovered_count += 1

        conversation.updated_at = now

        db.flush()

        logger.warning(

            "Stale conversation messages recovered | "
            "count=%s",

            recovered_count,
        )

        return recovered_count


    def recover_owned_conversation(
        self,
        db: Session,
        user_id: int,
        conversation_id: UUID,
    ) -> int:

        statement = (

            select(Conversation)

            .where(

                Conversation.conversation_id
                == conversation_id,

                Conversation.user_id
                == user_id,
            )

            .with_for_update()

            .execution_options(
                populate_existing=True
            )
        )

        try:

            conversation = (

                db.execute(statement)

                .scalar_one_or_none()
            )

            if conversation is None:

                return 0

            recovered_count = (
                self.recover_locked_conversation(

                    db=db,

                    conversation=conversation,
                )
            )

            db.commit()

            return recovered_count

        except Exception:

            db.rollback()

            raise


conversation_recovery_service = (
    ConversationRecoveryService()
)