from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class InformationInput(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200,
        description="Title of the information"
    )

    content: str = Field(
        min_length=1,
        max_length=20000,
        description="Raw textual information"
    )

    source: Literal[
        "note", "email", "document", "calendar"
    ] = "note"

    @field_validator("title", "content", mode="before")
    @classmethod
    def normalize_text(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("source", mode="before")
    @classmethod
    def normalize_source(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value

class InformationData(BaseModel):

    title: str

    content: str

    source: Literal[
        "note", "email", "document", "calendar"
    ]

    created_at: datetime

    updated_at: datetime

class InformationResponse(BaseModel):
    note_id: int
    data: InformationData


class IngestionResponse(InformationResponse):
    message: str

class InformationListItem(InformationData):
    note_id: int


class InformationListResponse(BaseModel):
    count: int
    data: list[InformationListItem]

class InformationUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200
    )

    content: str | None = Field(
        default=None,
        min_length=1,
        max_length=20000
    )

    source: Literal[
        "note", "email", "document", "calendar"
    ] | None = None

    @field_validator("title", "content", "source", mode="before")
    @classmethod
    def normalize_update(cls, value):

        if value is None:
            raise ValueError("Field cannot be null")

        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("source", mode="before")
    @classmethod
    def normalize_update_source(cls, value):

        if isinstance(value, str):
            return value.lower()

        return value
