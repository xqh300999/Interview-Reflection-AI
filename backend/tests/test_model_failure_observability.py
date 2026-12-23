import asyncio
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.db.session import get_db_session
from app.models.session import ModelUsage
from app.providers.asr import AudioTranscriptionError
from app.providers.base import QuestionExtractionError

RAW_TEXT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队很小，先保证本地事务一致性。\n\n"
    "AI 评审\n你们怎么验证延迟目标？\n\n"
    "用户\n用脱敏样本做了 10 并发压测。"
)


def _import_session(client: TestClient) -> dict[str, Any]:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "失败调用观测测试",
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


class _FailingExtractor:
    provider_name = "bailian"
    model_name = "deepseek-v4.1-flash-1214"

    async def extract(self, turns: list) -> None:
        raise QuestionExtractionError("模型服务暂时不可用，请稍后重试。")


class _FailingTranscriber:
    provider_name = "bailian"
    model_name = "qwen3-asr-flash"

    async def transcribe(self, audio_bytes: bytes, media_type: str) -> None:
        raise AudioTranscriptionError("语音识别服务暂时不可用，请稍后重试。")


def test_failed_extraction_is_recorded_without_a_session(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "app.api.routes.sessions.build_question_extractor",
        lambda settings: _FailingExtractor(),
    )

    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "不会保存的场次",
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )

    assert response.status_code == 502
    assert response.json()["detail"] == "模型服务暂时不可用，请稍后重试。"
    assert client.get("/api/v1/sessions").json() == []
    failures = client.get("/api/v1/model-usage/failures").json()
    assert failures["total"] == 1
    failure = failures["failures"][0]
    assert failure["session_id"] is None
    assert failure["task_type"] == "extraction"
    assert failure["provider"] == "bailian"
    assert failure["model_name"] == "deepseek-v4.1-flash-1214"
    assert failure["status"] == "failed"
    assert failure["error_message"] == "模型服务暂时不可用，请稍后重试。"
    assert failure["input_tokens"] == 0
    assert failure["output_tokens"] == 0
    assert Decimal(str(failure["estimated_cost"])) == Decimal("0.000000")
    assert failure["latency_ms"] >= 0
    assert "raw_text" not in failure


def test_failed_transcription_is_attached_to_session_usage(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = _import_session(client)
    question = session["question_groups"][0]["questions"][0]
    monkeypatch.setattr(
        "app.api.routes.reflections.build_transcriber",
        lambda settings: _FailingTranscriber(),
    )

    response = client.post(
        f"/api/v1/questions/{question['id']}/reflection/transcribe",
        files={"audio": ("voice.webm", b"temporary audio", "audio/webm")},
    )

    assert response.status_code == 502
    assert response.json()["detail"] == "语音识别服务暂时不可用，请稍后重试。"
    assert (
        client.get(
            f"/api/v1/questions/{question['id']}/reflection"
        ).json()
        is None
    )
    usage = client.get(f"/api/v1/sessions/{session['id']}/usage").json()
    assert usage["call_count"] == 2
    assert usage["success_count"] == 1
    assert usage["failed_count"] == 1
    failure = next(
        call
        for call in usage["calls"]
        if call["task_type"] == "asr_transcription"
    )
    assert failure["session_id"] == session["id"]
    assert failure["provider"] == "bailian"
    assert failure["model_name"] == "qwen3-asr-flash"
    assert failure["status"] == "failed"
    assert failure["input_tokens"] == 0
    assert failure["output_tokens"] == 0
    assert Decimal(str(failure["estimated_cost"])) == Decimal("0.000000")
    assert usage["next_model_call_allowed"] is True

    failures = client.get("/api/v1/model-usage/failures").json()
    assert failures["total"] == 1
    assert failures["failures"][0]["session_id"] == session["id"]


def test_failure_list_is_newest_first_and_limited(client: TestClient) -> None:
    async def add_failures() -> None:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            database.add_all(
                [
                    ModelUsage(
                        session_id=None,
                        task_type="extraction",
                        provider="bailian",
                        model_name="deepseek-v4.1-flash-1214",
                        status="failed",
                        error_message="较早的失败",
                        created_at=datetime(2026, 12, 23, 1, 0, tzinfo=UTC),
                    ),
                    ModelUsage(
                        session_id=None,
                        task_type="asr_transcription",
                        provider="bailian",
                        model_name="qwen3-asr-flash",
                        status="failed",
                        error_message="较新的失败",
                        created_at=datetime(2026, 12, 23, 2, 0, tzinfo=UTC),
                    ),
                ]
            )
            await database.commit()

    asyncio.run(add_failures())

    response = client.get("/api/v1/model-usage/failures?limit=1")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["failures"]) == 1
    assert body["failures"][0]["error_message"] == "较新的失败"
    assert client.get("/api/v1/model-usage/failures?limit=0").status_code == 422
    assert client.get("/api/v1/model-usage/failures?limit=21").status_code == 422
