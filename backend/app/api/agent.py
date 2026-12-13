
import logging

from fastapi import APIRouter, Depends

from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user

from backend.app.schemas.agent import (
    AgentRequest,
    AgentResponse
)

from backend.app.agents.graph import memora_graph

from backend.app.agents.approval_service import (
    approval_service
)


logger = logging.getLogger("memora.agent.api")


router = APIRouter(
    prefix="/agent",
    tags=["MEMORA Agent"]
)


@router.post(
    "/chat",
    response_model=AgentResponse
)
def agent_chat(
    request: AgentRequest,
    current_user: User = Depends(get_current_user)
):

    initial_state = {
        "user_id": current_user.user_id,
        "message": request.message,
        "allow_external_processing": (
            request.allow_external_processing
        ),
        "requires_approval": False,
        "approved": False,
        "status": "started",
        "error": None
    }

    result = memora_graph.invoke(initial_state)

    action_id = None

    if result.get("status") == "awaiting_approval":

        try:

            action_plan = result.get("action_plan")

            if action_plan is None:
                raise ValueError("Missing action plan")

            pending_action = approval_service.create(
                user_id=current_user.user_id,
                action_plan=action_plan
            )

            action_id = pending_action["action_id"]

        except Exception as exc:

            logger.error(
                "Pending action creation failed | error=%s",
                type(exc).__name__
            )

            result.update({
                "status": "failed",
                "requires_approval": False,
                "action_plan": None,
                "response": (
                    "MEMORA could not prepare the action "
                    "for approval."
                ),
                "error": "approval_creation_failed"
            })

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
            False
        ),

        "response": result.get(
            "response",
            "No response generated"
        ),

        "error": result.get("error"),

        "tool_result": result.get("tool_result"),

        "action_plan": result.get("action_plan"),

        "action_id": action_id
    }
