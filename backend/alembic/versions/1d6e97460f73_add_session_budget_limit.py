"""add session budget limit

Revision ID: 1d6e97460f73
Revises: a7c4e2f8b6d1
Create Date: 2026-12-23 13:46:37.266705

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "1d6e97460f73"
down_revision: str | Sequence[str] | None = "a7c4e2f8b6d1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Store an optional estimated-cost budget per session."""
    with op.batch_alter_table("defense_sessions") as batch_op:
        batch_op.add_column(
            sa.Column(
                "budget_limit",
                sa.Numeric(precision=12, scale=6),
                nullable=True,
            )
        )


def downgrade() -> None:
    """Remove the optional budget while keeping all other session data."""
    with op.batch_alter_table("defense_sessions") as batch_op:
        batch_op.drop_column("budget_limit")
