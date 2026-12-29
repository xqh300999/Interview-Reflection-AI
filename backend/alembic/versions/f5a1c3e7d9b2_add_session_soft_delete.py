"""add session soft delete

Revision ID: f5a1c3e7d9b2
Revises: e4b8c1d5f2a6
Create Date: 2026-12-23 12:55:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f5a1c3e7d9b2"
down_revision: str | Sequence[str] | None = "e4b8c1d5f2a6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Hide a whole session while keeping its evidence available for restore."""
    with op.batch_alter_table("defense_sessions") as batch_op:
        batch_op.add_column(sa.Column("deleted_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    """Drop the session-level marker and restore every retained session."""
    with op.batch_alter_table("defense_sessions") as batch_op:
        batch_op.drop_column("deleted_at")
