"""add review tasks

Revision ID: d2a7e5b91c44
Revises: c9f4b7a2d6e1
Create Date: 2026-12-23 12:28:00.000000

"""

from collections.abc import Sequence
from uuid import uuid4

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d2a7e5b91c44"
down_revision: str | Sequence[str] | None = "c9f4b7a2d6e1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create one review task per existing question without losing evidence."""
    op.create_table(
        "review_tasks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("question_id", sa.Uuid(), nullable=False),
        sa.Column(
            "status",
            sa.String(length=30),
            server_default=sa.text("'pending'"),
            nullable=False,
        ),
        sa.Column(
            "due_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("last_reviewed_at", sa.DateTime(), nullable=True),
        sa.Column("last_self_rating", sa.Integer(), nullable=True),
        sa.Column(
            "interval_days",
            sa.Integer(),
            server_default=sa.text("1"),
            nullable=False,
        ),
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
    )
    op.create_index(
        op.f("ix_review_tasks_question_id"),
        "review_tasks",
        ["question_id"],
        unique=True,
    )

    bind = op.get_bind()
    question_ids = bind.execute(sa.text("SELECT id FROM questions")).scalars().all()
    statement = sa.text(
        """
        INSERT INTO review_tasks
            (id, question_id, status, due_at, last_reviewed_at,
             last_self_rating, interval_days, created_at, updated_at)
        VALUES
            (:id, :question_id, 'pending', CURRENT_TIMESTAMP, NULL,
             NULL, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """
    )
    for question_id in question_ids:
        bind.execute(statement, {"id": uuid4().hex, "question_id": question_id})


def downgrade() -> None:
    """Drop review tasks; question and session evidence is untouched."""
    op.drop_index(op.f("ix_review_tasks_question_id"), table_name="review_tasks")
    op.drop_table("review_tasks")
