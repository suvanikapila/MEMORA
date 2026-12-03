
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    String,
    Text,
    DateTime,
    Identity,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class Information(Base):

    __tablename__ = "information"

    note_id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    source: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    content_hash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "source IN ('note', 'email', 'document', 'calendar')",
            name="check_valid_source"
        ),
        CheckConstraint(
            "char_length(trim(title)) BETWEEN 1 AND 200",
            name="check_title_length"
        ),
        CheckConstraint(
            "char_length(trim(content)) BETWEEN 1 AND 20000",
            name="check_content_length"
        ),
    )
