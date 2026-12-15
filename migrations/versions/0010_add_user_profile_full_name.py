
"""Add user profile full name."""

from alembic import op
import sqlalchemy as sa


revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade() -> None:

    op.add_column(
        "users",
        sa.Column(
            "full_name",
            sa.String(length=100),
            nullable=True
        )
    )


def downgrade() -> None:

    op.drop_column(
        "users",
        "full_name"
    )
