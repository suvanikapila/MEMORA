from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4
from zoneinfo import ZoneInfo

import pytest

import backend.app.services.reminder_service as module

from backend.app.services.reminder_service import (
    ReminderService,
    ReminderError,
)

from backend.app.schemas.reminder import ReminderCreate


@pytest.fixture
def service():

    return ReminderService()


@pytest.fixture
def db(monkeypatch):

    session = MagicMock()

    session.__enter__.return_value = session

    monkeypatch.setattr(
        module,
        "SessionLocal",
        lambda: session,
    )

    return session


def make_reminder(status):

    now = datetime.now(timezone.utc)

    return SimpleNamespace(
        reminder_id=uuid4(),
        user_id=1,
        status=status,
        remind_at=now + timedelta(hours=1),
        updated_at=now,
        triggered_at=None,
        delivered_at=None,
        dismissed_at=None,
    )


def mock_reminder(
    service,
    db,
    monkeypatch,
    status,
):

    record = make_reminder(status)

    db.execute.return_value.scalar_one_or_none.return_value = (
        record
    )

    monkeypatch.setattr(
        service,
        "serialize",
        lambda item: {
            "reminder_id": str(item.reminder_id),
            "status": item.status,
        },
    )

    return record


# ==========================================
# VALID STATUS TRANSITIONS
# ==========================================

@pytest.mark.parametrize(
    "method,initial,expected",
    [
        ("confirm", "pending", "scheduled"),
        ("cancel", "pending", "cancelled"),
        ("cancel", "scheduled", "cancelled"),
        ("cancel", "triggered", "cancelled"),
        ("mark_delivered", "triggered", "delivered"),
        ("dismiss", "triggered", "dismissed"),
        ("dismiss", "delivered", "dismissed"),
    ],
)
def test_valid_reminder_transition(
    service,
    db,
    monkeypatch,
    method,
    initial,
    expected,
):

    record = mock_reminder(
        service,
        db,
        monkeypatch,
        initial,
    )

    operation = getattr(service, method)

    result = operation(
        reminder_id=record.reminder_id,
        user_id=1,
    )

    assert result["status"] == expected

    assert record.status == expected

    db.commit.assert_called_once()

    if method == "mark_delivered":

        assert record.delivered_at is not None

    if method == "dismiss":

        assert record.dismissed_at is not None


# ==========================================
# INVALID STATUS TRANSITIONS
# ==========================================

@pytest.mark.parametrize(
    "method,initial",
    [
        ("confirm", "scheduled"),
        ("confirm", "cancelled"),
        ("cancel", "delivered"),
        ("cancel", "dismissed"),
        ("mark_delivered", "scheduled"),
        ("mark_delivered", "cancelled"),
        ("dismiss", "pending"),
        ("dismiss", "scheduled"),
    ],
)
def test_invalid_reminder_transition(
    service,
    db,
    monkeypatch,
    method,
    initial,
):

    record = mock_reminder(
        service,
        db,
        monkeypatch,
        initial,
    )

    operation = getattr(service, method)

    with pytest.raises(ReminderError):

        operation(
            reminder_id=record.reminder_id,
            user_id=1,
        )

    assert record.status == initial

    db.commit.assert_not_called()


# ==========================================
# IDEMPOTENT NOTIFICATION OPERATIONS
# ==========================================

@pytest.mark.parametrize(
    "method,status",
    [
        ("mark_delivered", "delivered"),
        ("dismiss", "dismissed"),
    ],
)
def test_idempotent_transition(
    service,
    db,
    monkeypatch,
    method,
    status,
):

    record = mock_reminder(
        service,
        db,
        monkeypatch,
        status,
    )

    result = getattr(service, method)(
        reminder_id=record.reminder_id,
        user_id=1,
    )

    assert result["status"] == status

    db.commit.assert_not_called()


# ==========================================
# EXPIRED REMINDER CONFIRMATION
# ==========================================

def test_expired_confirmation_rejected(
    service,
    db,
    monkeypatch,
):

    record = mock_reminder(
        service,
        db,
        monkeypatch,
        "pending",
    )

    record.remind_at = (
        datetime.now(timezone.utc)
        - timedelta(minutes=5)
    )

    with pytest.raises(ReminderError):

        service.confirm(
            reminder_id=record.reminder_id,
            user_id=1,
        )

    assert record.status == "pending"

    db.commit.assert_not_called()


# ==========================================
# OWNERSHIP LOOKUP
# ==========================================

def test_missing_owned_reminder_rejected(
    service,
    db,
):

    db.execute.return_value.scalar_one_or_none.return_value = (
        None
    )

    with pytest.raises(ReminderError) as error:

        service.get(
            reminder_id=uuid4(),
            user_id=999,
        )

    assert error.value.status_code == 404

    db.commit.assert_not_called()


def test_invalid_reminder_identifier(
    service,
    db,
):

    with pytest.raises(ReminderError) as error:

        service.get(
            reminder_id="invalid-id",
            user_id=1,
        )

    assert error.value.status_code == 404

    db.execute.assert_not_called()


# ==========================================
# DEDUPLICATION
# ==========================================

def create_data(title, remind_at):

    return ReminderCreate(
        title=title,
        remind_at=remind_at,
        priority="medium",
        timezone="Asia/Kolkata",
    )


def test_equivalent_reminders_share_key(service):

    scheduled_time = (
        datetime.now(timezone.utc)
        + timedelta(days=2)
    )

    first = create_data(
        "Submit Report",
        scheduled_time,
    )

    second = create_data(
        "submit report",
        scheduled_time.astimezone(
            ZoneInfo("Asia/Kolkata")
        ),
    )

    first_key = service.generate_key(
        first,
        "manual",
    )

    second_key = service.generate_key(
        second,
        "manual",
    )

    assert first_key == second_key


def test_different_times_have_different_keys(service):

    scheduled_time = (
        datetime.now(timezone.utc)
        + timedelta(days=2)
    )

    first = create_data(
        "Submit Report",
        scheduled_time,
    )

    second = create_data(
        "Submit Report",
        scheduled_time + timedelta(hours=1),
    )

    assert service.generate_key(
        first,
        "manual",
    ) != service.generate_key(
        second,
        "manual",
    )


def test_duplicate_creation_returns_existing(
    service,
    db,
    monkeypatch,
):

    existing = mock_reminder(
        service,
        db,
        monkeypatch,
        "scheduled",
    )

    data = create_data(
        "Submit Report",
        datetime.now(timezone.utc)
        + timedelta(days=2),
    )

    result = service.create(
        user_id=1,
        data=data,
    )

    assert result["reminder_id"] == str(
        existing.reminder_id
    )

    db.add.assert_not_called()

    db.commit.assert_not_called()


# ==========================================
# BACKGROUND TRIGGER PROCESSING
# ==========================================

def test_scheduled_reminder_becomes_triggered(
    service,
    db,
):

    record = make_reminder("scheduled")

    record.remind_at = (
        datetime.now(timezone.utc)
        - timedelta(minutes=1)
    )

    db.execute.return_value.scalars.return_value.all.return_value = [
        record
    ]

    count = service.trigger_due_reminders()

    assert count == 1

    assert record.status == "triggered"

    assert record.triggered_at is not None

    db.commit.assert_called_once()


def test_empty_reminder_queue(
    service,
    db,
):

    db.execute.return_value.scalars.return_value.all.return_value = []

    count = service.trigger_due_reminders()

    assert count == 0