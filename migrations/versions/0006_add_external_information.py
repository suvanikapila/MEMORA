
"""Add external information synchronization metadata.

Revision ID: 0006
Revises: 0005
"""

from alembic import op
import sqlalchemy as sa


revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade():

    columns = [
        sa.Column(
            "external_provider",
            sa.String(30),
            nullable=True,
        ),
        sa.Column(
            "external_account",
            sa.String(254),
            nullable=True,
        ),
        sa.Column(
            "external_id",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "external_metadata",
            sa.JSON(),
            nullable=True,
        ),
        sa.Column(
            "synced_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    ]

    for column in columns:
        op.add_column("information", column)

    op.create_unique_constraint(
        "uq_information_external_identity",
        "information",
        [
            "user_id",
            "external_provider",
            "external_account",
            "source",
            "external_id",
        ],
    )

    # Remove the actual existing database constraint.
    op.drop_constraint(
        "check_valid_source",
        "information",
        type_="check",
    )

    # Create the updated constraint matching our model.
    op.create_check_constraint(
        "ck_information_source",
        "information",
        "source IN "
        "('note', 'email', 'document', 'calendar', 'task')",
    )


def downgrade():

    connection = op.get_bind()

    count = connection.execute(
        sa.text(
            "SELECT COUNT(*) FROM information "
            "WHERE source = 'task' "
            "OR external_provider IS NOT NULL"
        )
    ).scalar_one()

    if count:
        raise RuntimeError(
            "Export or remove imported records before downgrade"
        )

    op.drop_constraint(
        "ck_information_source",
        "information",
        type_="check",
    )

    # Restore the original database constraint.
    op.create_check_constraint(
        "check_valid_source",
        "information",
        "source IN "
        "('note', 'email', 'document', 'calendar')",
    )

    op.drop_constraint(
        "uq_information_external_identity",
        "information",
        type_="unique",
    )

    for column in [
        "synced_at",
        "external_metadata",
        "external_id",
        "external_account",
        "external_provider",
    ]:
        op.drop_column("information", column)
