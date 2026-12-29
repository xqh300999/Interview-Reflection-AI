import asyncio
from decimal import Decimal
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.db.session import get_db_session
from app.models.session import (
    Answer,
    DefenseSession,
    ModelUsage,
    Question,
    QuestionGroup,
    Reflection,
    RetryAnswer,
    ReviewEvent,
    ReviewTask,
    TranscriptTurn,
)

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


def _all_questions(session: dict) -> list[dict]:
    return [
        question
        for group in session["question_groups"]
        for question in group["questions"]
    ]


def _group_of(session: dict, question_id: str) -> dict:
    return next(
        group
        for group in session["question_groups"]
        if any(question["id"] == question_id for question in group["questions"])
    )


def _seed_failed_usages(client: TestClient, session_id: str) -> tuple[str, str]:
    async def seed() -> tuple[str, str]:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            linked = ModelUsage(
                session_id=UUID(session_id),
                task_type="extraction",
                provider="test-provider",
                model_name="test-model",
                input_tokens=7,
                output_tokens=0,
                estimated_cost=Decimal("0.000001"),
                latency_ms=43,
                status="failed",
                error_message="包含隐私的错误详情",
            )
            unassigned = ModelUsage(
                session_id=None,
                task_type="extraction",
                provider="test-provider",
                model_name="test-model",
                status="failed",
                error_message="未关联场次的失败记录",
            )
            database.add_all([linked, unassigned])
            await database.commit()
            await database.refresh(linked)
            await database.refresh(unassigned)
            return str(linked.id), str(unassigned.id)

    return asyncio.run(seed())


def _session_row_counts(
    client: TestClient,
    session_id: str,
    group_ids: list[str],
    question_ids: list[str],
) -> dict[str, int]:
    async def read() -> dict[str, int]:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            session_uuid = UUID(session_id)
            group_uuids = [UUID(value) for value in group_ids]
            question_uuids = [UUID(value) for value in question_ids]
            conditions = {
                "turns": (TranscriptTurn, TranscriptTurn.session_id == session_uuid),
                "groups": (
                    QuestionGroup,
                    QuestionGroup.id.in_(group_uuids),
                ),
                "questions": (Question, Question.id.in_(question_uuids)),
                "answers": (Answer, Answer.question_id.in_(question_uuids)),
                "review_tasks": (
                    ReviewTask,
                    ReviewTask.question_id.in_(question_uuids),
                ),
                "review_events": (
                    ReviewEvent,
                    ReviewEvent.question_id.in_(question_uuids),
                ),
                "retry_answers": (
                    RetryAnswer,
                    RetryAnswer.question_id.in_(question_uuids),
                ),
                "reflections": (
                    Reflection,
                    Reflection.question_id.in_(question_uuids),
                ),
                "linked_usages": (
                    ModelUsage,
                    ModelUsage.session_id == session_uuid,
                ),
                "sessions": (DefenseSession, DefenseSession.id == session_uuid),
            }
            counts = {
                "sessions": await database.scalar(
                    select(func.count())
                    .select_from(DefenseSession)
                    .where(DefenseSession.id == session_uuid)
                )
                or 0
            }
            for label, (model, condition) in conditions.items():
                counts[label] = (
                    await database.scalar(
                        select(func.count()).select_from(model).where(condition)
                    )
                    or 0
                )
            return counts

    return asyncio.run(read())


def test_purge_deleted_session_erases_content_but_keeps_usage_ledger(
    client: TestClient,
) -> None:
    session = _import_session(client, "彻底擦除测试")
    other = _import_session(client, "必须保留的另一场")
    questions = _all_questions(session)
    groups = session["question_groups"]
    group_ids = [group["id"] for group in groups]
    question_ids = [question["id"] for question in questions]
    first = questions[0]

    assert (
        client.post(
            f"/api/v1/questions/{first['id']}/review",
            json={"result": "completed", "self_rating": 4},
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/api/v1/questions/{first['id']}/retries",
            json={"answer_text": "擦除前保存的重答。"},
        ).status_code
        == 201
    )
    assert (
        client.put(
            f"/api/v1/questions/{first['id']}/reflection",
            json={"transcript": "擦除前保存的反思。"},
        ).status_code
        == 200
    )
    linked_usage_id, unassigned_usage_id = _seed_failed_usages(
        client, session["id"]
    )
    summary_before = client.get("/api/v1/model-usage/summary").json()
    failures_before = client.get("/api/v1/model-usage/failures").json()
    assert summary_before["session_count"] == 2
    assert summary_before["failed_count"] == 2
    assert any(
        item["id"] == linked_usage_id for item in failures_before["failures"]
    )

    last = questions[-1]
    last_group = _group_of(session, last["id"])
    assert (
        client.delete(
            f"/api/v1/question-groups/{last_group['id']}/questions/{last['id']}"
        ).status_code
        == 200
    )
    for group in groups:
        assert client.delete(f"/api/v1/question-groups/{group['id']}").status_code == 200

    counts_before = _session_row_counts(client, session["id"], group_ids, question_ids)
    assert counts_before["sessions"] == 1
    assert counts_before["linked_usages"] == 2
    for label in (
        "turns",
        "groups",
        "questions",
        "answers",
        "review_tasks",
        "review_events",
        "retry_answers",
        "reflections",
    ):
        assert counts_before[label] > 0, label

    assert client.delete(f"/api/v1/sessions/{session['id']}").status_code == 200
    purge_url = f"/api/v1/sessions/{session['id']}/purge"

    rejected = client.post(purge_url, json={"confirm_title": "错误的标题"})
    assert rejected.status_code == 400
    assert rejected.json()["detail"] == "场次标题不一致，未执行永久擦除。"
    assert client.post(purge_url, json={}).status_code == 422
    assert client.post(purge_url, json={"confirm_title": "   "}).status_code == 422
    assert (
        client.post(purge_url, json={"confirm_title": "x" * 201}).status_code == 422
    )
    assert _session_row_counts(client, session["id"], group_ids, question_ids) == counts_before

    purged = client.post(purge_url, json={"confirm_title": session["title"]})
    assert purged.status_code == 200
    assert purged.json() == {"session_id": session["id"], "purged": True}

    assert client.get(f"/api/v1/sessions/{session['id']}").status_code == 404
    assert (
        client.get(
            f"/api/v1/sessions/{session['id']}",
            params={"include_deleted": "true"},
        ).status_code
        == 404
    )
    assert client.post(f"/api/v1/sessions/{session['id']}/restore").status_code == 404
    assert client.post(purge_url, json={"confirm_title": session["title"]}).status_code == 404
    assert [
        item["id"]
        for item in client.get(
            "/api/v1/sessions", params={"include_deleted": "true"}
        ).json()
    ] == [other["id"]]

    counts_after = _session_row_counts(client, session["id"], group_ids, question_ids)
    assert counts_after == {label: 0 for label in counts_before}

    summary_after = client.get("/api/v1/model-usage/summary").json()
    assert summary_after["call_count"] == summary_before["call_count"]
    assert summary_after["input_tokens"] == summary_before["input_tokens"]
    assert summary_after["output_tokens"] == summary_before["output_tokens"]
    assert summary_after["estimated_cost"] == summary_before["estimated_cost"]
    assert summary_after["session_count"] == summary_before["session_count"] - 1

    failures_after = client.get("/api/v1/model-usage/failures").json()
    by_id = {item["id"]: item for item in failures_after["failures"]}
    linked = by_id[linked_usage_id]
    assert linked["session_id"] is None
    assert linked["error_message"] is None
    assert linked["input_tokens"] == 7
    assert linked["estimated_cost"] == "0.000001"
    assert by_id[unassigned_usage_id]["error_message"] == "未关联场次的失败记录"

    assert client.get(f"/api/v1/sessions/{other['id']}").status_code == 200


def test_purge_requires_a_deleted_session(client: TestClient) -> None:
    session = _import_session(client, "仍然活跃的场次")
    purge_url = f"/api/v1/sessions/{session['id']}/purge"

    active = client.post(purge_url, json={"confirm_title": session["title"]})
    assert active.status_code == 409
    assert active.json()["detail"] == "只能永久擦除已删除的场次；请先删除该场次。"
    assert client.get(f"/api/v1/sessions/{session['id']}").status_code == 200

    missing = client.post(
        f"/api/v1/sessions/{MISSING_SESSION_ID}/purge",
        json={"confirm_title": "任意标题"},
    )
    assert missing.status_code == 404
    assert missing.json()["detail"] == "复盘场次不存在。"
