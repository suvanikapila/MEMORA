
"""Add persistent agent actions.

Revision ID: 0007
Revises: 0006
"""

from alembic import op
import sqlalchemy as sa

from sqlalchemy.dialects import postgresql


revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade():

    op.create_table(

        "agent_actions",

        sa.Column(
            "action_id",
            postgresql.UUID(as_uuid=True),
            nullable=False
        ),

        sa.Column(
            "user_id",
            sa.BigInteger(),
            nullable=False
        ),

        sa.Column(
            "status",
            sa.String(length=20),
            nullable=False
        ),

        sa.Column(
            "action_plan",
            postgresql.JSONB(),
            nullable=False
        ),

        sa.Column(
            "result",
            postgresql.JSONB(),
            nullable=True
        ),

        sa.Column(
            "error",
            sa.Text(),
            nullable=True
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False
        ),

        sa.Column(
            "expires_at",
            sa.DateTime(timezone=True),
            nullable=False
        ),

        sa.Column(
            "approved_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),

        sa.Column(
            "executed_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False
        ),

        sa.PrimaryKeyConstraint("action_id"),

        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
            ondelete="CASCADE"
        ),

        sa.CheckConstraint(
            "status IN ('pending', 'executing', "
            "'completed', 'rejected', 'expired', 'failed')",
            name="ck_agent_action_status"
        )
    )

    op.create_index(
        "ix_agent_actions_user_status",
        "agent_actions",
        ["user_id", "status"]
    )

    op.execute(
        "ALTER TABLE agent_actions "
        "ENABLE ROW LEVEL SECURITY"
    )


def downgrade():

    op.drop_index(
        "ix_agent_actions_user_status",
        table_name="agent_actions"
    )

    op.drop_table("agent_actions")
