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
        params={"format": "yaml"},
    )
    assert unsupported.status_code == 422


def test_json_export_is_a_complete_snapshot_with_deleted_records(
    client: TestClient,
) -> None:
    session = _import_session(client)
    deleted_group, remaining_group = session["question_groups"]
    question = deleted_group["questions"][0]
    retry = client.post(
        f"/api/v1/questions/{question['id']}/retries",
        json={"answer_text": "重答中先给结论，再说明证据和边界。", "summary": "重答摘要"},
    )
    assert retry.status_code == 201
    retry_answer = retry.json()
    comparison = client.patch(
        f"/api/v1/questions/{question['id']}/retries/"
        f"{retry_answer['id']}/comparison",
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
    reviewed = client.post(
        f"/api/v1/questions/{question['id']}/review",
        json={"result": "completed", "self_rating": 4},
    )
    assert reviewed.status_code == 200
    reflection = client.put(
        f"/api/v1/questions/{question['id']}/reflection",
        json={
            "transcript": "我补充了取舍和验证证据。",
            "self_rating": 4,
            "key_reason": "没有先给结论。",
            "next_action": "先讲结论，再给指标。",
        },
    )
    assert reflection.status_code == 200
    for result in ("skipped", "pending"):
        response = client.post(
            f"/api/v1/questions/{question['id']}/review",
            json={"result": result},
        )
        assert response.status_code == 200
    assert (
        client.post(
            f"/api/v1/questions/{question['id']}/review",
            json={"result": "completed", "self_rating": 4},
        ).status_code
        == 200
    )

    remaining_question = remaining_group["questions"][0]
    deleted_question = client.delete(
        f"/api/v1/question-groups/{remaining_group['id']}/questions/"
        f"{remaining_question['id']}"
    )
    assert deleted_question.status_code == 200
    assert (
        client.delete(f"/api/v1/question-groups/{deleted_group['id']}").status_code
        == 200
    )

    response = client.get(
        f"/api/v1/sessions/{session['id']}/export",
        params={"format": "json"},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json; charset=utf-8"
    assert (
        response.headers["content-disposition"]
        == f'attachment; filename="session-{session["id"]}.json"'
    )
    payload = response.json()
    assert payload["export_version"] == 2
    assert payload["includes_deleted"] is True
    assert payload["exported_at"].endswith("Z")
    assert set(payload) == {
        "export_version",
        "exported_at",
        "includes_deleted",
        "session",
        "transcript_turns",
        "question_groups",
        "model_usages",
        "diagnosis",
    }
    assert payload["session"]["id"] == session["id"]
    assert payload["session"]["raw_text"] == EXPORT_RAW_TEXT
    assert payload["session"]["deleted_at"] is None
    assert payload["session"]["budget_limit"] is None
    assert len(payload["transcript_turns"]) == 5
    first_turn = payload["transcript_turns"][0]
    assert first_turn["speaker_role"] == "user"
    assert first_turn["speaker_label"] == "用户"
    assert first_turn["sequence_no"] == 1
    assert first_turn["text"] in EXPORT_RAW_TEXT

    exported_groups = {group["id"]: group for group in payload["question_groups"]}
    exported_group = exported_groups[deleted_group["id"]]
    assert exported_group["deleted_at"] is not None
    assert exported_group["title"] == deleted_group["title"]
    exported_question = exported_group["questions"][0]
    assert exported_question["id"] == question["id"]
    assert exported_question["question_text"] == question["question_text"]
    assert exported_question["answer"]["answer_text"] == question["answer"]["answer_text"]
    assert exported_question["review_task"]["status"] == "completed"
    assert exported_question["review_task"]["last_self_rating"] == 4
    assert len(exported_question["retry_answers"]) == 1
    exported_retry = exported_question["retry_answers"][0]
    assert exported_retry["answer_text"] == "重答中先给结论，再说明证据和边界。"
    assert exported_retry["summary"] == "重答摘要"
    assert exported_retry["comparison"]["conclusion"] == {
        "assessment": "better",
        "note": "先给结论。",
        "helpful": True,
    }
    exported_reflection = exported_question["reflection"]
    assert exported_reflection["question_id"] == question["id"]
    assert exported_reflection["transcript"] == "我补充了取舍和验证证据。"
    assert exported_reflection["self_rating"] == 4
    assert exported_reflection["key_reason"] == "没有先给结论。"
    assert exported_reflection["next_action"] == "先讲结论，再给指标。"
    assert exported_reflection["audio_reference"] is None
    assert exported_reflection["created_at"].endswith("Z")
    assert exported_reflection["updated_at"].endswith("Z")
    exported_events = exported_question["review_events"]
    assert sorted(event["result"] for event in exported_events) == [
        "completed",
        "completed",
        "pending",
        "skipped",
    ]
    assert [
        event["self_rating"]
        for event in exported_events
        if event["result"] == "completed"
    ] == [4, 4]
    assert all(
        event["self_rating"] is None
        for event in exported_events
        if event["result"] != "completed"
    )
    assert all(event["due_at"].endswith("Z") for event in exported_events)
    assert all(event["reviewed_at"].endswith("Z") for event in exported_events)
    assert all(
        event["question_id"] == question["id"]
        for event in exported_question["review_events"]
    )
    review_order = [
        (event["reviewed_at"], event["id"])
        for event in exported_question["review_events"]
    ]
    assert review_order == sorted(review_order)

    exported_deleted_question = next(
        item
        for item in exported_groups[remaining_group["id"]]["questions"]
        if item["id"] == remaining_question["id"]
    )
    assert exported_deleted_question["deleted_at"] is not None
    assert exported_deleted_question["reflection"] is None
    assert exported_deleted_question["review_events"] == []
    assert len(payload["model_usages"]) >= 1
    assert {usage["session_id"] for usage in payload["model_usages"]} == {
        session["id"]
    }
    assert isinstance(payload["model_usages"][0]["estimated_cost"], str)
    assert "DATABASE_URL" not in response.text
    assert '"api_key"' not in response.text


def test_json_export_requires_an_active_session(client: TestClient) -> None:
    session = _import_session(client)
    assert client.delete(f"/api/v1/sessions/{session['id']}").status_code == 200

    response = client.get(
        f"/api/v1/sessions/{session['id']}/export",
        params={"format": "json"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "复盘场次不存在。"
