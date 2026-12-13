
from datetime import datetime, date
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class PlannedAction(BaseModel):

    model_config = ConfigDict(extra="forbid")

    tool: Literal[
        "google_calendar",
        "google_tasks",
        "reminder_service"
    ]

    operation: Literal[
        "create",
        "update",
        "delete",
        "complete"
    ]

    title: str | None = Field(default=None, max_length=200)

    description: str | None = Field(
        default=None,
        max_length=5000
    )

    start: datetime | None = None
    end: datetime | None = None

    due_date: date | None = None

    reminder_at: datetime | None = None

    external_id: str | None = None

    location: str | None = Field(
        default=None,
        max_length=500
    )

    timezone: str = "Asia/Kolkata"


class ActionPlanningResult(BaseModel):

    model_config = ConfigDict(extra="forbid")

    status: Literal[
        "planned",
        "needs_clarification",
        "unsupported"
    ]

    action: PlannedAction | None = None

    clarification: str | None = None

    summary: str = Field(min_length=1, max_length=1000)
