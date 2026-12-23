from fastapi.testclient import TestClient

RETRY_RAW_TEXT = (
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
            "title": "重答测试",
            "session_type": "defense",
            "raw_text": RETRY_RAW_TEXT,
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


def _workspace(client: TestClient, question_id: str) -> dict:
    response = client.get(f"/api/v1/questions/{question_id}/retries")
    assert response.status_code == 200
    return response.json()


def _comparison() -> dict:
    return {
        "conclusion": {
            "assessment": "better",
            "note": "先说明故障边界，再给结论。",
            "helpful": True,
        },
        "evidence": {
            "assessment": "same",
            "note": "仍然只用了同一个并发数字。",
            "helpful": False,
        },
        "boundary": {
            "assessment": "worse",
            "note": "新增了没有依据的承诺。",
            "helpful": False,
        },
    }


def test_retry_workspace_and_sequential_attempts(client: TestClient) -> None:
    session = _import_session(client)
    question = _questions(session)[0]
    group = next(
        group
        for group in session["question_groups"]
        if any(item["id"] == question["id"] for item in group["questions"])
    )
    url = f"/api/v1/questions/{question['id']}/retries"

    workspace = _workspace(client, question["id"])
    assert workspace["question"] == {
        "id": question["id"],
        "question_text": question["question_text"],
        "question_type": question["question_type"],
        "severity": question["severity"],
    }
    assert workspace["group"] == {
        "id": group["id"],
        "group_no": group["group_no"],
        "title": group["title"],
    }
    assert workspace["session"] == {
        "id": session["id"],
        "title": session["title"],
    }
    assert workspace["original_answer_text"] == question["answer"]["answer_text"]
    assert workspace["retries"] == []

    first = client.post(
        url,
        json={
            "answer_text": "  第一次重答：会区分设备和服务器。  ",
            "summary": "  补上故障边界。 ",
        },
    )
    assert first.status_code == 201
    first_answer = first.json()
    assert first_answer["question_id"] == question["id"]
    assert first_answer["attempt_no"] == 1
    assert first_answer["answer_text"] == "第一次重答：会区分设备和服务器。"
    assert first_answer["summary"] == "补上故障边界。"
    assert first_answer["comparison"] is None
    assert first_answer["audio_reference"] is None
    assert first_answer["created_at"] is not None
    assert first_answer["updated_at"] is not None

    second = client.post(url, json={"answer_text": "第二次重答：补充恢复时间。"})
    assert second.status_code == 201
    second_answer = second.json()
    assert second_answer["attempt_no"] == 2
    assert second_answer["summary"] is None

    saved = _workspace(client, question["id"])["retries"]
    assert [retry["attempt_no"] for retry in saved] == [1, 2]
    assert [retry["id"] for retry in saved] == [
        first_answer["id"],
        second_answer["id"],
    ]
    assert (
        client.post(url, json={"answer_text": "   "}).status_code
        == 422
    )
    assert client.post(url, json={"answer_text": "x" * 50_001}).status_code == 422
    assert client.get(f"/api/v1/questions/{MISSING_ID}/retries").status_code == 404
    assert (
        client.post(
            f"/api/v1/questions/{MISSING_ID}/retries",
            json={"answer_text": "不存在的题目。"},
        ).status_code
        == 404
    )


def test_comparison_requires_all_dimensions_and_helpful_note(
    client: TestClient,
) -> None:
    session = _import_session(client)
    question = _questions(session)[0]
    workspace_url = f"/api/v1/questions/{question['id']}/retries"
    retry = client.post(
        workspace_url,
        json={"answer_text": "先给结论，再说证据和边界。"},
    ).json()
    comparison_url = (
        f"/api/v1/questions/{question['id']}/retries/"
        f"{retry['id']}/comparison"
    )

    for payload in (
        {},
        {"conclusion": _comparison()["conclusion"]},
        {
            **_comparison(),
            "conclusion": {"assessment": "great", "note": "", "helpful": False},
        },
        {
            **_comparison(),
            "conclusion": {"assessment": "better", "note": "   ", "helpful": True},
        },
        {
            **_comparison(),
            "conclusion": {
                "assessment": "better",
                "note": "x" * 501,
                "helpful": True,
            },
        },
    ):
        assert client.patch(comparison_url, json=payload).status_code == 422

    payload = _comparison()
    saved = client.patch(comparison_url, json=payload)
    assert saved.status_code == 200
    assert saved.json()["comparison"] == payload
    assert saved.json()["id"] == retry["id"]
    assert saved.json()["attempt_no"] == 1
    assert saved.json()["answer_text"] == retry["answer_text"]
    assert _workspace(client, question["id"])["retries"][0]["comparison"] == payload

    assert (
        client.patch(
            f"/api/v1/questions/{question['id']}/retries/{MISSING_ID}/comparison",
            json=payload,
        ).status_code
        == 404
    )
    other_question = _questions(session)[1]
    assert (
        client.patch(
            f"/api/v1/questions/{other_question['id']}/retries/"
            f"{retry['id']}/comparison",
            json=payload,
        ).status_code
        == 404
    )


def test_retries_hide_when_question_is_soft_deleted_and_survive_restore(
    client: TestClient,
) -> None:
    session = _import_session(client)
    group = session["question_groups"][0]
    question = group["questions"][0]
    retry = client.post(
        f"/api/v1/questions/{question['id']}/retries",
        json={"answer_text": "第一次重答。"},
    ).json()
    comparison = _comparison()
    assert (
        client.patch(
            f"/api/v1/questions/{question['id']}/retries/"
            f"{retry['id']}/comparison",
            json=comparison,
        ).status_code
        == 200
    )

    assert (
        client.delete(
            f"/api/v1/question-groups/{group['id']}/questions/{question['id']}"
        ).status_code
        == 200
    )
    assert (
        client.get(f"/api/v1/questions/{question['id']}/retries").status_code
        == 404
    )
    assert (
        client.post(
            f"/api/v1/questions/{question['id']}/retries",
            json={"answer_text": "被删除时的重答。"},
        ).status_code
        == 404
    )
    assert (
        client.patch(
            f"/api/v1/questions/{question['id']}/retries/"
            f"{retry['id']}/comparison",
            json=comparison,
        ).status_code
        == 404
    )

    assert (
        client.post(
            f"/api/v1/question-groups/{group['id']}/questions/"
            f"{question['id']}/restore"
        ).status_code
        == 200
    )
    restored = _workspace(client, question["id"])
    assert len(restored["retries"]) == 1
    assert restored["retries"][0]["id"] == retry["id"]
    assert restored["retries"][0]["comparison"] == comparison
    assert (
        client.post(
            f"/api/v1/questions/{question['id']}/retries",
            json={"answer_text": "恢复后的第二次重答。"},
        ).json()["attempt_no"]
        == 2
    )

    assert (
        client.delete(f"/api/v1/question-groups/{group['id']}").status_code
        == 200
    )
    assert (
        client.get(f"/api/v1/questions/{question['id']}/retries").status_code
        == 404
    )
    assert (
        client.post(f"/api/v1/question-groups/{group['id']}/restore").status_code
        == 200
    )
    assert len(_workspace(client, question["id"])["retries"]) == 2
