import asyncio
from copy import deepcopy
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.models.session import (
    Answer,
    DefenseSession,
    ModelUsage,
    Question,
    QuestionGroup,
    Reflection,
    RetryAnswer,
    ReviewEvent,
    ReviewTask,
    TranscriptTurn,
)
from app.schemas.session_backup import LibraryBackupImport
from app.services.session_backup_import import import_library_backup

RAW_TEXT = (
    "用户\n我们选择模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你个人具体负责什么？\n\n"
    "用户\n我负责接口和数据库迁移。"
)
MISSING_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient, title: str) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": title,
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


def _export_library(
    client: TestClient,
    include_deleted: bool = True,
) -> dict:
    response = client.get(
        "/api/v1/export",
        params={"include_deleted": str(include_deleted).lower()},
    )
    assert response.status_code == 200
    return response.json()


def _export_session(client: TestClient, session_id: str) -> dict:
    response = client.get(
        f"/api/v1/sessions/{session_id}/export",
        params={"format": "json"},
    )
    assert response.status_code == 200
    return response.json()


def _uuid_strings(value: object) -> set[str]:
    if isinstance(value, str):
        try:
            UUID(value)
        except ValueError:
            return set()
        return {value}
    if isinstance(value, dict):
        result: set[str] = set()
        for item in value.values():
            result |= _uuid_strings(item)
        return result
    if isinstance(value, list):
        result = set()
        for item in value:
            result |= _uuid_strings(item)
        return result
    return set()


def _without_ids(value: object) -> object:
    if isinstance(value, dict):
        return {
            key: None if key == "id" or key.endswith("_id") else _without_ids(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_without_ids(item) for item in value]
    return value


def _record_by_title(payload: dict, title: str) -> dict:
    return next(
        record
        for record in payload["sessions"]
        if record["session"]["title"] == title
    )


def test_import_library_backup_creates_independent_copies_and_preserves_state(
    client: TestClient,
) -> None:
    active_title = "全库导入活动场次"
    deleted_title = "全库导入已删除场次"
    active = _import_session(client, active_title)
    deleted = _import_session(client, deleted_title)

    source_group = active["question_groups"][0]
    source_question = source_group["questions"][0]
    assert (
        client.put(
            f"/api/v1/sessions/{active['id']}/usage/budget",
            json={"budget_limit": "12.500000"},
        ).status_code
        == 200
    )
    retry = client.post(
        f"/api/v1/questions/{source_question['id']}/retries",
        json={"answer_text": "先给结论，再给证据。", "summary": "重答摘要"},
    )
    assert retry.status_code == 201
    retry_id = retry.json()["id"]
    comparison = client.patch(
        f"/api/v1/questions/{source_question['id']}/retries/"
        f"{retry_id}/comparison",
        json={
            "conclusion": {
                "assessment": "better",
                "note": "先给结论。",
                "helpful": True,
            },
            "evidence": {"assessment": "same"},
            "boundary": {"assessment": "worse"},
        },
    )
    assert comparison.status_code == 200
    for result in ("completed", "skipped"):
        reviewed = client.post(
            f"/api/v1/questions/{source_question['id']}/review",
            json={
                "result": result,
                "self_rating": 4 if result == "completed" else None,
            },
        )
        assert reviewed.status_code == 200
    reflection = client.put(
        f"/api/v1/questions/{source_question['id']}/reflection",
        json={
            "transcript": "我补充了取舍和验证证据。",
            "self_rating": 4,
            "key_reason": "没有先给结论。",
            "next_action": "先讲结论，再讲指标。",
        },
    )
    assert reflection.status_code == 200

    assert client.delete(
        f"/api/v1/question-groups/{source_group['id']}"
    ).status_code == 200
    other_group = active["question_groups"][1]
    assert (
        client.delete(
            f"/api/v1/question-groups/{other_group['id']}/questions/"
            f"{other_group['questions'][0]['id']}"
        ).status_code
        == 200
    )
    assert client.delete(f"/api/v1/sessions/{deleted['id']}").status_code == 200

    original_library = _export_library(client)
    assert original_library["export_version"] == 2
    assert original_library["includes_deleted_sessions"] is True
    assert original_library["session_count"] == 2
    original_active = _record_by_title(original_library, active_title)
    original_deleted = _record_by_title(original_library, deleted_title)
    assert original_active["session"]["budget_limit"] == "12.500000"
    assert original_active["model_usages"]
    assert original_deleted["session"]["deleted_at"] is not None
    original_active_single = _export_session(client, active["id"])

    imported = client.post(
        "/api/v1/export/import",
        json=original_library,
    )
    assert imported.status_code == 201, imported.text
    result = imported.json()
    new_ids = result["imported_session_ids"]
    assert set(result) == {
        "imported_session_count",
        "imported_deleted_session_count",
        "imported_session_ids",
    }
    assert result["imported_session_count"] == 2
    assert result["imported_deleted_session_count"] == 1
    assert {UUID(value) for value in new_ids}.isdisjoint(
        _uuid_strings(original_library)
    )

    original_active_after = _export_session(client, active["id"])
    assert {
        key: value
        for key, value in original_active_after.items()
        if key != "exported_at"
    } == {
        key: value
        for key, value in original_active_single.items()
        if key != "exported_at"
    }
    after_library = _export_library(client)
    assert after_library["session_count"] == 4
    original_ids = {active["id"], deleted["id"]}
    after_records_by_id = {
        record["session"]["id"]: record for record in after_library["sessions"]
    }
    assert after_records_by_id[active["id"]] == original_active
    assert after_records_by_id[deleted["id"]] == original_deleted
    new_records = [
        record
        for record in after_library["sessions"]
        if record["session"]["id"] not in original_ids
    ]
    assert {record["session"]["id"] for record in new_records} == set(new_ids)
    imported_active = next(
        record
        for record in new_records
        if record["session"]["title"] == active_title
    )
    imported_deleted = next(
        record
        for record in new_records
        if record["session"]["title"] == deleted_title
    )
    assert imported_active["session"]["id"] != active["id"]
    assert imported_deleted["session"]["id"] != deleted["id"]
    assert imported_deleted["session"]["deleted_at"] is not None
    assert _without_ids(imported_active) == _without_ids(original_active)
    assert _without_ids(imported_deleted) == _without_ids(original_deleted)
    assert _uuid_strings(imported_active).isdisjoint(
        _uuid_strings(original_active)
    )
    assert _uuid_strings(imported_deleted).isdisjoint(
        _uuid_strings(original_deleted)
    )

    for original_record, imported_record in (
        (original_active, imported_active),
        (original_deleted, imported_deleted),
    ):
        new_session_id = imported_record["session"]["id"]
        assert new_session_id != original_record["session"]["id"]
        assert all(
            turn["session_id"] == new_session_id
            for turn in imported_record["transcript_turns"]
        )
        assert all(
            usage["session_id"] == new_session_id
            for usage in imported_record["model_usages"]
        )
        imported_questions = []
        for group in imported_record["question_groups"]:
            assert group["session_id"] == new_session_id
            for question in group["questions"]:
                assert question["group_id"] == group["id"]
                imported_questions.append(question)
                for retry_answer in question["retry_answers"]:
                    assert retry_answer["question_id"] == question["id"]
                for field in ("answer", "review_task", "reflection"):
                    child = question[field]
                    if child is not None:
                        assert child["question_id"] == question["id"]
                for event in question["review_events"]:
                    assert event["question_id"] == question["id"]
        for question in imported_questions:
            if question["parent_question_id"] is not None:
                assert question["parent_question_id"] in {
                    item["id"] for item in imported_questions
                }

    assert len(client.get("/api/v1/sessions").json()) == 2
    all_sessions = client.get(
        "/api/v1/sessions",
        params={"include_deleted": True},
    ).json()
    assert len(all_sessions) == 4
    reimported = client.post(
        "/api/v1/export/import",
        json=original_library,
    )
    assert reimported.status_code == 201
    assert set(reimported.json()["imported_session_ids"]).isdisjoint(new_ids)
    assert len(
        client.get(
            "/api/v1/sessions",
            params={"include_deleted": True},
        ).json()
    ) == 6


def test_import_library_backup_accepts_active_only_export_and_keeps_children(
    client: TestClient,
) -> None:
    source = _import_session(client, "仅活动场次导入")
    deleted_group = source["question_groups"][0]
    assert client.delete(
        f"/api/v1/question-groups/{deleted_group['id']}"
    ).status_code == 200

    active_only = _export_library(client, include_deleted=False)
    assert active_only["includes_deleted_sessions"] is False
    assert active_only["session_count"] == 1
    original_record = active_only["sessions"][0]
    assert original_record["question_groups"][0]["deleted_at"] is not None

    imported = client.post("/api/v1/export/import", json=active_only)
    assert imported.status_code == 201, imported.text
    assert imported.json()["imported_session_count"] == 1
    assert imported.json()["imported_deleted_session_count"] == 0
    new_id = imported.json()["imported_session_ids"][0]
    assert new_id != source["id"]

    after = _export_library(client)
    assert after["session_count"] == 2
    imported_record = next(
        record
        for record in after["sessions"]
        if record["session"]["id"] == new_id
    )
    assert _without_ids(imported_record) == _without_ids(original_record)
    assert imported_record["question_groups"][0]["deleted_at"] is not None
    assert imported_record["question_groups"][0]["id"] != deleted_group["id"]
    assert len(client.get("/api/v1/sessions").json()) == 2


def test_import_library_backup_accepts_empty_snapshot(client: TestClient) -> None:
    baseline = client.get(
        "/api/v1/sessions",
        params={"include_deleted": True},
    ).json()
    response = client.post(
        "/api/v1/export/import",
        json={
            "export_version": 2,
            "includes_deleted_sessions": True,
            "session_count": 0,
            "sessions": [],
        },
    )
    assert response.status_code == 201, response.text
    assert response.json() == {
        "imported_session_count": 0,
        "imported_deleted_session_count": 0,
        "imported_session_ids": [],
    }
    assert (
        client.get(
            "/api/v1/sessions",
            params={"include_deleted": True},
        ).json()
        == baseline
    )


def test_import_library_backup_rejects_invalid_inputs_without_writing(
    client: TestClient,
) -> None:
    active = _import_session(client, "校验用活动场次")
    deleted = _import_session(client, "校验用已删除场次")
    assert client.delete(f"/api/v1/sessions/{deleted['id']}").status_code == 200
    active_question = active["question_groups"][0]["questions"][0]
    first_retry = client.post(
        f"/api/v1/questions/{active_question['id']}/retries",
        json={"answer_text": "第一次重答。"},
    )
    assert first_retry.status_code == 201
    second_retry = client.post(
        f"/api/v1/questions/{active_question['id']}/retries",
        json={"answer_text": "第二次重答。"},
    )
    assert second_retry.status_code == 201

    source = _export_library(client)
    assert source["session_count"] == 2
    baseline = client.get(
        "/api/v1/sessions",
        params={"include_deleted": True},
    ).json()
    invalid_payloads: list[tuple[str, dict]] = []

    old_version = deepcopy(source)
    old_version["export_version"] = 1
    invalid_payloads.append(("old-version", old_version))

    missing_count = deepcopy(source)
    missing_count.pop("session_count")
    invalid_payloads.append(("missing-session-count", missing_count))

    missing_deleted_flag = deepcopy(source)
    missing_deleted_flag.pop("includes_deleted_sessions")
    invalid_payloads.append(("missing-deleted-flag", missing_deleted_flag))

    wrong_count = deepcopy(source)
    wrong_count["session_count"] = 3
    invalid_payloads.append(("session-count-mismatch", wrong_count))

    unknown_field = deepcopy(source)
    unknown_field["unexpected"] = True
    invalid_payloads.append(("unknown-library-field", unknown_field))

    single_export = _export_session(client, active["id"])
    invalid_payloads.append(("single-session-export", single_export))

    duplicate_source = deepcopy(source)
    duplicate_source["sessions"].append(deepcopy(duplicate_source["sessions"][0]))
    duplicate_source["session_count"] = 3
    invalid_payloads.append(("duplicate-source-session-id", duplicate_source))

    contradictory_flag = deepcopy(source)
    contradictory_flag["includes_deleted_sessions"] = False
    invalid_payloads.append(("deleted-session-not-declared", contradictory_flag))

    record_cases: list[tuple[str, dict]] = []

    unknown_record_field = deepcopy(source)
    unknown_record_field["sessions"][0]["unexpected"] = True
    record_cases.append(("unknown-record-field", unknown_record_field))

    wrong_group = deepcopy(source)
    wrong_group["sessions"][0]["question_groups"][0]["session_id"] = str(uuid4())
    record_cases.append(("wrong-group-session", wrong_group))

    wrong_question = deepcopy(source)
    wrong_question["sessions"][0]["question_groups"][0]["questions"][0][
        "group_id"
    ] = str(uuid4())
    record_cases.append(("wrong-question-group", wrong_question))

    missing_parent = deepcopy(source)
    missing_parent["sessions"][0]["question_groups"][0]["questions"][0][
        "parent_question_id"
    ] = MISSING_ID
    record_cases.append(("missing-parent", missing_parent))

    cyclic_parent = deepcopy(source)
    cyclic_question = cyclic_parent["sessions"][0]["question_groups"][0][
        "questions"
    ][0]
    cyclic_question["parent_question_id"] = cyclic_question["id"]
    record_cases.append(("cyclic-parent", cyclic_parent))

    duplicate_question = deepcopy(source)
    question_list = duplicate_question["sessions"][0]["question_groups"][0][
        "questions"
    ]
    question_list.append(deepcopy(question_list[0]))
    record_cases.append(("duplicate-question-id", duplicate_question))

    duplicate_group = deepcopy(source)
    groups = duplicate_group["sessions"][0]["question_groups"]
    groups[1]["group_no"] = groups[0]["group_no"]
    record_cases.append(("duplicate-group-number", duplicate_group))

    duplicate_turn = deepcopy(source)
    turns = duplicate_turn["sessions"][0]["transcript_turns"]
    turns[1]["sequence_no"] = turns[0]["sequence_no"]
    record_cases.append(("duplicate-turn-sequence", duplicate_turn))

    duplicate_retry = deepcopy(source)
    source_retry_question = next(
        question
        for record in duplicate_retry["sessions"]
        if record["session"]["id"] == active["id"]
        for group in record["question_groups"]
        for question in group["questions"]
        if question["retry_answers"]
    )
    source_retry_question["retry_answers"][1]["attempt_no"] = source_retry_question[
        "retry_answers"
    ][0]["attempt_no"]
    record_cases.append(("duplicate-retry-attempt", duplicate_retry))

    invalid_payloads.extend(record_cases)
    for label, payload in invalid_payloads:
        response = client.post("/api/v1/export/import", json=payload)
        assert response.status_code == 422, (label, response.text)

    malformed = client.post(
        "/api/v1/export/import",
        content="{not valid json",
        headers={"Content-Type": "application/json"},
    )
    assert malformed.status_code == 422
    empty = client.post("/api/v1/export/import")
    assert empty.status_code == 422
    assert (
        client.get(
            "/api/v1/sessions",
            params={"include_deleted": True},
        ).json()
        == baseline
    )


async def _table_counts(db: AsyncSession) -> tuple[int, ...]:
    models = (
        DefenseSession,
        TranscriptTurn,
        QuestionGroup,
        Question,
        Answer,
        ReviewTask,
        RetryAnswer,
        Reflection,
        ReviewEvent,
        ModelUsage,
    )
    counts: list[int] = []
    for model in models:
        result = await db.execute(select(func.count()).select_from(model))
        counts.append(int(result.scalar_one()))
    return tuple(counts)


def test_import_library_backup_rolls_back_all_copies_on_write_failure(
    client: TestClient,
) -> None:
    _import_session(client, "事务回滚第一场")
    _import_session(client, "事务回滚第二场")
    payload = _export_library(client)
    failing_title = "事务故意失败的第二场"
    payload["sessions"][-1]["session"]["title"] = failing_title
    backup = LibraryBackupImport.model_validate(payload)

    async def attempt_import() -> tuple[tuple[int, ...], tuple[int, ...], bool]:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            before = await _table_counts(database)
            await database.execute(
                text(
                    "CREATE TRIGGER fail_library_copy "
                    "BEFORE INSERT ON defense_sessions "
                    f"WHEN NEW.title = '{failing_title}' "
                    "BEGIN SELECT RAISE(ABORT, 'forced import failure'); END"
                )
            )
            await database.commit()
            failed = False
            try:
                await import_library_backup(database, backup)
            except Exception:
                failed = True
            after = await _table_counts(database)
            return before, after, failed
        raise AssertionError("数据库依赖未提供会话")

    before, after, failed = asyncio.run(attempt_import())
    assert failed is True
    assert after == before
