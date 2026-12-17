from datetime import datetime, timedelta, timezone
from uuid import uuid4
from unittest.mock import patch

from fastapi import HTTPException
from sqlalchemy import select, func

from backend.app.database import SessionLocal
from backend.app.models.user import User
from backend.app.models.conversation import Conversation
from backend.app.models.conversation_message import ConversationMessage

from backend.app.schemas.conversation import (
    ConversationMessageRequest,
)

from backend.app.services.conversation_service import (
    conversation_service,
    conversation_engine,
)


def expect_conflict(operation):

    try:
        operation()

    except HTTPException as exc:
        assert exc.status_code == 409
        return exc.detail

    raise AssertionError("Expected HTTP 409")


def count_messages(db, conversation_id):

    return db.execute(
        select(func.count(ConversationMessage.message_id))
        .where(
            ConversationMessage.conversation_id
            == conversation_id
        )
    ).scalar_one()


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
            raise RuntimeError("No active user found")

        user_id = user.user_id

        try:

            conversation = Conversation(
                conversation_id=conversation_id,
                user_id=user_id,
                title="IDEMPOTENCY RUNTIME TEST",
                mode="agent",
            )

            db.add(conversation)
            db.commit()

            request = ConversationMessageRequest(
                request_id=uuid4(),
                message="Explain machine learning",
                allow_external_processing=True,
            )

            outcome = {
                "content": "Machine learning learns from data.",
                "status": "completed",
                "result": None,
                "error": None,
            }

            # ==================================
            # TEST 1: ORIGINAL REQUEST
            # ==================================

            with patch.object(
                conversation_engine,
                "process",
                return_value=outcome,
            ) as engine:

                first = conversation_service.send_message(
                    db=db,
                    current_user=user,
                    conversation_id=conversation_id,
                    request=request,
                )

                assert first.assistant_message.status == "completed"
                assert engine.call_count == 1

                assert count_messages(db, conversation_id) == 2

                db.rollback()

                print("[PASS] Original request processed")

                # ==============================
                # TEST 2: REPLAY
                # ==============================

                replay = conversation_service.send_message(
                    db=db,
                    current_user=user,
                    conversation_id=conversation_id,
                    request=request,
                )

                assert replay.user_message.message_id == (
                    first.user_message.message_id
                )

                assert replay.assistant_message.message_id == (
                    first.assistant_message.message_id
                )

                assert replay.assistant_message.content == (
                    first.assistant_message.content
                )

                assert engine.call_count == 1

                print("[PASS] Saved response replayed")
                print("[PASS] Duplicate AI execution prevented")

                # ==============================
                # TEST 3: NO DUPLICATE ROWS
                # ==============================

                assert count_messages(db, conversation_id) == 2

                db.rollback()

                print("[PASS] No duplicate database messages")

                # ==============================
                # TEST 4: PAYLOAD MISMATCH
                # ==============================

                modified_request = request.model_copy(
                    update={
                        "message": "Explain deep learning"
                    }
                )

                detail = expect_conflict(
                    lambda: conversation_service.send_message(
                        db=db,
                        current_user=user,
                        conversation_id=conversation_id,
                        request=modified_request,
                    )
                )

                assert "different payload" in detail
                assert engine.call_count == 1

                print("[PASS] Request ID payload mismatch rejected")

                # ==============================
                # TEST 5: INTENTIONAL REPEAT
                # ==============================

                new_request = request.model_copy(
                    update={"request_id": uuid4()}
                )

                second = conversation_service.send_message(
                    db=db,
                    current_user=user,
                    conversation_id=conversation_id,
                    request=new_request,
                )

                assert second.user_message.message_id != (
                    first.user_message.message_id
                )

                assert engine.call_count == 2

                assert count_messages(db, conversation_id) == 4

                db.rollback()

                print("[PASS] Same message with new ID accepted")

            # ==================================
            # TEST 6: ACTIVE DUPLICATE
            # ==================================

            active_request = ConversationMessageRequest(
                request_id=uuid4(),
                message="Simulate active request",
                allow_external_processing=True,
            )

            reservation = conversation_service.reserve_turn(
                db=db,
                user_id=user_id,
                conversation_id=conversation_id,
                request=active_request,
            )

            detail = expect_conflict(
                lambda: conversation_service.reserve_turn(
                    db=db,
                    user_id=user_id,
                    conversation_id=conversation_id,
                    request=active_request,
                )
            )

            assert "already being processed" in detail

            print("[PASS] Active duplicate request rejected")

            # ==================================
            # TEST 7: STALE REQUEST REPLAY
            # ==================================

            assistant = db.get(
                ConversationMessage,
                reservation["assistant_message_id"],
            )

            assistant.updated_at = (
                datetime.now(timezone.utc)
                - timedelta(minutes=15)
            )

            db.commit()

            with patch.object(
                conversation_engine,
                "process",
            ) as engine:

                recovered = conversation_service.send_message(
                    db=db,
                    current_user=user,
                    conversation_id=conversation_id,
                    request=active_request,
                )

                assert recovered.assistant_message.status == "failed"

                assert recovered.assistant_message.error == (
                    "conversation_processing_interrupted"
                )

                engine.assert_not_called()

            print("[PASS] Stale request replayed as saved failure")

            # ==================================
            # TEST 8: CROSS-SESSION PERSISTENCE
            # ==================================

            with SessionLocal() as verification_db:

                saved = verification_db.get(
                    ConversationMessage,
                    reservation["assistant_message_id"],
                )

                assert saved.status == "failed"

                assert count_messages(
                    verification_db,
                    conversation_id,
                ) == 6

                persisted_user = verification_db.get(
                    ConversationMessage,
                    first.user_message.message_id,
                )

                assert persisted_user.request_id == request.request_id
                assert len(persisted_user.request_hash) == 64

            print("[PASS] Request identity and recovery persisted")

            # ==================================
            # TEST 9: REPLAY IN NEW SESSION
            # ==================================

            with SessionLocal() as new_db:

                same_user = new_db.get(User, user_id)

                with patch.object(
                    conversation_engine,
                    "process",
                ) as engine:

                    response = conversation_service.send_message(
                        db=new_db,
                        current_user=same_user,
                        conversation_id=conversation_id,
                        request=request,
                    )

                    assert response.assistant_message.message_id == (
                        first.assistant_message.message_id
                    )

                    engine.assert_not_called()

            print("[PASS] Idempotency survives new database session")

            print()
            print("ALL 9 IDEMPOTENCY RUNTIME CHECKS PASSED")

        finally:

            db.rollback()

            test_conversation = db.get(
                Conversation,
                conversation_id,
            )

            if test_conversation is not None:

                db.delete(test_conversation)
                db.commit()

                print("[CLEANUP] Test conversation removed")


if __name__ == "__main__":
    main()