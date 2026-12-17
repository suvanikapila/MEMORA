from datetime import (
    datetime,
    timedelta,
    timezone,
)

from uuid import uuid4

from sqlalchemy import select

from backend.app.database import SessionLocal

from backend.app.models.user import User

from backend.app.models.conversation import (
    Conversation,
)

from backend.app.models.conversation_message import (
    ConversationMessage,
)

from backend.app.services.conversation_service import (
    conversation_service,
)

from fastapi import HTTPException


def main():

    conversation_id = uuid4()

    with SessionLocal() as db:

        user = db.execute(

            select(User)

            .where(
                User.is_active.is_(True),
                User.email == "retrieval_benchmark@gmail.com",)

            .order_by(User.user_id)

            .limit(1)

        ).scalar_one_or_none()

        if user is None:

            raise RuntimeError(
                "No active user found."
            )

        user_id = user.user_id

        now = datetime.now(timezone.utc)

        stale_time = now - timedelta(
            minutes=15
        )

        try:

            # ==================================
            # CREATE ISOLATED TEST CONVERSATION
            # ==================================

            conversation = Conversation(

                conversation_id=conversation_id,

                user_id=user_id,

                title="RECOVERY RUNTIME TEST",

                mode="agent",
            )

            db.add(conversation)

            db.flush()

            user_message = ConversationMessage(

                conversation_id=conversation_id,

                sequence_number=1,

                role="user",

                content="Recovery experiment",

                status="completed",

                created_at=stale_time,

                updated_at=stale_time,
            )

            assistant_message = ConversationMessage(

                conversation_id=conversation_id,

                sequence_number=2,

                role="assistant",

                content="",

                status="sending",

                created_at=stale_time,

                updated_at=stale_time,
            )

            db.add_all([
                user_message,
                assistant_message,
            ])

            db.flush()

            reservation = {

                "user_message_id":
                    user_message.message_id,

                "assistant_message_id":
                    assistant_message.message_id,

                "should_generate_title": False,
            }

            db.commit()

            print(
                "[PASS] Simulated interrupted request created"
            )


            # ==================================
            # TEST 1: RECOVERY
            # ==================================

            detail = (
                conversation_service.get_conversation(

                    db=db,

                    user_id=user_id,

                    conversation_id=conversation_id,
                )
            )

            recovered = detail.messages[1]

            assert recovered.status == "failed"

            assert recovered.error == (
                "conversation_processing_interrupted"
            )

            print(
                "[PASS] Stale request recovered"
            )


            # ==================================
            # TEST 2: RECOVERY PERSISTENCE
            # ==================================

            with SessionLocal() as verification_db:

                saved = verification_db.get(

                    ConversationMessage,

                    reservation["assistant_message_id"],
                )

                assert saved.status == "failed"

            print(
                "[PASS] Recovery persisted in PostgreSQL"
            )


            # ==================================
            # TEST 3: LATE RESPONSE PROTECTION
            # ==================================

            try:

                conversation_service.finalize_turn(

                    db=db,

                    user_id=user_id,

                    conversation_id=conversation_id,

                    reservation=reservation,

                    outcome={

                        "content": "Late AI response",

                        "status": "completed",

                        "result": None,

                        "error": None,
                    },
                )

            except HTTPException as exc:

                assert exc.status_code == 409

            else:

                raise AssertionError(
                    "Late response was incorrectly accepted"
                )

            print(
                "[PASS] Late AI response rejected"
            )


            # ==================================
            # TEST 4: HISTORY INTEGRITY
            # ==================================

            history = (
                conversation_service.build_history(

                    db=db,

                    conversation_id=conversation_id,
                )
            )

            assert history == []

            db.rollback()

            print(
                "[PASS] Interrupted turn excluded from history"
            )


            # ==================================
            # TEST 5: RECENT REQUEST PROTECTION
            # ==================================

            recent_user = ConversationMessage(

                conversation_id=conversation_id,

                sequence_number=3,

                role="user",

                content="Recent request experiment",

                status="completed",
            )

            recent_assistant = ConversationMessage(

                conversation_id=conversation_id,

                sequence_number=4,

                role="assistant",

                content="",

                status="sending",
            )

            db.add_all([
                recent_user,
                recent_assistant,
            ])

            db.flush()

            recent_id = recent_assistant.message_id

            db.commit()

            detail = (
                conversation_service.get_conversation(

                    db=db,

                    user_id=user_id,

                    conversation_id=conversation_id,
                )
            )

            recent = detail.messages[-1]

            assert recent.status == "sending"

            print(
                "[PASS] Recent active request preserved"
            )


            # ==================================
            # TEST 6: CONCURRENT REQUEST GUARD
            # ==================================

            try:

                conversation_service.ensure_not_processing(

                    db=db,

                    conversation_id=conversation_id,
                )

            except HTTPException as exc:

                assert exc.status_code == 409

            else:

                raise AssertionError(
                    "Active request guard failed"
                )

            db.rollback()

            print(
                "[PASS] Active request guard working"
            )


            # ==================================
            # TEST 7: CONVERSATION UNBLOCKING
            # ==================================

            recent_message = db.get(

                ConversationMessage,

                recent_id,
            )

            recent_message.updated_at = (
                datetime.now(timezone.utc)
                - timedelta(minutes=15)
            )

            db.commit()

            conversation_service.get_conversation(

                db=db,

                user_id=user_id,

                conversation_id=conversation_id,
            )

            conversation_service.ensure_not_processing(

                db=db,

                conversation_id=conversation_id,
            )

            db.rollback()

            print(
                "[PASS] Recovered conversation unblocked"
            )

            print()

            print(
                "ALL 7 RUNTIME CHECKS PASSED"
            )

        finally:

            # ==================================
            # CLEAN UP ONLY OUR TEST CONVERSATION
            # ==================================

            db.rollback()

            test_conversation = db.get(

                Conversation,

                conversation_id,
            )

            if test_conversation is not None:

                db.delete(test_conversation)

                db.commit()

                print(
                    "[CLEANUP] Test conversation removed"
                )


if __name__ == "__main__":

    main()