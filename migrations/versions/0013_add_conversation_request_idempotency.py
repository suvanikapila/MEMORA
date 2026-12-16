"""Add conversation request idempotency.

Revision ID: 0013
Revises: 0012
"""

from alembic import op

import sqlalchemy as sa

from sqlalchemy.dialects import postgresql


revision = "0013"

down_revision = "0012"

branch_labels = None

depends_on = None


def upgrade():

    op.add_column(
        "conversation_messages",
        sa.Column(
            "request_id",
            postgresql.UUID(as_uuid=True),
            nullable=True,
        ),
    )

    op.add_column(
        "conversation_messages",
        sa.Column(
            "request_hash",
            sa.String(length=64),
            nullable=True,
        ),
    )

    op.create_unique_constraint(
        "uq_conversation_message_request",
        "conversation_messages",
        [
            "conversation_id",
            "request_id",
        ],
    )

    op.create_check_constraint(
        "ck_conversation_message_request",
        "conversation_messages",
        """
        (
            request_id IS NULL
            AND request_hash IS NULL
        )
        OR
        (
            role = 'user'
            AND request_id IS NOT NULL
            AND request_hash IS NOT NULL
            AND length(request_hash) = 64
        )
        """,
    )


def downgrade():

    op.drop_constraint(
        "ck_conversation_message_request",
        "conversation_messages",
        type_="check",
    )

    op.drop_constraint(
        "uq_conversation_message_request",
        "conversation_messages",
        type_="unique",
    )

    op.drop_column(
        "conversation_messages",
        "request_hash",
    )

    op.drop_column(
        "conversation_messages",
        "request_id",
    )