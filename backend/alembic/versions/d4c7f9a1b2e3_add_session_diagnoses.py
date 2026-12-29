"""add session diagnoses

Revision ID: d4c7f9a1b2e3
Revises: ccffdc0fbe4e
Create Date: 2026-12-25 23:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d4c7f9a1b2e3"
down_revision: str | Sequence[str] | None = "ccffdc0fbe4e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Store the latest user-triggered AI diagnosis of one session."""
    op.create_table(
        "session_diagnoses",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("strengths", sa.JSON(), nullable=False),
        sa.Column("priority_gaps", sa.JSON(), nullable=False),
        sa.Column("next_actions", sa.JSON(), nullable=False),
        sa.Column("question_findings", sa.JSON(), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=False),
        sa.Column("input_tokens", sa.Integer(), server_default="0", nullable=False),
        sa.Column("output_tokens", sa.Integer(), server_default="0", nullable=False),
        sa.Column("estimated_cost", sa.Numeric(12, 6), server_default="0", nullable=False),
        sa.Column("latency_ms", sa.Integer(), server_default="0", nullable=False),
        sa.Column("review_tasks_created", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "analyzed_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["session_id"],
            ["defense_sessions.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("session_id"),
    )
    op.create_index(
        op.f("ix_session_diagnoses_session_id"),
        "session_diagnoses",
        ["session_id"],
        unique=True,
    )


def downgrade() -> None:
    """Drop stored diagnoses; session cards and review tasks remain intact."""
    op.drop_index(
        op.f("ix_session_diagnoses_session_id"),
        table_name="session_diagnoses",
    )
    op.drop_table("session_diagnoses")
