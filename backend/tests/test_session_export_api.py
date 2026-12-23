from fastapi.testclient import TestClient

EXPORT_RAW_TEXT = (
    "用户\n我们选择模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你个人具体负责什么？\n\n"
    "用户\n我负责接口和数据库迁移。"
)
MISSING_SESSION_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "Markdown 导出测试",
            "session_type": "defense",
            "raw_text": EXPORT_RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


def test_export_returns_active_question_cards_without_deleted_content(
    client: TestClient,
) -> None:
    session = _import_session(client)
    groups = session["question_groups"]
    assert len(groups) == 2
    deleted_group, active_group = groups
    assert client.delete(f"/api/v1/question-groups/{deleted_group['id']}").status_code == 200

    response = client.get(f"/api/v1/sessions/{session['id']}/export")

    assert response.status_code == 200
    assert response.headers["content-type"] == "text/markdown; charset=utf-8"
    assert (
        response.headers["content-disposition"]
        == f'attachment; filename="session-{session["id"]}.md"'
    )
    content = response.text
    assert content.startswith("# Markdown 导出测试\n")
    assert "> 答辩错题本 · 复盘问题卡导出" in content
    assert "- 活动问题组：1" in content
    assert "- 活动问题：1" in content
    assert f"## {active_group['group_no']}. {active_group['title']}" in content
    assert active_group["questions"][0]["question_text"] in content
    assert active_group["questions"][0]["answer"]["answer_text"] in content
    assert deleted_group["title"] not in content
    assert deleted_group["questions"][0]["question_text"] not in content
    assert deleted_group["id"] not in content
    assert active_group["id"] not in content
    assert "**回答**" in content
    assert content.endswith("\n")


def test_export_marks_missing_answer_and_keeps_empty_active_group(
    client: TestClient,
) -> None:
    session = _import_session(client)
    group = session["question_groups"][0]
    question = group["questions"][0]
    edited = client.patch(
        f"/api/v1/question-groups/{group['id']}",
        json={
            "title": "人工修订标题",
            "questions": [
                {
                    "id": question["id"],
                    "question_text": "人工修订问题？",
                    "answer_text": "",
                }
            ],
        },
    )
    assert edited.status_code == 200

    with_answer = client.get(f"/api/v1/sessions/{session['id']}/export").text
    assert "## 1. 人工修订标题" in with_answer
    assert "### 1.1 主问题（人工修订）" in with_answer
    assert "人工修订问题？" in with_answer
    assert "_（暂无回答）_" in with_answer
    assert "- 人工修订：是" in with_answer

    assert (
        client.delete(
            f"/api/v1/question-groups/{group['id']}/questions/{question['id']}"
        ).status_code
        == 200
    )
    without_question = client.get(f"/api/v1/sessions/{session['id']}/export").text
    assert "## 1. 人工修订标题" in without_question
    assert "_这个活动问题组没有活动问题。_" in without_question
    assert "人工修订问题？" not in without_question
    assert "- 活动问题：1" in without_question


def test_export_rejects_unknown_session_and_unsupported_format(
    client: TestClient,
) -> None:
    missing = client.get(f"/api/v1/sessions/{MISSING_SESSION_ID}/export")
    assert missing.status_code == 404
    assert missing.json()["detail"] == "复盘场次不存在。"

    session = _import_session(client)
    unsupported = client.get(
        f"/api/v1/sessions/{session['id']}/export",
        params={"format": "json"},
    )
    assert unsupported.status_code == 422
