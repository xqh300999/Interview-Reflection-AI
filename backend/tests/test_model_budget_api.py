import asyncio
from decimal import Decimal
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.db.session import get_db_session
from app.models.session import ModelUsage
from app.providers.asr import AudioTranscriptionError, TranscriptionResult

RAW_TEXT = (
    "用户\n我们采用模块化单体，先保证本地事务一致性。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队规模小，先控制部署和排障成本。\n\n"
    "AI 评审\n你们如何验证延迟目标？\n\n"
    "用户\n先用脱敏样本做本地回归，记录每次耗时。"
)


def _import_session(client: TestClient) -> tuple[str, str]:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "硬预算测试",
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    session = response.json()
    return session["id"], session["question_groups"][0]["questions"][0]["id"]


class _StubTranscriber:
    provider_name = "bailian"
    model_name = "qwen3-asr-flash"

    def __init__(
        self,
        *,
        input_tokens: int = 0,
        output_tokens: int = 0,
        error: AudioTranscriptionError | None = None,
    ) -> None:
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.error = error
        self.calls = 0

    async def transcribe(
        self,
        audio_bytes: bytes,
        media_type: str,
    ) -> TranscriptionResult:
        self.calls += 1
        if self.error is not None:
            raise self.error
        return TranscriptionResult(
            provider="bailian",
            model_name="qwen3-asr-flash",
            transcript="转写后的反思文字。",
            latency_ms=37,
            input_tokens=self.input_tokens,
            output_tokens=self.output_tokens,
        )


def _patch_transcriber(
    monkeypatch: pytest.MonkeyPatch,
    stub: _StubTranscriber,
) -> None:
    monkeypatch.setattr(
        "app.api.routes.reflections.build_transcriber",
        lambda settings: stub,
    )


def _transcribe(client: TestClient, question_id: str):
    return client.post(
        f"/api/v1/questions/{question_id}/reflection/transcribe",
        files={"audio": ("voice.webm", b"temporary audio", "audio/webm")},
    )


def _add_usage(
    client: TestClient,
    session_id: str,
    estimated_cost: Decimal,
) -> None:
    async def add_record() -> None:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            database.add(
                ModelUsage(
                    session_id=UUID(session_id),
                    task_type="comparison",
                    provider="mock",
                    model_name="mock-rule-v1",
                    input_tokens=10,
                    output_tokens=5,
                    estimated_cost=estimated_cost,
                    latency_ms=17,
                    status="success",
                )
            )
            await database.commit()

    asyncio.run(add_record())


def test_usage_response_exposes_environment_limits(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MAX_MODEL_CALLS_PER_SESSION", "5")
    monkeypatch.setenv("MAX_MODEL_COST_PER_SESSION", "1")
    monkeypatch.setenv("TOTAL_DEMO_BUDGET", "20")
    get_settings.cache_clear()
    session_id, _ = _import_session(client)

    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()

    assert usage["model_call_limit"] == 5
    assert Decimal(str(usage["model_cost_limit"])) == Decimal("1")
    assert Decimal(str(usage["total_demo_budget"])) == Decimal("20")
    assert Decimal(str(usage["total_demo_estimated_cost"])) == Decimal("0")
    assert usage["next_model_call_allowed"] is True
    assert usage["next_model_call_block_reason"] is None


def test_session_call_limit_blocks_before_transcription(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id, question_id = _import_session(client)
    monkeypatch.setenv("MAX_MODEL_CALLS_PER_SESSION", "1")
    get_settings.cache_clear()
    stub = _StubTranscriber()
    _patch_transcriber(monkeypatch, stub)

    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert usage["next_model_call_allowed"] is False
    assert "次数" in usage["next_model_call_block_reason"]

    response = _transcribe(client, question_id)
    assert response.status_code == 429
    assert "次数" in response.json()["detail"]
    assert stub.calls == 0


def test_session_cost_limit_blocks_before_transcription(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id, question_id = _import_session(client)
    _add_usage(client, session_id, Decimal("0.500000"))
    monkeypatch.setenv("MAX_MODEL_COST_PER_SESSION", "0.5")
    get_settings.cache_clear()
    stub = _StubTranscriber()
    _patch_transcriber(monkeypatch, stub)

    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert Decimal(str(usage["estimated_cost"])) == Decimal("0.500000")
    assert usage["next_model_call_allowed"] is False
    assert "费用" in usage["next_model_call_block_reason"]

    response = _transcribe(client, question_id)
    assert response.status_code == 429
    assert "费用" in response.json()["detail"]
    assert stub.calls == 0


def test_demo_budget_blocks_import_and_includes_deleted_sessions(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id, _ = _import_session(client)
    _add_usage(client, session_id, Decimal("0.500000"))
    assert client.delete(f"/api/v1/sessions/{session_id}").status_code == 200

    monkeypatch.setenv("TOTAL_DEMO_BUDGET", "0.5")
    get_settings.cache_clear()
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "不应创建",
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )

    assert response.status_code == 429
    assert "演示总估算费用" in response.json()["detail"]
    assert client.get("/api/v1/sessions").json() == []


def test_successful_asr_call_records_tokens_and_zero_cost(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id, question_id = _import_session(client)
    stub = _StubTranscriber(input_tokens=120, output_tokens=20)
    _patch_transcriber(monkeypatch, stub)

    response = _transcribe(client, question_id)
    assert response.status_code == 200
    assert stub.calls == 1

    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert usage["call_count"] == 2
    assert usage["success_count"] == 2
    asr = next(
        call for call in usage["calls"] if call["task_type"] == "asr_transcription"
    )
    assert asr["provider"] == "bailian"
    assert asr["model_name"] == "qwen3-asr-flash"
    assert asr["input_tokens"] == 120
    assert asr["output_tokens"] == 20
    assert asr["latency_ms"] == 37
    assert asr["status"] == "success"
    assert Decimal(str(asr["estimated_cost"])) == Decimal("0.000000")


def test_failed_asr_call_records_failed_usage(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id, question_id = _import_session(client)
    stub = _StubTranscriber(error=AudioTranscriptionError("语音识别服务暂时不可用。"))
    _patch_transcriber(monkeypatch, stub)

    response = _transcribe(client, question_id)
    assert response.status_code == 502
    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert usage["call_count"] == 2
    assert usage["success_count"] == 1
    assert usage["failed_count"] == 1
    assert any(call["task_type"] == "extraction" for call in usage["calls"])
    failed = next(
        call
        for call in usage["calls"]
        if call["task_type"] == "asr_transcription"
    )
    assert failed["task_type"] == "asr_transcription"
    assert failed["provider"] == "bailian"
    assert failed["model_name"] == "qwen3-asr-flash"
    assert failed["status"] == "failed"
    assert failed["error_message"] == "语音识别服务暂时不可用。"
    assert failed["input_tokens"] == 0
    assert failed["output_tokens"] == 0
    assert Decimal(str(failed["estimated_cost"])) == Decimal("0.000000")
