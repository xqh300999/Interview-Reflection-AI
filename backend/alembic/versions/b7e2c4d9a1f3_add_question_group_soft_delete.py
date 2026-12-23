"""add question group soft delete

Revision ID: b7e2c4d9a1f3
Revises: 8d3f6a2b7c10
Create Date: 2026-12-23 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b7e2c4d9a1f3"
down_revision: str | Sequence[str] | None = "8d3f6a2b7c10"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Mark a whole question group as deleted without removing its records."""
    with op.batch_alter_table("question_groups") as batch_op:
        batch_op.add_column(sa.Column("deleted_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    """Remove the soft-delete marker and make all retained groups active again."""
    with op.batch_alter_table("question_groups") as batch_op:
        batch_op.drop_column("deleted_at")
