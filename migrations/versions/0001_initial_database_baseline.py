
from alembic import op
import sqlalchemy as sa


revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():

    op.create_table(
        "information",

        sa.Column(
            "note_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True
        ),

        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("source", sa.String(20), nullable=False),

        sa.Column(
            "content_hash",
            sa.String(64),
            nullable=False,
            unique=True
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False
        ),

        sa.CheckConstraint(
            "source IN ('note', 'email', 'document', 'calendar')",
            name="check_valid_source"
        ),

        sa.CheckConstraint(
            "char_length(trim(title)) BETWEEN 1 AND 200",
            name="check_title_length"
        ),

        sa.CheckConstraint(
            "char_length(trim(content)) BETWEEN 1 AND 20000",
            name="check_content_length"
        )
    )

    op.execute(
        "ALTER TABLE public.information ENABLE ROW LEVEL SECURITY"
    )


def downgrade():

    op.drop_table("information")
