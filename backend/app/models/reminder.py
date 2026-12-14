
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
    Integer,
    UniqueConstraint,
    func
)

from sqlalchemy.dialects.postgresql import UUID

from backend.app.database import Base


class Reminder(Base):

    __tablename__ = "reminders"

    __table_args__ = (

        CheckConstraint(
            "status IN ('pending', 'scheduled', "
            "'triggered', 'delivered', "
            "'dismissed', 'cancelled', 'failed')",
            name="ck_reminder_status"
        ),

        CheckConstraint(
            "source IN ('manual', 'agent', 'extraction')",
            name="ck_reminder_source"
        ),

        CheckConstraint(
            "priority IN ('low', 'medium', 'high')",
            name="ck_reminder_priority"
        ),

        CheckConstraint(
            "attempt_count >= 0",
            name="ck_reminder_attempt_count"
        ),

        UniqueConstraint(
            "user_id",
            "deduplication_key",
            name="uq_reminder_user_deduplication"
        ),

        Index(
            "ix_reminders_status_remind_at",
            "status",
            "remind_at"
        ),

        Index(
            "ix_reminders_user_status",
            "user_id",
            "status"
        )
    )

    reminder_id = Column(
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

    note_id = Column(
        BigInteger,
        ForeignKey(
            "information.note_id",
            ondelete="SET NULL"
        ),
        nullable=True
    )

    action_id = Column(
        UUID(as_uuid=True),
        ForeignKey(
            "agent_actions.action_id",
            ondelete="SET NULL"
        ),
        nullable=True
    )

    title = Column(
        String(200),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    source = Column(
        String(20),
        nullable=False,
        default="manual"
    )

    priority = Column(
        String(10),
        nullable=False,
        default="medium"
    )

    status = Column(
        String(20),
        nullable=False,
        default="scheduled"
    )

    remind_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    deadline_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    timezone = Column(
        String(64),
        nullable=False,
        default="Asia/Kolkata"
    )

    evidence = Column(
        Text,
        nullable=True
    )

    deduplication_key = Column(
        String(64),
        nullable=False
    )

    attempt_count = Column(
        Integer,
        nullable=False,
        default=0
    )

    last_error = Column(
        Text,
        nullable=True
    )

    triggered_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    delivered_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    dismissed_at = Column(
        DateTime(timezone=True),
        nullable=True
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
