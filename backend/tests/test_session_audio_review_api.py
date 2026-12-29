from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.providers.asr import TranscriptionResult
from app.providers.base import TranscriptReviewError
from app.providers.mock import MockTranscriptReviewer
from app.services.audio_transcription import AudioChunk

ORIGINAL_TRANSCRIPT = "ASR 原始输出：嗯那个数据库的事务。"
EDITABLE_TRANSCRIPT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队很小，先保证本地事务一致性。"
)


class _StubTranscriber:
    provider_name = "bailian"
    model_name = "qwen3-asr-flash-chunk"

    async def transcribe(
        self,
        audio_bytes: bytes,
        media_type: str,
        *,
        audio_seconds: float | None = None,
    ) -> TranscriptionResult:
        return TranscriptionResult(
            provider="bailian",
            model_name=self.model_name,
            transcript=ORIGINAL_TRANSCRIPT,
            latency_ms=37,
            input_tokens=12,
            output_tokens=5,
            estimated_cost=Decimal("0.00025"),
        )


def _upload_session(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> str:
    stub = _StubTranscriber()
    monkeypatch.setattr(
        "app.api.routes.sessions.probe_audio_duration_ms",
        lambda _path: 5000,
    )
    monkeypatch.setattr(
        "app.services.audio_transcription.build_transcriber",
        lambda _settings: stub,
    )
    monkeypatch.setattr(
        "app.services.audio_transcription.build_audio_chunks",
        lambda _path, _duration_ms, _settings: [
            AudioChunk(
                index=0,
                start_ms=0,
                end_ms=5000,
                audio_bytes=b"chunk-0",
            )
        ],
    )
    response = client.post(
        "/api/v1/sessions/import-audio",
        files={"file": ("答辩录音.mp3", b"fake-audio", "audio/mpeg")},
        data={"title": "音频审核测试"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def _review(
    client: TestClient,
    session_id: str,
    *,
    transcript: str = EDITABLE_TRANSCRIPT,
    key: str | None = None,
):
    headers = {"Idempotency-Key": key} if key is not None else None
    return client.post(
        f"/api/v1/sessions/{session_id}/audio/review",
        json={"transcript": transcript},
        headers=headers,
    )


def _apply(
    client: TestClient,
    session_id: str,
    *,
    key: str | None = None,
):
    headers = {"Idempotency-Key": key} if key is not None else None
    return client.post(
        f"/api/v1/sessions/{session_id}/audio/review/apply",
        headers=headers,
    )


def test_review_and_apply_audio_transcript_as_an_editable_draft(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id = _upload_session(client, monkeypatch)
    before_apply = client.get(f"/api/v1/sessions/{session_id}").json()
    assert before_apply["audio"]["transcript"] == ORIGINAL_TRANSCRIPT

    response = _review(client, session_id, key="review-1")
    assert response.status_code == 200
    body = response.json()
    audio = body["audio"]

    assert audio["review_is_reasonable"] is True
    assert audio["review_issues"] == []
    assert audio["review_cleaned_transcript"] == EDITABLE_TRANSCRIPT.strip()
    assert audio["review_question_groups"][0]["questions"][0][
        "question_text"
    ] == "为什么没有采用微服务？"
    assert audio["review_applied_at"] is None
    assert audio["reviewed_at"] is not None
    assert audio["transcript"] == ORIGINAL_TRANSCRIPT
    assert body["question_groups"] == []

    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    review_calls = [
        call for call in usage["calls"] if call["task_type"] == "transcript_review"
    ]
    assert len(review_calls) == 1
    assert review_calls[0]["status"] == "success"
    assert review_calls[0]["provider"] == "mock"
    assert usage["call_count"] == 2

    applied = _apply(client, session_id, key="apply-1")
    assert applied.status_code == 200
    body = applied.json()
    assert body["audio"]["transcript"] == ORIGINAL_TRANSCRIPT
    assert body["audio"]["review_applied_at"] is not None
    assert len(body["question_groups"]) == 1
    question = body["question_groups"][0]["questions"][0]
    assert question["question_text"] == "为什么没有采用微服务？"
    assert question["answer"]["answer_text"] == "团队很小，先保证本地事务一致性。"
    exported = client.get(
        f"/api/v1/sessions/{session_id}/export?format=json"
    ).json()
    assert exported["session"]["raw_text"] == EDITABLE_TRANSCRIPT.strip()
    assert len(exported["transcript_turns"]) == 3

    replay = _apply(client, session_id, key="apply-1")
    assert replay.status_code == 200
    assert replay.json()["audio"]["review_applied_at"] is not None
    conflict = _apply(client, session_id, key="apply-2")
    assert conflict.status_code == 409

    reviewed_again = _review(client, session_id, key="review-2")
    assert reviewed_again.status_code == 409
    assert "已应用" in reviewed_again.json()["detail"]


def test_review_without_enough_evidence_needs_editing_before_apply(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id = _upload_session(client, monkeypatch)
    insufficient = "用户\n我只负责后端日志。\n"

    response = _review(client, session_id, transcript=insufficient)
    assert response.status_code == 200
    body = response.json()
    audio = body["audio"]
    assert audio["review_is_reasonable"] is False
    assert audio["review_issues"]
    assert audio["review_question_groups"] == []
    assert body["question_groups"] == []

    blocked = _apply(client, session_id, key="apply-1")
    assert blocked.status_code == 409
    assert "未通过" in blocked.json()["detail"]
    assert (
        client.get(f"/api/v1/sessions/{session_id}").json()["audio"][
            "review_applied_at"
        ]
        is None
    )

    retried = _review(client, session_id, key="review-2")
    assert retried.status_code == 200
    assert retried.json()["audio"]["review_is_reasonable"] is True
    applied = _apply(client, session_id, key="apply-1")
    assert applied.status_code == 200
    assert len(applied.json()["question_groups"]) == 1


class _FlakyReviewer:
    provider_name = "bailian"
    model_name = "review-test-model"

    def __init__(self) -> None:
        self.calls = 0
        self.delegate = MockTranscriptReviewer()

    async def review(self, review_input):
        self.calls += 1
        if self.calls == 1:
            raise TranscriptReviewError("模型服务暂时不可用，请稍后重试。")
        return await self.delegate.review(review_input)


def test_failed_review_is_observed_and_same_key_can_retry(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id = _upload_session(client, monkeypatch)
    reviewer = _FlakyReviewer()
    monkeypatch.setattr(
        "app.api.routes.sessions.build_transcript_reviewer",
        lambda _settings: reviewer,
    )

    failed = _review(client, session_id, key="review-retry")
    assert failed.status_code == 502
    assert "暂时不可用" in failed.json()["detail"]
    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    failed_reviews = [
        call
        for call in usage["calls"]
        if call["task_type"] == "transcript_review" and call["status"] == "failed"
    ]
    assert len(failed_reviews) == 1
    assert failed_reviews[0]["error_message"] == "模型服务暂时不可用，请稍后重试。"
    assert (
        client.get(f"/api/v1/sessions/{session_id}").json()["audio"]["reviewed_at"]
        is None
    )

    retried = _review(client, session_id, key="review-retry")
    assert retried.status_code == 200
    assert retried.json()["audio"]["review_is_reasonable"] is True
    assert reviewer.calls == 2
    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert usage["call_count"] == 3
    assert usage["failed_count"] == 1
    assert usage["success_count"] == 2


def test_review_respects_session_model_call_budget(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_id = _upload_session(client, monkeypatch)
    monkeypatch.setenv("MAX_MODEL_CALLS_PER_SESSION", "1")
    get_settings.cache_clear()

    blocked = _review(client, session_id)
    assert blocked.status_code == 429
    assert "上限" in blocked.json()["detail"]
    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert usage["call_count"] == 1
    assert usage["calls"][0]["task_type"] == "asr_transcription"
    assert (
        client.get(f"/api/v1/sessions/{session_id}").json()["audio"]["reviewed_at"]
        is None
    )
