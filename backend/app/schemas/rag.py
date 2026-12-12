
from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):

    role: Literal["user", "assistant"]

    content: str = Field(
        min_length=1,
        max_length=2000,
    )


class RAGRequest(BaseModel):

    question: str = Field(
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

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=6,
    )

    retrieval_mode: Literal[
        "semantic",
        "hybrid",
    ] = "hybrid"

    use_reranking: bool = True

    source: Literal[
        "note",
        "email",
        "document",
        "calendar",
        "task",
    ] | None = None

    allow_external_processing: bool = False


class AnswerClaim(BaseModel):

    text: str

    source_ids: list[int]


class GeneratedAnswer(BaseModel):

    answerable: bool

    claims: list[AnswerClaim]


class RAGSource(BaseModel):

    source_id: int

    note_id: int

    chunk_id: int

    title: str

    content: str

    source: str

    similarity: float | None = None


class RAGResponse(BaseModel):

    status: Literal[
        "answered",
        "insufficient_context",
        "failed",
    ]

    question: str

    answer: str

    sources: list[RAGSource] = Field(
        default_factory=list
    )

    model: str | None = None

    retrieved_count: int = 0

    context_characters: int = 0

    retrieval_latency_ms: float | None = None

    generation_latency_ms: float | None = None

    total_latency_ms: float | None = None

    input_tokens: int | None = None

    output_tokens: int | None = None

    error: str | None = None

    rewritten_question: str | None = None

    retrieval_mode: str = "semantic"

    reranking_applied: bool = False
