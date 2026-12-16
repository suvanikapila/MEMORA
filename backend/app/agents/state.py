from typing import Literal, Any

from typing_extensions import (
    TypedDict,
    NotRequired,
)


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

    # Required input

    user_id: int

    message: str

    allow_external_processing: bool


    # Conversation context

    history: NotRequired[
        list[dict[str, str]]
    ]


    # Authenticated personalization

    user_name: NotRequired[str | None]


    # Intent classification

    intent: NotRequired[AgentIntent]

    reasoning_summary: NotRequired[str]


    # Tool execution

    selected_tool: NotRequired[str | None]

    tool_result: NotRequired[
        dict[str, Any] | None
    ]


    # Human approval

    requires_approval: NotRequired[bool]

    approved: NotRequired[bool]


    # Final output

    response: NotRequired[str]

    status: NotRequired[str]

    error: NotRequired[str | None]

    action_plan: NotRequired[
        dict[str, Any] | None
    ]