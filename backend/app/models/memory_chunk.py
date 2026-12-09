
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    Text,
    DateTime,
    Identity,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column

from pgvector.sqlalchemy import Vector

from backend.app.database import Base


class MemoryChunk(Base):

    __tablename__ = "memory_chunks"

    __table_args__ = (

        UniqueConstraint(
            "note_id",
            "chunk_index",
            name="uq_memory_note_chunk",
        ),

        CheckConstraint(
            "chunk_index >= 0",
            name="ck_memory_chunk_index",
        ),

        CheckConstraint(
            "start_char >= 0 AND end_char > start_char",
            name="ck_memory_chunk_offsets",
        ),

        CheckConstraint(
            "char_length(trim(content)) > 0",
            name="ck_memory_content_not_empty",
        ),

        CheckConstraint(
            "char_length(content) = end_char - start_char",
            name="ck_memory_content_length",
        ),
    )

    chunk_id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )

    note_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "information.note_id",
            ondelete="CASCADE",
            name="fk_memory_information",
        ),
        nullable=False,
        index=True,
    )

    chunk_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    start_char: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    end_char: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    source_content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    embedding: Mapped[list[float]] = mapped_column(
        Vector(768),
        nullable=False,
    )

    embedding_model: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    embedding_version: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    chunking_version: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
