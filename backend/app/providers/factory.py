from app.core.config import Settings
from app.providers.bailian import BailianQuestionExtractor
from app.providers.base import (
    QuestionExtractionError,
    QuestionExtractor,
    SessionDiagnoser,
    TranscriptReviewer,
)
from app.providers.mock import (
    MockQuestionExtractor,
    MockSessionDiagnoser,
    MockTranscriptReviewer,
)


def build_question_extractor(settings: Settings) -> QuestionExtractor:
    if settings.llm_provider == "mock":
        return MockQuestionExtractor()
    if settings.llm_provider == "bailian":
        return BailianQuestionExtractor(settings)
    raise QuestionExtractionError("不支持的模型提供方，请检查 LLM_PROVIDER。")


def build_session_diagnoser(settings: Settings) -> SessionDiagnoser:
    if settings.llm_provider == "mock":
        return MockSessionDiagnoser()
    if settings.llm_provider == "bailian":
        return BailianQuestionExtractor(settings)
    raise QuestionExtractionError("不支持的模型提供方，请检查 LLM_PROVIDER。")


def build_transcript_reviewer(settings: Settings) -> TranscriptReviewer:
    if settings.llm_provider == "mock":
        return MockTranscriptReviewer()
    if settings.llm_provider == "bailian":
        return BailianQuestionExtractor(settings)
    raise QuestionExtractionError("不支持的模型提供方，请检查 LLM_PROVIDER。")
