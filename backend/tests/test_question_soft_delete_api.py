from fastapi.testclient import TestClient

THREAD_RAW_TEXT = """问答记录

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


def _import_thread(client: TestClient, title: str = "单题删除恢复测试") -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": title,
            "session_type": "defense",
            "raw_text": THREAD_RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    detail = client.get(f"/api/v1/sessions/{response.json()['id']}")
    assert detail.status_code == 200
    return detail.json()


def _question_url(group: dict, question: dict) -> str:
    return f"/api/v1/question-groups/{group['id']}/questions/{question['id']}"


def _without_state_timestamps(question: dict) -> dict:
    return {
        key: value
        for key, value in question.items()
        if key not in {"updated_at", "deleted_at"}
    }


def test_import_sets_parent_question_ids_for_linear_thread(client: TestClient) -> None:
    session = _import_thread(client)
    group = session["question_groups"][0]
    main, follow_up = group["questions"]

    assert main["depth"] == 0
    assert main["parent_question_id"] is None
    assert main["deleted_at"] is None
    assert follow_up["depth"] == 1
    assert follow_up["parent_question_id"] == main["id"]
    assert follow_up["deleted_at"] is None


def test_delete_leaf_question_then_restore_preserves_content(
    client: TestClient,
) -> None:
    session = _import_thread(client)
    group = session["question_groups"][0]
    main, follow_up = group["questions"]
    follow_up_url = _question_url(group, follow_up)
    group_url = f"/api/v1/question-groups/{group['id']}"
    session_url = f"/api/v1/sessions/{session['id']}"

    response = client.delete(follow_up_url)
    assert response.status_code == 200
    deleted_group = response.json()
    assert deleted_group["deleted_at"] is None
    assert deleted_group["updated_at"] != group["updated_at"]
    assert deleted_group["is_user_edited"] is False
    assert [question["id"] for question in deleted_group["questions"]] == [
        main["id"],
        follow_up["id"],
    ]
    deleted_question = deleted_group["questions"][1]
    assert deleted_question["deleted_at"] is not None
    assert deleted_question["updated_at"] != follow_up["updated_at"]
    assert deleted_question["is_user_edited"] is False
    assert deleted_question["answer"] == follow_up["answer"]
    assert _without_state_timestamps(deleted_question) == _without_state_timestamps(
        follow_up
    )

    default_detail = client.get(session_url)
    assert default_detail.status_code == 200
    assert [
        question["id"]
        for question in default_detail.json()["question_groups"][0]["questions"]
    ] == [main["id"]]
    with_deleted = client.get(session_url, params={"include_deleted": "true"})
    assert with_deleted.status_code == 200
    listed_deleted = with_deleted.json()["question_groups"][0]["questions"][1]
    assert listed_deleted["deleted_at"] == deleted_question["deleted_at"]
    assert listed_deleted["answer"] == follow_up["answer"]

    blocked_edit = client.patch(
        group_url,
        json={
            "title": "不应保存的标题",
            "questions": [
                {
                    "id": follow_up["id"],
                    "answer_text": "不应写入的回答",
                }
            ],
        },
    )
    assert blocked_edit.status_code == 409
    assert blocked_edit.json()["detail"] == "问题已删除，请先恢复后再编辑。"
    unchanged = client.get(
        session_url, params={"include_deleted": "true"}
    ).json()["question_groups"][0]
    assert unchanged["title"] == group["title"]
    assert unchanged["questions"][1]["deleted_at"] == deleted_question["deleted_at"]
    assert unchanged["questions"][1]["answer"] == follow_up["answer"]

    repeated_delete = client.delete(follow_up_url)
    assert repeated_delete.status_code == 200
    assert repeated_delete.json()["updated_at"] == deleted_group["updated_at"]
    assert (
        repeated_delete.json()["questions"][1]["updated_at"]
        == deleted_question["updated_at"]
    )

    restored_response = client.post(f"{follow_up_url}/restore")
    assert restored_response.status_code == 200
    restored_group = restored_response.json()
    restored_question = restored_group["questions"][1]
    assert restored_question["deleted_at"] is None
    assert restored_question["updated_at"] != deleted_question["updated_at"]
    assert restored_question["is_user_edited"] is False
    assert restored_group["updated_at"] != deleted_group["updated_at"]
    assert _without_state_timestamps(restored_question) == _without_state_timestamps(
        follow_up
    )

    repeated_restore = client.post(f"{follow_up_url}/restore")
    assert repeated_restore.status_code == 200
    assert repeated_restore.json()["updated_at"] == restored_group["updated_at"]
    assert (
        repeated_restore.json()["questions"][1]["updated_at"]
        == restored_question["updated_at"]
    )
    assert [
        question["id"]
        for question in client.get(session_url).json()["question_groups"][0]["questions"]
    ] == [main["id"], follow_up["id"]]


def test_delete_follow_up_first_and_restore_parent_first(client: TestClient) -> None:
    session = _import_thread(client)
    group = session["question_groups"][0]
    main, follow_up = group["questions"]
    main_url = _question_url(group, main)
    follow_up_url = _question_url(group, follow_up)
    session_url = f"/api/v1/sessions/{session['id']}"

    blocked_parent_delete = client.delete(main_url)
    assert blocked_parent_delete.status_code == 409
    assert (
        blocked_parent_delete.json()["detail"]
        == "该问题仍有未删除的追问，请先删除追问。"
    )

    assert client.delete(follow_up_url).status_code == 200
    deleted_parent = client.delete(main_url)
    assert deleted_parent.status_code == 200
    assert all(
        question["deleted_at"] is not None
        for question in deleted_parent.json()["questions"]
    )
    hidden_detail = client.get(session_url)
    assert hidden_detail.status_code == 200
    hidden_groups = hidden_detail.json()["question_groups"]
    assert len(hidden_groups) == 1
    assert hidden_groups[0]["deleted_at"] is None
    assert hidden_groups[0]["questions"] == []

    blocked_restore = client.post(f"{follow_up_url}/restore")
    assert blocked_restore.status_code == 409
    assert blocked_restore.json()["detail"] == "请先恢复上一级问题。"

    title_update = client.patch(
        f"/api/v1/question-groups/{group['id']}",
        json={"title": "空组仍可编辑标题"},
    )
    assert title_update.status_code == 200
    assert title_update.json()["title"] == "空组仍可编辑标题"
    assert all(
        question["deleted_at"] is not None
        for question in title_update.json()["questions"]
    )

    assert client.post(f"{main_url}/restore").status_code == 200
    restored = client.post(f"{follow_up_url}/restore")
    assert restored.status_code == 200
    assert all(
        question["deleted_at"] is None for question in restored.json()["questions"]
    )
    visible = client.get(session_url).json()["question_groups"][0]
    assert [question["id"] for question in visible["questions"]] == [
        main["id"],
        follow_up["id"],
    ]


def test_question_operations_are_scoped_to_group_and_require_active_group(
    client: TestClient,
) -> None:
    first = _import_thread(client, "第一场")
    second = _import_thread(client, "第二场")
    group = first["question_groups"][0]
    main = group["questions"][0]
    foreign_question = second["question_groups"][0]["questions"][0]
    foreign_url = _question_url(group, foreign_question)

    wrong_question = client.delete(foreign_url)
    assert wrong_question.status_code == 404
    assert wrong_question.json()["detail"] == "问题不存在或不属于该问题组。"
    missing_question = client.post(f"{_question_url(group, {'id': MISSING_ID})}/restore")
    assert missing_question.status_code == 404
    assert missing_question.json()["detail"] == "问题不存在或不属于该问题组。"
    missing_group = client.delete(
        f"/api/v1/question-groups/{MISSING_ID}/questions/{main['id']}"
    )
    assert missing_group.status_code == 404
    assert missing_group.json()["detail"] == "问题组不存在。"

    group_url = f"/api/v1/question-groups/{group['id']}"
    assert client.delete(group_url).status_code == 200
    blocked_by_deleted_group = client.delete(_question_url(group, main))
    assert blocked_by_deleted_group.status_code == 404
    assert blocked_by_deleted_group.json()["detail"] == "问题组不存在。"
    assert client.post(f"{group_url}/restore").status_code == 200

    with_deleted = client.get(
        f"/api/v1/sessions/{first['id']}",
        params={"include_deleted": "true"},
    ).json()
    assert len(with_deleted["question_groups"][0]["questions"]) == 2
    assert client.delete(_question_url(group, main)).status_code == 409
