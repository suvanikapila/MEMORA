
"""Add persistent semantic memory.

Revision ID: 0004
Revises: 0003
"""

from alembic import op

import sqlalchemy as sa

from pgvector.sqlalchemy import Vector


revision = "0004"

down_revision = "0003"

branch_labels = None

depends_on = None


def upgrade():

    # Ensure the vector extension is available.

    op.execute(
        "CREATE EXTENSION IF NOT EXISTS vector "
        "WITH SCHEMA extensions"
    )

    op.execute(
        "SET LOCAL search_path TO public, extensions"
    )

    op.create_table(

        "memory_chunks",

        sa.Column(
            "chunk_id",
            sa.BigInteger(),
            sa.Identity(always=True),
            primary_key=True,
        ),

        sa.Column(
            "note_id",
            sa.BigInteger(),
            nullable=False,
        ),

        sa.Column(
            "chunk_index",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "content",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "start_char",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "end_char",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "content_hash",
            sa.String(64),
            nullable=False,
        ),

        sa.Column(
            "source_content_hash",
            sa.String(64),
            nullable=False,
        ),

        sa.Column(
            "embedding",
            Vector(768),
            nullable=False,
        ),

        sa.Column(
            "embedding_model",
            sa.String(100),
            nullable=False,
        ),

        sa.Column(
            "embedding_version",
            sa.String(20),
            nullable=False,
        ),

        sa.Column(
            "chunking_version",
            sa.String(20),
            nullable=False,
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),

        sa.ForeignKeyConstraint(
            ["note_id"],
            ["information.note_id"],
            ondelete="CASCADE",
            name="fk_memory_information",
        ),

        sa.UniqueConstraint(
            "note_id",
            "chunk_index",
            name="uq_memory_note_chunk",
        ),

        sa.CheckConstraint(
            "chunk_index >= 0",
            name="ck_memory_chunk_index",
        ),

        sa.CheckConstraint(
            "start_char >= 0 AND end_char > start_char",
            name="ck_memory_chunk_offsets",
        ),

        sa.CheckConstraint(
            "char_length(trim(content)) > 0",
            name="ck_memory_content_not_empty",
        ),

        sa.CheckConstraint(
            "char_length(content) = end_char - start_char",
            name="ck_memory_content_length",
        ),
    )

    op.create_index(
        "ix_memory_chunks_note_id",
        "memory_chunks",
        ["note_id"],
    )

    # Prevent direct public access through Supabase.

    op.execute(
        "ALTER TABLE public.memory_chunks "
        "ENABLE ROW LEVEL SECURITY"
    )


def downgrade():

    op.drop_index(
        "ix_memory_chunks_note_id",
        table_name="memory_chunks",
    )

    op.drop_table("memory_chunks")
