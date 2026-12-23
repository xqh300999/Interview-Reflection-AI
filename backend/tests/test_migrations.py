from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text

from alembic import command
from app.core.config import get_settings

BACKEND_ROOT = Path(__file__).resolve().parents[1]
PREVIOUS_REVISION = "44f77705f015"
EDIT_METADATA_REVISION = "8d3f6a2b7c10"
HEAD_REVISION = "b7e2c4d9a1f3"
TABLES = [
    "defense_sessions",
    "question_groups",
    "questions",
    "answers",
    "transcript_turns",
]
EDITED_TABLES = ["question_groups", "questions", "answers"]

SESSION_ID = "00000000000000000000000000000001"
GROUP_ID = "00000000000000000000000000000002"
QUESTION_ID = "00000000000000000000000000000003"
ANSWER_ID = "00000000000000000000000000000004"
TURN_ID = "00000000000000000000000000000005"


def _alembic_config(database_path: Path, monkeypatch: pytest.MonkeyPatch) -> Config:
    monkeypatch.setenv(
        "DATABASE_URL", f"sqlite+aiosqlite:///{database_path.as_posix()}"
    )
    get_settings.cache_clear()
    config = Config(str(BACKEND_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_ROOT / "alembic"))
    return config


def _seed_previous_schema_rows(engine) -> None:
    with engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO defense_sessions
                    (id, title, session_type, status, raw_text, created_at, updated_at)
                VALUES
                    (:id, '迁移保留', 'defense', 'ready', '脱敏原始文本',
                     '2026-12-01 10:00:00', '2026-12-01 10:00:00')
                """
            ),
            {"id": SESSION_ID},
        )
        connection.execute(
            text(
                """
                INSERT INTO question_groups
                    (id, session_id, group_no, title, severity, status)
                VALUES
                    (:id, :session_id, 1, '原有问题组', 4, 'open')
                """
            ),
            {"id": GROUP_ID, "session_id": SESSION_ID},
        )
        connection.execute(
            text(
                """
                INSERT INTO questions
                    (id, group_id, source_turn_no, depth, question_text, asker_role,
                     question_type, intent_codes, severity)
                VALUES
                    (:id, :group_id, 2, 0, '原有问题文本', 'reviewer',
                     'main', '["decision_basis"]', 4)
                """
            ),
            {"id": QUESTION_ID, "group_id": GROUP_ID},
        )
        connection.execute(
            text(
                """
                INSERT INTO answers
                    (id, question_id, source_turn_no, answer_text, summary, metadata_json)
                VALUES
                    (:id, :question_id, 3, '原有回答文本', NULL, '{}')
                """
            ),
            {"id": ANSWER_ID, "question_id": QUESTION_ID},
        )
        connection.execute(
            text(
                """
                INSERT INTO transcript_turns
                    (id, session_id, sequence_no, speaker_role, speaker_label, text, turn_type)
                VALUES
                    (:id, :session_id, 1, 'reviewer', 'AI 评审', '原有问题文本', 'question')
                """
            ),
            {"id": TURN_ID, "session_id": SESSION_ID},
        )


def _assert_rows_preserved(engine) -> None:
    with engine.connect() as connection:
        for table in TABLES:
            count = connection.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
            assert count == 1, table
        assert connection.execute(text("PRAGMA foreign_key_check")).all() == []
        title = connection.execute(
            text("SELECT title FROM question_groups WHERE id = :id"), {"id": GROUP_ID}
        ).scalar_one()
        question_text = connection.execute(
            text("SELECT question_text FROM questions WHERE id = :id"),
            {"id": QUESTION_ID},
        ).scalar_one()
        answer_text = connection.execute(
            text("SELECT answer_text FROM answers WHERE id = :id"),
            {"id": ANSWER_ID},
        ).scalar_one()
        assert title == "原有问题组"
        assert question_text == "原有问题文本"
        assert answer_text == "原有回答文本"


def test_question_card_edit_migration_preserves_data_and_is_reversible(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database_path = tmp_path / "migration.db"
    config = _alembic_config(database_path, monkeypatch)
    sync_engine = create_engine(f"sqlite+pysqlite:///{database_path.as_posix()}")

    try:
        command.upgrade(config, PREVIOUS_REVISION)
        _seed_previous_schema_rows(sync_engine)

        command.upgrade(config, "head")
        _assert_rows_preserved(sync_engine)

        inspector = inspect(sync_engine)
        for table in EDITED_TABLES:
            columns = {column["name"] for column in inspector.get_columns(table)}
            assert "is_user_edited" in columns
            assert "updated_at" in columns
        group_columns = {
            column["name"] for column in inspector.get_columns("question_groups")
        }
        assert "deleted_at" in group_columns

        with sync_engine.connect() as connection:
            revision = connection.execute(
                text("SELECT version_num FROM alembic_version")
            ).scalar_one()
            assert revision == HEAD_REVISION
            for table in EDITED_TABLES:
                rows = connection.execute(
                    text(
                        f"SELECT is_user_edited, updated_at FROM {table}"
                    )
                ).mappings().all()
                assert len(rows) == 1
                assert bool(rows[0]["is_user_edited"]) is False
                assert rows[0]["updated_at"] is not None
            deleted_at = connection.execute(
                text("SELECT deleted_at FROM question_groups")
            ).scalar_one()
            assert deleted_at is None

        group_constraints = inspector.get_unique_constraints("question_groups")
        assert any(
            constraint["column_names"] == ["session_id", "group_no"]
            for constraint in group_constraints
        )
        group_indexes = inspector.get_indexes("question_groups")
        assert any(
            index["column_names"] == ["session_id"] for index in group_indexes
        )
        assert inspector.get_foreign_keys("questions")
        assert inspector.get_foreign_keys("answers")

        command.downgrade(config, EDIT_METADATA_REVISION)
        _assert_rows_preserved(sync_engine)
        inspector.clear_cache()
        assert "deleted_at" not in {
            column["name"] for column in inspector.get_columns("question_groups")
        }
        for table in EDITED_TABLES:
            columns = {column["name"] for column in inspector.get_columns(table)}
            assert "is_user_edited" in columns
            assert "updated_at" in columns

        command.downgrade(config, PREVIOUS_REVISION)
        _assert_rows_preserved(sync_engine)
        inspector.clear_cache()
        downgraded_columns = {
            table: {column["name"] for column in inspector.get_columns(table)}
            for table in EDITED_TABLES
        }
        for table, columns in downgraded_columns.items():
            assert "is_user_edited" not in columns, table
            assert "updated_at" not in columns, table

        command.upgrade(config, "head")
        _assert_rows_preserved(sync_engine)
    finally:
        sync_engine.dispose()
        get_settings.cache_clear()
