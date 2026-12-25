import asyncio
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import get_settings
from app.db.session import get_db_session
from app.models.session import IdempotencyRecord
from app.providers.asr import AudioTranscriptionError, TranscriptionResult
from app.providers.base import QuestionExtractionError
from app.providers.mock import MockQuestionExtractor

RAW_TEXT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队很小，先保证本地事务一致性。\n\n"
    "AI 评审\n你们怎么验证延迟目标？\n\n"
    "用户\n用脱敏样本做了 10 并发压测。"
)
IMPORT_PAYLOAD = {
    "title": "幂等导入测试",
    "session_type": "defense",
    "raw_text": RAW_TEXT,
    "language": "zh-CN",
}


class _CountingExtractor:
    def __init__(self) -> None:
        self.calls = 0

    async def extract(self, turns: list) -> Any:
        self.calls += 1
        return await MockQuestionExtractor().extract(turns)


class _FlakyExtractor(_CountingExtractor):
    async def extract(self, turns: list) -> Any:
        self.calls += 1
        if self.calls == 1:
            raise QuestionExtractionError("模型服务暂时不可用，请稍后重试。")
        return await MockQuestionExtractor().extract(turns)


class _CountingTranscriber:
    provider_name = "bailian"
    model_name = "qwen3-asr-flash"

    def __init__(self) -> None:
        self.calls = 0

    async def transcribe(
        self,
        audio_bytes: bytes,
        media_type: str,
    ) -> TranscriptionResult:
        self.calls += 1
        return TranscriptionResult(
            provider=self.provider_name,
            model_name=self.model_name,
            transcript=f"转写结果 {len(audio_bytes)} 字节 {media_type}",
            latency_ms=17,
        )


class _FlakyTranscriber(_CountingTranscriber):
    async def transcribe(
        self,
        audio_bytes: bytes,
        media_type: str,
    ) -> TranscriptionResult:
        if self.calls == 0:
            self.calls += 1
            raise AudioTranscriptionError("语音识别服务暂时不可用，请稍后重试。")
        return await super().transcribe(audio_bytes, media_type)


def _load_records(client: TestClient) -> list[IdempotencyRecord]:
    async def read() -> list[IdempotencyRecord]:
        override = client.app.dependency_overrides[get_db_session]
        async for database in override():
            result = await database.execute(
                select(IdempotencyRecord).order_by(IdempotencyRecord.created_at)
            )
            return list(result.scalars())
        return []

    return asyncio.run(read())


def _create_session(client: TestClient) -> dict[str, Any]:
    response = client.post("/api/v1/sessions/import", json=IMPORT_PAYLOAD)
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


def _first_question(session: dict[str, Any]) -> dict[str, Any]:
    return session["question_groups"][0]["questions"][0]


def _post_import(
    client: TestClient,
    *,
    key: str | None = None,
    payload: dict[str, Any] | None = None,
) -> Any:
    headers = {"Idempotency-Key": key} if key is not None else None
    return client.post(
        "/api/v1/sessions/import",
        json=payload or IMPORT_PAYLOAD,
        headers=headers,
    )


def _post_audio(
    client: TestClient,
    question_id: str,
    *,
    key: str,
    audio: bytes = b"temporary audio",
    filename: str = "voice.webm",
    media_type: str = "audio/webm",
) -> Any:
    return client.post(
        f"/api/v1/questions/{question_id}/reflection/transcribe",
        files={"audio": (filename, audio, media_type)},
        headers={"Idempotency-Key": key},
    )


def test_import_idempotency_replays_success_without_duplicate_work(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    extractor = _CountingExtractor()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_question_extractor",
        lambda settings: extractor,
    )

    first = _post_import(client, key="import-replay")
    assert first.status_code == 201
    session_id = first.json()["id"]
    replay = _post_import(client, key="import-replay")
    assert replay.status_code == 201
    assert replay.json()["id"] == session_id
    assert extractor.calls == 1
    assert len(client.get("/api/v1/sessions").json()) == 1
    assert (
        client.get(f"/api/v1/sessions/{session_id}/usage").json()["call_count"] == 1
    )

    conflict = _post_import(
        client,
        key="import-replay",
        payload={**IMPORT_PAYLOAD, "title": "另一个标题"},
    )
    assert conflict.status_code == 409
    assert "不同的请求内容" in conflict.json()["detail"]
    assert extractor.calls == 1
    assert len(client.get("/api/v1/sessions").json()) == 1

    records = _load_records(client)
    assert len(records) == 1
    record = records[0]
    assert record.operation == "session_import"
    assert record.key == "import-replay"
    assert record.status == "succeeded"
    assert record.attempt_count == 1
    assert str(record.result_session_id) == session_id

    for invalid_key in ("a" * 201, "has space"):
        invalid = _post_import(client, key=invalid_key)
        assert invalid.status_code == 400
        assert "Idempotency-Key" in invalid.json()["detail"]
    assert extractor.calls == 1


def test_import_idempotency_retry_after_failure_reuses_the_same_operation(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    extractor = _FlakyExtractor()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_question_extractor",
        lambda settings: extractor,
    )

    failed = _post_import(client, key="import-retry")
    assert failed.status_code == 502
    assert client.get("/api/v1/sessions").json() == []
    assert client.get("/api/v1/model-usage/failures").json()["total"] == 1
    record = _load_records(client)[0]
    assert record.status == "failed"
    assert record.attempt_count == 1

    retried = _post_import(client, key="import-retry")
    assert retried.status_code == 201
    assert retried.json()["id"]
    assert extractor.calls == 2
    assert len(client.get("/api/v1/sessions").json()) == 1
    usage = client.get(f"/api/v1/sessions/{retried.json()['id']}/usage").json()
    assert usage["call_count"] == 1
    assert usage["failed_count"] == 0
    assert client.get("/api/v1/model-usage/summary").json()["call_count"] == 2
    record = _load_records(client)[0]
    assert record.status == "succeeded"
    assert record.attempt_count == 2
    assert str(record.result_session_id) == retried.json()["id"]

    replay = _post_import(client, key="import-retry")
    assert replay.status_code == 201
    assert replay.json()["id"] == retried.json()["id"]
    assert extractor.calls == 2
    assert client.get("/api/v1/model-usage/summary").json()["call_count"] == 2


def test_import_retry_cannot_bypass_the_total_demo_budget(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    extractor = _FlakyExtractor()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_question_extractor",
        lambda settings: extractor,
    )
    assert _post_import(client, key="import-budget").status_code == 502

    monkeypatch.setenv("TOTAL_DEMO_BUDGET", "0")
    get_settings.cache_clear()
    try:
        blocked = _post_import(client, key="import-budget")
        assert blocked.status_code == 429
        assert "演示总估算费用已达到上限" in blocked.json()["detail"]
        assert extractor.calls == 1
        assert client.get("/api/v1/sessions").json() == []
        assert _load_records(client)[0].attempt_count == 1
    finally:
        monkeypatch.setenv("TOTAL_DEMO_BUDGET", "20")
        get_settings.cache_clear()

    success = _post_import(client, key="import-budget")
    assert success.status_code == 201
    assert extractor.calls == 2


def test_reflection_transcription_idempotency_and_content_conflict(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = _create_session(client)
    question = _first_question(session)
    transcriber = _CountingTranscriber()
    monkeypatch.setattr(
        "app.api.routes.reflections.build_transcriber",
        lambda settings: transcriber,
    )

    first = _post_audio(client, question["id"], key="audio-replay")
    assert first.status_code == 200
    replay = _post_audio(client, question["id"], key="audio-replay")
    assert replay.status_code == 200
    assert replay.json() == first.json()
    assert transcriber.calls == 1
    assert (
        client.get(f"/api/v1/sessions/{session['id']}/usage").json()["call_count"]
        == 2
    )

    conflict = _post_audio(
        client,
        question["id"],
        key="audio-replay",
        audio=b"different audio",
    )
    assert conflict.status_code == 409
    assert "不同的请求内容" in conflict.json()["detail"]
    assert transcriber.calls == 1
    assert (
        client.get(f"/api/v1/sessions/{session['id']}/usage").json()["call_count"]
        == 2
    )


def test_reflection_transcription_retry_after_failure_is_logged_once_per_attempt(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = _create_session(client)
    question = _first_question(session)
    transcriber = _FlakyTranscriber()
    monkeypatch.setattr(
        "app.api.routes.reflections.build_transcriber",
        lambda settings: transcriber,
    )

    failed = _post_audio(client, question["id"], key="audio-retry")
    assert failed.status_code == 502
    usage = client.get(f"/api/v1/sessions/{session['id']}/usage").json()
    assert usage["call_count"] == 2
    assert usage["failed_count"] == 1
    assert client.get("/api/v1/model-usage/failures").json()["total"] == 1
    record = _load_records(client)[0]
    assert record.status == "failed"
    assert record.attempt_count == 1

    retried = _post_audio(client, question["id"], key="audio-retry")
    assert retried.status_code == 200
    assert transcriber.calls == 2
    usage = client.get(f"/api/v1/sessions/{session['id']}/usage").json()
    assert usage["call_count"] == 3
    assert usage["success_count"] == 2
    assert usage["failed_count"] == 1
    assert client.get("/api/v1/model-usage/failures").json()["total"] == 1
    record = _load_records(client)[0]
    assert record.status == "succeeded"
    assert record.attempt_count == 2

    replay = _post_audio(client, question["id"], key="audio-retry")
    assert replay.status_code == 200
    assert replay.json() == retried.json()
    assert transcriber.calls == 2
    assert (
        client.get(f"/api/v1/sessions/{session['id']}/usage").json()["call_count"]
        == 3
    )
