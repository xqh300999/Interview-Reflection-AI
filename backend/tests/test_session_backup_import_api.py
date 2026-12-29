from copy import deepcopy
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

RAW_TEXT = (
    "用户\n我们选择模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你个人具体负责什么？\n\n"
    "用户\n我负责接口和数据库迁移。"
)
MISSING_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "备份导入测试",
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return response.json()


def _export(client: TestClient, session_id: str) -> dict:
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


def test_import_backup_restores_complete_session_as_new_copy(
    client: TestClient,
) -> None:
    source = _import_session(client)
    source_id = source["id"]
    source_group = source["question_groups"][0]
    source_question = source_group["questions"][0]
    source_question_id = source_question["id"]

    assert (
        client.put(
            f"/api/v1/sessions/{source_id}/usage/budget",
            json={"budget_limit": "12.500000"},
        ).status_code
        == 200
    )
    retry = client.post(
        f"/api/v1/questions/{source_question_id}/retries",
        json={"answer_text": "先给结论，再给证据。", "summary": "重答摘要"},
    )
    assert retry.status_code == 201
    retry_id = retry.json()["id"]
    comparison = client.patch(
        f"/api/v1/questions/{source_question_id}/retries/{retry_id}/comparison",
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
            f"/api/v1/questions/{source_question_id}/review",
            json={"result": result, "self_rating": 4 if result == "completed" else None},
        )
        assert reviewed.status_code == 200
    reflection = client.put(
        f"/api/v1/questions/{source_question_id}/reflection",
        json={
            "transcript": "我补充了取舍和验证证据。",
            "self_rating": 4,
            "key_reason": "没有先给结论。",
            "next_action": "先讲结论，再给指标。",
        },
    )
    assert reflection.status_code == 200

    assert client.delete(f"/api/v1/question-groups/{source_group['id']}").status_code == 200
    remaining_group = source["question_groups"][1]
    assert (
        client.delete(
            f"/api/v1/question-groups/{remaining_group['id']}/questions/"
            f"{remaining_group['questions'][0]['id']}"
        ).status_code
        == 200
    )

    original_export = _export(client, source_id)
    assert original_export["export_version"] == 2
    assert original_export["includes_deleted"] is True
    assert len(original_export["question_groups"]) == 2

    imported = client.post(
        "/api/v1/sessions/import-backup",
        json=original_export,
    )
    assert imported.status_code == 201, imported.text
    new_id = imported.json()["id"]
    assert new_id != source_id
    assert client.get(f"/api/v1/sessions/{source_id}").status_code == 200
    new_session = client.get(f"/api/v1/sessions/{new_id}")
    assert new_session.status_code == 200

    imported_export = _export(client, new_id)
    assert imported_export["export_version"] == 2
    assert _without_ids(
        {
            key: value
            for key, value in imported_export.items()
            if key != "exported_at"
        }
    ) == _without_ids(
        {
            key: value
            for key, value in original_export.items()
            if key != "exported_at"
        }
    )

    original_ids = _uuid_strings(original_export)
    imported_ids = _uuid_strings(imported_export)
    assert original_ids.isdisjoint(imported_ids)
    assert imported_export["session"]["id"] == new_id
    assert all(
        turn["session_id"] == new_id
        for turn in imported_export["transcript_turns"]
    )
    assert all(
        usage["session_id"] == new_id
        for usage in imported_export["model_usages"]
    )

    imported_questions = [
        question
        for group in imported_export["question_groups"]
        for question in group["questions"]
    ]
    for group in imported_export["question_groups"]:
        assert group["session_id"] == new_id
        for question in group["questions"]:
            assert question["group_id"] == group["id"]
            for retry in question["retry_answers"]:
                assert retry["question_id"] == question["id"]
            if question["answer"] is not None:
                assert question["answer"]["question_id"] == question["id"]
            if question["review_task"] is not None:
                assert question["review_task"]["question_id"] == question["id"]
            if question["reflection"] is not None:
                assert question["reflection"]["question_id"] == question["id"]
            for event in question["review_events"]:
                assert event["question_id"] == question["id"]
    for question in imported_questions:
        if question["parent_question_id"] is not None:
            assert question["parent_question_id"] in {
                item["id"] for item in imported_questions
            }

    assert client.post("/api/v1/sessions/import-backup", json=original_export).status_code == 201
    assert len(client.get("/api/v1/sessions").json()) == 3
    assert len(client.get("/api/v1/sessions", params={"include_deleted": True}).json()) == 3


def test_import_backup_rejects_invalid_files_without_writing(
    client: TestClient,
) -> None:
    source = _import_session(client)
    source_export = _export(client, source["id"])
    baseline = client.get("/api/v1/sessions", params={"include_deleted": True}).json()

    invalid_payloads: list[tuple[str, dict]] = []

    old_version = deepcopy(source_export)
    old_version["export_version"] = 1
    invalid_payloads.append(("old-version", old_version))

    invalid_payloads.append(("library-format", client.get("/api/v1/export").json()))

    deleted_session = deepcopy(source_export)
    deleted_session["session"]["deleted_at"] = "2026-12-24T10:00:00Z"
    invalid_payloads.append(("deleted-session", deleted_session))

    wrong_group = deepcopy(source_export)
    wrong_group["question_groups"][0]["session_id"] = str(uuid4())
    invalid_payloads.append(("wrong-group-session", wrong_group))

    wrong_question = deepcopy(source_export)
    wrong_question["question_groups"][0]["questions"][0]["group_id"] = str(uuid4())
    invalid_payloads.append(("wrong-question-group", wrong_question))

    missing_parent = deepcopy(source_export)
    missing_parent["question_groups"][0]["questions"][0]["parent_question_id"] = MISSING_ID
    invalid_payloads.append(("missing-parent", missing_parent))

    cyclic_parent = deepcopy(source_export)
    question = cyclic_parent["question_groups"][0]["questions"][0]
    question["parent_question_id"] = question["id"]
    invalid_payloads.append(("cyclic-parent", cyclic_parent))

    all_questions = [
        question
        for group in source_export["question_groups"]
        for question in group["questions"]
    ]
    first_question = all_questions[0]
    second_question = next(
        item for item in all_questions if item["id"] != first_question["id"]
    )
    dangling_parent = deepcopy(source_export)
    dangling_parent["question_groups"][0]["questions"][0][
        "parent_question_id"
    ] = second_question["id"]
    for group in dangling_parent["question_groups"]:
        for item in group["questions"]:
            if item["id"] == second_question["id"]:
                item["parent_question_id"] = MISSING_ID
    invalid_payloads.append(("dangling-parent-chain", dangling_parent))

    duplicate_question = deepcopy(source_export)
    duplicate_question["question_groups"][0]["questions"].append(
        deepcopy(duplicate_question["question_groups"][0]["questions"][0])
    )
    invalid_payloads.append(("duplicate-question-id", duplicate_question))

    duplicate_group = deepcopy(source_export)
    first_group_no = duplicate_group["question_groups"][0]["group_no"]
    duplicate_group["question_groups"][1]["group_no"] = first_group_no
    invalid_payloads.append(("duplicate-group-number", duplicate_group))

    unknown_field = deepcopy(source_export)
    unknown_field["unexpected"] = True
    invalid_payloads.append(("unknown-field", unknown_field))

    for label, payload in invalid_payloads:
        response = client.post("/api/v1/sessions/import-backup", json=payload)
        assert response.status_code == 422, (label, response.text)

    assert client.get("/api/v1/sessions", params={"include_deleted": True}).json() == baseline
