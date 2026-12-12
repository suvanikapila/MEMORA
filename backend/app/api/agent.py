from fastapi import APIRouter, Depends

from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user
from backend.app.schemas.agent import AgentRequest, AgentResponse
from backend.app.agents.graph import memora_graph


router = APIRouter(
    prefix="/agent",
    tags=["MEMORA Agent"],
)


@router.post(
    "/chat",
    response_model=AgentResponse,
)
def agent_chat(
    request: AgentRequest,
    current_user: User = Depends(get_current_user),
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
        "error": None,
    }

    result = memora_graph.invoke(initial_state)

    return {
        "status": result.get("status", "failed"),
        "message": request.message,
        "intent": result.get("intent"),
        "reasoning_summary": result.get(
            "reasoning_summary"
        ),
        "selected_tool": result.get("selected_tool"),
        "requires_approval": result.get(
            "requires_approval", False
        ),
        "response": result.get(
            "response", "No response generated"
        ),
        "error": result.get("error"),
    }