"""Add Gmail incremental sync checkpoint.

Revision ID: 0011
Revises: 0010
"""

from alembic import op
import sqlalchemy as sa


revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade():

    op.add_column(
        "connected_accounts",
        sa.Column(
            "gmail_history_id",
            sa.String(length=64),
            nullable=True,
        ),
    )

    op.add_column(
        "connected_accounts",
        sa.Column(
            "gmail_last_synced_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )


def downgrade():

    op.drop_column(
        "connected_accounts",
        "gmail_last_synced_at",
    )

    op.drop_column(
        "connected_accounts",
        "gmail_history_id",
    )