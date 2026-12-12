
from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    Text,
    Float,
    DateTime,
    Identity,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    JSON,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

from backend.app.database import Base


class Information(Base):

    __tablename__ = "information"

    __table_args__ = (

        UniqueConstraint(
            "user_id",
            "content_hash",
            name="uq_user_content_hash",
        ),

        UniqueConstraint(
            "user_id",
            "external_provider",
            "external_account",
            "source",
            "external_id",
            name="uq_information_external_identity",
        ),

        CheckConstraint(
            "char_length(trim(title)) > 0",
            name="ck_information_title_not_empty",
        ),

        CheckConstraint(
            "char_length(trim(content)) > 0",
            name="ck_information_content_not_empty",
        ),

        CheckConstraint(
            "source IN "
            "('note', 'email', 'document', 'calendar', 'task')",
            name="ck_information_source",
        ),

        CheckConstraint(
            "classification_status IN "
            "('pending', 'classified', 'abstained', 'failed')",
            name="ck_classification_status",
        ),

        CheckConstraint(
            "predicted_category IN "
            "('academic', 'career', 'finance', 'meeting', "
            "'personal', 'general', 'unknown')",
            name="ck_predicted_category",
        ),

        CheckConstraint(
            "user_category IN "
            "('academic', 'career', 'finance', 'meeting', "
            "'personal', 'general')",
            name="ck_user_category",
        ),

        CheckConstraint(
            "confidence >= 0 AND confidence <= 1",
            name="ck_classification_confidence",
        ),

        CheckConstraint(
            "confidence_margin >= 0 AND confidence_margin <= 1",
            name="ck_confidence_margin",
        ),

        CheckConstraint(
            "recognized_features >= 0",
            name="ck_recognized_features",
        ),

        CheckConstraint(
            "inference_latency_ms >= 0",
            name="ck_inference_latency",
        ),
    )

    # ==========================================
    # Core information fields
    # ==========================================

    note_id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE",
            name="fk_information_user",
        ),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    source: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # ==========================================
    # External integration metadata
    # ==========================================

    external_provider: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    external_account: Mapped[str | None] = mapped_column(
        String(254),
        nullable=True,
    )

    external_id: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    external_metadata: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    synced_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # ==========================================
    # AI-generated classification metadata
    # ==========================================

    predicted_category: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    confidence_margin: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    classification_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="pending",
        default="pending",
    )

    classification_reason: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    recognized_features: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    model_version: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    classified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    inference_latency_ms: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    # ==========================================
    # User-defined classification
    # ==========================================

    user_category: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    @property
    def effective_category(self):

        return (
            self.user_category
            or self.predicted_category
            or "unknown"
        )
