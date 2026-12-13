
from uuid import uuid4

from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Index,
    func
)

from sqlalchemy.dialects.postgresql import UUID, JSONB

from backend.app.database import Base


class AgentAction(Base):

    __tablename__ = "agent_actions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'executing', "
            "'completed', 'rejected', 'expired', 'failed')",
            name="ck_agent_action_status"
        ),

        Index(
            "ix_agent_actions_user_status",
            "user_id",
            "status"
        ),
    )

    action_id = Column(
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

    status = Column(
        String(20),
        nullable=False,
        default="pending"
    )

    action_plan = Column(
        JSONB,
        nullable=False
    )

    result = Column(
        JSONB,
        nullable=True
    )

    error = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    approved_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    executed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )
