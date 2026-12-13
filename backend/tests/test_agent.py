
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from backend.app.agents.graph import memora_graph

from backend.app.agents.intent_router import intent_router

from backend.app.agents.action_planner import action_planner

from backend.app.agents.tools import agent_tools

from backend.app.schemas.action_plan import (
    ActionPlanningResult
)

from backend.app.utils.gemini_retry import (
    generate_with_retry
)


def build_state(message, consent=True):

    return {
        "user_id": 1,
        "message": message,
        "allow_external_processing": consent,
        "requires_approval": False,
        "approved": False,
        "status": "started",
        "error": None
    }


# --------------------------------------------------
# 1. Privacy enforcement
# --------------------------------------------------

def test_agent_requires_consent():

    result = memora_graph.invoke(
        build_state(
            "Summarize my personal information",
            consent=False
        )
    )

    assert result["status"] == "consent_required"

    assert not result.get("requires_approval", False)


# --------------------------------------------------
# 2. Information tool routing
# --------------------------------------------------

@pytest.mark.parametrize(
    "intent,expected_tool",
    [
        ("general", "general_response"),
        ("recall", "rag_service"),
        ("extract", "llm_service")
    ]
)
def test_information_routing(
    monkeypatch,
    intent,
    expected_tool
):

    monkeypatch.setattr(
        intent_router,
        "classify",
        lambda state: {
            "intent": intent,
            "reasoning_summary": "Mock classification",
            "status": "classified",
            "error": None
        }
    )

    execute = Mock(
        return_value={
            "status": "completed",
            "response": "Mock tool response",
            "error": None
        }
    )

    monkeypatch.setattr(
        agent_tools,
        "execute",
        execute
    )

    result = memora_graph.invoke(
        build_state("Test instruction")
    )

    assert result["selected_tool"] == expected_tool

    assert result["status"] == "completed"

    assert result["requires_approval"] is False

    execute.assert_called_once()


# --------------------------------------------------
# 3. Action routing and approval
# --------------------------------------------------

@pytest.mark.parametrize(
    "intent,expected_tool",
    [
        ("calendar_action", "google_calendar"),
        ("task_action", "google_tasks"),
        ("reminder", "reminder_service")
    ]
)
def test_action_routing(
    monkeypatch,
    intent,
    expected_tool
):

    monkeypatch.setattr(
        intent_router,
        "classify",
        lambda state: {
            "intent": intent,
            "reasoning_summary": "Mock action intent",
            "status": "classified",
            "error": None
        }
    )

    planner = Mock(
        return_value={
            "status": "awaiting_approval",
            "requires_approval": True,
            "approved": False,
            "response": "Action prepared",
            "error": None
        }
    )

    monkeypatch.setattr(
        action_planner,
        "plan",
        planner
    )

    executor = Mock()

    monkeypatch.setattr(
        agent_tools,
        "execute",
        executor
    )

    result = memora_graph.invoke(
        build_state("Prepare an action")
    )

    assert result["selected_tool"] == expected_tool

    assert result["status"] == "awaiting_approval"

    assert result["requires_approval"] is True

    assert result["approved"] is False

    planner.assert_called_once()

    executor.assert_not_called()


# --------------------------------------------------
# 4. Action parameter validation
# --------------------------------------------------

def build_calendar_plan(start, end):

    return ActionPlanningResult.model_validate({
        "status": "planned",
        "summary": "Test calendar event",
        "action": {
            "tool": "google_calendar",
            "operation": "create",
            "title": "Test Event",
            "start": start.isoformat(),
            "end": end.isoformat(),
            "timezone": "Asia/Kolkata"
        }
    })


def calendar_state():

    return {
        **build_state("Schedule an event"),
        "intent": "calendar_action",
        "selected_tool": "google_calendar"
    }


def test_valid_calendar_plan():

    start = datetime.now(timezone.utc) + timedelta(days=1)

    end = start + timedelta(hours=1)

    plan = build_calendar_plan(start, end)

    result = action_planner.validate_plan(
        plan,
        calendar_state()
    )

    assert result.status == "planned"


def test_invalid_calendar_duration():

    start = datetime.now(timezone.utc) + timedelta(days=1)

    end = start - timedelta(hours=1)

    plan = build_calendar_plan(start, end)

    with pytest.raises(ValueError):

        action_planner.validate_plan(
            plan,
            calendar_state()
        )


def test_tool_mismatch():

    start = datetime.now(timezone.utc) + timedelta(days=1)

    end = start + timedelta(hours=1)

    plan = build_calendar_plan(start, end)

    state = calendar_state()

    state["selected_tool"] = "google_tasks"

    with pytest.raises(ValueError):

        action_planner.validate_plan(plan, state)


# --------------------------------------------------
# 5. Gemini retry and model failover
# --------------------------------------------------

class MockGeminiError(Exception):

    def __init__(self, code):

        super().__init__(f"Mock error {code}")

        self.code = code


def test_retry_recovers(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_FALLBACK_MODEL",
        ""
    )

    monkeypatch.setattr(
        "backend.app.utils.gemini_retry.time.sleep",
        lambda seconds: None
    )

    expected = SimpleNamespace(text="Success")

    client = Mock()

    client.models.generate_content.side_effect = [
        MockGeminiError(503),
        expected
    ]

    result = generate_with_retry(
        client=client,
        model="primary",
        contents="Test",
        config=None,
        max_attempts=3
    )

    assert result.text == "Success"

    assert client.models.generate_content.call_count == 2


def test_model_failover(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_FALLBACK_MODEL",
        "fallback"
    )

    monkeypatch.setattr(
        "backend.app.utils.gemini_retry.time.sleep",
        lambda seconds: None
    )

    client = Mock()

    client.models.generate_content.side_effect = [
        MockGeminiError(503),
        MockGeminiError(503),
        SimpleNamespace(text="Fallback success")
    ]

    result = generate_with_retry(
        client=client,
        model="primary",
        contents="Test",
        config=None,
        max_attempts=2
    )

    assert result.text == "Fallback success"

    calls = client.models.generate_content.call_args_list

    assert calls[0].kwargs["model"] == "primary"

    assert calls[1].kwargs["model"] == "primary"

    assert calls[2].kwargs["model"] == "fallback"


def test_non_retryable_error(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_FALLBACK_MODEL",
        "fallback"
    )

    client = Mock()

    client.models.generate_content.side_effect = (
        MockGeminiError(400)
    )

    with pytest.raises(MockGeminiError):

        generate_with_retry(
            client=client,
            model="primary",
            contents="Test",
            config=None
        )

    assert client.models.generate_content.call_count == 1


def test_all_models_fail(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_FALLBACK_MODEL",
        "fallback"
    )

    monkeypatch.setattr(
        "backend.app.utils.gemini_retry.time.sleep",
        lambda seconds: None
    )

    client = Mock()

    client.models.generate_content.side_effect = (
        MockGeminiError(503)
    )

    with pytest.raises(MockGeminiError):

        generate_with_retry(
            client=client,
            model="primary",
            contents="Test",
            config=None,
            max_attempts=2
        )

    assert client.models.generate_content.call_count == 4
