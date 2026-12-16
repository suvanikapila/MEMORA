from datetime import (
    datetime,
    timedelta,
    timezone,
)

from unittest.mock import MagicMock

from uuid import uuid4

from backend.app.services.conversation_recovery_service import (
    conversation_recovery_service,
)


def create_mock_conversation():

    conversation = MagicMock()

    conversation.conversation_id = uuid4()

    conversation.updated_at = datetime.now(
        timezone.utc
    )

    return conversation


def create_stale_message():

    message = MagicMock()

    message.message_id = uuid4()

    message.role = "assistant"

    message.status = "sending"

    message.content = ""

    message.error = None

    message.result = None

    message.updated_at = (

        datetime.now(timezone.utc)

        - timedelta(minutes=15)
    )

    return message


# ==========================================
# RECOVERY THRESHOLD
# ==========================================

def test_recovery_threshold():

    assert (
        conversation_recovery_service
        .STALE_AFTER_SECONDS
        == 600
    )


def test_recovery_cutoff():

    now = datetime.now(timezone.utc)

    cutoff = (
        conversation_recovery_service
        .get_cutoff()
    )

    difference = (
        now - cutoff
    ).total_seconds()

    assert 599 <= difference <= 601


# ==========================================
# STALE MESSAGE RECOVERY
# ==========================================

def test_recover_stale_message():

    db = MagicMock()

    conversation = create_mock_conversation()

    message = create_stale_message()

    db.execute.return_value.scalars.return_value.all.return_value = [
        message
    ]

    count = (
        conversation_recovery_service
        .recover_locked_conversation(

            db=db,

            conversation=conversation,
        )
    )

    assert count == 1

    assert message.status == "failed"

    assert message.error == (
        "conversation_processing_interrupted"
    )

    assert message.result is None

    assert message.content

    db.flush.assert_called_once()

    db.commit.assert_not_called()


def test_recover_multiple_stale_messages():

    db = MagicMock()

    conversation = create_mock_conversation()

    messages = [
        create_stale_message(),
        create_stale_message(),
        create_stale_message(),
    ]

    db.execute.return_value.scalars.return_value.all.return_value = (
        messages
    )

    count = (
        conversation_recovery_service
        .recover_locked_conversation(

            db=db,

            conversation=conversation,
        )
    )

    assert count == 3

    for message in messages:

        assert message.status == "failed"

        assert message.error == (
            "conversation_processing_interrupted"
        )


def test_no_stale_messages():

    db = MagicMock()

    conversation = create_mock_conversation()

    db.execute.return_value.scalars.return_value.all.return_value = []

    count = (
        conversation_recovery_service
        .recover_locked_conversation(

            db=db,

            conversation=conversation,
        )
    )

    assert count == 0

    db.flush.assert_not_called()


def test_recovery_updates_timestamps():

    db = MagicMock()

    conversation = create_mock_conversation()

    message = create_stale_message()

    old_timestamp = message.updated_at

    db.execute.return_value.scalars.return_value.all.return_value = [
        message
    ]

    conversation_recovery_service.recover_locked_conversation(

        db=db,

        conversation=conversation,
    )

    assert message.updated_at > old_timestamp

    assert (
        conversation.updated_at
        == message.updated_at
    )


# ==========================================
# OWNERSHIP PROTECTION
# ==========================================

def test_missing_owned_conversation():

    db = MagicMock()

    db.execute.return_value.scalar_one_or_none.return_value = None

    count = (
        conversation_recovery_service
        .recover_owned_conversation(

            db=db,

            user_id=1,

            conversation_id=uuid4(),
        )
    )

    assert count == 0

    db.flush.assert_not_called()

    db.commit.assert_not_called()


def test_owned_conversation_recovery():

    db = MagicMock()

    conversation = create_mock_conversation()

    message = create_stale_message()

    db.execute.return_value.scalar_one_or_none.return_value = (
        conversation
    )

    db.execute.return_value.scalars.return_value.all.return_value = [
        message
    ]

    count = (
        conversation_recovery_service
        .recover_owned_conversation(

            db=db,

            user_id=1,

            conversation_id=(
                conversation.conversation_id
            ),
        )
    )

    assert count == 1

    assert message.status == "failed"

    db.commit.assert_called_once()


# ==========================================
# TRANSACTION FAILURE
# ==========================================

def test_recovery_rolls_back_on_failure():

    db = MagicMock()

    db.execute.side_effect = RuntimeError(
        "Database unavailable"
    )

    try:

        conversation_recovery_service.recover_owned_conversation(

            db=db,

            user_id=1,

            conversation_id=uuid4(),
        )

    except RuntimeError:

        pass

    else:

        raise AssertionError(
            "Expected RuntimeError"
        )

    db.rollback.assert_called_once()

    db.commit.assert_not_called()