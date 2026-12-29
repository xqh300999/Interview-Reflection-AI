import base64
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from time import perf_counter

import httpx

from app.core.config import Settings


class AudioTranscriptionError(Exception):
    """A user-facing transcription failure that must not leak provider details."""


@dataclass(frozen=True)
class TranscriptionResult:
    provider: str
    model_name: str
    transcript: str
    latency_ms: int
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost: Decimal = Decimal("0")


def _usage_token_count(body: object, key: str) -> int:
    if not isinstance(body, dict):
        return 0
    usage = body.get("usage")
    if not isinstance(usage, dict):
        return 0
    value = usage.get(key)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return 0
    return value


class BailianASRProvider:
    """Aliyun Bailian OpenAI-compatible Qwen ASR provider."""

    provider_name = "bailian"

    def __init__(
        self,
        settings: Settings,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        if not settings.dashscope_api_key:
            raise AudioTranscriptionError(
                "未配置 DASHSCOPE_API_KEY，无法调用语音识别服务。"
            )
        self._api_key = settings.dashscope_api_key
        self._base_url = settings.llm_base_url.rstrip("/")
        self._timeout = settings.asr_timeout_seconds
        self._transport = transport
        self.model_name = settings.asr_model
        self._price_per_second = settings.asr_price_per_second

    def _request_body(self, audio_bytes: bytes, media_type: str) -> dict[str, object]:
        encoded = base64.b64encode(audio_bytes).decode("ascii")
        return {
            "model": self.model_name,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_audio",
                            "input_audio": {
                                "data": f"data:{media_type};base64,{encoded}",
                            },
                        }
                    ],
                }
            ],
            "stream": False,
        }

    async def transcribe(
        self,
        audio_bytes: bytes,
        media_type: str,
        *,
        audio_seconds: float | None = None,
    ) -> TranscriptionResult:
        started_at = perf_counter()
        try:
            async with httpx.AsyncClient(
                timeout=self._timeout,
                transport=self._transport,
                trust_env=False,
            ) as client:
                response = await client.post(
                    f"{self._base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type": "application/json",
                    },
                    json=self._request_body(audio_bytes, media_type),
                )
        except httpx.TimeoutException as exc:
            raise AudioTranscriptionError("语音识别服务响应超时，请稍后重试。") from exc
        except httpx.HTTPError as exc:
            raise AudioTranscriptionError("无法连接语音识别服务，请稍后重试。") from exc
        latency_ms = round((perf_counter() - started_at) * 1000)

        if response.status_code != 200:
            raise AudioTranscriptionError("语音识别服务暂时不可用，请稍后重试。")
        try:
            body = response.json()
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise AudioTranscriptionError("语音识别服务返回格式异常，请稍后重试。") from exc
        if not isinstance(content, str) or not content.strip():
            raise AudioTranscriptionError("语音识别服务没有返回有效的转写文本。")

        return TranscriptionResult(
            provider=self.provider_name,
            model_name=self.model_name,
            transcript=content.strip(),
            latency_ms=latency_ms,
            input_tokens=_usage_token_count(body, "prompt_tokens"),
            output_tokens=_usage_token_count(body, "completion_tokens"),
            estimated_cost=(
                (Decimal(str(max(audio_seconds, 0))) * self._price_per_second).quantize(
                    Decimal("0.000001"), rounding=ROUND_HALF_UP
                )
                if audio_seconds is not None
                else Decimal("0")
            ),
        )


def build_transcriber(settings: Settings) -> BailianASRProvider:
    return BailianASRProvider(settings)
