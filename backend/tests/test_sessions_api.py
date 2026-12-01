from fastapi.testclient import TestClient


def test_preview_text_returns_turn_statistics(client: TestClient) -> None:
    response = client.post(
        "/api/v1/sessions/preview-text",
        json={
            "raw_text": "用户\n我们的项目采用模块化单体。\n\n教授\n为什么不用微服务？",
            "language": "zh-CN",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["total_turns"] == 2
    assert payload["question_turns"] == 1
    assert payload["speaker_labels"] == ["用户", "教授"]


def test_preview_text_rejects_unknown_format(client: TestClient) -> None:
    response = client.post(
        "/api/v1/sessions/preview-text",
        json={"raw_text": "没有角色标签的普通文本"},
    )

    assert response.status_code == 422


def test_import_session_persists_question_groups(client: TestClient) -> None:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "模块化单体答辩复盘",
            "session_type": "defense",
            "raw_text": (
                "用户\n我们的项目采用模块化单体。\n\n"
                "AI 评审\n为什么没有选择微服务？\n\n"
                "用户\n因为团队规模小，当前更需要本地事务一致性。"
            ),
            "language": "zh-CN",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["title"] == "模块化单体答辩复盘"
    assert len(payload["question_groups"]) == 1
    assert payload["question_groups"][0]["questions"][0]["intent_codes"] == [
        "decision_basis"
    ]
    assert payload["question_groups"][0]["questions"][0]["answer"]["answer_text"].startswith(
        "因为团队规模小"
    )

    session_id = payload["id"]
    detail_response = client.get(f"/api/v1/sessions/{session_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["id"] == session_id

    list_response = client.get("/api/v1/sessions")
    assert list_response.status_code == 200
    assert list_response.json()[0]["id"] == session_id
