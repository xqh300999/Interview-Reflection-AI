"""add retry answers

Revision ID: e4b8c1d5f2a6
Revises: d2a7e5b91c44
Create Date: 2026-12-23 12:40:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e4b8c1d5f2a6"
down_revision: str | Sequence[str] | None = "d2a7e5b91c44"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Store each retry and its user-confirmed comparison separately."""
    op.create_table(
        "retry_answers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("question_id", sa.Uuid(), nullable=False),
        sa.Column("attempt_no", sa.Integer(), nullable=False),
        sa.Column("audio_reference", sa.Text(), nullable=True),
        sa.Column("answer_text", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("comparison", sa.JSON(), nullable=True),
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
        sa.UniqueConstraint(
            "question_id",
            "attempt_no",
            name="uq_retry_question_attempt",
        ),
    )
    op.create_index(
        op.f("ix_retry_answers_question_id"),
        "retry_answers",
        ["question_id"],
        unique=False,
    )


def downgrade() -> None:
    """Drop retry records; the original question and answer remain intact."""
    op.drop_index(
        op.f("ix_retry_answers_question_id"),
        table_name="retry_answers",
    )
    op.drop_table("retry_answers")
