from uuid import uuid4

from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    Index,
    func,
)

from sqlalchemy.dialects.postgresql import (
    UUID,
    JSONB,
)

from backend.app.database import Base


class ConversationMessage(Base):

    __tablename__ = "conversation_messages"

    __table_args__ = (

        CheckConstraint(
            "role IN ('user', 'assistant')",
            name="ck_conversation_message_role",
        ),

        CheckConstraint(
            "status IN ('sending', 'completed', 'failed')",
            name="ck_conversation_message_status",
        ),

        CheckConstraint(
            "sequence_number > 0",
            name="ck_conversation_message_sequence",
        ),

        UniqueConstraint(
            "conversation_id",
            "sequence_number",
            name="uq_conversation_message_sequence",
        ),

        UniqueConstraint(
            "conversation_id",
            "request_id",
            name="uq_conversation_message_request",
        ),

        CheckConstraint(
            """
            (
                request_id IS NULL
                AND request_hash IS NULL
            )
            OR
            (
                role = 'user'
                AND request_id IS NOT NULL
                AND request_hash IS NOT NULL
                AND length(request_hash) = 64
            )
            """,
            name="ck_conversation_message_request",
        ),

        Index(
            "ix_conversation_messages_created",
            "conversation_id",
            "created_at",
        ),
    )

    message_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    conversation_id = Column(
        UUID(as_uuid=True),
        ForeignKey(
            "conversations.conversation_id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    sequence_number = Column(
        BigInteger,
        nullable=False,
    )

    role = Column(
        String(20),
        nullable=False,
    )

    content = Column(
        Text,
        nullable=False,
    )

    status = Column(
        String(20),
        nullable=False,
        default="completed",
        server_default="completed",
    )

    result = Column(
        JSONB,
        nullable=True,
    )

    error = Column(
        Text,
        nullable=True,
    )

    request_id = Column(
        UUID(as_uuid=True),
        nullable=True,
    )

    request_hash = Column(
        String(64),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )