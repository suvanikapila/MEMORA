
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator
)


ReminderStatus = Literal[
    "pending",
    "scheduled",
    "triggered",
    "delivered",
    "dismissed",
    "cancelled",
    "failed"
]

ReminderPriority = Literal[
    "low",
    "medium",
    "high"
]

ReminderSource = Literal[
    "manual",
    "agent",
    "extraction"
]


class ReminderCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        min_length=1,
        max_length=200
    )

    description: str | None = Field(
        default=None,
        max_length=5000
    )

    remind_at: datetime

    deadline_at: datetime | None = None

    priority: ReminderPriority = "medium"

    timezone: str = Field(
        default="Asia/Kolkata",
        max_length=64
    )

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):

        value = value.strip()

        if not value:

            raise ValueError(
                "Title cannot be empty"
            )

        return value

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value):

        try:

            ZoneInfo(value)

        except ZoneInfoNotFoundError:

            raise ValueError("Invalid timezone")

        return value

    @field_validator("remind_at", "deadline_at")
    @classmethod
    def validate_datetime(cls, value):

        if value is None:

            return value

        if (
            value.tzinfo is None
            or value.utcoffset() is None
        ):

            raise ValueError(
                "Datetime must include timezone offset"
            )

        return value

    @model_validator(mode="after")
    def validate_schedule(self):

        if self.remind_at <= datetime.now(timezone.utc):

            raise ValueError(
                "Reminder must be scheduled in the future"
            )

        if (
            self.deadline_at is not None
            and self.remind_at > self.deadline_at
        ):

            raise ValueError(
                "Reminder cannot occur after its deadline"
            )

        return self


class ReminderResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    reminder_id: UUID

    note_id: int | None = None

    action_id: UUID | None = None

    title: str

    description: str | None = None

    source: ReminderSource

    priority: ReminderPriority

    status: ReminderStatus

    remind_at: datetime

    deadline_at: datetime | None = None

    timezone: str

    evidence: str | None = None

    attempt_count: int

    last_error: str | None = None

    triggered_at: datetime | None = None

    delivered_at: datetime | None = None

    dismissed_at: datetime | None = None

    created_at: datetime

    updated_at: datetime


class ReminderListResponse(BaseModel):

    count: int

    reminders: list[ReminderResponse]
