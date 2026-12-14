
"""Add persistent reminders.

Revision ID: 0008
Revises: 0007
"""

from alembic import op
import sqlalchemy as sa

from sqlalchemy.dialects import postgresql


revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade():

    op.create_table(

        "reminders",

        sa.Column(
            "reminder_id",
            postgresql.UUID(as_uuid=True),
            nullable=False
        ),

        sa.Column(
            "user_id",
            sa.BigInteger(),
            nullable=False
        ),

        sa.Column(
            "note_id",
            sa.BigInteger(),
            nullable=True
        ),

        sa.Column(
            "action_id",
            postgresql.UUID(as_uuid=True),
            nullable=True
        ),

        sa.Column(
            "title",
            sa.String(200),
            nullable=False
        ),

        sa.Column(
            "description",
            sa.Text(),
            nullable=True
        ),

        sa.Column(
            "source",
            sa.String(20),
            nullable=False
        ),

        sa.Column(
            "priority",
            sa.String(10),
            nullable=False
        ),

        sa.Column(
            "status",
            sa.String(20),
            nullable=False
        ),

        sa.Column(
            "remind_at",
            sa.DateTime(timezone=True),
            nullable=False
        ),

        sa.Column(
            "deadline_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),

        sa.Column(
            "timezone",
            sa.String(64),
            nullable=False
        ),

        sa.Column(
            "evidence",
            sa.Text(),
            nullable=True
        ),

        sa.Column(
            "deduplication_key",
            sa.String(64),
            nullable=False
        ),

        sa.Column(
            "attempt_count",
            sa.Integer(),
            nullable=False
        ),

        sa.Column(
            "last_error",
            sa.Text(),
            nullable=True
        ),

        sa.Column(
            "triggered_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),

        sa.Column(
            "delivered_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),

        sa.Column(
            "dismissed_at",
            sa.DateTime(timezone=True),
            nullable=True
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

        sa.PrimaryKeyConstraint("reminder_id"),

        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
            ondelete="CASCADE"
        ),

        sa.ForeignKeyConstraint(
            ["note_id"],
            ["information.note_id"],
            ondelete="SET NULL"
        ),

        sa.ForeignKeyConstraint(
            ["action_id"],
            ["agent_actions.action_id"],
            ondelete="SET NULL"
        ),

        sa.UniqueConstraint(
            "user_id",
            "deduplication_key",
            name="uq_reminder_user_deduplication"
        ),

        sa.CheckConstraint(
            "status IN ('pending', 'scheduled', "
            "'triggered', 'delivered', "
            "'dismissed', 'cancelled', 'failed')",
            name="ck_reminder_status"
        ),

        sa.CheckConstraint(
            "source IN ('manual', 'agent', 'extraction')",
            name="ck_reminder_source"
        ),

        sa.CheckConstraint(
            "priority IN ('low', 'medium', 'high')",
            name="ck_reminder_priority"
        ),

        sa.CheckConstraint(
            "attempt_count >= 0",
            name="ck_reminder_attempt_count"
        )
    )

    op.create_index(
        "ix_reminders_status_remind_at",
        "reminders",
        ["status", "remind_at"]
    )

    op.create_index(
        "ix_reminders_user_status",
        "reminders",
        ["user_id", "status"]
    )

    op.execute(
        "ALTER TABLE reminders "
        "ENABLE ROW LEVEL SECURITY"
    )


def downgrade():

    op.drop_index(
        "ix_reminders_user_status",
        table_name="reminders"
    )

    op.drop_index(
        "ix_reminders_status_remind_at",
        table_name="reminders"
    )

    op.drop_table("reminders")
