
from datetime import datetime, date
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator,
)


class CalendarEventCreate(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200,
    )

    description: str = Field(
        default="",
        max_length=5000,
    )

    location: str = Field(
        default="",
        max_length=500,
    )

    start: datetime

    end: datetime

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):

        value = value.strip()

        if not value:
            raise ValueError("Title cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_event_times(self):

        if (
            self.start.utcoffset() is None
            or self.end.utcoffset() is None
        ):

            raise ValueError(
                "Start and end must include timezone offsets"
            )

        if self.end <= self.start:

            raise ValueError(
                "End time must be after start time"
            )

        return self


class CalendarEventUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
    )

    location: str | None = Field(
        default=None,
        max_length=500,
    )

    start: datetime | None = None

    end: datetime | None = None

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:

            raise ValueError(
                "Provide at least one field to update"
            )

        for field in self.model_fields_set:

            if getattr(self, field) is None:

                raise ValueError(
                    f"{field} cannot be null"
                )

        if self.title is not None:

            self.title = self.title.strip()

            if not self.title:

                raise ValueError(
                    "Title cannot be empty"
                )

        for value in [self.start, self.end]:

            if (
                value is not None
                and value.utcoffset() is None
            ):

                raise ValueError(
                    "Datetime must include timezone offset"
                )

        if (self.start is None) != (self.end is None):

            raise ValueError(
                "Provide both start and end when rescheduling"
            )

        if (
            self.start is not None
            and self.end is not None
            and self.end <= self.start
        ):

            raise ValueError(
                "End time must be after start time"
            )

        return self


class GoogleTaskCreate(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200,
    )

    notes: str = Field(
        default="",
        max_length=5000,
    )

    due_date: date | None = None

    task_list_id: str = Field(
        default="@default",
        min_length=1,
        max_length=1024,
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


class GoogleTaskUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )

    notes: str | None = Field(
        default=None,
        max_length=5000,
    )

    due_date: date | None = None

    status: Literal[
        "needsAction",
        "completed",
    ] | None = None

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:

            raise ValueError(
                "Provide at least one field to update"
            )

        for field in self.model_fields_set:

            if (
                field != "due_date"
                and getattr(self, field) is None
            ):

                raise ValueError(
                    f"{field} cannot be null"
                )

        if self.title is not None:

            self.title = self.title.strip()

            if not self.title:

                raise ValueError(
                    "Title cannot be empty"
                )

        return self


class GoogleActionResponse(BaseModel):

    status: Literal[
        "success",
        "failed",
    ]

    provider: Literal["google"] = "google"

    resource: Literal[
        "calendar",
        "task",
    ]

    action: Literal[
        "create",
        "update",
        "delete",
        "complete",
    ]

    external_id: str | None = None

    data: dict | None = None

    message: str
