from datetime import datetime, timezone
from uuid import uuid4
from unittest.mock import MagicMock

import pytest

from fastapi import HTTPException

from backend.app.models.conversation import Conversation

from backend.app.schemas.conversation import (
    ConversationCreate,
    ConversationMessageRequest,
)

from backend.app.services.conversation_service import (
    conversation_service,
)


CONVERSATION_ID = uuid4()


def sample_conversation():

    now = datetime.now(timezone.utc)

    return {
        "conversation_id": str(CONVERSATION_ID),
        "title": "Test conversation",
        "mode": "agent",
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
    }


# ==========================================
# AUTHENTICATION TESTS
# ==========================================

@pytest.mark.parametrize(
    "method,path,body",
    [
        ("GET", "/conversations", None),

        (
            "POST",
            "/conversations",
            {"mode": "agent"},
        ),

        (
            "GET",
            f"/conversations/{CONVERSATION_ID}",
            None,
        ),

        (
            "PATCH",
            f"/conversations/{CONVERSATION_ID}",
            {"title": "Updated title"},
        ),

        (
            "DELETE",
            f"/conversations/{CONVERSATION_ID}",
            None,
        ),

        (
            "POST",
            f"/conversations/{CONVERSATION_ID}/messages",
            {
                "message": "Hello",
                "allow_external_processing": True,
            },
        ),
    ],
)
def test_conversation_requires_authentication(
    anonymous_client,
    method,
    path,
    body,
):

    kwargs = {}

    if body is not None:
        kwargs["json"] = body

    response = anonymous_client.request(
        method,
        path,
        **kwargs,
    )

    assert response.status_code == 401


# ==========================================
# CREATE CONVERSATION
# ==========================================

def test_create_conversation(
    client,
    monkeypatch,
    mock_db,
):

    service = MagicMock(
        return_value=sample_conversation()
    )

    monkeypatch.setattr(
        conversation_service,
        "create",
        service,
    )

    response = client.post(
        "/conversations",
        json={
            "mode": "agent",
            "title": "Test conversation",
        },
    )

    assert response.status_code == 201

    assert response.json()["mode"] == "agent"

    assert response.json()["title"] == (
        "Test conversation"
    )

    service.assert_called_once()

    arguments = service.call_args.kwargs

    assert arguments["db"] is mock_db

    assert arguments["user_id"] == 1

    assert isinstance(
        arguments["request"],
        ConversationCreate,
    )


# ==========================================
# LIST CONVERSATIONS
# ==========================================

def test_list_conversations(
    client,
    monkeypatch,
    mock_db,
):

    service = MagicMock(
        return_value={
            "count": 1,
            "total": 1,
            "limit": 50,
            "offset": 0,
            "conversations": [
                sample_conversation()
            ],
        }
    )

    monkeypatch.setattr(
        conversation_service,
        "list_conversations",
        service,
    )

    response = client.get("/conversations")

    assert response.status_code == 200

    assert response.json()["count"] == 1

    service.assert_called_once_with(
        db=mock_db,
        user_id=1,
        limit=50,
        offset=0,
    )


# ==========================================
# RETRIEVE CONVERSATION
# ==========================================

def test_get_conversation(
    client,
    monkeypatch,
    mock_db,
):

    service = MagicMock(
        return_value={
            **sample_conversation(),
            "messages": [],
        }
    )

    monkeypatch.setattr(
        conversation_service,
        "get_conversation",
        service,
    )

    response = client.get(
        f"/conversations/{CONVERSATION_ID}"
    )

    assert response.status_code == 200

    assert response.json()["messages"] == []

    service.assert_called_once_with(
        db=mock_db,
        user_id=1,
        conversation_id=CONVERSATION_ID,
    )


# ==========================================
# RENAME CONVERSATION
# ==========================================

def test_rename_conversation(
    client,
    monkeypatch,
    mock_db,
):

    service = MagicMock(
        return_value={
            **sample_conversation(),
            "title": "Updated title",
        }
    )

    monkeypatch.setattr(
        conversation_service,
        "rename",
        service,
    )

    response = client.patch(
        f"/conversations/{CONVERSATION_ID}",
        json={
            "title": "Updated title",
        },
    )

    assert response.status_code == 200

    assert response.json()["title"] == (
        "Updated title"
    )

    arguments = service.call_args.kwargs

    assert arguments["db"] is mock_db

    assert arguments["user_id"] == 1

    assert arguments["conversation_id"] == (
        CONVERSATION_ID
    )

    assert arguments["request"].title == (
        "Updated title"
    )


# ==========================================
# DELETE CONVERSATION
# ==========================================

def test_delete_conversation(
    client,
    monkeypatch,
    mock_db,
):

    service = MagicMock(
        return_value=None
    )

    monkeypatch.setattr(
        conversation_service,
        "delete",
        service,
    )

    response = client.delete(
        f"/conversations/{CONVERSATION_ID}"
    )

    assert response.status_code == 204

    assert response.content == b""

    service.assert_called_once_with(
        db=mock_db,
        user_id=1,
        conversation_id=CONVERSATION_ID,
    )


# ==========================================
# OWNERSHIP QUERY
# ==========================================

def test_conversation_ownership_query(
    mock_db,
):

    mock_db.execute.return_value \
        .scalar_one_or_none.return_value = None

    with pytest.raises(HTTPException) as exc:

        conversation_service.find_owned(
            db=mock_db,
            user_id=2,
            conversation_id=CONVERSATION_ID,
        )

    assert exc.value.status_code == 404

    statement = mock_db.execute.call_args.args[0]

    expected = (
        (
            Conversation.conversation_id
            == CONVERSATION_ID
        )
        &
        (
            Conversation.user_id == 2
        )
    )

    assert statement.whereclause.compare(
        expected
    )


# ==========================================
# UNAVAILABLE CONVERSATIONS
# ==========================================

@pytest.mark.parametrize(
    "method,service_name,body",
    [
        (
            "GET",
            "get_conversation",
            None,
        ),

        (
            "PATCH",
            "rename",
            {"title": "Updated title"},
        ),

        (
            "DELETE",
            "delete",
            None,
        ),
    ],
)
def test_conversation_not_found(
    client,
    monkeypatch,
    method,
    service_name,
    body,
):

    service = MagicMock(
        side_effect=HTTPException(
            status_code=404,
            detail="Conversation not found",
        )
    )

    monkeypatch.setattr(
        conversation_service,
        service_name,
        service,
    )

    kwargs = {}

    if body is not None:
        kwargs["json"] = body

    response = client.request(
        method,
        f"/conversations/{CONVERSATION_ID}",
        **kwargs,
    )

    assert response.status_code == 404

    assert service.call_args.kwargs[
        "user_id"
    ] == 1


# ==========================================
# REQUEST VALIDATION
# ==========================================

@pytest.mark.parametrize(
    "body",
    [
        {"mode": "invalid"},

        {"title": ""},

        {"title": "   "},

        {"title": "a" * 201},

        {"mode": "agent", "user_id": 2},

        {"mode": "agent", "messages": []},
    ],
)
def test_invalid_conversation_request(
    client,
    body,
):

    response = client.post(
        "/conversations",
        json=body,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "body",
    [
        {"message": ""},

        {"message": "   "},

        {"message": "a" * 4001},

        {"message": "Hello", "top_k": 0},

        {"message": "Hello", "top_k": 21},

        {
            "message": "Hello",
            "min_similarity": 1.5,
        },

        {
            "message": "Hello",
            "source": "invalid",
        },

        {
            "message": "Hello",
            "role": "assistant",
        },

        {
            "message": "Hello",
            "result": {"status": "completed"},
        },
    ],
)
def test_invalid_message_request(
    client,
    body,
):

    response = client.post(
        f"/conversations/{CONVERSATION_ID}/messages",
        json=body,
    )

    assert response.status_code == 422


# ==========================================
# CONSENT ENFORCEMENT
# ==========================================

def test_message_requires_consent():

    request = ConversationMessageRequest(
        message="Hello",
        allow_external_processing=False,
    )

    with pytest.raises(HTTPException) as exc:

        conversation_service.validate_message(
            mode="agent",
            request=request,
        )

    assert exc.value.status_code == 403


@pytest.mark.parametrize(
    "mode",
    ["rag", "semantic"],
)
def test_mode_specific_message_limit(mode):

    request = ConversationMessageRequest(
        message="a" * 1001,
        allow_external_processing=True,
    )

    with pytest.raises(HTTPException) as exc:

        conversation_service.validate_message(
            mode=mode,
            request=request,
        )

    assert exc.value.status_code == 422


# ==========================================
# AUTOMATIC TITLE GENERATION
# ==========================================
def test_short_title_generation():

    title = conversation_service.generate_title(
        "When is my friend's birthday?"
    )

    assert title == (
        "When is my friend's birthday"
    )


def test_long_title_generation():

    title = conversation_service.generate_title(
        "a" * 100
    )

    assert len(title) == 48

    assert title.endswith("...")


def test_title_whitespace_normalization():

    title = conversation_service.generate_title(
        "    Hello   MEMORA \n How are you?  "
    )

    assert title == (
        "Hello MEMORA How are you"
    )

# ==========================================
# CONCURRENT REQUEST PROTECTION
# ==========================================

def test_active_message_blocks_new_request(
    mock_db,
):

    mock_db.execute.return_value \
        .scalar_one_or_none.return_value = uuid4()

    with pytest.raises(HTTPException) as exc:

        conversation_service.ensure_not_processing(
            db=mock_db,
            conversation_id=CONVERSATION_ID,
        )

    assert exc.value.status_code == 409


def test_no_active_message_allows_request(
    mock_db,
):

    mock_db.execute.return_value \
        .scalar_one_or_none.return_value = None

    conversation_service.ensure_not_processing(
        db=mock_db,
        conversation_id=CONVERSATION_ID,
    )


# ==========================================
# CONVERSATIONAL HISTORY
# ==========================================

def make_message(
    sequence,
    role,
    content,
    status="completed",
):

    message = MagicMock()

    message.sequence_number = sequence

    message.role = role

    message.content = content

    message.status = status

    return message


def test_history_contains_completed_pairs(
    mock_db,
):

    messages = [

        make_message(
            1, "user", "First question"
        ),

        make_message(
            2, "assistant", "First answer"
        ),

        make_message(
            3, "user", "Second question"
        ),

        make_message(
            4, "assistant", "Second answer"
        ),
    ]

    mock_db.execute.return_value \
        .scalars.return_value \
        .all.return_value = messages[::-1]

    history = conversation_service.build_history(
        db=mock_db,
        conversation_id=CONVERSATION_ID,
    )

    assert len(history) == 4

    assert history[0]["content"] == (
        "First question"
    )

    assert history[-1]["content"] == (
        "Second answer"
    )


def test_history_excludes_failed_pairs(
    mock_db,
):

    messages = [

        make_message(
            1, "user", "Valid question"
        ),

        make_message(
            2, "assistant", "Valid answer"
        ),

        make_message(
            3, "user", "Failed question"
        ),

        make_message(
            4,
            "assistant",
            "Error",
            status="failed",
        ),
    ]

    mock_db.execute.return_value \
        .scalars.return_value \
        .all.return_value = messages[::-1]

    history = conversation_service.build_history(
        db=mock_db,
        conversation_id=CONVERSATION_ID,
    )

    assert len(history) == 2

    assert history[-1]["content"] == (
        "Valid answer"
    )


def test_history_is_bounded(mock_db):

    messages = []

    for index in range(5):

        messages.extend([

            make_message(
                index * 2 + 1,
                "user",
                f"Question {index}",
            ),

            make_message(
                index * 2 + 2,
                "assistant",
                f"Answer {index}",
            ),
        ])

    mock_db.execute.return_value \
        .scalars.return_value \
        .all.return_value = messages[::-1]

    history = conversation_service.build_history(
        db=mock_db,
        conversation_id=CONVERSATION_ID,
    )

    assert len(history) == 6

    assert history[0]["content"] == "Question 2"

    assert history[-1]["content"] == "Answer 4"


def test_history_truncates_long_content(
    mock_db,
):

    messages = [

        make_message(
            1, "user", "a" * 3000
        ),

        make_message(
            2, "assistant", "b" * 3000
        ),
    ]

    mock_db.execute.return_value \
        .scalars.return_value \
        .all.return_value = messages[::-1]

    history = conversation_service.build_history(
        db=mock_db,
        conversation_id=CONVERSATION_ID,
    )

    assert len(history) == 2

    assert len(history[0]["content"]) == 2000

    assert len(history[1]["content"]) == 2000