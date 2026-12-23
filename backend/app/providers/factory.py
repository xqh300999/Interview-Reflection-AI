from app.core.config import Settings
from app.providers.bailian import BailianQuestionExtractor
from app.providers.base import QuestionExtractionError, QuestionExtractor
from app.providers.mock import MockQuestionExtractor


def build_question_extractor(settings: Settings) -> QuestionExtractor:
    if settings.llm_provider == "mock":
        return MockQuestionExtractor()
    if settings.llm_provider == "bailian":
        return BailianQuestionExtractor(settings)
    raise QuestionExtractionError("不支持的模型提供方，请检查 LLM_PROVIDER。")
