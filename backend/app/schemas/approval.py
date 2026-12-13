
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel


class PendingActionResponse(BaseModel):

    action_id: str

    status: Literal[
        "pending",
        "executing",
        "completed",
        "rejected",
        "expired",
        "failed"
    ]

    action_plan: dict[str, Any]

    created_at: datetime

    expires_at: datetime

    approved_at: datetime | None = None

    executed_at: datetime | None = None

    updated_at: datetime | None = None

    result: dict[str, Any] | None = None

    error: str | None = None


class ActionHistoryResponse(BaseModel):

    count: int

    actions: list[PendingActionResponse]
