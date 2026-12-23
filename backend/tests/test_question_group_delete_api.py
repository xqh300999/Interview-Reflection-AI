from fastapi.testclient import TestClient

TWO_GROUP_RAW_TEXT = (
    "用户\n我们选择模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队小，先保证本地事务一致性。\n\n"
    "AI 评审\n你个人具体负责什么？\n\n"
    "用户\n我负责接口和数据库迁移。"
)
MISSING_GROUP_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient, title: str = "删除恢复测试") -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": title,
            "session_type": "defense",
            "raw_text": TWO_GROUP_RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    detail = client.get(f"/api/v1/sessions/{response.json()['id']}")
    assert detail.status_code == 200
    return detail.json()


def _without_state_timestamps(group: dict) -> dict:
    return {key: value for key, value in group.items() if key not in {"updated_at", "deleted_at"}}


def test_delete_hides_group_then_restore_returns_it_unchanged(
    client: TestClient,
) -> None:
    session = _import_session(client)
    groups = session["question_groups"]
    assert len(groups) == 2
    assert all(group["deleted_at"] is None for group in groups)
    first, second = groups
    group_url = f"/api/v1/question-groups/{first['id']}"
    session_url = f"/api/v1/sessions/{session['id']}"

    deleted_response = client.delete(group_url)
    assert deleted_response.status_code == 200
    deleted = deleted_response.json()
    assert deleted["deleted_at"] is not None
    assert deleted["updated_at"] != first["updated_at"]
    assert deleted["is_user_edited"] is False
    assert _without_state_timestamps(deleted) == _without_state_timestamps(first)

    default_detail = client.get(session_url).json()
    assert [group["id"] for group in default_detail["question_groups"]] == [second["id"]]
    with_deleted = client.get(
        session_url,
        params={"include_deleted": "true"},
    ).json()
    assert [group["id"] for group in with_deleted["question_groups"]] == [
        first["id"],
        second["id"],
    ]
    listed_deleted = with_deleted["question_groups"][0]
    assert listed_deleted["deleted_at"] == deleted["deleted_at"]
    assert listed_deleted["questions"] == first["questions"]

    blocked_edit = client.patch(group_url, json={"title": "已删除后不应保存"})
    assert blocked_edit.status_code == 404
    assert blocked_edit.json()["detail"] == "问题组不存在。"

    repeated_delete = client.delete(group_url)
    assert repeated_delete.status_code == 200
    assert repeated_delete.json()["deleted_at"] == deleted["deleted_at"]
    assert repeated_delete.json()["updated_at"] == deleted["updated_at"]

    restored_response = client.post(f"{group_url}/restore")
    assert restored_response.status_code == 200
    restored = restored_response.json()
    assert restored["deleted_at"] is None
    assert restored["updated_at"] != deleted["updated_at"]
    assert restored["is_user_edited"] is False
    assert _without_state_timestamps(restored) == _without_state_timestamps(first)

    repeated_restore = client.post(f"{group_url}/restore")
    assert repeated_restore.status_code == 200
    assert repeated_restore.json()["deleted_at"] is None
    assert repeated_restore.json()["updated_at"] == restored["updated_at"]

    restored_detail = client.get(session_url).json()
    assert [group["id"] for group in restored_detail["question_groups"]] == [
        first["id"],
        second["id"],
    ]


def test_delete_and_restore_preserve_manual_edit_marks(client: TestClient) -> None:
    session = _import_session(client)
    group = session["question_groups"][0]
    question = group["questions"][0]
    answer = question["answer"]
    group_url = f"/api/v1/question-groups/{group['id']}"

    edited_response = client.patch(
        group_url,
        json={
            "title": "人工修订后的问题组",
            "questions": [
                {
                    "id": question["id"],
                    "question_text": "人工修订后的问题？",
                    "answer_text": "人工补录的回答。",
                }
            ],
        },
    )
    assert edited_response.status_code == 200
    edited = edited_response.json()
    assert edited["is_user_edited"] is True
    assert edited["questions"][0]["is_user_edited"] is True
    assert edited["questions"][0]["answer"]["is_user_edited"] is True

    deleted = client.delete(group_url)
    assert deleted.status_code == 200
    assert deleted.json()["is_user_edited"] is True
    assert deleted.json()["questions"][0]["is_user_edited"] is True
    assert deleted.json()["questions"][0]["answer"]["is_user_edited"] is True
    assert deleted.json()["questions"][0]["question_text"] == "人工修订后的问题？"
    assert deleted.json()["questions"][0]["answer"]["answer_text"] == "人工补录的回答。"
    assert deleted.json()["updated_at"] != edited["updated_at"]

    restored = client.post(f"{group_url}/restore")
    assert restored.status_code == 200
    assert restored.json()["deleted_at"] is None
    assert restored.json()["is_user_edited"] is True
    assert restored.json()["questions"][0]["is_user_edited"] is True
    assert restored.json()["questions"][0]["answer"]["is_user_edited"] is True
    assert restored.json()["questions"][0]["answer"]["source_turn_no"] == (
        answer["source_turn_no"]
    )
    assert restored.json()["updated_at"] != deleted.json()["updated_at"]


def test_soft_delete_is_scoped_to_one_session(client: TestClient) -> None:
    first_session = _import_session(client, "第一场")
    second_session = _import_session(client, "第二场")
    deleted_group = first_session["question_groups"][0]

    response = client.delete(f"/api/v1/question-groups/{deleted_group['id']}")
    assert response.status_code == 200

    first_default = client.get(f"/api/v1/sessions/{first_session['id']}").json()
    second_default = client.get(f"/api/v1/sessions/{second_session['id']}").json()
    assert len(first_default["question_groups"]) == 1
    assert [group["id"] for group in second_default["question_groups"]] == [
        group["id"] for group in second_session["question_groups"]
    ]
    assert all(group["deleted_at"] is None for group in second_default["question_groups"])


def test_delete_and_restore_return_404_for_unknown_group(client: TestClient) -> None:
    deleted = client.delete(f"/api/v1/question-groups/{MISSING_GROUP_ID}")
    restored = client.post(f"/api/v1/question-groups/{MISSING_GROUP_ID}/restore")

    assert deleted.status_code == 404
    assert deleted.json()["detail"] == "问题组不存在。"
    assert restored.status_code == 404
    assert restored.json()["detail"] == "问题组不存在。"


def test_session_with_only_deleted_groups_remains_readable(client: TestClient) -> None:
    session = _import_session(client)
    for group in session["question_groups"]:
        response = client.delete(f"/api/v1/question-groups/{group['id']}")
        assert response.status_code == 200

    session_url = f"/api/v1/sessions/{session['id']}"
    default_detail = client.get(session_url)
    assert default_detail.status_code == 200
    assert default_detail.json()["question_groups"] == []

    with_deleted = client.get(session_url, params={"include_deleted": "true"})
    assert with_deleted.status_code == 200
    assert len(with_deleted.json()["question_groups"]) == 2
    assert all(group["deleted_at"] is not None for group in with_deleted.json()["question_groups"])
