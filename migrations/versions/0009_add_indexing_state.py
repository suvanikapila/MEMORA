
from alembic import op

import sqlalchemy as sa


revision = "0009"

down_revision = "0008"

branch_labels = None

depends_on = None


def upgrade():

    op.create_table(

        "indexing_states",

        sa.Column(
            "note_id",
            sa.BigInteger(),
            nullable=False
        ),

        sa.Column(
            "version_key",
            sa.String(length=64),
            nullable=False
        ),

        sa.Column(
            "status",
            sa.String(length=20),
            nullable=False,
            server_default="pending"
        ),

        sa.Column(
            "attempt_count",
            sa.Integer(),
            nullable=False,
            server_default="0"
        ),

        sa.Column(
            "last_error",
            sa.Text(),
            nullable=True
        ),

        sa.Column(
            "next_retry_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),

        sa.Column(
            "indexed_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now()
        ),

        sa.ForeignKeyConstraint(
            ["note_id"],
            ["information.note_id"],
            ondelete="CASCADE"
        ),

        sa.PrimaryKeyConstraint("note_id")
    )

    op.execute(
        "ALTER TABLE indexing_states "
        "ENABLE ROW LEVEL SECURITY"
    )


def downgrade():

    op.drop_table("indexing_states")
