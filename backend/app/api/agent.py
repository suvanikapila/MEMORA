import logging
import time

from fastapi import APIRouter, Depends

from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user

from backend.app.schemas.agent import (
    AgentRequest,
    AgentResponse,
)

from backend.app.agents.graph import memora_graph
from backend.app.agents.context import normalize_history
from backend.app.agents.approval_service import approval_service

from backend.app.agents.action_security import (
    action_security,
    ActionSecurityError,
)


logger = logging.getLogger("memora.agent.api")


router = APIRouter(
    prefix="/agent",
    tags=["MEMORA Agent"],
)


def run_agent(
    request: AgentRequest,
    current_user: User,
    history: list[dict] | None = None,
):

    request_start = time.perf_counter()

    full_name = (
        getattr(current_user, "full_name", None)
        or ""
    ).strip()

    first_name = (
        full_name.split()[0]
        if full_name
        else None
    )

    normalized_history = normalize_history(history)

    initial_state = {
        "user_id": current_user.user_id,
        "user_name": first_name,
        "message": request.message,
        "history": normalized_history,
        "allow_external_processing": (
            request.allow_external_processing
        ),
        "requires_approval": False,
        "approved": False,
        "status": "started",
        "error": None,
    }

    graph_start = time.perf_counter()

    result = memora_graph.invoke(initial_state)

    graph_latency = (
        time.perf_counter() - graph_start
    ) * 1000

    logger.info(
        "Agent graph completed | "
        "intent=%s | tool=%s | status=%s | "
        "history_messages=%s | "
        "graph_latency_ms=%.2f",
        result.get("intent"),
        result.get("selected_tool"),
        result.get("status"),
        len(normalized_history),
        graph_latency,
    )

    action_id = None

    # ==========================================
    # INDEPENDENT ACTION AUTHORIZATION BOUNDARY
    # ==========================================

    if result.get("status") == "awaiting_approval":

        approval_start = time.perf_counter()

        try:

            validated_action = (
                action_security.validate_pending_result(
                    result=result,
                    allow_external_processing=(
                        request.allow_external_processing
                    ),
                )
            )

            pending_action = approval_service.create(
                user_id=current_user.user_id,
                action_plan=validated_action.model_dump(
                    mode="json"
                ),
            )

            action_id = pending_action["action_id"]

            result.update({
                "action_plan": validated_action.model_dump(
                    mode="json"
                ),
                "requires_approval": True,
                "approved": False,
                "response": (
                    "Action prepared for review. "
                    "No action has been executed."
                ),
            })

            logger.info(
                "Pending action created | "
                "approval_latency_ms=%.2f",
                (
                    time.perf_counter()
                    - approval_start
                ) * 1000,
            )

        except ActionSecurityError:

            logger.warning(
                "Pending action blocked | "
                "reason=security_validation_failed"
            )

            result.update({
                "status": "failed",
                "requires_approval": False,
                "approved": False,
                "action_plan": None,
                "response": (
                    "MEMORA could not safely prepare "
                    "this action. Please clarify your request."
                ),
                "error": "action_security_validation_failed",
            })

        except Exception as exc:

            logger.error(
                "Pending action creation failed | "
                "error=%s",
                type(exc).__name__,
            )

            result.update({
                "status": "failed",
                "requires_approval": False,
                "approved": False,
                "action_plan": None,
                "response": (
                    "MEMORA could not prepare "
                    "the action for approval."
                ),
                "error": "approval_creation_failed",
            })

    else:

        # Information responses cannot carry executable
        # action plans or authorization flags.

        result.update({
            "requires_approval": False,
            "approved": False,
            "action_plan": None,
        })

    total_latency = (
        time.perf_counter() - request_start
    ) * 1000

    logger.info(
        "Agent request completed | "
        "intent=%s | tool=%s | status=%s | "
        "total_latency_ms=%.2f",
        result.get("intent"),
        result.get("selected_tool"),
        result.get("status"),
        total_latency,
    )

    return {
        "status": result.get("status", "failed"),
        "message": request.message,
        "intent": result.get("intent"),
        "reasoning_summary": result.get(
            "reasoning_summary"
        ),
        "selected_tool": result.get("selected_tool"),
        "requires_approval": result.get(
            "requires_approval",
            False,
        ),
        "response": result.get(
            "response",
            "No response generated",
        ),
        "error": result.get("error"),
        "tool_result": result.get("tool_result"),
        "action_plan": result.get("action_plan"),
        "action_id": action_id,
    }


@router.post(
    "/chat",
    response_model=AgentResponse,
)
def agent_chat(
    request: AgentRequest,
    current_user: User = Depends(get_current_user),
):

    return run_agent(
        request=request,
        current_user=current_user,
        history=None,
    )