from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import DateTime, create_engine, inspect, text

import app.models  # noqa: F401
from alembic import command
from app.core.config import get_settings
from app.db.base import Base

BACKEND_ROOT = Path(__file__).resolve().parents[1]
PREVIOUS_REVISION = "44f77705f015"
EDIT_METADATA_REVISION = "8d3f6a2b7c10"
GROUP_SOFT_DELETE_REVISION = "b7e2c4d9a1f3"
BUDGET_REVISION = "b97021ef319e"
FAILURE_OBSERVABILITY_REVISION = "d59b07b94084"
IDEMPOTENCY_REVISION = "ccffdc0fbe4e"
DIAGNOSIS_REVISION = "d4c7f9a1b2e3"
AUDIO_REVISION = "e6a9c4b2d7f1"
AUDIO_REVIEW_REVISION = "f8c2d4e6a1b3"
HEAD_REVISION = AUDIO_REVIEW_REVISION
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
CHILD_QUESTION_IDS = (
    "00000000000000000000000000000006",
    "00000000000000000000000000000007",
)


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
        question_columns = {
            column["name"] for column in inspector.get_columns("questions")
        }
        assert "parent_question_id" in question_columns
        assert "deleted_at" in question_columns
        session_columns = {
            column["name"] for column in inspector.get_columns("defense_sessions")
        }
        assert "deleted_at" in session_columns
        assert "budget_limit" in session_columns
        assert inspector.has_table("review_tasks")
        review_columns = {
            column["name"] for column in inspector.get_columns("review_tasks")
        }
        assert {
            "question_id",
            "status",
            "due_at",
            "last_reviewed_at",
            "last_self_rating",
            "interval_days",
            "created_at",
            "updated_at",
        } <= review_columns
        assert inspector.has_table("retry_answers")
        retry_columns = {
            column["name"] for column in inspector.get_columns("retry_answers")
        }
        assert {
            "question_id",
            "attempt_no",
            "audio_reference",
            "answer_text",
            "summary",
            "comparison",
            "created_at",
            "updated_at",
        } <= retry_columns
        assert inspector.has_table("model_usages")
        usage_columns = {
            column["name"] for column in inspector.get_columns("model_usages")
        }
        assert {
            "session_id",
            "task_type",
            "provider",
            "model_name",
            "input_tokens",
            "output_tokens",
            "estimated_cost",
            "latency_ms",
            "status",
            "error_message",
            "created_at",
        } <= usage_columns
        usage_session_column = next(
            column
            for column in inspector.get_columns("model_usages")
            if column["name"] == "session_id"
        )
        assert usage_session_column["nullable"] is True
        assert inspector.has_table("reflections")
        reflection_columns = {
            column["name"] for column in inspector.get_columns("reflections")
        }
        assert {
            "question_id",
            "audio_reference",
            "transcript",
            "self_rating",
            "key_reason",
            "next_action",
            "created_at",
            "updated_at",
        } <= reflection_columns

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
            session_deleted_at = connection.execute(
                text("SELECT deleted_at FROM defense_sessions")
            ).scalar_one()
            assert session_deleted_at is None
            budget_limit = connection.execute(
                text("SELECT budget_limit FROM defense_sessions")
            ).scalar_one()
            assert budget_limit is None
            parent_question_id = connection.execute(
                text(
                    "SELECT parent_question_id FROM questions WHERE id = :id"
                ),
                {"id": QUESTION_ID},
            ).scalar_one()
            assert parent_question_id is None
            review_task = connection.execute(
                text(
                    "SELECT question_id, status, last_reviewed_at, "
                    "last_self_rating, interval_days FROM review_tasks"
                )
            ).mappings().one()
            assert review_task["question_id"] == QUESTION_ID
            assert review_task["status"] == "pending"
            assert review_task["last_reviewed_at"] is None
            assert review_task["last_self_rating"] is None
            assert review_task["interval_days"] == 1
            usage_count = connection.execute(
                text("SELECT COUNT(*) FROM model_usages")
            ).scalar_one()
            assert usage_count == 0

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
        assert any(
            foreign_key["constrained_columns"] == ["parent_question_id"]
            and foreign_key["referred_table"] == "questions"
            for foreign_key in inspector.get_foreign_keys("questions")
        )
        assert any(
            index["column_names"] == ["parent_question_id"]
            for index in inspector.get_indexes("questions")
        )
        review_indexes = inspector.get_indexes("review_tasks")
        assert any(
            index["column_names"] == ["question_id"] and index["unique"]
            for index in review_indexes
        )
        review_foreign_keys = inspector.get_foreign_keys("review_tasks")
        assert any(
            foreign_key["constrained_columns"] == ["question_id"]
            and foreign_key["referred_table"] == "questions"
            for foreign_key in review_foreign_keys
        )
        retry_constraints = inspector.get_unique_constraints("retry_answers")
        assert any(
            constraint["column_names"] == ["question_id", "attempt_no"]
            for constraint in retry_constraints
        )
        retry_indexes = inspector.get_indexes("retry_answers")
        assert any(
            index["column_names"] == ["question_id"]
            for index in retry_indexes
        )
        retry_foreign_keys = inspector.get_foreign_keys("retry_answers")
        assert any(
            foreign_key["constrained_columns"] == ["question_id"]
            and foreign_key["referred_table"] == "questions"
            for foreign_key in retry_foreign_keys
        )
        usage_indexes = inspector.get_indexes("model_usages")
        assert {
            tuple(index["column_names"])
            for index in usage_indexes
            if index["column_names"]
        } >= {
            ("session_id", "created_at"),
            ("task_type", "status"),
        }
        usage_foreign_keys = inspector.get_foreign_keys("model_usages")
        assert any(
            foreign_key["constrained_columns"] == ["session_id"]
            and foreign_key["referred_table"] == "defense_sessions"
            for foreign_key in usage_foreign_keys
        )
        reflection_indexes = inspector.get_indexes("reflections")
        assert any(
            index["column_names"] == ["question_id"] and index["unique"]
            for index in reflection_indexes
        )
        reflection_foreign_keys = inspector.get_foreign_keys("reflections")
        assert any(
            foreign_key["constrained_columns"] == ["question_id"]
            and foreign_key["referred_table"] == "questions"
            for foreign_key in reflection_foreign_keys
        )

        command.downgrade(config, "1d6e97460f73")
        inspector.clear_cache()
        assert not inspector.has_table("reflections")
        assert inspector.has_table("model_usages")
        command.upgrade(config, "head")
        _assert_rows_preserved(sync_engine)
        inspector.clear_cache()
        assert inspector.has_table("reflections")

        command.downgrade(config, GROUP_SOFT_DELETE_REVISION)
        _assert_rows_preserved(sync_engine)
        inspector.clear_cache()
        assert not inspector.has_table("review_tasks")
        assert not inspector.has_table("retry_answers")
        assert not inspector.has_table("model_usages")
        assert not inspector.has_table("reflections")
        question_columns = {
            column["name"] for column in inspector.get_columns("questions")
        }
        assert "parent_question_id" not in question_columns
        assert "deleted_at" not in question_columns
        group_columns = {
            column["name"] for column in inspector.get_columns("question_groups")
        }
        assert "deleted_at" in group_columns
        session_columns = {
            column["name"] for column in inspector.get_columns("defense_sessions")
        }
        assert "deleted_at" not in session_columns
        assert "budget_limit" not in session_columns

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
        inspector.clear_cache()
        assert inspector.has_table("review_tasks")
        assert inspector.has_table("retry_answers")
        assert inspector.has_table("model_usages")
        assert inspector.has_table("reflections")
        assert "deleted_at" in {
            column["name"] for column in inspector.get_columns("defense_sessions")
        }
        assert "budget_limit" in {
            column["name"] for column in inspector.get_columns("defense_sessions")
        }
    finally:
        sync_engine.dispose()
        get_settings.cache_clear()


def test_question_thread_migration_backfills_existing_linear_chains(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database_path = tmp_path / "question-thread-migration.db"
    config = _alembic_config(database_path, monkeypatch)
    sync_engine = create_engine(f"sqlite+pysqlite:///{database_path.as_posix()}")

    try:
        command.upgrade(config, PREVIOUS_REVISION)
        _seed_previous_schema_rows(sync_engine)
        with sync_engine.begin() as connection:
            for depth, (question_id, turn_no) in enumerate(
                zip(CHILD_QUESTION_IDS, (4, 6), strict=True),
                start=1,
            ):
                connection.execute(
                    text(
                        """
                        INSERT INTO questions
                            (id, group_id, source_turn_no, depth, question_text, asker_role,
                             question_type, intent_codes, severity)
                        VALUES
                            (:id, :group_id, :turn_no, :depth, :question_text, 'reviewer',
                             'follow_up', '["general"]', 4)
                        """
                    ),
                    {
                        "id": question_id,
                        "group_id": GROUP_ID,
                        "turn_no": turn_no,
                        "depth": depth,
                        "question_text": f"原有追问 {depth}",
                    },
                )

        command.upgrade(config, "head")
        with sync_engine.connect() as connection:
            rows = connection.execute(
                text("SELECT id, parent_question_id FROM questions ORDER BY depth")
            ).mappings().all()
            assert [row["id"] for row in rows] == [
                QUESTION_ID,
                CHILD_QUESTION_IDS[0],
                CHILD_QUESTION_IDS[1],
            ]
            assert [row["parent_question_id"] for row in rows] == [
                None,
                QUESTION_ID,
                CHILD_QUESTION_IDS[0],
            ]

        command.downgrade(config, GROUP_SOFT_DELETE_REVISION)
        with sync_engine.connect() as connection:
            count = connection.execute(text("SELECT COUNT(*) FROM questions")).scalar_one()
            assert count == 3

        command.upgrade(config, "head")
        with sync_engine.connect() as connection:
            rows = connection.execute(
                text("SELECT id, parent_question_id FROM questions ORDER BY depth")
            ).mappings().all()
            assert [row["parent_question_id"] for row in rows] == [
                None,
                QUESTION_ID,
                CHILD_QUESTION_IDS[0],
            ]
    finally:
        sync_engine.dispose()
        get_settings.cache_clear()


def test_model_usage_failure_migration_and_downgrade(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database_path = tmp_path / "model-usage-failure-migration.db"
    config = _alembic_config(database_path, monkeypatch)
    sync_engine = create_engine(f"sqlite+pysqlite:///{database_path.as_posix()}")

    try:
        command.upgrade(config, BUDGET_REVISION)
        command.upgrade(config, "head")
        with sync_engine.begin() as connection:
            connection.execute(
                text(
                    """
                    INSERT INTO model_usages
                        (id, session_id, task_type, provider, model_name,
                         input_tokens, output_tokens, estimated_cost, latency_ms,
                         status, error_message, created_at)
                    VALUES
                        (:id, NULL, 'extraction', 'bailian',
                         'deepseek-v4.1-flash-1214', 0, 0, 0, 12,
                         'failed', '测试失败', '2026-12-23 10:00:00')
                    """
                ),
                {"id": "00000000000000000000000000000008"},
            )

        with sync_engine.connect() as connection:
            assert connection.execute(
                text("SELECT COUNT(*) FROM model_usages")
            ).scalar_one() == 1
            session_column = next(
                column
                for column in inspect(connection).get_columns("model_usages")
                if column["name"] == "session_id"
            )
            assert session_column["nullable"] is True

        sync_engine.dispose()
        command.downgrade(config, BUDGET_REVISION)

        with sync_engine.connect() as connection:
            assert connection.execute(
                text("SELECT COUNT(*) FROM model_usages")
            ).scalar_one() == 0
            session_column = next(
                column
                for column in inspect(connection).get_columns("model_usages")
                if column["name"] == "session_id"
            )
            assert session_column["nullable"] is False

        command.upgrade(config, "head")
    finally:
        sync_engine.dispose()
        get_settings.cache_clear()


def test_review_history_migration_and_downgrade(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database_path = tmp_path / "review-history-migration.db"
    config = _alembic_config(database_path, monkeypatch)
    sync_engine = create_engine(f"sqlite+pysqlite:///{database_path.as_posix()}")

    try:
        command.upgrade(config, FAILURE_OBSERVABILITY_REVISION)
        _seed_previous_schema_rows(sync_engine)
        command.upgrade(config, "head")
        with sync_engine.begin() as connection:
            connection.execute(
                text(
                    """
                    INSERT INTO review_events
                        (id, question_id, result, self_rating, due_at,
                         interval_days, reviewed_at)
                    VALUES
                        (:id, :question_id, 'completed', 4,
                         '2026-12-24 10:00:00', 1, '2026-12-23 10:00:00')
                    """
                ),
                {
                    "id": "00000000000000000000000000000009",
                    "question_id": QUESTION_ID,
                },
            )

        with sync_engine.connect() as connection:
            inspector = inspect(connection)
            assert "review_events" in inspector.get_table_names()
            columns = {
                column["name"]: column
                for column in inspector.get_columns("review_events")
            }
            assert set(columns) == {
                "id",
                "question_id",
                "result",
                "self_rating",
                "due_at",
                "interval_days",
                "reviewed_at",
            }
            assert columns["self_rating"]["nullable"] is True
            indexes = {
                index["name"]: index["column_names"]
                for index in inspector.get_indexes("review_events")
            }
            assert indexes["ix_review_events_question_id"] == ["question_id"]
            assert indexes["ix_review_events_reviewed_at"] == ["reviewed_at"]
            assert connection.execute(
                text("SELECT COUNT(*) FROM review_events")
            ).scalar_one() == 1

        command.downgrade(config, FAILURE_OBSERVABILITY_REVISION)
        with sync_engine.connect() as connection:
            assert "review_events" not in inspect(connection).get_table_names()
        _assert_rows_preserved(sync_engine)

        command.upgrade(config, "head")
        with sync_engine.connect() as connection:
            assert connection.execute(
                text("SELECT COUNT(*) FROM review_events")
            ).scalar_one() == 0
    finally:
        sync_engine.dispose()
        get_settings.cache_clear()


def test_all_datetime_model_columns_are_timezone_aware() -> None:
    expected = {
        ("defense_sessions", "created_at"),
        ("defense_sessions", "updated_at"),
        ("defense_sessions", "deleted_at"),
        ("question_groups", "updated_at"),
        ("question_groups", "deleted_at"),
        ("questions", "updated_at"),
        ("questions", "deleted_at"),
        ("answers", "updated_at"),
        ("review_tasks", "due_at"),
        ("review_tasks", "last_reviewed_at"),
        ("review_tasks", "created_at"),
        ("review_tasks", "updated_at"),
        ("review_events", "due_at"),
        ("review_events", "reviewed_at"),
        ("retry_answers", "created_at"),
        ("retry_answers", "updated_at"),
        ("reflections", "created_at"),
        ("reflections", "updated_at"),
        ("model_usages", "created_at"),
        ("idempotency_records", "created_at"),
        ("idempotency_records", "updated_at"),
        ("session_diagnoses", "analyzed_at"),
        ("session_audios", "created_at"),
        ("session_audios", "updated_at"),
        ("session_audios", "started_at"),
        ("session_audios", "completed_at"),
        ("session_audios", "reviewed_at"),
        ("session_audios", "review_applied_at"),
    }
    actual = {
        (table.name, column.name)
        for table in Base.metadata.sorted_tables
        for column in table.columns
        if isinstance(column.type, DateTime)
    }
    assert actual == expected
    assert all(
        column.type.timezone is True
        for table in Base.metadata.sorted_tables
        for column in table.columns
        if isinstance(column.type, DateTime)
    )


def test_idempotency_migration_and_downgrade(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database_path = tmp_path / "idempotency-migration.db"
    config = _alembic_config(database_path, monkeypatch)
    sync_engine = create_engine(f"sqlite+pysqlite:///{database_path.as_posix()}")

    try:
        command.upgrade(config, "head")
        with sync_engine.connect() as connection:
            inspector = inspect(connection)
            assert "idempotency_records" in inspector.get_table_names()
            columns = {
                column["name"]: column
                for column in inspector.get_columns("idempotency_records")
            }
            assert set(columns) == {
                "id",
                "operation",
                "key",
                "request_hash",
                "status",
                "attempt_count",
                "result_session_id",
                "response_json",
                "error_message",
                "created_at",
                "updated_at",
            }
            assert columns["result_session_id"]["nullable"] is True
            assert columns["response_json"]["nullable"] is True
            indexes = {
                index["name"]: index["column_names"]
                for index in inspector.get_indexes("idempotency_records")
            }
            assert indexes["ix_idempotency_records_created_at"] == ["created_at"]
            assert indexes["ix_idempotency_records_result_session_id"] == [
                "result_session_id"
            ]

        command.downgrade(config, "2f8937f32558")
        with sync_engine.connect() as connection:
            assert "idempotency_records" not in inspect(connection).get_table_names()

        command.upgrade(config, "head")
        with sync_engine.connect() as connection:
            assert "idempotency_records" in inspect(connection).get_table_names()
    finally:
        sync_engine.dispose()
        get_settings.cache_clear()
