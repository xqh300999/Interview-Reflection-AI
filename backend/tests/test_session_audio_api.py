from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.providers.asr import AudioTranscriptionError, TranscriptionResult
from app.services.audio_transcription import AudioChunk, segment_transcript

TITLE = "音频答辩复盘"


class _StubTranscriber:
    provider_name = "bailian"
    model_name = "qwen3-asr-flash-chunk"

    def __init__(
        self,
        transcripts: list[str],
        *,
        error: AudioTranscriptionError | None = None,
    ) -> None:
        self.transcripts = transcripts
        self.error = error
        self.calls: list[tuple[bytes, str, float | None]] = []

    async def transcribe(
        self,
        audio_bytes: bytes,
        media_type: str,
        *,
        audio_seconds: float | None = None,
    ) -> TranscriptionResult:
        self.calls.append((audio_bytes, media_type, audio_seconds))
        if self.error is not None:
            raise self.error
        transcript = self.transcripts[min(len(self.calls) - 1, len(self.transcripts) - 1)]
        return TranscriptionResult(
            provider="bailian",
            model_name=self.model_name,
            transcript=transcript,
            latency_ms=37,
            input_tokens=12,
            output_tokens=5,
            estimated_cost=Decimal("0.00025"),
        )


def _patch_audio(
    monkeypatch: pytest.MonkeyPatch,
    stub: _StubTranscriber,
    *,
    duration_ms: int = 5000,
) -> None:
    monkeypatch.setattr(
        "app.api.routes.sessions.probe_audio_duration_ms",
        lambda _path: duration_ms,
    )
    monkeypatch.setattr(
        "app.services.audio_transcription.build_transcriber",
        lambda _settings: stub,
    )
    monkeypatch.setattr(
        "app.services.audio_transcription.build_audio_chunks",
        lambda _path, _duration_ms, _settings: [
            AudioChunk(index=0, start_ms=0, end_ms=2500, audio_bytes=b"chunk-0"),
            AudioChunk(
                index=1, start_ms=2500, end_ms=5000, audio_bytes=b"chunk-1"
            ),
        ],
    )


def _upload(
    client: TestClient,
    *,
    title: str | None = TITLE,
    filename: str = "答辩录音.mp3",
    content: bytes = b"fake-audio",
):
    data = {"title": title} if title is not None else {}
    return client.post(
        "/api/v1/sessions/import-audio",
        files={"file": (filename, content, "audio/mpeg")},
        data=data,
    )


def test_import_audio_transcribes_in_background_and_serves_timestamps(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    stub = _StubTranscriber(["第一段从结论讲起。", "第二段补充证据。"])
    _patch_audio(monkeypatch, stub)

    uploaded = _upload(client)
    assert uploaded.status_code == 201
    created = uploaded.json()
    assert created["title"] == TITLE
    assert created["status"] == "transcribing"
    assert created["audio"]["status"] == "queued"
    session_id = created["id"]

    session = client.get(f"/api/v1/sessions/{session_id}").json()
    assert session["status"] == "ready"
    assert session["question_groups"] == []
    exported = client.get(f"/api/v1/sessions/{session_id}/export?format=json").json()
    assert exported["session"]["raw_text"] == "第一段从结论讲起。\n第二段补充证据。"
    audio = session["audio"]
    assert audio["original_filename"] == "答辩录音.mp3"
    assert audio["duration_ms"] == 5000
    assert audio["byte_size"] == len(b"fake-audio")
    assert audio["status"] == "completed"
    assert audio["progress_percent"] == 100
    assert audio["processed_ms"] == 5000
    assert audio["provider"] == "bailian"
    assert audio["model_name"] == "qwen3-asr-flash-chunk"
    assert audio["has_file"] is True
    assert audio["started_at"] is not None
    assert audio["completed_at"] is not None
    assert audio["segments"] == [
        {"start_ms": 0, "end_ms": 2500, "text": "第一段从结论讲起。"},
        {"start_ms": 2500, "end_ms": 5000, "text": "第二段补充证据。"},
    ]
    assert stub.calls == [
        (b"chunk-0", "audio/wav", 2.5),
        (b"chunk-1", "audio/wav", 2.5),
    ]

    download = client.get(f"/api/v1/sessions/{session_id}/audio")
    assert download.status_code == 200
    assert download.headers["content-type"] == "audio/mpeg"
    assert download.content == b"fake-audio"

    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert usage["call_count"] == 2
    assert usage["success_count"] == 2
    assert usage["input_tokens"] == 24
    assert usage["output_tokens"] == 10
    assert Decimal(str(usage["estimated_cost"])) == Decimal("0.000500")
    assert {call["task_type"] for call in usage["calls"]} == {"asr_transcription"}

    assert len(list((tmp_path / "audio").iterdir())) == 1


def test_import_audio_validates_file_and_duration(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    stub = _StubTranscriber(["不会被调用。"])

    unsupported = _upload(client, filename="notes.txt", content=b"text")
    assert unsupported.status_code == 415
    assert "不支持的音频格式" in unsupported.json()["detail"]

    empty = _upload(client, content=b"")
    assert empty.status_code == 400
    assert "音频文件为空" in empty.json()["detail"]

    _patch_audio(monkeypatch, stub, duration_ms=800_001)
    too_long = _upload(client)
    assert too_long.status_code == 400
    assert "音频过长" in too_long.json()["detail"]
    assert list((tmp_path / "audio").iterdir()) == []


def test_import_audio_without_title_uses_filename_stem(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stub = _StubTranscriber(["第一段。", "第二段。"])
    _patch_audio(monkeypatch, stub)
    response = _upload(client, title=None, filename="现场答辩.wav")
    assert response.status_code == 201
    assert response.json()["title"] == "现场答辩"


def test_audio_transcription_failure_is_persisted(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    error = AudioTranscriptionError("语音识别服务暂时不可用，请稍后重试。")
    stub = _StubTranscriber(["不会成功。"], error=error)
    _patch_audio(monkeypatch, stub)

    uploaded = _upload(client)
    assert uploaded.status_code == 201
    session_id = uploaded.json()["id"]
    session = client.get(f"/api/v1/sessions/{session_id}").json()

    assert session["status"] == "audio_failed"
    assert session["audio"]["status"] == "failed"
    assert session["audio"]["error_message"] == str(error)
    assert session["audio"]["progress_percent"] == 0
    assert client.get(f"/api/v1/sessions/{session_id}/audio").status_code == 200
    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert usage["call_count"] == 1
    assert usage["failed_count"] == 1
    assert usage["calls"][0]["status"] == "failed"
    assert usage["calls"][0]["task_type"] == "asr_transcription"
    assert usage["calls"][0]["error_message"] == str(error)
    assert Decimal(str(usage["calls"][0]["estimated_cost"])) == Decimal("0")


def test_each_audio_chunk_checks_the_session_call_limit(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MAX_MODEL_CALLS_PER_SESSION", "1")
    get_settings.cache_clear()
    stub = _StubTranscriber(["第一段。", "第二段。"])
    _patch_audio(monkeypatch, stub)

    uploaded = _upload(client)
    assert uploaded.status_code == 201
    session_id = uploaded.json()["id"]
    session = client.get(f"/api/v1/sessions/{session_id}").json()

    assert len(stub.calls) == 1
    assert session["status"] == "audio_failed"
    assert session["audio"]["status"] == "failed"
    assert "上限" in session["audio"]["error_message"]
    assert session["audio"]["progress_percent"] == 50
    usage = client.get(f"/api/v1/sessions/{session_id}/usage").json()
    assert usage["call_count"] == 1
    assert usage["success_count"] == 1


def test_audio_is_hidden_while_deleted_and_removed_on_purge(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    stub = _StubTranscriber(["唯一一段。"])
    _patch_audio(monkeypatch, stub)
    uploaded = _upload(client)
    assert uploaded.status_code == 201
    session_id = uploaded.json()["id"]
    audio_path = next((tmp_path / "audio").iterdir())

    assert client.delete(f"/api/v1/sessions/{session_id}").status_code == 200
    assert client.get(f"/api/v1/sessions/{session_id}/audio").status_code == 404
    assert client.post(f"/api/v1/sessions/{session_id}/restore").status_code == 200
    assert client.get(f"/api/v1/sessions/{session_id}/audio").status_code == 200

    assert client.delete(f"/api/v1/sessions/{session_id}").status_code == 200
    purged = client.post(
        f"/api/v1/sessions/{session_id}/purge",
        json={"confirm_title": TITLE},
    )
    assert purged.status_code == 200
    assert purged.json() == {"session_id": session_id, "purged": True}
    assert not audio_path.exists()
    assert client.get(f"/api/v1/sessions/{session_id}").status_code == 404
    assert client.get(f"/api/v1/sessions/{session_id}/audio").status_code == 404


def test_segment_transcript_keeps_time_bounds() -> None:
    segments = segment_transcript("先给结论。再说明证据！最后补充边界", 1000, 4000)
    assert [segment["text"] for segment in segments] == [
        "先给结论。",
        "再说明证据！",
        "最后补充边界",
    ]
    assert segments[0]["start_ms"] == 1000
    assert segments[-1]["end_ms"] == 4000
    assert all(
        left["end_ms"] == right["start_ms"]
        for left, right in zip(segments, segments[1:], strict=False)
    )
