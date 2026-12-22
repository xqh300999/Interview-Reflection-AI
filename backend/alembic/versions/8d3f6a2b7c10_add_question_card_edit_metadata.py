"""add question card edit metadata

Revision ID: 8d3f6a2b7c10
Revises: 44f77705f015
Create Date: 2026-12-22 22:50:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8d3f6a2b7c10"
down_revision: str | Sequence[str] | None = "44f77705f015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add manual-edit flags and timestamps to editable question cards."""
    with op.batch_alter_table("question_groups") as batch_op:
        batch_op.add_column(
            sa.Column(
                "is_user_edited", sa.Boolean(), server_default=sa.false(), nullable=False
            )
        )
        batch_op.add_column(
            sa.Column(
                "updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False
            )
        )

    with op.batch_alter_table("questions") as batch_op:
        batch_op.add_column(
            sa.Column(
                "is_user_edited", sa.Boolean(), server_default=sa.false(), nullable=False
            )
        )
        batch_op.add_column(
            sa.Column(
                "updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False
            )
        )

    with op.batch_alter_table("answers") as batch_op:
        batch_op.add_column(
            sa.Column(
                "is_user_edited", sa.Boolean(), server_default=sa.false(), nullable=False
            )
        )
        batch_op.add_column(
            sa.Column(
                "updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False
            )
        )


def downgrade() -> None:
    """Remove manual-edit flags and timestamps."""
    with op.batch_alter_table("answers") as batch_op:
        batch_op.drop_column("updated_at")
        batch_op.drop_column("is_user_edited")

    with op.batch_alter_table("questions") as batch_op:
        batch_op.drop_column("updated_at")
        batch_op.drop_column("is_user_edited")

    with op.batch_alter_table("question_groups") as batch_op:
        batch_op.drop_column("updated_at")
        batch_op.drop_column("is_user_edited")
