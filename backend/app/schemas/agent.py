
from typing import Any

from pydantic import BaseModel, Field, ConfigDict

from backend.app.agents.state import AgentIntent


class AgentRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=4000
    )

    allow_external_processing: bool = False


class IntentClassification(BaseModel):

    model_config = ConfigDict(extra="forbid")

    intent: AgentIntent

    reasoning_summary: str = Field(
        min_length=1,
        max_length=500
    )


class AgentResponse(BaseModel):

    status: str

    message: str

    intent: AgentIntent | None = None

    reasoning_summary: str | None = None

    selected_tool: str | None = None

    requires_approval: bool = False

    response: str

    error: str | None = None

    tool_result: dict[str, Any] | None = None

    action_plan: dict[str, Any] | None = None

    action_id: str | None = None
