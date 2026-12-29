from fastapi.testclient import TestClient

RAW_TEXT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你们测试了多少并发，延迟阈值是多少？\n\n"
    "用户\n10 条并发，延迟约 2 秒。"
)
MISSING_SESSION_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient, title: str) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": title,
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


def _comparison() -> dict:
    return {
        "conclusion": {
            "assessment": "better",
            "note": "补充了判断依据。",
            "helpful": True,
        },
        "evidence": {
            "assessment": "same",
            "note": "证据没有变化。",
            "helpful": False,
        },
        "boundary": {
            "assessment": "same",
            "note": "仍保留了原有边界。",
            "helpful": False,
        },
    }


def test_delete_and_restore_session_keeps_evidence_and_blocks_child_routes(
    client: TestClient,
) -> None:
    session = _import_session(client, "整场删除测试")
    other_session = _import_session(client, "保留的另一场")
    group = session["question_groups"][0]
    question = group["questions"][0]
    original_task = next(
        task
        for task in client.get("/api/v1/review-tasks").json()
        if task["question"]["id"] == question["id"]
    )
    completed = client.post(
        f"/api/v1/questions/{question['id']}/review",
        json={"result": "completed", "self_rating": 4},
    )
    assert completed.status_code == 200
    retry_response = client.post(
        f"/api/v1/questions/{question['id']}/retries",
        json={"answer_text": "删除前保存的重答。"},
    )
    assert retry_response.status_code == 201
    retry = retry_response.json()

    deleted = client.delete(f"/api/v1/sessions/{session['id']}")
    assert deleted.status_code == 200
    deleted_session = deleted.json()
    assert deleted_session["deleted_at"] is not None
    assert deleted_session["title"] == "整场删除测试"
    assert deleted_session["question_groups"] == session["question_groups"]

    repeated = client.delete(f"/api/v1/sessions/{session['id']}")
    assert repeated.status_code == 200
    assert repeated.json()["deleted_at"] == deleted_session["deleted_at"]

    active_sessions = client.get("/api/v1/sessions").json()
    assert [item["id"] for item in active_sessions] == [other_session["id"]]
    all_sessions = client.get(
        "/api/v1/sessions",
        params={"include_deleted": "true"},
    ).json()
    sessions_by_id = {item["id"]: item for item in all_sessions}
    assert set(sessions_by_id) == {session["id"], other_session["id"]}
    assert sessions_by_id[session["id"]]["deleted_at"] == deleted_session["deleted_at"]
    assert sessions_by_id[other_session["id"]]["deleted_at"] is None

    detail_url = f"/api/v1/sessions/{session['id']}"
    for params in ({}, {"include_deleted": "true"}):
        assert client.get(detail_url, params=params).status_code == 404
    assert client.get(f"{detail_url}/export").status_code == 404

    group_url = f"/api/v1/question-groups/{group['id']}"
    assert client.patch(group_url, json={"title": "不应写入"}).status_code == 404
    assert client.delete(group_url).status_code == 404
    assert client.post(f"{group_url}/restore").status_code == 404
    question_url = f"{group_url}/questions/{question['id']}"
    assert client.delete(question_url).status_code == 404
    assert client.post(f"{question_url}/restore").status_code == 404

    review_url = f"/api/v1/questions/{question['id']}/review"
    assert client.post(review_url, json={"result": "pending"}).status_code == 404
    retries_url = f"/api/v1/questions/{question['id']}/retries"
    assert client.get(retries_url).status_code == 404
    assert (
        client.post(retries_url, json={"answer_text": "删除后不应保存。"}).status_code
        == 404
    )
    comparison_url = f"{retries_url}/{retry['id']}/comparison"
    assert client.patch(comparison_url, json=_comparison()).status_code == 404

    active_tasks = client.get("/api/v1/review-tasks").json()
    assert len(active_tasks) == 2
    assert {task["session"]["id"] for task in active_tasks} == {other_session["id"]}

    missing = client.delete(f"/api/v1/sessions/{MISSING_SESSION_ID}")
    assert missing.status_code == 404
    assert missing.json()["detail"] == "复盘场次不存在。"
    missing_restore = client.post(f"/api/v1/sessions/{MISSING_SESSION_ID}/restore")
    assert missing_restore.status_code == 404
    assert missing_restore.json()["detail"] == "复盘场次不存在。"

    restored = client.post(f"{detail_url}/restore")
    assert restored.status_code == 200
    assert restored.json() == session
    assert {
        item["id"] for item in client.get("/api/v1/sessions").json()
    } == {other_session["id"], session["id"]}

    restored_task = next(
        task
        for task in client.get("/api/v1/review-tasks").json()
        if task["question"]["id"] == question["id"]
    )
    assert restored_task["id"] == original_task["id"]
    assert restored_task["status"] == "completed"
    assert restored_task["last_self_rating"] == 4
    workspace = client.get(retries_url)
    assert workspace.status_code == 200
    assert [item["id"] for item in workspace.json()["retries"]] == [retry["id"]]

    edited = client.patch(group_url, json={"title": "恢复后可编辑"})
    assert edited.status_code == 200
    assert edited.json()["title"] == "恢复后可编辑"
    repeated_restore = client.post(f"{detail_url}/restore")
    assert repeated_restore.status_code == 200
    assert repeated_restore.json()["deleted_at"] is None


def test_restore_session_does_not_resurrect_a_previously_deleted_group(
    client: TestClient,
) -> None:
    session = _import_session(client, "保留子项删除状态")
    deleted_group, active_group = session["question_groups"]
    assert (
        client.delete(f"/api/v1/question-groups/{deleted_group['id']}").status_code
        == 200
    )
    assert client.delete(f"/api/v1/sessions/{session['id']}").status_code == 200

    restored = client.post(f"/api/v1/sessions/{session['id']}/restore")
    assert restored.status_code == 200
    assert [group["id"] for group in restored.json()["question_groups"]] == [
        active_group["id"]
    ]

    detail = client.get(f"/api/v1/sessions/{session['id']}")
    assert detail.status_code == 200
    assert [group["id"] for group in detail.json()["question_groups"]] == [
        active_group["id"]
    ]
    with_deleted = client.get(
        f"/api/v1/sessions/{session['id']}",
        params={"include_deleted": "true"},
    )
    assert with_deleted.status_code == 200
    deleted_group_in_detail = next(
        group
        for group in with_deleted.json()["question_groups"]
        if group["id"] == deleted_group["id"]
    )
    assert deleted_group_in_detail["deleted_at"] is not None
    assert deleted_group_in_detail["questions"] == deleted_group["questions"]

    group_restore = client.post(f"/api/v1/question-groups/{deleted_group['id']}/restore")
    assert group_restore.status_code == 200
    assert [group["id"] for group in group_restore.json()["questions"]] == [
        deleted_group["questions"][0]["id"]
    ]
