import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.providers.asr import AudioTranscriptionError, TranscriptionResult

RAW_TEXT = (
    "用户\n我们采用模块化单体。\n\n"
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队很小，先保证本地事务一致性。\n\n"
    "AI 评审\n你们怎么验证延迟目标？\n\n"
    "用户\n用脱敏样本做了 10 并发压测。"
)
MISSING_ID = "00000000-0000-0000-0000-000000000000"


def _import_session(client: TestClient) -> dict:
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "反思测试",
            "session_type": "defense",
            "raw_text": RAW_TEXT,
            "language": "zh-CN",
        },
    )
    assert response.status_code == 201
    return client.get(f"/api/v1/sessions/{response.json()['id']}").json()


def _questions(session: dict) -> list[dict]:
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


class _StubTranscriber:
    def __init__(
        self,
        *,
        transcript: str = "转写后的反思文字。",
        error: AudioTranscriptionError | None = None,
    ) -> None:
        self.transcript = transcript
        self.error = error
        self.calls: list[tuple[bytes, str]] = []

    async def transcribe(
        self,
        audio_bytes: bytes,
        media_type: str,
    ) -> TranscriptionResult:
        self.calls.append((audio_bytes, media_type))
        if self.error is not None:
            raise self.error
        return TranscriptionResult(
            provider="bailian",
            model_name="qwen3-asr-flash",
            transcript=self.transcript,
            latency_ms=37,
        )


def _patch_transcriber(
    monkeypatch: pytest.MonkeyPatch,
    stub: _StubTranscriber,
) -> None:
    monkeypatch.setattr(
        "app.api.routes.reflections.build_transcriber",
        lambda settings: stub,
    )


def test_reflection_crud_and_transcription(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = _import_session(client)
    question = _questions(session)[0]
    url = f"/api/v1/questions/{question['id']}/reflection"

    empty = client.get(url)
    assert empty.status_code == 200
    assert empty.json() is None

    stub = _StubTranscriber()
    _patch_transcriber(monkeypatch, stub)
    transcription = client.post(
        f"{url}/transcribe",
        files={"audio": ("voice.webm", b"temporary audio", "audio/webm;codecs=opus")},
    )
    assert transcription.status_code == 200
    assert transcription.json() == {
        "transcript": "转写后的反思文字。",
        "provider": "bailian",
        "model_name": "qwen3-asr-flash",
        "latency_ms": 37,
    }
    assert stub.calls == [(b"temporary audio", "audio/webm")]
    assert client.get(url).json() is None

    saved = client.put(
        url,
        json={
            "transcript": "  转写后的反思文字。  ",
            "self_rating": 4,
            "key_reason": "  补充了故障边界。 ",
            "next_action": "  下次先讲结论。 ",
        },
    )
    assert saved.status_code == 200
    first = saved.json()
    assert first["question_id"] == question["id"]
    assert first["transcript"] == "转写后的反思文字。"
    assert first["self_rating"] == 4
    assert first["key_reason"] == "补充了故障边界。"
    assert first["next_action"] == "下次先讲结论。"
    assert first["audio_reference"] is None
    assert first["created_at"] is not None
    assert first["updated_at"] is not None

    updated = client.put(
        url,
        json={
            "transcript": "第二次修改的反思。",
            "self_rating": None,
            "key_reason": "   ",
            "next_action": None,
        },
    )
    assert updated.status_code == 200
    second = updated.json()
    assert second["id"] == first["id"]
    assert second["created_at"] == first["created_at"]
    assert second["transcript"] == "第二次修改的反思。"
    assert second["self_rating"] is None
    assert second["key_reason"] is None
    assert client.get(url).json() == second

    deleted = client.delete(url)
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.get(url).json() is None
    assert client.delete(url).status_code == 204


def test_reflection_rejects_inactive_parents(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = _import_session(client)
    questions = _questions(session)
    leaf = next(
        question
        for question in questions
        if not any(child["parent_question_id"] == question["id"] for child in questions)
    )
    group = _group_of(session, leaf["id"])
    url = f"/api/v1/questions/{leaf['id']}/reflection"
    assert client.put(url, json={"transcript": "保留的反思"}).status_code == 200

    assert (
        client.delete(
            f"/api/v1/question-groups/{group['id']}/questions/{leaf['id']}"
        ).status_code
        == 200
    )
    assert client.get(url).status_code == 404
    assert client.put(url, json={"transcript": "不能修改"}).status_code == 404
    assert client.delete(url).status_code == 404
    assert (
        client.post(
            f"{url}/transcribe",
            files={"audio": ("voice.webm", b"audio", "audio/webm")},
        ).status_code
        == 404
    )
    assert (
        client.post(
            f"/api/v1/question-groups/{group['id']}/questions/{leaf['id']}/restore"
        ).status_code
        == 200
    )
    assert client.get(url).json()["transcript"] == "保留的反思"

    assert client.delete(f"/api/v1/question-groups/{group['id']}").status_code == 200
    assert client.get(url).status_code == 404
    assert (
        client.post(f"/api/v1/question-groups/{group['id']}/restore").status_code
        == 200
    )
    assert client.get(url).json()["transcript"] == "保留的反思"

    assert client.delete(f"/api/v1/sessions/{session['id']}").status_code == 200
    assert client.get(url).status_code == 404
    assert client.post(f"/api/v1/sessions/{session['id']}/restore").status_code == 200
    assert client.get(url).json()["transcript"] == "保留的反思"

    assert client.get(f"/api/v1/questions/{MISSING_ID}/reflection").status_code == 404


def test_reflection_validates_text_and_rating(
    client: TestClient,
) -> None:
    session = _import_session(client)
    url = f"/api/v1/questions/{_questions(session)[0]['id']}/reflection"

    assert client.put(url, json={"transcript": "   "}).status_code == 422
    assert (
        client.put(url, json={"transcript": "反思", "self_rating": 0}).status_code
        == 422
    )
    assert (
        client.put(url, json={"transcript": "反思", "self_rating": 6}).status_code
        == 422
    )
    assert client.get(url).json() is None


def test_reflection_transcription_validates_audio_and_maps_failures(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = _import_session(client)
    question = _questions(session)[0]
    url = f"/api/v1/questions/{question['id']}/reflection/transcribe"
    stub = _StubTranscriber()
    _patch_transcriber(monkeypatch, stub)

    assert (
        client.post(url, files={"audio": ("voice.webm", b"", "audio/webm")}).status_code
        == 422
    )
    assert (
        client.post(
            url, files={"audio": ("notes.txt", b"text", "text/plain")}
        ).status_code
        == 415
    )

    monkeypatch.setenv("ASR_MAX_AUDIO_BYTES", "5")
    get_settings.cache_clear()
    assert (
        client.post(
            url, files={"audio": ("voice.webm", b"123456", "audio/webm")}
        ).status_code
        == 413
    )
    assert stub.calls == []

    failing = _StubTranscriber(
        error=AudioTranscriptionError("语音识别服务暂时不可用，请稍后重试。")
    )
    _patch_transcriber(monkeypatch, failing)
    failed = client.post(
        url, files={"audio": ("voice.webm", b"1234", "audio/webm")}
    )
    assert failed.status_code == 502
    assert failed.json() == {"detail": "语音识别服务暂时不可用，请稍后重试。"}
    assert client.get(f"/api/v1/questions/{question['id']}/reflection").json() is None
