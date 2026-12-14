
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Text,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class IndexingState(Base):

    __tablename__ = "indexing_states"

    note_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "information.note_id",
            ondelete="CASCADE"
        ),
        primary_key=True
    )

    version_key: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending"
    )

    attempt_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    last_error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    next_retry_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    indexed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
