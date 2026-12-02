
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
