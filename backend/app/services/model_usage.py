import json

from app.models.session import ModelUsage
from app.providers.mock import QuestionGroupDraft
from app.schemas.transcript import TranscriptTurnPreview

MOCK_PROVIDER = "mock"
MOCK_MODEL_NAME = "mock-rule-v1"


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


def build_mock_extraction_usage(
    turns: list[TranscriptTurnPreview],
    drafts: list[QuestionGroupDraft],
    latency_ms: int,
) -> ModelUsage:
    return ModelUsage(
        task_type="extraction",
        provider=MOCK_PROVIDER,
        model_name=MOCK_MODEL_NAME,
        input_tokens=estimate_tokens(extraction_input_text(turns)),
        output_tokens=estimate_tokens(extraction_output_text(drafts)),
        estimated_cost=0,
        latency_ms=max(0, latency_ms),
        status="success",
    )
