"""add model usage records

Revision ID: a7c4e2f8b6d1
Revises: f5a1c3e7d9b2
Create Date: 2026-12-23 13:05:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a7c4e2f8b6d1"
down_revision: str | Sequence[str] | None = "f5a1c3e7d9b2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Record model call metadata, token estimates and latency per session."""
    op.create_table(
        "model_usages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("task_type", sa.String(length=50), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=False),
        sa.Column("input_tokens", sa.Integer(), server_default="0", nullable=False),
        sa.Column("output_tokens", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "estimated_cost",
            sa.Numeric(precision=12, scale=6),
            server_default="0",
            nullable=False,
        ),
        sa.Column("latency_ms", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "status",
            sa.String(length=30),
            server_default="success",
            nullable=False,
        ),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["session_id"],
            ["defense_sessions.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_model_usages_session_id"),
        "model_usages",
        ["session_id"],
        unique=False,
    )
    op.create_index(
        "ix_model_usages_session_created_at",
        "model_usages",
        ["session_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_model_usages_task_type_status",
        "model_usages",
        ["task_type", "status"],
        unique=False,
    )


def downgrade() -> None:
    """Drop call records; sessions and extracted question cards remain intact."""
    op.drop_index("ix_model_usages_task_type_status", table_name="model_usages")
    op.drop_index("ix_model_usages_session_created_at", table_name="model_usages")
    op.drop_index(op.f("ix_model_usages_session_id"), table_name="model_usages")
    op.drop_table("model_usages")
