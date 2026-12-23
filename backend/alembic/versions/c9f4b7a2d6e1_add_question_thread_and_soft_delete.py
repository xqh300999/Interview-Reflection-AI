"""add question parent chain and soft delete

Revision ID: c9f4b7a2d6e1
Revises: b7e2c4d9a1f3
Create Date: 2026-12-23 12:20:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c9f4b7a2d6e1"
down_revision: str | Sequence[str] | None = "b7e2c4d9a1f3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Keep a question thread and soft-delete marker without losing evidence."""
    with op.batch_alter_table("questions") as batch_op:
        batch_op.add_column(sa.Column("parent_question_id", sa.Uuid(), nullable=True))
        batch_op.add_column(sa.Column("deleted_at", sa.DateTime(), nullable=True))
        batch_op.create_index(
            batch_op.f("ix_questions_parent_question_id"),
            ["parent_question_id"],
            unique=False,
        )
        batch_op.create_foreign_key(
            "fk_questions_parent_question_id_questions",
            "questions",
            ["parent_question_id"],
            ["id"],
            ondelete="SET NULL",
        )

    # Existing sessions are linear threads. Materialize that implicit chain once
    # so later edits can use an explicit parent relation for all data.
    bind = op.get_bind()
    rows = bind.execute(
        sa.text(
            "SELECT id, group_id FROM questions "
            "ORDER BY group_id, depth, source_turn_no, id"
        )
    ).mappings().all()
    previous_group: str | None = None
    previous_id: object | None = None
    for row in rows:
        group_key = str(row["group_id"])
        if group_key == previous_group and previous_id is not None:
            bind.execute(
                sa.text(
                    "UPDATE questions SET parent_question_id = :parent_id "
                    "WHERE id = :question_id"
                ),
                {"parent_id": previous_id, "question_id": row["id"]},
            )
        previous_group = group_key
        previous_id = row["id"]


def downgrade() -> None:
    """Remove the explicit thread and restore every retained question to active."""
    with op.batch_alter_table("questions") as batch_op:
        batch_op.drop_constraint(
            "fk_questions_parent_question_id_questions",
            type_="foreignkey",
        )
        batch_op.drop_index(batch_op.f("ix_questions_parent_question_id"))
        batch_op.drop_column("deleted_at")
        batch_op.drop_column("parent_question_id")
