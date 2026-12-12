
from typing import TypedDict, Literal, NotRequired


AgentIntent = Literal[
    "recall",
    "extract",
    "calendar_action",
    "task_action",
    "reminder",
    "general",
    "clarification",
    "unsupported",
]


class AgentState(TypedDict):

    # Input
    user_id: int
    message: str
    allow_external_processing: bool

    # Understanding
    intent: NotRequired[AgentIntent]
    reasoning_summary: NotRequired[str]

    # Execution planning
    selected_tool: NotRequired[str | None]
    requires_approval: NotRequired[bool]
    approved: NotRequired[bool]

    # Results
    response: NotRequired[str]
    status: NotRequired[str]
    error: NotRequired[str | None]
