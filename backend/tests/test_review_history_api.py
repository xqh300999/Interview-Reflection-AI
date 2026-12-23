from datetime import datetime

from fastapi.testclient import TestClient

REVIEW_RAW_TEXT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你们测试了多少并发，延迟阈值是多少？\n\n"
    "用户\n10 条并发，延迟约 2 秒。"
)
MISSING_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "复习历史测试",
            "session_type": "defense",
            "raw_text": REVIEW_RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


def _questions(session: dict) -> list[dict]:
    return [
        question
        for group in session["question_groups"]
        for question in group["questions"]
    ]


def _history(client: TestClient, **params: object) -> list[dict]:
    response = client.get("/api/v1/review/history", params=params)
    assert response.status_code == 200
    return response.json()


def test_review_actions_append_history_snapshots(client: TestClient) -> None:
    session = _import_session(client)
    question = _questions(session)[0]
    question_id = question["id"]
    review_url = f"/api/v1/questions/{question_id}/review"
    assert _history(client) == []

    completed = client.post(
        review_url,
        json={"result": "completed", "self_rating": 5},
    )
    assert completed.status_code == 200
    completed_task = completed.json()
    entries = _history(client)
    assert len(entries) == 1
    entry = entries[0]
    assert entry["result"] == "completed"
    assert entry["self_rating"] == 5
    assert entry["interval_days"] == 1
    assert entry["due_at"] == completed_task["due_at"]
    assert datetime.fromisoformat(entry["reviewed_at"])
    assert entry["question"] == completed_task["question"]
    assert entry["group"] == completed_task["group"]
    assert entry["session"] == completed_task["session"]

    skipped = client.post(review_url, json={"result": "skipped"})
    assert skipped.status_code == 200
    skipped_task = skipped.json()
    pending = client.post(review_url, json={"result": "pending"})
    assert pending.status_code == 200
    pending_task = pending.json()

    entries = _history(client)
    assert [entry["result"] for entry in entries] == [
        "pending",
        "skipped",
        "completed",
    ]
    assert [entry["self_rating"] for entry in entries] == [None, None, 5]
    assert [entry["due_at"] for entry in entries] == [
        pending_task["due_at"],
        skipped_task["due_at"],
        completed_task["due_at"],
    ]
    assert len({entry["id"] for entry in entries}) == 3

    invalid = client.post(
        review_url,
        json={"result": "skipped", "self_rating": 4},
    )
    assert invalid.status_code == 422
    missing = client.post(
        f"/api/v1/questions/{MISSING_ID}/review",
        json={"result": "completed"},
    )
    assert missing.status_code == 404
    assert len(_history(client)) == 3


def test_review_history_limit_and_soft_delete_visibility(
    client: TestClient,
) -> None:
    session = _import_session(client)
    first, second = _questions(session)
    first_url = f"/api/v1/questions/{first['id']}/review"
    for payload in (
        {"result": "completed", "self_rating": 4},
        {"result": "skipped"},
        {"result": "completed", "self_rating": 5},
    ):
        assert client.post(first_url, json=payload).status_code == 200
    assert (
        client.post(
            f"/api/v1/questions/{second['id']}/review",
            json={"result": "completed"},
        ).status_code
        == 200
    )
    all_entries = _history(client)
    assert len(all_entries) == 4
    assert _history(client, limit=2) == all_entries[:2]
    assert len(_history(client, limit=50)) == 4
    assert client.get("/api/v1/review/history", params={"limit": 0}).status_code == 422
    assert client.get("/api/v1/review/history", params={"limit": 51}).status_code == 422

    group = next(
        group
        for group in session["question_groups"]
        if any(question["id"] == first["id"] for question in group["questions"])
    )
    deleted = client.delete(
        f"/api/v1/question-groups/{group['id']}/questions/{first['id']}"
    )
    assert deleted.status_code == 200
    assert [entry["question"]["id"] for entry in _history(client)] == [second["id"]]
    restored = client.post(
        f"/api/v1/question-groups/{group['id']}/questions/{first['id']}/restore"
    )
    assert restored.status_code == 200
    assert _history(client) == all_entries

    deleted_group = client.delete(f"/api/v1/question-groups/{group['id']}")
    assert deleted_group.status_code == 200
    assert all(
        entry["group"]["id"] != group["id"] for entry in _history(client)
    )
    assert (
        client.post(f"/api/v1/question-groups/{group['id']}/restore").status_code
        == 200
    )
    assert _history(client) == all_entries

    assert client.delete(f"/api/v1/sessions/{session['id']}").status_code == 200
    assert _history(client) == []
    assert (
        client.post(f"/api/v1/sessions/{session['id']}/restore").status_code
        == 200
    )
    assert _history(client) == all_entries
