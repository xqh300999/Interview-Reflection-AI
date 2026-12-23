from typing import Protocol

from app.providers.schemas import ExtractionResult
from app.schemas.transcript import TranscriptTurnPreview


class QuestionExtractionError(Exception):
    """A user-facing extraction failure that must not leak provider details."""


class QuestionExtractor(Protocol):
    async def extract(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> ExtractionResult:
        ...
