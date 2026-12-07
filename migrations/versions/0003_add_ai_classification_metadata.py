"""Add AI classification metadata."""

from alembic import op
import sqlalchemy as sa


revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():

    op.add_column(
        "information",
        sa.Column(
            "predicted_category",
            sa.String(20),
            nullable=True,
        ),
    )

    op.add_column(
        "information",
        sa.Column("confidence", sa.Float(), nullable=True),
    )

    op.add_column(
        "information",
        sa.Column(
            "confidence_margin",
            sa.Float(),
            nullable=True,
        ),
    )

    op.add_column(
        "information",
        sa.Column(
            "classification_status",
            sa.String(20),
            server_default="pending",
            nullable=False,
        ),
    )

    op.add_column(
        "information",
        sa.Column(
            "classification_reason",
            sa.String(100),
            nullable=True,
        ),
    )

    op.add_column(
        "information",
        sa.Column(
            "recognized_features",
            sa.Integer(),
            nullable=True,
        ),
    )

    op.add_column(
        "information",
        sa.Column(
            "model_version",
            sa.String(50),
            nullable=True,
        ),
    )

    op.add_column(
        "information",
        sa.Column(
            "classified_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )

    op.add_column(
        "information",
        sa.Column(
            "inference_latency_ms",
            sa.Float(),
            nullable=True,
        ),
    )

    op.add_column(
        "information",
        sa.Column(
            "user_category",
            sa.String(20),
            nullable=True,
        ),
    )

    constraints = {
        "ck_classification_status":
            "classification_status IN "
            "('pending', 'classified', 'abstained', 'failed')",

        "ck_predicted_category":
            "predicted_category IN "
            "('academic', 'career', 'finance', 'meeting', "
            "'personal', 'general', 'unknown')",

        "ck_user_category":
            "user_category IN "
            "('academic', 'career', 'finance', 'meeting', "
            "'personal', 'general')",

        "ck_classification_confidence":
            "confidence >= 0 AND confidence <= 1",

        "ck_confidence_margin":
            "confidence_margin >= 0 AND confidence_margin <= 1",

        "ck_recognized_features":
            "recognized_features >= 0",

        "ck_inference_latency":
            "inference_latency_ms >= 0",
    }

    for name, condition in constraints.items():
        op.create_check_constraint(
            name,
            "information",
            condition,
        )


def downgrade():

    raise RuntimeError(
        "Downgrade disabled to prevent loss of AI metadata."
    )