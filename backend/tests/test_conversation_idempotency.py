from datetime import datetime, timezone
from uuid import uuid4
from unittest.mock import MagicMock

import pytest

from fastapi import HTTPException

from backend.app.models.conversation import Conversation
from backend.app.models.conversation_message import ConversationMessage

from backend.app.schemas.conversation import (
    ConversationMessageRequest,
    ConversationTurnResponse,
)

from backend.app.services.conversation_idempotency_service import (
    conversation_idempotency_service as service,
)

from backend.app.services.conversation_service import (
    ConversationService,
    conversation_engine,
)


CONVERSATION_ID = uuid4()
REQUEST_ID = uuid4()


def make_request(**overrides):

    payload = {
        "request_id": REQUEST_ID,
        "message": "Explain machine learning",
        "allow_external_processing": True,
    }

    payload.update(overrides)

    return ConversationMessageRequest(**payload)


def make_conversation():

    now = datetime.now(timezone.utc)

    return Conversation(
        conversation_id=CONVERSATION_ID,
        user_id=1,
        title="Machine Learning",
        mode="agent",
        created_at=now,
        updated_at=now,
    )


def make_pair(
    request,
    status="completed",
):

    now = datetime.now(timezone.utc)

    user_message = ConversationMessage(
        message_id=uuid4(),
        conversation_id=CONVERSATION_ID,
        sequence_number=1,
        role="user",
        content=request.message,
        status="completed",
        request_id=request.request_id,
        request_hash=service.generate_request_hash(
            request,
            "agent",
        ),
        created_at=now,
        updated_at=now,
    )

    assistant_message = ConversationMessage(
        message_id=uuid4(),
        conversation_id=CONVERSATION_ID,
        sequence_number=2,
        role="assistant",
        content="Saved response",
        status=status,
        result=None,
        error=(
            "conversation_processing_failed"
            if status == "failed"
            else None
        ),
        created_at=now,
        updated_at=now,
    )

    return user_message, assistant_message


def configure_lookup(
    db,
    user_message,
    assistant_message,
):

    user_result = MagicMock()
    user_result.scalar_one_or_none.return_value = user_message

    assistant_result = MagicMock()
    assistant_result.scalar_one_or_none.return_value = assistant_message

    db.execute.side_effect = [
        user_result,
        assistant_result,
    ]


# ==========================================
# FINGERPRINT TESTS
# ==========================================

def test_hash_is_deterministic():

    request = make_request()

    first = service.generate_request_hash(
        request,
        "agent",
    )

    second = service.generate_request_hash(
        request,
        "agent",
    )

    assert first == second
    assert len(first) == 64
    assert int(first, 16) >= 0


def test_hash_excludes_request_id():

    first = make_request(request_id=uuid4())
    second = make_request(request_id=uuid4())

    assert (
        service.generate_request_hash(first, "agent")
        == service.generate_request_hash(second, "agent")
    )


@pytest.mark.parametrize(
    "overrides",
    [
        {"message": "Explain deep learning"},
        {"top_k": 10},
        {"min_similarity": 0.8},
        {"source": "email"},
        {"retrieval_mode": "semantic"},
        {"use_reranking": False},
        {"allow_external_processing": False},
    ],
)
def test_hash_changes_with_payload(overrides):

    first = make_request()
    second = make_request(**overrides)

    assert (
        service.generate_request_hash(first, "agent")
        != service.generate_request_hash(second, "agent")
    )


def test_hash_changes_with_mode():

    request = make_request()

    assert (
        service.generate_request_hash(request, "agent")
        != service.generate_request_hash(request, "rag")
    )


def test_default_values_produce_same_hash():

    first = make_request()

    second = make_request(
        top_k=5,
        min_similarity=0.65,
        retrieval_mode="hybrid",
        use_reranking=True,
        source=None,
    )

    assert (
        service.generate_request_hash(first, "agent")
        == service.generate_request_hash(second, "agent")
    )


# ==========================================
# DUPLICATE LOOKUP TESTS
# ==========================================

def test_request_without_id_skips_lookup():

    db = MagicMock()

    response = service.find_existing_turn(
        db=db,
        conversation=make_conversation(),
        request=make_request(request_id=None),
    )

    assert response is None

    db.execute.assert_not_called()


def test_unknown_request_returns_none():

    db = MagicMock()

    db.execute.return_value.scalar_one_or_none.return_value = None

    response = service.find_existing_turn(
        db=db,
        conversation=make_conversation(),
        request=make_request(),
    )

    assert response is None


def test_lookup_is_conversation_scoped():

    db = MagicMock()

    db.execute.return_value.scalar_one_or_none.return_value = None

    service.find_existing_turn(
        db=db,
        conversation=make_conversation(),
        request=make_request(),
    )

    statement = db.execute.call_args.args[0]

    expected = (
        (
            ConversationMessage.conversation_id
            == CONVERSATION_ID
        )
        &
        (
            ConversationMessage.request_id
            == REQUEST_ID
        )
        &
        (
            ConversationMessage.role
            == "user"
        )
    )

    assert statement.whereclause.compare(expected)


@pytest.mark.parametrize(
    "status",
    ["completed", "failed"],
)
def test_terminal_response_replayed(status):

    db = MagicMock()
    request = make_request()

    user_message, assistant_message = make_pair(
        request,
        status=status,
    )

    configure_lookup(
        db,
        user_message,
        assistant_message,
    )

    response = service.find_existing_turn(
        db=db,
        conversation=make_conversation(),
        request=request,
    )

    assert isinstance(response, ConversationTurnResponse)

    assert response.user_message.message_id == (
        user_message.message_id
    )

    assert response.assistant_message.message_id == (
        assistant_message.message_id
    )

    assert response.assistant_message.status == status

    db.commit.assert_not_called()
    db.rollback.assert_not_called()


def test_payload_mismatch_rejected():

    db = MagicMock()

    original = make_request()
    modified = make_request(top_k=10)

    user_message, assistant_message = make_pair(original)

    configure_lookup(
        db,
        user_message,
        assistant_message,
    )

    with pytest.raises(HTTPException) as exc:

        service.find_existing_turn(
            db=db,
            conversation=make_conversation(),
            request=modified,
        )

    assert exc.value.status_code == 409

    assert "different payload" in exc.value.detail

    assert db.execute.call_count == 1


def test_processing_duplicate_rejected():

    db = MagicMock()
    request = make_request()

    user_message, assistant_message = make_pair(
        request,
        status="sending",
    )

    configure_lookup(
        db,
        user_message,
        assistant_message,
    )

    with pytest.raises(HTTPException) as exc:

        service.find_existing_turn(
            db=db,
            conversation=make_conversation(),
            request=request,
        )

    assert exc.value.status_code == 409

    assert "already being processed" in exc.value.detail


def test_missing_assistant_message_rejected():

    db = MagicMock()
    request = make_request()

    user_message, _ = make_pair(request)

    configure_lookup(
        db,
        user_message,
        None,
    )

    with pytest.raises(HTTPException) as exc:

        service.find_existing_turn(
            db=db,
            conversation=make_conversation(),
            request=request,
        )

    assert exc.value.status_code == 409


# ==========================================
# CONVERSATION LIFECYCLE TESTS
# ==========================================

def test_replay_skips_active_request_guard(monkeypatch):

    conversation_service = ConversationService()

    db = MagicMock()
    request = make_request()

    conversation = make_conversation()

    user_message, assistant_message = make_pair(request)

    configure_lookup(
        db,
        user_message,
        assistant_message,
    )

    ownership = MagicMock(return_value=conversation)

    recovery = MagicMock(return_value=0)

    active_guard = MagicMock()

    monkeypatch.setattr(
        conversation_service,
        "find_owned",
        ownership,
    )

    monkeypatch.setattr(
        conversation_service,
        "recover_stale_messages",
        recovery,
    )

    monkeypatch.setattr(
        conversation_service,
        "ensure_not_processing",
        active_guard,
    )

    reservation = conversation_service.reserve_turn(
        db=db,
        user_id=1,
        conversation_id=CONVERSATION_ID,
        request=request,
    )

    assert reservation["replayed"] is True

    ownership.assert_called_once_with(
        db=db,
        user_id=1,
        conversation_id=CONVERSATION_ID,
        lock=True,
    )

    recovery.assert_called_once()

    active_guard.assert_not_called()

    db.add_all.assert_not_called()

    db.commit.assert_called_once()


def test_replay_skips_ai_processing(monkeypatch):

    conversation_service = ConversationService()

    db = MagicMock()
    request = make_request()

    current_user = MagicMock()
    current_user.user_id = 1

    user_message, assistant_message = make_pair(request)

    response = ConversationTurnResponse(
        conversation=make_conversation(),
        user_message=user_message,
        assistant_message=assistant_message,
    )

    reservation = MagicMock(
        return_value={
            "replayed": True,
            "response": response,
        }
    )

    engine = MagicMock()
    finalize = MagicMock()

    monkeypatch.setattr(
        conversation_service,
        "reserve_turn",
        reservation,
    )

    monkeypatch.setattr(
        conversation_engine,
        "process",
        engine,
    )

    monkeypatch.setattr(
        conversation_service,
        "finalize_turn",
        finalize,
    )

    result = conversation_service.send_message(
        db=db,
        current_user=current_user,
        conversation_id=CONVERSATION_ID,
        request=request,
    )

    assert result == response

    engine.assert_not_called()
    finalize.assert_not_called()


def test_new_reservation_stores_request_identity(monkeypatch):

    conversation_service = ConversationService()

    db = MagicMock()
    request = make_request()
    conversation = make_conversation()

    monkeypatch.setattr(
        conversation_service,
        "find_owned",
        MagicMock(return_value=conversation),
    )

    monkeypatch.setattr(
        conversation_service,
        "recover_stale_messages",
        MagicMock(return_value=0),
    )

    monkeypatch.setattr(
        service,
        "find_existing_turn",
        MagicMock(return_value=None),
    )

    monkeypatch.setattr(
        conversation_service,
        "ensure_not_processing",
        MagicMock(),
    )

    monkeypatch.setattr(
        conversation_service,
        "build_history",
        MagicMock(return_value=[]),
    )

    db.execute.return_value.scalar_one.return_value = 0

    def assign_ids():

        messages = db.add_all.call_args.args[0]

        for message in messages:
            message.message_id = uuid4()

    db.flush.side_effect = assign_ids

    reservation = conversation_service.reserve_turn(
        db=db,
        user_id=1,
        conversation_id=CONVERSATION_ID,
        request=request,
    )

    messages = db.add_all.call_args.args[0]

    user_message, assistant_message = messages

    assert reservation["replayed"] is False

    assert user_message.request_id == REQUEST_ID

    assert user_message.request_hash == (
        service.generate_request_hash(request, "agent")
    )

    assert assistant_message.request_id is None
    assert assistant_message.request_hash is None

    assert assistant_message.status == "sending"

    db.commit.assert_called_once()


def test_conflicting_request_rolls_back(monkeypatch):

    conversation_service = ConversationService()

    db = MagicMock()

    monkeypatch.setattr(
        conversation_service,
        "find_owned",
        MagicMock(return_value=make_conversation()),
    )

    monkeypatch.setattr(
        conversation_service,
        "recover_stale_messages",
        MagicMock(return_value=0),
    )

    monkeypatch.setattr(
        service,
        "find_existing_turn",
        MagicMock(
            side_effect=HTTPException(
                status_code=409,
                detail="Request payload mismatch",
            )
        ),
    )

    with pytest.raises(HTTPException) as exc:

        conversation_service.reserve_turn(
            db=db,
            user_id=1,
            conversation_id=CONVERSATION_ID,
            request=make_request(),
        )

    assert exc.value.status_code == 409

    db.rollback.assert_called_once()
    db.commit.assert_not_called()
    db.add_all.assert_not_called()


def test_unauthorized_request_never_reaches_lookup(monkeypatch):

    conversation_service = ConversationService()

    db = MagicMock()

    monkeypatch.setattr(
        conversation_service,
        "find_owned",
        MagicMock(
            side_effect=HTTPException(
                status_code=404,
                detail="Conversation not found",
            )
        ),
    )

    lookup = MagicMock()

    monkeypatch.setattr(
        service,
        "find_existing_turn",
        lookup,
    )

    with pytest.raises(HTTPException) as exc:

        conversation_service.reserve_turn(
            db=db,
            user_id=2,
            conversation_id=CONVERSATION_ID,
            request=make_request(),
        )

    assert exc.value.status_code == 404

    lookup.assert_not_called()

    db.rollback.assert_called_once()