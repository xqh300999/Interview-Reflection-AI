import asyncio
import base64
import json
from decimal import Decimal

import httpx
import pytest

from app.core.config import Settings
from app.providers.asr import (
    AudioTranscriptionError,
    BailianASRProvider,
)


def _settings(api_key: str | None = "test-key") -> Settings:
    return Settings(
        _env_file=None,
        dashscope_api_key=api_key,
        llm_base_url="https://example.test/v1",
        asr_model="qwen3-asr-flash",
        asr_timeout_seconds=1,
        asr_max_audio_bytes=1024,
    )


def test_bailian_asr_provider_sends_audio_and_returns_transcript() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer test-key"
        assert request.url.path == "/v1/chat/completions"
        body = json.loads(request.content)
        assert body["model"] == "qwen3-asr-flash"
        assert body["stream"] is False
        assert "stream_options" not in body
        content = body["messages"][0]["content"][0]
        assert content["type"] == "input_audio"
        data = content["input_audio"]["data"]
        assert data.startswith("data:audio/webm;base64,")
        assert base64.b64decode(data.split(",", 1)[1]) == b"fake audio bytes"
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"role": "assistant", "content": "  我补充了边界。 "}}
                ],
                "usage": {"prompt_tokens": 321, "completion_tokens": 12},
            },
        )

    provider = BailianASRProvider(
        _settings(),
        transport=httpx.MockTransport(handler),
    )
    result = asyncio.run(
        provider.transcribe(b"fake audio bytes", "audio/webm", audio_seconds=10)
    )

    assert result.provider == "bailian"
    assert result.model_name == "qwen3-asr-flash"
    assert result.transcript == "我补充了边界。"
    assert result.latency_ms >= 0
    assert result.input_tokens == 321
    assert result.output_tokens == 12
    assert result.estimated_cost == Decimal("0.002200")


def test_bailian_asr_provider_requires_api_key() -> None:
    with pytest.raises(AudioTranscriptionError, match="DASHSCOPE_API_KEY"):
        BailianASRProvider(_settings(api_key=None))


def test_bailian_asr_provider_maps_timeout_and_http_failures() -> None:
    def timeout_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    timeout_provider = BailianASRProvider(
        _settings(),
        transport=httpx.MockTransport(timeout_handler),
    )
    with pytest.raises(AudioTranscriptionError, match="超时"):
        asyncio.run(timeout_provider.transcribe(b"audio", "audio/webm"))

    def failure_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": {"message": "secret details"}})

    failure_provider = BailianASRProvider(
        _settings(),
        transport=httpx.MockTransport(failure_handler),
    )
    with pytest.raises(AudioTranscriptionError, match="暂时不可用"):
        asyncio.run(failure_provider.transcribe(b"audio", "audio/webm"))


def test_bailian_asr_provider_rejects_empty_content() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"choices": [{"message": {"role": "assistant", "content": "   "}}]},
        )

    provider = BailianASRProvider(
        _settings(),
        transport=httpx.MockTransport(handler),
    )
    with pytest.raises(AudioTranscriptionError, match="有效的转写文本"):
        asyncio.run(provider.transcribe(b"audio", "audio/webm"))
