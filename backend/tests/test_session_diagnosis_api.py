import asyncio
from decimal import Decimal
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import get_settings
from app.db.session import get_db_session
from app.models.session import IdempotencyRecord
from app.providers.base import SessionDiagnosisError
from app.providers.schemas import (
    DiagnosisInput,
    DiagnosisPayload,
    DiagnosisQuestionDraft,
    SessionDiagnosisResult,
)
from app.services.diagnosis_validation import validate_diagnosis_payload

RAW_TEXT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队很小，先保证本地事务一致性。\n\n"
    "AI 评审\n你们怎么验证延迟目标？\n\n"
    "用户\n用脱敏样本做了 10 并发压测。"
)


def _static_result(diagnosis_input: DiagnosisInput) -> SessionDiagnosisResult:
    return SessionDiagnosisResult(
        provider="bailian",
        model_name="diagnosis-test-model",
        summary="已按当前问题逐条给出诊断。",
        strengths=["保留了原始回答。"],
        priority_gaps=["证据还不够具体。"],
        next_actions=["补一个可核对的指标。"],
        questions=[
            DiagnosisQuestionDraft(
                question_ref=index,
                gap_kind="missing_theory",
                gap="缺少可核对的证据。",
                next_step="补充一个指标或测试结果。",
                intent_codes=["theory"],
                severity=2,
            )
            for index in range(1, len(diagnosis_input.questions) + 1)
        ],
        input_tokens=321,
        output_tokens=123,
        estimated_cost=Decimal("0.000456"),
        latency_ms=37,
    )


class _StaticDiagnoser:
    provider_name = "bailian"
    model_name = "diagnosis-test-model"

    def __init__(self) -> None:
        self.calls = 0
        self.last_input: DiagnosisInput | None = None

    async def diagnose(
        self,
        diagnosis_input: DiagnosisInput,
    ) -> SessionDiagnosisResult:
        self.calls += 1
        self.last_input = diagnosis_input
        return _static_result(diagnosis_input)


class _FlakyDiagnoser(_StaticDiagnoser):
    async def diagnose(
        self,
        diagnosis_input: DiagnosisInput,
    ) -> SessionDiagnosisResult:
        self.calls += 1
        if self.calls == 1:
            raise SessionDiagnosisError("模型服务暂时不可用，请稍后重试。")
        self.last_input = diagnosis_input
        return _static_result(diagnosis_input)


def _import_session(client: TestClient, title: str = "AI 诊断测试") -> dict[str, Any]:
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
    detail = client.get(f"/api/v1/sessions/{response.json()['id']}")
    assert detail.status_code == 200
    return detail.json()


def _questions(session: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        question
        for group in session["question_groups"]
        for question in group["questions"]
    ]


def _diagnose(
    client: TestClient,
    session_id: str,
    key: str | None = None,
) -> Any:
    headers = {"Idempotency-Key": key} if key is not None else None
    return client.post(
        f"/api/v1/sessions/{session_id}/diagnose",
        headers=headers,
    )


def _review_tasks(client: TestClient, session_id: str) -> list[dict[str, Any]]:
    response = client.get("/api/v1/review-tasks")
    assert response.status_code == 200
    return [
        task
        for task in response.json()
        if task["session"]["id"] == session_id
    ]


def _usage(client: TestClient, session_id: str) -> dict[str, Any]:
    response = client.get(f"/api/v1/sessions/{session_id}/usage")
    assert response.status_code == 200
    return response.json()


def _records(client: TestClient, key: str) -> list[IdempotencyRecord]:
    async def read() -> list[IdempotencyRecord]:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            result = await database.execute(
                select(IdempotencyRecord)
                .where(IdempotencyRecord.key == key)
                .order_by(IdempotencyRecord.created_at)
            )
            return list(result.scalars())
        return []

    return asyncio.run(read())


def test_diagnose_applies_result_usage_and_review_enrollment(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    diagnoser = _StaticDiagnoser()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_session_diagnoser",
        lambda settings: diagnoser,
    )
    session = _import_session(client)
    session_id = session["id"]
    before = _review_tasks(client, session_id)

    assert session["diagnosis"] is None
    assert before

    response = _diagnose(client, session_id)

    assert response.status_code == 200
    body = response.json()
    diagnosis = body["diagnosis"]
    assert diagnosis["summary"] == "已按当前问题逐条给出诊断。"
    assert diagnosis["provider"] == "bailian"
    assert diagnosis["model_name"] == "diagnosis-test-model"
    assert diagnosis["input_tokens"] == 321
    assert diagnosis["output_tokens"] == 123
    assert diagnosis["estimated_cost"] == "0.000456"
    assert diagnosis["latency_ms"] == 37
    assert diagnosis["review_tasks_created"] == 0

    active_questions = _questions(body)
    assert diagnoser.calls == 1
    assert diagnoser.last_input is not None
    assert len(diagnoser.last_input.questions) == len(active_questions)
    assert {
        finding["question_id"] for finding in diagnosis["question_findings"]
    } == {question["id"] for question in active_questions}
    assert all(
        question["intent_codes"] == ["theory"] and question["severity"] == 2
        for question in active_questions
    )
    assert len(_review_tasks(client, session_id)) == len(before)

    usage = _usage(client, session_id)
    assert usage["call_count"] == 2
    assert usage["failed_count"] == 0
    diagnosis_calls = [
        call for call in usage["calls"] if call["task_type"] == "diagnosis"
    ]
    assert len(diagnosis_calls) == 1
    assert diagnosis_calls[0]["input_tokens"] == 321
    assert diagnosis_calls[0]["output_tokens"] == 123
    assert diagnosis_calls[0]["estimated_cost"] == "0.000456"

    listed = client.get("/api/v1/sessions").json()
    item = next(entry for entry in listed if entry["id"] == session_id)
    assert item["diagnosis"]["summary"] == "已按当前问题逐条给出诊断。"
    detail = client.get(f"/api/v1/sessions/{session_id}").json()
    assert detail["diagnosis"]["summary"] == diagnosis["summary"]


def test_diagnose_preserves_user_edits_and_skips_deleted_questions(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    diagnoser = _StaticDiagnoser()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_session_diagnoser",
        lambda settings: diagnoser,
    )
    session = _import_session(client)
    session_id = session["id"]
    groups = session["question_groups"]
    edited_group = groups[0]
    edited_question = edited_group["questions"][0]
    remaining_group = groups[1]
    deleted_question = remaining_group["questions"][0]
    edited_question_id = edited_question["id"]

    edited = client.patch(
        f"/api/v1/question-groups/{edited_group['id']}",
        json={
            "questions": [
                {
                    "id": edited_question_id,
                    "question_text": "为什么选择模块化单体而不是微服务？",
                    "intent_codes": ["operations"],
                    "severity": 1,
                }
            ]
        },
    )
    assert edited.status_code == 200
    edited_question = next(
        question
        for question in edited.json()["questions"]
        if question["id"] == edited_question_id
    )
    assert edited_question["is_user_edited"] is True

    deleted = client.delete(
        f"/api/v1/question-groups/{remaining_group['id']}"
        f"/questions/{deleted_question['id']}"
    )
    assert deleted.status_code == 200

    response = _diagnose(client, session_id)

    assert response.status_code == 200
    body = response.json()
    findings = body["diagnosis"]["question_findings"]
    assert [finding["question_id"] for finding in findings] == [
        edited_question_id
    ]
    active_question = next(
        question
        for question in _questions(body)
        if question["id"] == edited_question_id
    )
    assert active_question["is_user_edited"] is True
    assert active_question["intent_codes"] == ["operations"]
    assert active_question["severity"] == 1
    assert deleted_question["id"] not in {
        finding["question_id"] for finding in findings
    }


def test_imported_history_without_tasks_is_enrolled_after_diagnosis(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    diagnoser = _StaticDiagnoser()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_session_diagnoser",
        lambda settings: diagnoser,
    )
    source = _import_session(client, "导出源场次")
    backup = client.get(
        f"/api/v1/sessions/{source['id']}/export",
        params={"format": "json"},
    ).json()
    for group in backup["question_groups"]:
        for question in group["questions"]:
            question["review_task"] = None
    backup["question_groups"][0]["questions"][0]["answer"] = None

    imported_response = client.post(
        "/api/v1/sessions/import-backup",
        json=backup,
    )

    assert imported_response.status_code == 201
    imported = imported_response.json()
    imported_id = imported["id"]
    active_questions = _questions(imported)
    assert imported["diagnosis"] is None
    assert _review_tasks(client, imported_id) == []

    first = _diagnose(client, imported_id, "imported-diagnosis")

    assert first.status_code == 200
    assert first.json()["diagnosis"]["review_tasks_created"] == len(
        active_questions
    )
    tasks = _review_tasks(client, imported_id)
    assert {task["question"]["id"] for task in tasks} == {
        question["id"] for question in active_questions
    }

    reviewed_question = tasks[0]["question"]["id"]
    reviewed = client.post(
        f"/api/v1/questions/{reviewed_question}/review",
        json={"result": "completed", "self_rating": 4},
    )
    assert reviewed.status_code == 200
    second = _diagnose(client, imported_id, "imported-diagnosis-2")
    assert second.status_code == 200
    assert second.json()["diagnosis"]["review_tasks_created"] == 0
    after_tasks = _review_tasks(client, imported_id)
    assert len(after_tasks) == len(active_questions)
    assert next(
        task for task in after_tasks if task["question"]["id"] == reviewed_question
    )["status"] == "completed"


def test_diagnosis_idempotency_survives_state_changes_and_rejects_conflict(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    diagnoser = _StaticDiagnoser()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_session_diagnoser",
        lambda settings: diagnoser,
    )
    session = _import_session(client, "诊断幂等测试")
    other_session = _import_session(client, "另一场诊断幂等测试")
    session_id = session["id"]
    key = "diagnosis-idempotent-key"

    first = _diagnose(client, session_id, key)
    second = _diagnose(client, session_id, key)

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["diagnosis"]["analyzed_at"] == first.json()["diagnosis"][
        "analyzed_at"
    ]
    assert diagnoser.calls == 1
    assert _usage(client, session_id)["call_count"] == 2
    records = _records(client, key)
    assert len(records) == 1
    assert records[0].status == "succeeded"
    assert records[0].attempt_count == 1

    conflict = _diagnose(client, other_session["id"], key)

    assert conflict.status_code == 409
    assert "不同的请求内容" in conflict.json()["detail"]
    assert diagnoser.calls == 1
    assert _usage(client, other_session["id"])["call_count"] == 1
    assert client.get(f"/api/v1/sessions/{other_session['id']}").json()[
        "diagnosis"
    ] is None


def test_failed_diagnosis_counts_budget_and_can_retry_with_same_key(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    diagnoser = _FlakyDiagnoser()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_session_diagnoser",
        lambda settings: diagnoser,
    )
    session = _import_session(client, "诊断失败预算测试")
    session_id = session["id"]
    key = "diagnosis-failure-retry"

    monkeypatch.setenv("MAX_MODEL_CALLS_PER_SESSION", "2")
    get_settings.cache_clear()
    try:
        failed = _diagnose(client, session_id, key)
        usage = _usage(client, session_id)

        assert failed.status_code == 502
        assert failed.json()["detail"] == "模型服务暂时不可用，请稍后重试。"
        assert diagnoser.calls == 1
        assert usage["call_count"] == 2
        assert usage["failed_count"] == 1
        failed_calls = [
            call for call in usage["calls"] if call["task_type"] == "diagnosis"
        ]
        assert len(failed_calls) == 1
        assert failed_calls[0]["status"] == "failed"
        assert failed_calls[0]["input_tokens"] == 0
        assert failed_calls[0]["output_tokens"] == 0
        assert failed_calls[0]["estimated_cost"] == "0.000000"
        assert _records(client, key)[0].status == "failed"
        assert client.get(f"/api/v1/sessions/{session_id}").json()[
            "diagnosis"
        ] is None

        blocked = _diagnose(client, session_id, key)

        assert blocked.status_code == 429
        assert "本场模型调用次数已达到上限" in blocked.json()["detail"]
        assert diagnoser.calls == 1
        assert _usage(client, session_id)["call_count"] == 2

        monkeypatch.setenv("MAX_MODEL_CALLS_PER_SESSION", "5")
        get_settings.cache_clear()
        retried = _diagnose(client, session_id, key)
        usage_after_retry = _usage(client, session_id)
        replayed = _diagnose(client, session_id, key)

        assert retried.status_code == 200
        assert replayed.status_code == 200
        assert diagnoser.calls == 2
        assert usage_after_retry["call_count"] == 3
        assert usage_after_retry["failed_count"] == 1
        records = _records(client, key)
        assert len(records) == 1
        assert records[0].status == "succeeded"
        assert records[0].attempt_count == 2
        assert replayed.json()["diagnosis"]["analyzed_at"] == retried.json()[
            "diagnosis"
        ]["analyzed_at"]
        assert _usage(client, session_id)["call_count"] == 3
    finally:
        monkeypatch.setenv("MAX_MODEL_CALLS_PER_SESSION", "5")
        get_settings.cache_clear()


def _payload_with_refs(*refs: int) -> DiagnosisPayload:
    return DiagnosisPayload(
        summary="摘要",
        strengths=["优点"],
        priority_gaps=["缺口"],
        next_actions=["行动"],
        questions=[
            DiagnosisQuestionDraft(
                question_ref=ref,
                gap_kind="missing_evidence",
                gap="缺少证据。",
                next_step="补一个指标。",
                intent_codes=["evidence"],
                severity=4,
            )
            for ref in refs
        ],
    )


def test_validate_diagnosis_payload_rejects_missing_or_unknown_questions() -> None:
    diagnosis_input = DiagnosisInput(
        title="校验测试",
        turns=[],
        questions=[
            {
                "question_ref": 1,
                "group_title": "项目约束",
                "question_text": "为什么选择单体？",
            },
            {
                "question_ref": 2,
                "group_title": "项目约束",
                "question_text": "如何验证？",
            },
        ],
    )

    with pytest.raises(SessionDiagnosisError, match="没有覆盖全部问题"):
        validate_diagnosis_payload(_payload_with_refs(1), diagnosis_input)

    with pytest.raises(SessionDiagnosisError, match="未知或重复的问题编号"):
        validate_diagnosis_payload(_payload_with_refs(1, 1), diagnosis_input)

    validate_diagnosis_payload(_payload_with_refs(2, 1), diagnosis_input)
