
from typing import Literal

from pydantic import BaseModel, ConfigDict

from backend.app.schemas.reminder import (
    ReminderResponse
)


class AutomationExtractionRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    allow_external_processing: bool = False


class AutomationExtractionResponse(BaseModel):

    status: Literal[
        "completed",
        "consent_required",
        "extraction_failed",
        "source_changed",
        "failed"
    ]

    note_id: int

    count: int

    reminders: list[ReminderResponse]

    skipped: int = 0
