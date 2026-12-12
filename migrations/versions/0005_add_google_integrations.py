
"""Add Google OAuth integration tables.

Revision ID: 0005
Revises: 0004
"""

from alembic import op
import sqlalchemy as sa


revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade():

    op.create_table(
        "connected_accounts",

        sa.Column(
            "account_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True,
        ),

        sa.Column(
            "user_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "users.user_id",
                ondelete="CASCADE",
            ),
            nullable=False,
        ),

        sa.Column(
            "provider",
            sa.String(30),
            nullable=False,
        ),

        sa.Column(
            "provider_email",
            sa.String(254),
            nullable=False,
        ),

        sa.Column(
            "encrypted_access_token",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "encrypted_refresh_token",
            sa.Text(),
            nullable=True,
        ),

        sa.Column(
            "token_expires_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),

        sa.Column(
            "granted_scopes",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "connection_status",
            sa.String(30),
            nullable=False,
        ),

        sa.Column(
            "last_synced_at",
            sa.DateTime(timezone=True),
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

        sa.UniqueConstraint(
            "user_id",
            "provider",
            name="uq_user_provider",
        ),
    )

    op.create_index(
        "ix_connected_accounts_user_id",
        "connected_accounts",
        ["user_id"],
    )

    op.create_table(
        "oauth_states",

        sa.Column(
            "state_hash",
            sa.String(64),
            primary_key=True,
        ),

        sa.Column(
            "user_id",
            sa.BigInteger(),
            sa.ForeignKey(
                "users.user_id",
                ondelete="CASCADE",
            ),
            nullable=False,
        ),

        sa.Column(
            "encrypted_code_verifier",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "expires_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    op.create_index(
        "ix_oauth_states_user_id",
        "oauth_states",
        ["user_id"],
    )

    op.create_index(
        "ix_oauth_states_expires_at",
        "oauth_states",
        ["expires_at"],
    )

    op.execute(
        "ALTER TABLE connected_accounts "
        "ENABLE ROW LEVEL SECURITY"
    )

    op.execute(
        "ALTER TABLE oauth_states "
        "ENABLE ROW LEVEL SECURITY"
    )


def downgrade():

    op.drop_table("oauth_states")
    op.drop_table("connected_accounts")
