
from sqlalchemy import (
    BigInteger,
    String,
    Text,
    DateTime,
    Identity,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class Information(Base):

    __tablename__ = "information"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "content_hash",
            name="uq_user_content_hash"
        ),

        CheckConstraint(
            "char_length(trim(title)) > 0",
            name="ck_information_title_not_empty"
        ),

        CheckConstraint(
            "char_length(trim(content)) > 0",
            name="ck_information_content_not_empty"
        ),

        CheckConstraint(
            "source IN ('note', 'email', 'document', 'calendar')",
            name="ck_information_source"
        ),
    )

    note_id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE",
            name="fk_information_user"
        ),
        nullable=False,
        index=True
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
        nullable=False
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
