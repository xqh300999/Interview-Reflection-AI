from datetime import datetime

from fastapi.testclient import TestClient

REVIEW_RAW_TEXT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你们测试了多少并发，延迟阈值是多少？\n\n"
    "用户\n10 条并发，延迟约 2 秒。"
)
STRUCTURED_RAW_TEXT = """问答记录

Q
为什么选择模块化单体？

教授 · 第 1 题

A
因为团队规模小。

Q
追问
多设备接入为什么是决定性依据？

教授 · 第 1 题

A
因为统一接入成本更低。
"""
MISSING_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient, raw_text: str = REVIEW_RAW_TEXT) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "复习队列测试",
            "session_type": "defense",
            "raw_text": raw_text,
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


def _tasks(client: TestClient, **params: object) -> list[dict]:
    response = client.get("/api/v1/review-tasks", params=params)
    assert response.status_code == 200
    return response.json()


def test_import_creates_pending_tasks_with_source_context(
    client: TestClient,
) -> None:
    session = _import_session(client)

    tasks = _tasks(client)
    questions = _questions(session)
    assert len(tasks) == len(questions) == 2
    assert len({task["question"]["id"] for task in tasks}) == 2
    assert _tasks(client, status="completed") == []

    task_by_question = {task["question"]["id"]: task for task in tasks}
    for question in questions:
        task = task_by_question[question["id"]]
        assert task["status"] == "pending"
        assert task["interval_days"] == 1
        assert task["last_reviewed_at"] is None
        assert task["last_self_rating"] is None
        assert task["question"] == {
            "id": question["id"],
            "question_text": question["question_text"],
            "question_type": question["question_type"],
            "parent_question_id": question["parent_question_id"],
            "depth": question["depth"],
            "severity": question["severity"],
            "intent_codes": question["intent_codes"],
        }
        assert task["session"] == {"id": session["id"], "title": session["title"]}
        group = next(
            group
            for group in session["question_groups"]
            if any(item["id"] == question["id"] for item in group["questions"])
        )
        assert task["group"]["id"] == group["id"]
        assert task["group"]["title"] == group["title"]
        assert task["group"]["group_no"] == group["group_no"]
        assert task["group"]["status"] == group["status"]

    severities = [task["question"]["severity"] for task in tasks]
    assert severities == sorted(severities, reverse=True)


def test_review_updates_status_rating_and_due_date(client: TestClient) -> None:
    _import_session(client)
    task = _tasks(client)[0]
    question_id = task["question"]["id"]
    review_url = f"/api/v1/questions/{question_id}/review"

    completed = client.post(
        review_url,
        json={"result": "completed", "self_rating": 5},
    )
    assert completed.status_code == 200
    completed_task = completed.json()
    assert completed_task["id"] == task["id"]
    assert completed_task["status"] == "completed"
    assert completed_task["last_self_rating"] == 5
    assert completed_task["last_reviewed_at"] is not None
    assert datetime.fromisoformat(completed_task["due_at"]) > datetime.fromisoformat(
        completed_task["last_reviewed_at"]
    )
    assert [item["id"] for item in _tasks(client, status="completed")] == [
        task["id"]
    ]
    assert len(_tasks(client, status="pending")) == 1

    requeued_after_completed = client.post(review_url, json={"result": "pending"})
    assert requeued_after_completed.status_code == 200
    assert requeued_after_completed.json()["status"] == "pending"
    assert requeued_after_completed.json()["last_self_rating"] == 5
    assert (
        requeued_after_completed.json()["last_reviewed_at"]
        == completed_task["last_reviewed_at"]
    )

    skipped = client.post(review_url, json={"result": "skipped"})
    assert skipped.status_code == 200
    assert skipped.json()["status"] == "skipped"
    assert skipped.json()["last_self_rating"] is None
    assert skipped.json()["last_reviewed_at"] is not None

    requeued = client.post(review_url, json={"result": "pending"})
    assert requeued.status_code == 200
    assert requeued.json()["status"] == "pending"
    assert requeued.json()["last_reviewed_at"] == skipped.json()["last_reviewed_at"]
    assert len(_tasks(client, status="pending")) == 2


def test_review_rejects_invalid_updates_and_missing_question(
    client: TestClient,
) -> None:
    session = _import_session(client)
    question = _questions(session)[0]
    review_url = f"/api/v1/questions/{question['id']}/review"

    for payload in (
        {"result": "completed", "self_rating": 0},
        {"result": "completed", "self_rating": 6},
        {"result": "skipped", "self_rating": 4},
        {"result": "pending", "self_rating": 3},
        {"result": "mastered"},
    ):
        assert client.post(review_url, json=payload).status_code == 422

    missing = client.post(
        f"/api/v1/questions/{MISSING_ID}/review",
        json={"result": "completed"},
    )
    assert missing.status_code == 404
    assert missing.json()["detail"] == "问题不存在或已删除。"


def test_review_queue_filters_follow_up_question_type(client: TestClient) -> None:
    session = _import_session(client, STRUCTURED_RAW_TEXT)
    questions = _questions(session)
    assert len(questions) == 2
    assert [question["question_type"] for question in questions] == [
        "main",
        "follow_up",
    ]

    follow_up_tasks = _tasks(client, question_type="follow_up")
    assert len(follow_up_tasks) == 1
    assert follow_up_tasks[0]["question"]["id"] == questions[1]["id"]
    assert follow_up_tasks[0]["question"]["parent_question_id"] == questions[0]["id"]
    assert len(_tasks(client, question_type="main")) == 1
    assert len(_tasks(client, min_severity="4")) == 2
    assert _tasks(client, min_severity="5") == []
    assert len(
        _tasks(client, status="pending", question_type="follow_up")
    ) == 1
    invalid_severity = client.get(
        "/api/v1/review-tasks",
        params={"min_severity": "0"},
    )
    assert invalid_severity.status_code == 422


def test_review_queue_hides_soft_deleted_question_until_restored(
    client: TestClient,
) -> None:
    session = _import_session(client)
    group = session["question_groups"][0]
    question = group["questions"][0]
    task_id = next(
        task["id"]
        for task in _tasks(client)
        if task["question"]["id"] == question["id"]
    )
    assert (
        client.post(
            f"/api/v1/questions/{question['id']}/review",
            json={"result": "skipped"},
        ).status_code
        == 200
    )

    deleted = client.delete(
        f"/api/v1/question-groups/{group['id']}/questions/{question['id']}"
    )
    assert deleted.status_code == 200
    assert all(
        task["question"]["id"] != question["id"] for task in _tasks(client)
    )
    assert (
        client.post(
            f"/api/v1/questions/{question['id']}/review",
            json={"result": "completed"},
        ).status_code
        == 404
    )

    restored = client.post(
        f"/api/v1/question-groups/{group['id']}/questions/{question['id']}/restore"
    )
    assert restored.status_code == 200
    restored_task = next(
        task
        for task in _tasks(client)
        if task["question"]["id"] == question["id"]
    )
    assert restored_task["id"] == task_id
    assert restored_task["status"] == "skipped"

    deleted_group = client.delete(f"/api/v1/question-groups/{group['id']}")
    assert deleted_group.status_code == 200
    tasks_after_group_delete = _tasks(client)
    assert all(
        task["group"]["id"] != group["id"] for task in tasks_after_group_delete
    )
    assert all(
        task["question"]["id"] != question["id"] for task in tasks_after_group_delete
    )
    restored_group = client.post(
        f"/api/v1/question-groups/{group['id']}/restore"
    )
    assert restored_group.status_code == 200
    restored_after_group_task = next(
        task
        for task in _tasks(client)
        if task["question"]["id"] == question["id"]
    )
    assert restored_after_group_task["id"] == task_id
    assert restored_after_group_task["status"] == "skipped"
