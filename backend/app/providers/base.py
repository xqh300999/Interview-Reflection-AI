from typing import Protocol

from app.providers.schemas import (
    DiagnosisInput,
    ExtractionResult,
    SessionDiagnosisResult,
    TranscriptReviewInput,
    TranscriptReviewResult,
)
from app.schemas.transcript import TranscriptTurnPreview


class QuestionExtractionError(Exception):
    """A user-facing extraction failure that must not leak provider details."""


class SessionDiagnosisError(Exception):
    """A user-facing diagnosis failure that must not leak provider details."""


class TranscriptReviewError(Exception):
    """A user-facing transcript review failure that must not leak provider details."""


class QuestionExtractor(Protocol):
    async def extract(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> ExtractionResult:
        ...


class SessionDiagnoser(Protocol):
    async def diagnose(
        self,
        diagnosis_input: DiagnosisInput,
    ) -> SessionDiagnosisResult:
        ...


class TranscriptReviewer(Protocol):
    async def review(
        self,
        review_input: TranscriptReviewInput,
    ) -> TranscriptReviewResult:
        ...
