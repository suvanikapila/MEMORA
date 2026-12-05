
from alembic import op
import sqlalchemy as sa


revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():

    op.create_table(
        "users",

        sa.Column(
            "user_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True
        ),

        sa.Column(
            "email",
            sa.String(254),
            nullable=False
        ),

        sa.Column(
            "password_hash",
            sa.String(255),
            nullable=False
        ),

        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False
        ),

        sa.UniqueConstraint(
            "email",
            name="users_email_key"
        )
    )

    op.execute(
        "ALTER TABLE public.users ENABLE ROW LEVEL SECURITY"
    )

    op.add_column(
        "information",
        sa.Column(
            "user_id",
            sa.BigInteger(),
            nullable=False
        )
    )

    op.create_foreign_key(
        "fk_information_user",
        "information",
        "users",
        ["user_id"],
        ["user_id"],
        ondelete="CASCADE"
    )

    op.drop_constraint(
        "information_content_hash_key",
        "information",
        type_="unique"
    )

    op.create_unique_constraint(
        "uq_user_content_hash",
        "information",
        ["user_id", "content_hash"]
    )

    op.create_index(
        "ix_information_user_id",
        "information",
        ["user_id"]
    )


def downgrade():

    raise RuntimeError(
        "Automatic downgrade is disabled because "
        "it could compromise user ownership and data."
    )
