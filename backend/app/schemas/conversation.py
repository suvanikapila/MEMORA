from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


ConversationMode = Literal[
    "agent",
    "rag",
    "semantic",
]

MessageRole = Literal[
    "user",
    "assistant",
]

MessageStatus = Literal[
    "sending",
    "completed",
    "failed",
]

MemorySource = Literal[
    "note",
    "email",
    "document",
    "calendar",
    "task",
]


class ConversationCreate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    mode: ConversationMode = "agent"

    title: str = Field(
        default="New conversation",
        min_length=1,
        max_length=200,
    )


class ConversationUpdate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(
        min_length=1,
        max_length=200,
    )


class ConversationMessageRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    request_id: UUID | None = None

    message: str = Field(
        min_length=1,
        max_length=4000,
    )

    allow_external_processing: bool = False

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

    retrieval_mode: Literal[
        "hybrid",
        "semantic",
    ] = "hybrid"

    use_reranking: bool = True

    source: MemorySource | None = None


class ConversationMessageResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    message_id: UUID

    conversation_id: UUID

    sequence_number: int

    role: MessageRole

    content: str

    status: MessageStatus

    result: dict | None = None

    error: str | None = None

    created_at: datetime

    updated_at: datetime


class ConversationResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    conversation_id: UUID

    title: str

    mode: ConversationMode

    created_at: datetime

    updated_at: datetime


class ConversationDetailResponse(
    ConversationResponse
):

    messages: list[
        ConversationMessageResponse
    ] = Field(default_factory=list)


class ConversationListResponse(BaseModel):

    count: int

    total: int

    limit: int

    offset: int

    conversations: list[
        ConversationResponse
    ]


class ConversationTurnResponse(BaseModel):

    conversation: ConversationResponse

    user_message: ConversationMessageResponse

    assistant_message: ConversationMessageResponse