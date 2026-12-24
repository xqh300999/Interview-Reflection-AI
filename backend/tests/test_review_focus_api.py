from uuid import uuid4

from fastapi.testclient import TestClient

from app.services.review_focus import summarize_review_focus

FOCUS_RAW_TEXT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你们测试了多少并发，延迟阈值是多少？\n\n"
    "用户\n10 条并发，延迟约 2 秒。"
)


def _import_session(client: TestClient) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "复习重点测试",
            "session_type": "defense",
            "raw_text": FOCUS_RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return response.json()


def _focus(client: TestClient, **params: object) -> list[dict]:
    response = client.get("/api/v1/review/focus", params=params)
    assert response.status_code == 200
    return response.json()


def test_summarize_review_focus_deduplicates_and_ranks() -> None:
    first_session = uuid4()
    second_session = uuid4()
    third_session = uuid4()
    rows = [
        (["evidence", "evidence", "decision_basis"], "pending", 5, first_session),
        (["evidence"], "completed", 5, second_session),
        (["evidence"], "skipped", 3, second_session),
        (["ownership"], "pending", 4, first_session),
        (["ownership"], "pending", 4, second_session),
        (["theory"], "completed", 5, first_session),
        (["mystery"], "pending", 3, third_session),
        (None, "pending", 5, first_session),
        ([""], "pending", 5, first_session),
    ]

    assert [
        (
            item.code,
            item.label,
            item.question_count,
            item.pending_count,
            item.skipped_count,
            item.completed_count,
            item.unmastered_count,
            item.high_severity_unmastered_count,
            item.session_count,
        )
        for item in summarize_review_focus(rows)
    ] == [
        ("ownership", "个人贡献", 2, 2, 0, 0, 2, 2, 2),
        ("evidence", "证据核验", 3, 1, 1, 1, 2, 1, 2),
        ("decision_basis", "决策依据", 1, 1, 0, 0, 1, 1, 1),
        ("mystery", "mystery", 1, 1, 0, 0, 1, 0, 1),
    ]
    assert [item.code for item in summarize_review_focus(rows, limit=1)] == [
        "ownership"
    ]


def test_review_focus_tracks_status_and_validates_limit(client: TestClient) -> None:
    assert _focus(client) == []

    _import_session(client)
    tasks = client.get("/api/v1/review-tasks").json()
    assert len(tasks) == 2
    assert [item["code"] for item in _focus(client)] == [
        "decision_basis",
        "evidence",
        "ownership",
    ]
    assert all(
        item["pending_count"] == 1
        and item["unmastered_count"] == 1
        and item["high_severity_unmastered_count"] == 1
        and item["session_count"] == 1
        for item in _focus(client)
    )
    assert [item["code"] for item in _focus(client, limit=2)] == [
        "decision_basis",
        "evidence",
    ]
    for limit in (0, 21):
        assert (
            client.get("/api/v1/review/focus", params={"limit": limit}).status_code
            == 422
        )

    decision_task = next(
        task
        for task in tasks
        if "decision_basis" in task["question"]["intent_codes"]
    )
    completed = client.post(
        f"/api/v1/questions/{decision_task['question']['id']}/review",
        json={"result": "completed", "self_rating": 3},
    )
    assert completed.status_code == 200
    assert [item["code"] for item in _focus(client)] == ["evidence", "ownership"]

    other_task = next(task for task in tasks if task["id"] != decision_task["id"])
    skipped = client.post(
        f"/api/v1/questions/{other_task['question']['id']}/review",
        json={"result": "skipped"},
    )
    assert skipped.status_code == 200
    assert [
        (
            item["code"],
            item["pending_count"],
            item["skipped_count"],
            item["completed_count"],
            item["unmastered_count"],
            item["high_severity_unmastered_count"],
        )
        for item in _focus(client)
    ] == [
        ("evidence", 0, 1, 0, 1, 1),
        ("ownership", 0, 1, 0, 1, 1),
    ]
