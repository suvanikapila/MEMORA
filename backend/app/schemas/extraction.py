from datetime import date, time
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


Category = Literal[
    "academic",
    "career",
    "finance",
    "meeting",
    "personal",
    "general",
    "unknown"
]


class ExtractionModel(BaseModel):

    model_config = ConfigDict(extra="forbid")


class ExtractedTask(ExtractionModel):

    title: str = Field(min_length=1)

    deadline: date | None

    deadline_text: str | None

    evidence: str = Field(min_length=1)


class ExtractedEvent(ExtractionModel):

    title: str = Field(min_length=1)

    event_date: date | None

    event_time: time | None

    timezone: str | None

    location: str | None

    evidence: str = Field(min_length=1)


class ExtractedEntity(ExtractionModel):

    name: str = Field(min_length=1)

    entity_type: Literal[
        "person",
        "organization",
        "location",
        "date",
        "money",
        "other"
    ]

    evidence: str = Field(min_length=1)


class InformationExtraction(ExtractionModel):

    summary: str = Field(min_length=1)

    category: Category

    tasks: list[ExtractedTask]

    events: list[ExtractedEvent]

    entities: list[ExtractedEntity]

    uncertainties: list[str]