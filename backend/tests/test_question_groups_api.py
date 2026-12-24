from fastapi.testclient import TestClient

SESSION_RAW_TEXT = (
    "用户\n我们的项目采用模块化单体。\n\n"
    "AI 评审\n为什么没有选择微服务？\n\n"
    "用户\n因为团队规模小，当前更需要本地事务一致性。"
)


def _import_session(client: TestClient, title: str = "可编辑问题卡测试") -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": title,
            "session_type": "defense",
            "raw_text": SESSION_RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    detail = client.get(f"/api/v1/sessions/{response.json()['id']}")
    assert detail.status_code == 200
    return detail.json()


def test_question_cards_start_unmodified(client: TestClient) -> None:
    session = _import_session(client)
    group = session["question_groups"][0]
    question = group["questions"][0]
    answer = question["answer"]

    assert group["is_user_edited"] is False
    assert group["updated_at"]
    assert question["is_user_edited"] is False
    assert question["updated_at"]
    assert answer["is_user_edited"] is False
    assert answer["updated_at"]


def test_patch_group_title_question_and_answer(client: TestClient) -> None:
    session = _import_session(client)
    group = session["question_groups"][0]
    question = group["questions"][0]
    answer = question["answer"]
    question_id = question["id"]

    response = client.patch(
        f"/api/v1/question-groups/{group['id']}",
        json={
            "title": "  项目选型与团队约束  ",
            "questions": [
                {
                    "id": question_id,
                    "question_text": "  为什么没有采用微服务架构？  ",
                    "answer_text": "  团队规模小，当前更需要本地事务一致性。  ",
                }
            ],
        },
    )

    assert response.status_code == 200
    updated_group = response.json()
    updated_question = updated_group["questions"][0]
    updated_answer = updated_question["answer"]
    assert updated_group["title"] == "项目选型与团队约束"
    assert updated_group["is_user_edited"] is True
    assert updated_group["updated_at"] != group["updated_at"]
    assert updated_question["question_text"] == "为什么没有采用微服务架构？"
    assert updated_question["is_user_edited"] is True
    assert updated_question["updated_at"] != question["updated_at"]
    assert updated_answer["answer_text"] == (
        "团队规模小，当前更需要本地事务一致性。"
    )
    assert updated_answer["is_user_edited"] is True
    assert updated_answer["updated_at"] != answer["updated_at"]

    # Only the explicitly edited text, edit marks, and timestamps change.
    assert updated_group["severity"] == group["severity"]
    assert updated_group["status"] == group["status"]
    for field in (
        "source_turn_no",
        "depth",
        "asker_role",
        "question_type",
        "intent_codes",
        "severity",
    ):
        assert updated_question[field] == question[field]
    assert updated_answer["source_turn_no"] == answer["source_turn_no"]
    assert updated_answer["summary"] == answer["summary"]

    detail = client.get(f"/api/v1/sessions/{session['id']}")
    assert detail.status_code == 200
    saved_group = detail.json()["question_groups"][0]
    assert saved_group["title"] == updated_group["title"]
    assert saved_group["questions"][0]["question_text"] == (
        updated_question["question_text"]
    )
    assert saved_group["questions"][0]["answer"]["answer_text"] == (
        updated_answer["answer_text"]
    )


def test_patch_question_intent_codes_and_severity(client: TestClient) -> None:
    session = _import_session(client, "考察方向与严重度编辑")
    group = session["question_groups"][0]
    question = group["questions"][0]
    answer = question["answer"]
    group_url = f"/api/v1/question-groups/{group['id']}"

    response = client.patch(
        group_url,
        json={
            "questions": [
                {
                    "id": question["id"],
                    "intent_codes": [
                        " evidence ",
                        "operations",
                        "evidence",
                        "failure_boundary",
                    ],
                    "severity": 5,
                }
            ]
        },
    )

    assert response.status_code == 200
    updated_group = response.json()
    updated_question = updated_group["questions"][0]
    assert updated_question["intent_codes"] == [
        "evidence",
        "operations",
        "failure_boundary",
    ]
    assert updated_question["severity"] == 5
    assert updated_question["is_user_edited"] is True
    assert updated_question["updated_at"] != question["updated_at"]
    assert updated_group["updated_at"] != group["updated_at"]
    assert updated_question["question_text"] == question["question_text"]
    assert updated_question["answer"] == answer
    assert updated_group["title"] == group["title"]
    assert updated_group["severity"] == group["severity"]

    detail = client.get(f"/api/v1/sessions/{session['id']}")
    assert detail.status_code == 200
    saved = detail.json()["question_groups"][0]["questions"][0]
    assert saved["intent_codes"] == updated_question["intent_codes"]
    assert saved["severity"] == 5

    reordered = client.patch(
        group_url,
        json={
            "questions": [
                {
                    "id": question["id"],
                    "intent_codes": ["failure_boundary", "evidence", "operations"],
                    "severity": 5,
                }
            ]
        },
    )
    assert reordered.status_code == 200
    assert reordered.json()["updated_at"] == updated_group["updated_at"]
    assert reordered.json()["questions"][0]["updated_at"] == (
        updated_question["updated_at"]
    )


def test_patch_question_type_and_review_filter(client: TestClient) -> None:
    session = _import_session(client, "问题类型纠错")
    group = session["question_groups"][0]
    question = group["questions"][0]
    url = f"/api/v1/question-groups/{group['id']}"

    response = client.patch(
        url,
        json={
            "questions": [
                {
                    "id": question["id"],
                    "question_type": "clarification",
                }
            ]
        },
    )

    assert response.status_code == 200
    updated_group = response.json()
    updated_question = updated_group["questions"][0]
    assert updated_question["question_type"] == "clarification"
    assert updated_question["is_user_edited"] is True
    assert updated_question["updated_at"] != question["updated_at"]
    assert updated_group["updated_at"] != group["updated_at"]
    assert updated_question["question_text"] == question["question_text"]
    assert updated_question["parent_question_id"] == question["parent_question_id"]
    assert updated_question["depth"] == question["depth"]
    assert updated_question["intent_codes"] == question["intent_codes"]
    assert updated_question["severity"] == question["severity"]
    assert updated_question["answer"] == question["answer"]

    detail = client.get(f"/api/v1/sessions/{session['id']}")
    assert detail.status_code == 200
    saved_question = detail.json()["question_groups"][0]["questions"][0]
    assert saved_question["question_type"] == "clarification"
    assert saved_question["is_user_edited"] is True

    tasks = client.get(
        "/api/v1/review-tasks",
        params={"question_type": "clarification"},
    )
    assert tasks.status_code == 200
    assert [task["question"]["id"] for task in tasks.json()] == [question["id"]]

    same_type = client.patch(
        url,
        json={"questions": [{"id": question["id"], "question_type": "clarification"}]},
    )
    assert same_type.status_code == 200
    unchanged = same_type.json()
    assert unchanged["updated_at"] == updated_group["updated_at"]
    assert unchanged["questions"][0]["updated_at"] == updated_question["updated_at"]


def test_patch_unchanged_intent_codes_and_severity_are_noop(
    client: TestClient,
) -> None:
    session = _import_session(client, "分类与严重度无变化")
    group = session["question_groups"][0]
    question = group["questions"][0]

    response = client.patch(
        f"/api/v1/question-groups/{group['id']}",
        json={
            "questions": [
                {
                    "id": question["id"],
                    "intent_codes": question["intent_codes"],
                    "severity": question["severity"],
                }
            ]
        },
    )

    assert response.status_code == 200
    unchanged_group = response.json()
    assert unchanged_group["is_user_edited"] is False
    assert unchanged_group["updated_at"] == group["updated_at"]
    unchanged_question = unchanged_group["questions"][0]
    assert unchanged_question["is_user_edited"] is False
    assert unchanged_question["updated_at"] == question["updated_at"]


def test_patch_adds_answer_for_unanswered_question_and_can_clear_it(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "补充回答测试",
            "session_type": "defense",
            "raw_text": "AI 评审\n请说明你个人的具体贡献？",
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    session = response.json()
    group = session["question_groups"][0]
    question = group["questions"][0]
    assert question["answer"] is None
    question_id = question["id"]
    group_url = f"/api/v1/question-groups/{group['id']}"

    added = client.patch(
        group_url,
        json={"questions": [{"id": question_id, "answer_text": "  我负责后端接口。  "}]},
    )
    assert added.status_code == 200
    added_question = added.json()["questions"][0]
    added_answer = added_question["answer"]
    assert added_answer is not None
    assert added_answer["source_turn_no"] is None
    assert added_answer["answer_text"] == "我负责后端接口。"
    assert added_answer["summary"] is None
    assert added_answer["is_user_edited"] is True
    assert added_question["is_user_edited"] is False
    assert added_question["question_text"] == question["question_text"]

    cleared = client.patch(
        group_url,
        json={"questions": [{"id": question_id, "answer_text": "   "}]},
    )
    assert cleared.status_code == 200
    cleared_question = cleared.json()["questions"][0]
    assert cleared_question["answer"]["answer_text"] is None
    assert cleared_question["answer"]["is_user_edited"] is True
    assert cleared_question["answer"]["source_turn_no"] is None
    assert cleared_question["is_user_edited"] is False


def test_patch_rejects_question_from_another_group_atomically(
    client: TestClient,
) -> None:
    first = _import_session(client, "第一场")
    second = _import_session(client, "第二场")
    first_group = first["question_groups"][0]
    first_question = first_group["questions"][0]
    foreign_question = second["question_groups"][0]["questions"][0]

    response = client.patch(
        f"/api/v1/question-groups/{first_group['id']}",
        json={
            "title": "这份标题不应保存",
            "questions": [
                {
                    "id": first_question["id"],
                    "question_text": "这段问题文本不应保存",
                },
                {
                    "id": foreign_question["id"],
                    "question_text": "跨组问题不应被修改",
                },
            ],
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "问题不存在或不属于该问题组。"
    detail = client.get(f"/api/v1/sessions/{first['id']}")
    assert detail.status_code == 200
    unchanged = detail.json()["question_groups"][0]
    assert unchanged["title"] == first_group["title"]
    assert unchanged["is_user_edited"] is False
    assert unchanged["questions"][0]["question_text"] == first_question["question_text"]
    assert unchanged["questions"][0]["is_user_edited"] is False

    second_detail = client.get(f"/api/v1/sessions/{second['id']}")
    assert second_detail.status_code == 200
    foreign_detail = second_detail.json()["question_groups"][0]["questions"][0]
    assert foreign_detail["question_text"] == foreign_question["question_text"]
    assert foreign_detail["is_user_edited"] is False


def test_patch_returns_404_for_unknown_group(client: TestClient) -> None:
    response = client.patch(
        "/api/v1/question-groups/00000000-0000-0000-0000-000000000000",
        json={"title": "不存在的组"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "问题组不存在。"


def test_patch_rejects_invalid_or_incomplete_requests(client: TestClient) -> None:
    session = _import_session(client)
    group = session["question_groups"][0]
    question_id = group["questions"][0]["id"]
    url = f"/api/v1/question-groups/{group['id']}"

    invalid_payloads = [
        {},
        {"title": "   "},
        {"questions": []},
        {"questions": [{"id": question_id}]},
        {"questions": [{"id": question_id, "question_text": "   "}]},
        {"questions": [{"id": question_id, "intent_codes": []}]},
        {"questions": [{"id": question_id, "intent_codes": ["not_a_tag"]}]},
        {"questions": [{"id": question_id, "intent_codes": ["evidence", " "]}]},
        {"questions": [{"id": question_id, "question_type": "unknown"}]},
        {"questions": [{"id": question_id, "question_type": " main "}]},
        {"questions": [{"id": question_id, "severity": 0}]},
        {"questions": [{"id": question_id, "severity": 6}]},
        {
            "questions": [
                {"id": question_id, "question_text": "第一次"},
                {"id": question_id, "question_text": "第二次"},
            ]
        },
    ]
    for payload in invalid_payloads:
        response = client.patch(url, json=payload)
        assert response.status_code == 422, payload

    detail = client.get(f"/api/v1/sessions/{session['id']}")
    assert detail.status_code == 200
    unchanged = detail.json()["question_groups"][0]
    assert unchanged["title"] == group["title"]
    assert unchanged["is_user_edited"] is False
    assert unchanged["questions"][0]["question_text"] == (
        group["questions"][0]["question_text"]
    )
    assert unchanged["questions"][0]["is_user_edited"] is False


def test_patch_noop_does_not_mark_card_as_edited(client: TestClient) -> None:
    session = _import_session(client)
    group = session["question_groups"][0]
    question = group["questions"][0]
    answer = question["answer"]

    response = client.patch(
        f"/api/v1/question-groups/{group['id']}",
        json={
            "title": group["title"],
            "questions": [
                {
                    "id": question["id"],
                    "question_text": question["question_text"],
                    "answer_text": answer["answer_text"],
                }
            ],
        },
    )

    assert response.status_code == 200
    unchanged_group = response.json()
    assert unchanged_group["is_user_edited"] is False
    assert unchanged_group["updated_at"] == group["updated_at"]
    unchanged_question = unchanged_group["questions"][0]
    assert unchanged_question["is_user_edited"] is False
    assert unchanged_question["updated_at"] == question["updated_at"]
    unchanged_answer = unchanged_question["answer"]
    assert unchanged_answer["is_user_edited"] is False
    assert unchanged_answer["updated_at"] == answer["updated_at"]
