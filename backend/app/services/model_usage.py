import json
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from app.models.session import ModelUsage
from app.providers.asr import TranscriptionResult
from app.providers.schemas import (
    ExtractionResult,
    QuestionGroupDraft,
    SessionDiagnosisResult,
    TranscriptReviewResult,
)
from app.schemas.transcript import TranscriptTurnPreview

MOCK_PROVIDER = "mock"
MOCK_MODEL_NAME = "mock-rule-v1"
COST_QUANTUM = Decimal("0.000001")
ONE_MILLION = Decimal("1000000")


def estimate_tokens(text: str) -> int:
    """Estimate tokens deterministically without claiming a provider tokenizer.

    CJK/full-width characters are treated as roughly one token each, while
    ASCII characters contribute roughly one token per four characters.
    """
    if not text.strip():
        return 0
    non_ascii = sum(1 for character in text if ord(character) > 127)
    ascii_count = len(text) - non_ascii
    return non_ascii + (ascii_count + 3) // 4


def extraction_input_text(turns: list[TranscriptTurnPreview]) -> str:
    return "\n".join(
        f"{turn.speaker_label} ({turn.speaker_role}): {turn.text}" for turn in turns
    )


def extraction_output_text(drafts: list[QuestionGroupDraft]) -> str:
    return json.dumps(
        [draft.model_dump(mode="json") for draft in drafts],
        ensure_ascii=False,
        separators=(",", ":"),
    )


def estimate_model_cost(
    input_tokens: int,
    output_tokens: int,
    *,
    input_price_per_million: Decimal,
    output_price_per_million: Decimal,
) -> Decimal:
    cost = (
        Decimal(input_tokens) * input_price_per_million
        + Decimal(output_tokens) * output_price_per_million
    ) / ONE_MILLION
    return cost.quantize(COST_QUANTUM, rounding=ROUND_HALF_UP)


def build_extraction_usage(
    result: ExtractionResult,
) -> ModelUsage:
    return ModelUsage(
        task_type="extraction",
        provider=result.provider,
        model_name=result.model_name,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        estimated_cost=result.estimated_cost.quantize(
            COST_QUANTUM,
            rounding=ROUND_HALF_UP,
        ),
        latency_ms=max(0, result.latency_ms),
        status="success",
    )


def build_asr_usage(result: TranscriptionResult) -> ModelUsage:
    return ModelUsage(
        task_type="asr_transcription",
        provider=result.provider,
        model_name=result.model_name,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        estimated_cost=result.estimated_cost.quantize(
            COST_QUANTUM,
            rounding=ROUND_HALF_UP,
        ),
        latency_ms=max(0, result.latency_ms),
        status="success",
    )


def build_diagnosis_usage(result: SessionDiagnosisResult) -> ModelUsage:
    return ModelUsage(
        task_type="diagnosis",
        provider=result.provider,
        model_name=result.model_name,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        estimated_cost=result.estimated_cost.quantize(
            COST_QUANTUM,
            rounding=ROUND_HALF_UP,
        ),
        latency_ms=max(0, result.latency_ms),
        status="success",
    )


def build_transcript_review_usage(result: TranscriptReviewResult) -> ModelUsage:
    return ModelUsage(
        task_type="transcript_review",
        provider=result.provider,
        model_name=result.model_name,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        estimated_cost=result.estimated_cost.quantize(
            COST_QUANTUM,
            rounding=ROUND_HALF_UP,
        ),
        latency_ms=max(0, result.latency_ms),
        status="success",
    )


def build_failed_usage(
    *,
    task_type: str,
    provider: str,
    model_name: str,
    latency_ms: int,
    error_message: str,
    session_id: UUID | None = None,
) -> ModelUsage:
    return ModelUsage(
        session_id=session_id,
        task_type=task_type,
        provider=provider,
        model_name=model_name,
        input_tokens=0,
        output_tokens=0,
        estimated_cost=Decimal("0").quantize(
            COST_QUANTUM,
            rounding=ROUND_HALF_UP,
        ),
        latency_ms=max(0, latency_ms),
        status="failed",
        error_message=error_message,
    )
