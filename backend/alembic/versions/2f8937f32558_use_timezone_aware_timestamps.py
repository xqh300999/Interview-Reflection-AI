"""use timezone aware timestamps

Revision ID: 2f8937f32558
Revises: f7dc23021300
Create Date: 2026-12-23 22:42:36.879134

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "2f8937f32558"
down_revision: str | Sequence[str] | None = "f7dc23021300"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# SQLite does not store a timezone, so this migration only changes PostgreSQL
# columns. Existing naive values were written as UTC by the application.
TIMESTAMP_COLUMNS = {
    "defense_sessions": ("created_at", "updated_at", "deleted_at"),
    "question_groups": ("updated_at", "deleted_at"),
    "questions": ("updated_at", "deleted_at"),
    "answers": ("updated_at",),
    "review_tasks": ("due_at", "last_reviewed_at", "created_at", "updated_at"),
    "review_events": ("due_at", "reviewed_at"),
    "retry_answers": ("created_at", "updated_at"),
    "reflections": ("created_at", "updated_at"),
    "model_usages": ("created_at",),
}


def _alter_timestamp_columns(*, to_aware: bool) -> None:
    if op.get_bind().dialect.name != "postgresql":
        return

    for table_name, columns in TIMESTAMP_COLUMNS.items():
        for column_name in columns:
            op.alter_column(
                table_name,
                column_name,
                existing_type=sa.DateTime(timezone=not to_aware),
                type_=sa.DateTime(timezone=to_aware),
                postgresql_using=f'"{column_name}" AT TIME ZONE \'UTC\'',
            )


def upgrade() -> None:
    """Upgrade schema."""
    _alter_timestamp_columns(to_aware=True)


def downgrade() -> None:
    """Downgrade schema."""
    _alter_timestamp_columns(to_aware=False)
