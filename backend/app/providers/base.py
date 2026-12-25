from typing import Protocol

from app.providers.schemas import DiagnosisInput, ExtractionResult, SessionDiagnosisResult
from app.schemas.transcript import TranscriptTurnPreview


class QuestionExtractionError(Exception):
    """A user-facing extraction failure that must not leak provider details."""


class SessionDiagnosisError(Exception):
    """A user-facing diagnosis failure that must not leak provider details."""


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
