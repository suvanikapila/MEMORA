import asyncio
import json
import time

from uuid import uuid4
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException

from backend.app.schemas.conversation import (
    ConversationMessageRequest,
)

from backend.app.services.conversation_stream_service import (
    ConversationStreamService,
)


# ==========================================
# TEST HELPERS
# ==========================================

def make_request(consent=True, include_id=True):

    return ConversationMessageRequest(
        message="Explain machine learning",
        allow_external_processing=consent,
        request_id=(
            uuid4()
            if include_id
            else None
        ),
    )


def parse_event(raw):

    lines = raw.strip().splitlines()

    return {
        "event": lines[0].removeprefix(
            "event: "
        ),
        "data": json.loads(
            lines[1].removeprefix("data: ")
        ),
    }


async def collect_events(service, request):

    events = []

    async for raw in service.stream(
        user_id=1,
        conversation_id=uuid4(),
        request=request,
    ):

        events.append(
            parse_event(raw)
        )

    return events


# ==========================================
# EVENT ENCODING
# ==========================================

def test_sse_event_format():

    raw = ConversationStreamService.encode_event(
        "processing",
        {"message": "Working"},
    )

    assert raw.startswith(
        "event: processing\n"
    )

    assert raw.endswith("\n\n")

    event = parse_event(raw)

    assert event["data"]["message"] == "Working"


def test_unicode_preserved():

    raw = ConversationStreamService.encode_event(
        "final",
        {"message": "नमस्ते ❤️"},
    )

    event = parse_event(raw)

    assert event["data"]["message"] == (
        "नमस्ते ❤️"
    )


def test_event_injection_is_escaped():

    raw = ConversationStreamService.encode_event(
        "final",
        {
            "message": (
                "Hello\n\nevent: fake\n"
                "data: malicious"
            )
        },
    )

    assert len(raw.strip().splitlines()) == 2

    event = parse_event(raw)

    assert event["event"] == "final"


# ==========================================
# SUCCESSFUL STREAMING
# ==========================================

def test_stream_processing_and_final():

    service = ConversationStreamService()

    expected = {
        "assistant_message": {
            "content": "Machine learning explanation",
            "status": "completed",
        }
    }

    with patch.object(
        service,
        "process_turn",
        return_value=expected,
    ) as process:

        events = asyncio.run(
            collect_events(
                service,
                make_request(),
            )
        )

    assert events[0]["event"] == "processing"

    assert events[-1]["event"] == "final"

    assert events[-1]["data"]["turn"] == expected

    process.assert_called_once()


def test_stream_reports_elapsed_time():

    service = ConversationStreamService()

    with patch.object(
        service,
        "process_turn",
        return_value={"status": "completed"},
    ):

        events = asyncio.run(
            collect_events(
                service,
                make_request(),
            )
        )

    assert events[-1]["data"]["elapsed_ms"] >= 0


def test_heartbeat_during_processing():

    service = ConversationStreamService()

    service.HEARTBEAT_SECONDS = 0.01

    def slow_process(*args):

        time.sleep(0.1)

        return {"status": "completed"}

    with patch.object(
        service,
        "process_turn",
        side_effect=slow_process,
    ):

        events = asyncio.run(
            collect_events(
                service,
                make_request(),
            )
        )

    event_types = [
        event["event"]
        for event in events
    ]

    assert "heartbeat" in event_types

    assert event_types[-1] == "final"


# ==========================================
# PRIVACY AND IDEMPOTENCY
# ==========================================

def test_stream_requires_consent():

    service = ConversationStreamService()

    with patch.object(
        service,
        "process_turn",
    ) as process:

        events = asyncio.run(
            collect_events(
                service,
                make_request(consent=False),
            )
        )

    assert events[0]["event"] == "error"

    assert events[0]["data"]["status_code"] == 403

    process.assert_not_called()


def test_stream_requires_request_id():

    service = ConversationStreamService()

    with patch.object(
        service,
        "process_turn",
    ) as process:

        events = asyncio.run(
            collect_events(
                service,
                make_request(include_id=False),
            )
        )

    assert events[0]["event"] == "error"

    assert events[0]["data"]["status_code"] == 422

    process.assert_not_called()


def test_stream_preserves_request_id():

    service = ConversationStreamService()

    request = make_request()

    with patch.object(
        service,
        "process_turn",
        return_value={"status": "completed"},
    ) as process:

        asyncio.run(
            collect_events(
                service,
                request,
            )
        )

    forwarded_request = process.call_args.args[2]

    assert forwarded_request.request_id == (
        request.request_id
    )


# ==========================================
# ERROR HANDLING
# ==========================================

def test_conflict_returned_as_stream_error():

    service = ConversationStreamService()

    with patch.object(
        service,
        "process_turn",
        side_effect=HTTPException(
            status_code=409,
            detail="Conversation is processing",
        ),
    ):

        events = asyncio.run(
            collect_events(
                service,
                make_request(),
            )
        )

    assert events[-1]["event"] == "error"

    assert events[-1]["data"]["status_code"] == 409


def test_internal_error_not_disclosed():

    service = ConversationStreamService()

    with patch.object(
        service,
        "process_turn",
        side_effect=RuntimeError(
            "Internal secret credential"
        ),
    ):

        events = asyncio.run(
            collect_events(
                service,
                make_request(),
            )
        )

    assert events[-1]["event"] == "error"

    assert events[-1]["data"]["status_code"] == 500

    assert "Internal secret credential" not in (
        events[-1]["data"]["message"]
    )


def test_stream_capacity_limit():

    service = ConversationStreamService()

    service.MAX_ACTIVE_STREAMS = 0

    with patch.object(
        service,
        "process_turn",
    ) as process:

        events = asyncio.run(
            collect_events(
                service,
                make_request(),
            )
        )

    assert events[0]["event"] == "error"

    assert events[0]["data"]["status_code"] == 503

    process.assert_not_called()


# ==========================================
# DISCONNECTION AND CLEANUP
# ==========================================

def test_worker_removed_after_completion():

    service = ConversationStreamService()

    async def run():

        with patch.object(
            service,
            "process_turn",
            return_value={"status": "completed"},
        ):

            await collect_events(
                service,
                make_request(),
            )

            await asyncio.sleep(0)

        assert len(service.active_tasks) == 0

    asyncio.run(run())


def test_worker_survives_stream_cancellation():

    service = ConversationStreamService()

    def slow_process(*args):

        time.sleep(0.1)

        return {"status": "completed"}

    async def run():

        with patch.object(
            service,
            "process_turn",
            side_effect=slow_process,
        ):

            generator = service.stream(
                user_id=1,
                conversation_id=uuid4(),
                request=make_request(),
            )

            first_event = await anext(generator)

            assert parse_event(
                first_event
            )["event"] == "processing"

            worker = next(
                iter(service.active_tasks)
            )

            waiting = asyncio.create_task(
                anext(generator)
            )

            await asyncio.sleep(0.01)

            waiting.cancel()

            try:

                await waiting

            except asyncio.CancelledError:

                pass

            result = await asyncio.wait_for(
                asyncio.shield(worker),
                timeout=2,
            )

            assert result["status"] == "completed"

            assert not worker.cancelled()

            await generator.aclose()

    asyncio.run(run())


# ==========================================
# AUTHENTICATED WORKER
# ==========================================

def test_worker_rejects_missing_user():

    service = ConversationStreamService()

    db = MagicMock()

    db.get.return_value = None

    with patch(
        "backend.app.services.conversation_stream_service.SessionLocal"
    ) as session:

        session.return_value.__enter__.return_value = db

        with patch(
            "backend.app.services.conversation_stream_service.conversation_service.send_message"
        ) as send:

            try:

                service.process_turn(
                    1,
                    uuid4(),
                    make_request(),
                )

                assert False, "Expected HTTPException"

            except HTTPException as exc:

                assert exc.status_code == 401

            send.assert_not_called()


def test_worker_rejects_inactive_user():

    service = ConversationStreamService()

    db = MagicMock()

    db.get.return_value = SimpleNamespace(
        user_id=1,
        is_active=False,
    )

    with patch(
        "backend.app.services.conversation_stream_service.SessionLocal"
    ) as session:

        session.return_value.__enter__.return_value = db

        with patch(
            "backend.app.services.conversation_stream_service.conversation_service.send_message"
        ) as send:

            try:

                service.process_turn(
                    1,
                    uuid4(),
                    make_request(),
                )

                assert False, "Expected HTTPException"

            except HTTPException as exc:

                assert exc.status_code == 401

            send.assert_not_called()