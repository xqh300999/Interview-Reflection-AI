"""add reflections

Revision ID: b97021ef319e
Revises: 1d6e97460f73
Create Date: 2026-12-23 20:29:40.480538

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b97021ef319e"
down_revision: str | Sequence[str] | None = "1d6e97460f73"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Store one editable text reflection per question."""
    op.create_table(
        "reflections",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("question_id", sa.Uuid(), nullable=False),
        sa.Column("audio_reference", sa.Text(), nullable=True),
        sa.Column("transcript", sa.Text(), nullable=False),
        sa.Column("self_rating", sa.Integer(), nullable=True),
        sa.Column("key_reason", sa.Text(), nullable=True),
        sa.Column("next_action", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["question_id"],
            ["questions.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("question_id"),
    )
    op.create_index(
        op.f("ix_reflections_question_id"),
        "reflections",
        ["question_id"],
        unique=True,
    )


def downgrade() -> None:
    """Drop reflections; original questions and answers remain intact."""
    op.drop_index(
        op.f("ix_reflections_question_id"),
        table_name="reflections",
    )
    op.drop_table("reflections")
