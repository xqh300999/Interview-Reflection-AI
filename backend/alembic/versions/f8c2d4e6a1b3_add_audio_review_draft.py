"""add audio transcript review draft

Revision ID: f8c2d4e6a1b3
Revises: e6a9c4b2d7f1
Create Date: 2026-12-26 00:55:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f8c2d4e6a1b3"
down_revision: str | Sequence[str] | None = "e6a9c4b2d7f1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Persist an editable AI review draft before the user chooses to apply it."""
    op.add_column(
        "session_audios",
        sa.Column("review_is_reasonable", sa.Boolean(), nullable=True),
    )
    op.add_column(
        "session_audios",
        sa.Column(
            "review_issues",
            sa.JSON(),
            server_default=sa.text("'[]'"),
            nullable=False,
        ),
    )
    op.add_column(
        "session_audios",
        sa.Column("review_cleaned_transcript", sa.Text(), nullable=True),
    )
    op.add_column(
        "session_audios",
        sa.Column(
            "review_question_groups",
            sa.JSON(),
            server_default=sa.text("'[]'"),
            nullable=False,
        ),
    )
    op.add_column(
        "session_audios",
        sa.Column("review_provider", sa.String(length=50), nullable=True),
    )
    op.add_column(
        "session_audios",
        sa.Column("review_model_name", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "session_audios",
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "session_audios",
        sa.Column("review_applied_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    """Remove only the unapplied/applied review draft metadata."""
    for column_name in (
        "review_applied_at",
        "reviewed_at",
        "review_model_name",
        "review_provider",
        "review_question_groups",
        "review_cleaned_transcript",
        "review_issues",
        "review_is_reasonable",
    ):
        op.drop_column("session_audios", column_name)
