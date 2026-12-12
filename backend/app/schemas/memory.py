
from typing import Literal

from pydantic import BaseModel, Field


class MemoryIndexRequest(BaseModel):

    allow_external_processing: bool = False

    force: bool = False


class SemanticSearchRequest(BaseModel):

    query: str = Field(
        min_length=1,
        max_length=1000,
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
    )

    min_similarity: float = Field(
        default=0.65,
        ge=0,
        le=1,
    )

    source: Literal[
        "note",
        "email",
        "document",
        "calendar",
        "task",
    ] | None = None

    allow_external_processing: bool = False


class RetrievedMemory(BaseModel):

    rank: int

    chunk_id: int

    note_id: int

    chunk_index: int

    title: str

    content: str

    source: str

    similarity: float

    start_char: int

    end_char: int

    created_at: str


class SemanticSearchResponse(BaseModel):

    status: Literal[
        "success",
        "no_results",
        "failed",
    ]

    query: str

    results: list[RetrievedMemory]

    count: int

    embedding_latency_ms: float | None = None

    database_latency_ms: float | None = None

    total_latency_ms: float | None = None

    error: str | None = None
