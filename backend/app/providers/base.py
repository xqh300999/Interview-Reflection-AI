from typing import Protocol

from app.providers.schemas import QuestionGroupDraft
from app.schemas.transcript import TranscriptTurnPreview


class QuestionExtractor(Protocol):
    def extract_groups(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> list[QuestionGroupDraft]:
        ...
