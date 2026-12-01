from app.providers.mock import MockQuestionExtractor
from app.schemas.transcript import TranscriptTurnPreview


def test_mock_extractor_links_answer_and_intents() -> None:
    turns = [
        TranscriptTurnPreview(
            sequence_no=1,
            speaker_label="教授",
            speaker_role="professor",
            text="你们测试过多少并发？延迟阈值是多少？",
        ),
        TranscriptTurnPreview(
            sequence_no=2,
            speaker_label="用户",
            speaker_role="user",
            text="目前测试了 10 条并发，延迟约 2 秒。",
        ),
    ]

    groups = MockQuestionExtractor().extract_groups(turns)

    assert len(groups) == 1
    question = groups[0].questions[0]
    assert "evidence" in question.intent_codes
    assert question.severity == 5
    assert question.answer_text == "目前测试了 10 条并发，延迟约 2 秒。"
