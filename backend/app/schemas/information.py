
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from backend.app.utils.classification import (
    Category,
    UserCategory,
    ClassificationStatus,
)


Source = Literal[
    "note",
    "email",
    "document",
    "calendar",
    "task",
]


class InformationInput(BaseModel):

    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=20000)
    source: Source = "note"

    @field_validator("title", "content", mode="before")
    @classmethod
    def clean_text(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("source", mode="before")
    @classmethod
    def clean_source(cls, value):

        if isinstance(value, str):
            return value.strip().lower()

        return value


class ClassificationData(BaseModel):

    predicted_category: Category | None = None

    confidence: float | None = Field(
        default=None, ge=0, le=1
    )

    confidence_margin: float | None = Field(
        default=None, ge=0, le=1
    )

    classification_status: ClassificationStatus = "pending"

    classification_reason: str | None = None

    recognized_features: int | None = Field(
        default=None, ge=0
    )

    model_version: str | None = None

    classified_at: datetime | None = None

    inference_latency_ms: float | None = Field(
        default=None, ge=0
    )

    user_category: UserCategory | None = None

    effective_category: Category = "unknown"


class InformationData(BaseModel):

    title: str
    content: str
    source: Source

    created_at: datetime
    updated_at: datetime

    # External integration metadata

    external_provider: str | None = None
    external_account: str | None = None
    external_id: str | None = None
    external_metadata: dict | None = None
    synced_at: datetime | None = None

    # ML classification metadata

    classification: ClassificationData = Field(
        default_factory=ClassificationData
    )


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
        max_length=200,
    )

    content: str | None = Field(
        default=None,
        min_length=1,
        max_length=20000,
    )

    source: Source | None = None

    @field_validator(
        "title", "content", "source",
        mode="before",
    )
    @classmethod
    def reject_null(cls, value):

        if value is None:
            raise ValueError(
                "Explicit null values are not allowed"
            )

        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("source", mode="before")
    @classmethod
    def normalize_source(cls, value):

        if isinstance(value, str):
            return value.strip().lower()

        return value


class CategoryCorrection(BaseModel):

    category: UserCategory | None
