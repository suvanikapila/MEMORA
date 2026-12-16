"""Add persistent conversations and message history.

Revision ID: 0012
Revises: 0011
"""

from alembic import op

import sqlalchemy as sa

from sqlalchemy.dialects import postgresql


revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade():

    # ==========================================
    # CONVERSATIONS TABLE
    # ==========================================

    op.create_table(

        "conversations",

        sa.Column(
            "conversation_id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),

        sa.Column(
            "user_id",
            sa.BigInteger(),
            nullable=False,
        ),

        sa.Column(
            "title",
            sa.String(length=200),
            server_default="New conversation",
            nullable=False,
        ),

        sa.Column(
            "mode",
            sa.String(length=20),
            server_default="agent",
            nullable=False,
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),

        sa.PrimaryKeyConstraint(
            "conversation_id",
        ),

        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
            ondelete="CASCADE",
        ),

        sa.CheckConstraint(
            "mode IN ('agent', 'rag', 'semantic')",
            name="ck_conversation_mode",
        ),
    )


    # CONVERSATION LOOKUP INDEX

    op.create_index(

        "ix_conversations_user_updated",

        "conversations",

        ["user_id", "updated_at"],

        unique=False,
    )


    # ==========================================
    # CONVERSATION MESSAGES TABLE
    # ==========================================

    op.create_table(

        "conversation_messages",

        sa.Column(
            "message_id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),

        sa.Column(
            "conversation_id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),

        sa.Column(
            "sequence_number",
            sa.BigInteger(),
            nullable=False,
        ),

        sa.Column(
            "role",
            sa.String(length=20),
            nullable=False,
        ),

        sa.Column(
            "content",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "status",
            sa.String(length=20),
            server_default="completed",
            nullable=False,
        ),

        sa.Column(
            "result",
            postgresql.JSONB(),
            nullable=True,
        ),

        sa.Column(
            "error",
            sa.Text(),
            nullable=True,
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),

        sa.PrimaryKeyConstraint(
            "message_id",
        ),

        sa.ForeignKeyConstraint(
            ["conversation_id"],
            ["conversations.conversation_id"],
            ondelete="CASCADE",
        ),

        sa.CheckConstraint(
            "role IN ('user', 'assistant')",
            name="ck_conversation_message_role",
        ),

        sa.CheckConstraint(
            "status IN ('sending', 'completed', 'failed')",
            name="ck_conversation_message_status",
        ),

        sa.CheckConstraint(
            "sequence_number > 0",
            name="ck_conversation_message_sequence",
        ),

        sa.UniqueConstraint(
            "conversation_id",
            "sequence_number",
            name="uq_conversation_message_sequence",
        ),
    )


    # MESSAGE LOOKUP INDEX

    op.create_index(

        "ix_conversation_messages_created",

        "conversation_messages",

        ["conversation_id", "created_at"],

        unique=False,
    )


    # ==========================================
    # ROW-LEVEL SECURITY
    # ==========================================

    op.execute(
        """
        ALTER TABLE conversations
        ENABLE ROW LEVEL SECURITY
        """
    )

    op.execute(
        """
        ALTER TABLE conversation_messages
        ENABLE ROW LEVEL SECURITY
        """
    )


def downgrade():

    # REMOVE CHILD TABLE FIRST

    op.drop_index(
        "ix_conversation_messages_created",
        table_name="conversation_messages",
    )

    op.drop_table(
        "conversation_messages"
    )


    # REMOVE PARENT TABLE

    op.drop_index(
        "ix_conversations_user_updated",
        table_name="conversations",
    )

    op.drop_table(
        "conversations"
    )