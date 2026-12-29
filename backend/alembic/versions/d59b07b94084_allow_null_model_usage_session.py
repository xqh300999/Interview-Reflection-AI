"""allow null model usage session

Revision ID: d59b07b94084
Revises: b97021ef319e
Create Date: 2026-12-23 21:14:03.874600

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'd59b07b94084'
down_revision: str | Sequence[str] | None = 'b97021ef319e'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("model_usages") as batch_op:
        batch_op.alter_column(
            "session_id",
            existing_type=sa.CHAR(length=32),
            nullable=True,
        )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(sa.text("DELETE FROM model_usages WHERE session_id IS NULL"))
    with op.batch_alter_table("model_usages") as batch_op:
        batch_op.alter_column(
            "session_id",
            existing_type=sa.CHAR(length=32),
            nullable=False,
        )
