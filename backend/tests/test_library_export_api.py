import re

from fastapi.testclient import TestClient

LIBRARY_EXPORT_RAW_TEXT = (
    "用户\n我们选择模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你个人具体负责什么？\n\n"
    "用户\n我负责接口和数据库迁移。"
)


def _import_session(client: TestClient, title: str) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": title,
            "session_type": "defense",
            "raw_text": LIBRARY_EXPORT_RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


def test_library_export_without_sessions_is_an_empty_backup(
    client: TestClient,
) -> None:
    response = client.get("/api/v1/export")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json; charset=utf-8"
    assert re.fullmatch(
        r'attachment; filename="interview-reflection-export-\d{8}T\d{6}Z.json"',
        response.headers["content-disposition"],
    )
    payload = response.json()
    assert payload["export_version"] == 2
    assert payload["exported_at"].endswith("Z")
    assert payload["includes_deleted_sessions"] is True
    assert payload["session_count"] == 0
    assert payload["sessions"] == []
    assert set(payload) == {
        "export_version",
        "exported_at",
        "includes_deleted_sessions",
        "session_count",
        "sessions",
    }


def test_library_export_includes_deleted_sessions_and_matches_single_export(
    client: TestClient,
) -> None:
    active_session = _import_session(client, "全库导出活动场次")
    deleted_session = _import_session(client, "全库导出已删除场次")
    deleted_group, _ = active_session["question_groups"]
    active_question = deleted_group["questions"][0]
    assert (
        client.put(
            f"/api/v1/questions/{active_question['id']}/reflection",
            json={"transcript": "全库备份应带上的反思。"},
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/api/v1/questions/{active_question['id']}/review",
            json={"result": "completed", "self_rating": 5},
        ).status_code
        == 200
    )
    assert (
        client.delete(
            f"/api/v1/question-groups/{deleted_group['id']}"
        ).status_code
        == 200
    )
    assert (
        client.delete(
            f"/api/v1/sessions/{deleted_session['id']}"
        ).status_code
        == 200
    )

    response = client.get("/api/v1/export")

    assert response.status_code == 200
    payload = response.json()
    assert payload["export_version"] == 2
    assert payload["exported_at"].endswith("Z")
    assert payload["includes_deleted_sessions"] is True
    assert payload["session_count"] == 2
    assert {
        record["session"]["id"] for record in payload["sessions"]
    } == {active_session["id"], deleted_session["id"]}
    order_keys = [
        (record["session"]["created_at"], record["session"]["id"])
        for record in payload["sessions"]
    ]
    assert order_keys == sorted(order_keys, reverse=True)

    active_record = next(
        record
        for record in payload["sessions"]
        if record["session"]["id"] == active_session["id"]
    )
    assert set(active_record) == {
        "session",
        "transcript_turns",
        "question_groups",
        "model_usages",
        "diagnosis",
    }
    assert active_record["session"]["raw_text"] == LIBRARY_EXPORT_RAW_TEXT
    assert active_record["session"]["deleted_at"] is None
    assert len(active_record["transcript_turns"]) == 5
    assert active_record["question_groups"][0]["id"] == deleted_group["id"]
    assert active_record["question_groups"][0]["deleted_at"] is not None
    exported_question = active_record["question_groups"][0]["questions"][0]
    assert exported_question["reflection"]["transcript"] == "全库备份应带上的反思。"
    assert exported_question["review_events"][0]["result"] == "completed"
    single_export = client.get(
        f"/api/v1/sessions/{active_session['id']}/export",
        params={"format": "json"},
    ).json()
    assert active_record == {
        key: single_export[key]
        for key in (
            "session",
            "transcript_turns",
            "question_groups",
            "model_usages",
            "diagnosis",
        )
    }

    deleted_record = next(
        record
        for record in payload["sessions"]
        if record["session"]["id"] == deleted_session["id"]
    )
    assert deleted_record["session"]["deleted_at"] is not None
    assert deleted_record["session"]["title"] == "全库导出已删除场次"
    assert "DATABASE_URL" not in response.text
    assert '"api_key"' not in response.text


def test_library_export_can_exclude_deleted_sessions_but_keeps_deleted_children(
    client: TestClient,
) -> None:
    active_session = _import_session(client, "仅活动场次导出")
    deleted_session = _import_session(client, "不纳入的已删除场次")
    deleted_group, _ = active_session["question_groups"]
    assert (
        client.delete(
            f"/api/v1/question-groups/{deleted_group['id']}"
        ).status_code
        == 200
    )
    assert (
        client.delete(
            f"/api/v1/sessions/{deleted_session['id']}"
        ).status_code
        == 200
    )

    response = client.get("/api/v1/export", params={"include_deleted": "false"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["includes_deleted_sessions"] is False
    assert payload["session_count"] == 1
    assert [record["session"]["id"] for record in payload["sessions"]] == [
        active_session["id"]
    ]
    exported_session = payload["sessions"][0]
    assert exported_session["question_groups"][0]["id"] == deleted_group["id"]
    assert exported_session["question_groups"][0]["deleted_at"] is not None
    assert len(exported_session["question_groups"]) == 2


def test_library_export_rejects_an_invalid_include_deleted_value(
    client: TestClient,
) -> None:
    response = client.get("/api/v1/export", params={"include_deleted": "maybe"})

    assert response.status_code == 422
