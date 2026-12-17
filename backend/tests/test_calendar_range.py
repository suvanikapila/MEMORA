from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import MagicMock

import pytest

from backend.app.services.google_data_service import (
    google_data_service,
    google_oauth_service,
)


IST = ZoneInfo("Asia/Kolkata")

START = datetime(2026, 12, 1, tzinfo=IST)
END = datetime(2027, 1, 1, tzinfo=IST)


@pytest.fixture
def calendar_mock(monkeypatch):

    token_mock = MagicMock(
        return_value="test-token"
    )

    request_mock = MagicMock()

    monkeypatch.setattr(
        google_oauth_service,
        "get_valid_access_token",
        token_mock,
    )

    monkeypatch.setattr(
        google_data_service,
        "request",
        request_mock,
    )

    return request_mock


def fetch(limit=500):

    return google_data_service.fetch_calendar_range(
        db=MagicMock(),
        user_id=1,
        start=START,
        end=END,
        limit=limit,
    )


def make_event(event_id="event-1", **kwargs):

    event = {
        "id": event_id,
        "summary": "Test meeting",
        "description": "Module 7 testing",
        "start": {
            "dateTime": "2026-12-18T14:00:00+05:30"
        },
        "end": {
            "dateTime": "2026-12-18T15:00:00+05:30"
        },
        "status": "confirmed",
        "organizer": {
            "self": True
        },
    }

    event.update(kwargs)

    return event


def test_calendar_range_method_exists():

    assert callable(
        google_data_service.fetch_calendar_range
    )


def test_empty_calendar(calendar_mock):

    calendar_mock.return_value = {
        "items": []
    }

    result = fetch()

    assert result["events"] == []
    assert result["truncated"] is False


def test_calendar_event_mapping(calendar_mock):

    calendar_mock.return_value = {
        "items": [make_event()]
    }

    result = fetch()

    event = result["events"][0]

    assert event["external_id"] == "event-1"
    assert event["title"] == "Test meeting"
    assert event["source"] == "calendar"
    assert event["status"] == "confirmed"


def test_correct_date_range(calendar_mock):

    calendar_mock.return_value = {
        "items": []
    }

    fetch()

    params = calendar_mock.call_args.kwargs["params"]

    assert params["timeMin"] == START.isoformat()
    assert params["timeMax"] == END.isoformat()
    assert params["timeZone"] == "Asia/Kolkata"


def test_cancelled_events_excluded(calendar_mock):

    calendar_mock.return_value = {
        "items": [
            make_event("active"),
            make_event(
                "cancelled",
                status="cancelled"
            ),
        ]
    }

    result = fetch()

    assert len(result["events"]) == 1
    assert result["events"][0]["external_id"] == "active"


def test_owned_event_is_editable(calendar_mock):

    calendar_mock.return_value = {
        "items": [make_event()]
    }

    result = fetch()

    assert result["events"][0]["can_modify"] is True


def test_invited_event_is_read_only(calendar_mock):

    calendar_mock.return_value = {
        "items": [
            make_event(
                organizer={"self": False}
            )
        ]
    }

    result = fetch()

    assert result["events"][0]["can_modify"] is False


def test_locked_event_is_read_only(calendar_mock):

    calendar_mock.return_value = {
        "items": [
            make_event(locked=True)
        ]
    }

    result = fetch()

    assert result["events"][0]["can_modify"] is False


def test_special_event_is_read_only(calendar_mock):

    calendar_mock.return_value = {
        "items": [
            make_event(eventType="birthday")
        ]
    }

    result = fetch()

    assert result["events"][0]["can_modify"] is False


def test_all_day_event(calendar_mock):

    calendar_mock.return_value = {
        "items": [
            make_event(
                start={"date": "2026-12-19"},
                end={"date": "2026-12-20"},
            )
        ]
    }

    result = fetch()

    event = result["events"][0]

    assert event["start"]["date"] == "2026-12-19"
    assert event["end"]["date"] == "2026-12-20"


def test_calendar_pagination(calendar_mock):

    calendar_mock.side_effect = [
        {
            "items": [make_event("event-1")],
            "nextPageToken": "page-2",
        },
        {
            "items": [make_event("event-2")],
        },
    ]

    result = fetch()

    assert len(result["events"]) == 2
    assert calendar_mock.call_count == 2
    assert result["truncated"] is False

    second_call = calendar_mock.call_args_list[1]

    assert (
        second_call.kwargs["params"]["pageToken"]
        == "page-2"
    )


def test_calendar_limit(calendar_mock):

    calendar_mock.return_value = {
        "items": [
            make_event("event-1"),
            make_event("event-2"),
        ],
        "nextPageToken": "next-page",
    }

    result = fetch(limit=2)

    assert len(result["events"]) == 2
    assert result["truncated"] is True
    assert calendar_mock.call_count == 1


def test_recurring_event(calendar_mock):

    calendar_mock.return_value = {
        "items": [
            make_event(
                recurringEventId="series-123"
            )
        ]
    }

    result = fetch()

    assert (
        result["events"][0]["recurring_event_id"]
        == "series-123"
    )


def test_pagination_safety_limit(calendar_mock):

    calendar_mock.return_value = {
        "items": [],
        "nextPageToken": "another-page",
    }

    result = fetch()

    assert calendar_mock.call_count == 20
    assert result["truncated"] is True