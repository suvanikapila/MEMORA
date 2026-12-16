from uuid import uuid4

from sqlalchemy import (
    Column,
    BigInteger,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Index,
    func,
)

from sqlalchemy.dialects.postgresql import UUID

from backend.app.database import Base


class Conversation(Base):

    __tablename__ = "conversations"

    __table_args__ = (

        CheckConstraint(
            "mode IN ('agent', 'rag', 'semantic')",
            name="ck_conversation_mode"
        ),

        Index(
            "ix_conversations_user_updated",
            "user_id",
            "updated_at"
        ),
    )

    conversation_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    user_id = Column(
        BigInteger,
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    title = Column(
        String(200),
        nullable=False,
        default="New conversation",
        server_default="New conversation"
    )

    mode = Column(
        String(20),
        nullable=False,
        default="agent",
        server_default="agent"
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )