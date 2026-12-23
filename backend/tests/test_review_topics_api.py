from uuid import uuid4

from fastapi.testclient import TestClient

from app.services.review_topics import summarize_review_topics

TOPIC_RAW_TEXT = (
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
            "title": "跨场次主题测试",
            "session_type": "defense",
            "raw_text": TOPIC_RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


def _topics(client: TestClient, **params: object) -> list[dict]:
    response = client.get("/api/v1/review/topics", params=params)
    assert response.status_code == 200
    return response.json()


def test_summarize_review_topics_deduplicates_and_orders() -> None:
    first_session = uuid4()
    second_session = uuid4()
    rows = [
        (["evidence", "evidence", "decision_basis"], first_session),
        (["evidence"], first_session),
        (["evidence"], second_session),
        (["mystery"], first_session),
        (["mystery"], second_session),
        (None, second_session),
        ([""], second_session),
    ]

    assert [
        (topic.code, topic.label, topic.question_count, topic.session_count)
        for topic in summarize_review_topics(rows)
    ] == [
        ("evidence", "证据核验", 3, 2),
        ("mystery", "mystery", 2, 2),
    ]
    assert [
        topic.code for topic in summarize_review_topics(rows, min_sessions=1)
    ] == ["evidence", "mystery", "decision_basis"]
    assert [topic.code for topic in summarize_review_topics(rows, limit=1)] == [
        "evidence"
    ]


def test_review_topics_require_and_count_cross_session_repetition(
    client: TestClient,
) -> None:
    first_session = _import_session(client)
    assert _topics(client) == []

    single_session_topics = _topics(client, min_sessions=1)
    assert {
        topic["code"]: topic["question_count"] for topic in single_session_topics
    } == {"decision_basis": 1, "evidence": 1, "ownership": 1}
    assert all(topic["session_count"] == 1 for topic in single_session_topics)

    _import_session(client)
    topics = _topics(client)
    assert [
        (topic["code"], topic["question_count"], topic["session_count"])
        for topic in topics
    ] == [
        ("decision_basis", 2, 2),
        ("evidence", 2, 2),
        ("ownership", 2, 2),
    ]
    assert all(topic["label"] for topic in topics)
    assert [topic["code"] for topic in _topics(client, limit=1)] == [
        "decision_basis"
    ]

    for params in ({"min_sessions": 0}, {"limit": 0}, {"limit": 21}):
        assert client.get("/api/v1/review/topics", params=params).status_code == 422

    question = next(
        question
        for group in first_session["question_groups"]
        for question in group["questions"]
        if "decision_basis" in question["intent_codes"]
    )
    group = next(
        group
        for group in first_session["question_groups"]
        if any(item["id"] == question["id"] for item in group["questions"])
    )
    deleted = client.delete(
        f"/api/v1/question-groups/{group['id']}/questions/{question['id']}"
    )
    assert deleted.status_code == 200
    assert [topic["code"] for topic in _topics(client)] == [
        "evidence",
        "ownership",
    ]

    restored = client.post(
        f"/api/v1/question-groups/{group['id']}/questions/{question['id']}/restore"
    )
    assert restored.status_code == 200
    assert len(_topics(client)) == 3

    deleted_group = client.delete(
        f"/api/v1/question-groups/{group['id']}"
    )
    assert deleted_group.status_code == 200
    assert [topic["code"] for topic in _topics(client)] == [
        "evidence",
        "ownership",
    ]
    restored_group = client.post(
        f"/api/v1/question-groups/{group['id']}/restore"
    )
    assert restored_group.status_code == 200
    assert len(_topics(client)) == 3

    deleted_session = client.delete(
        f"/api/v1/sessions/{first_session['id']}"
    )
    assert deleted_session.status_code == 200
    assert _topics(client) == []
    restored_session = client.post(
        f"/api/v1/sessions/{first_session['id']}/restore"
    )
    assert restored_session.status_code == 200
    assert len(_topics(client)) == 3
