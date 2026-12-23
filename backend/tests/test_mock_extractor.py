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


def test_mock_extractor_builds_follow_up_chain() -> None:
    turns = [
        TranscriptTurnPreview(
            sequence_no=1,
            speaker_label="教授",
            speaker_role="professor",
            text="为什么选择模块化单体？",
            group_no=1,
        ),
        TranscriptTurnPreview(
            sequence_no=2,
            speaker_label="用户",
            speaker_role="user",
            text="因为团队规模较小。",
            group_no=1,
        ),
        TranscriptTurnPreview(
            sequence_no=3,
            speaker_label="教授",
            speaker_role="professor",
            text="追问一下，多设备接入为什么是决定性依据？",
            group_no=1,
        ),
        TranscriptTurnPreview(
            sequence_no=4,
            speaker_label="用户",
            speaker_role="user",
            text="因为统一接入成本更低。",
            group_no=1,
        ),
    ]

    groups = MockQuestionExtractor().extract_groups(turns)

    assert len(groups) == 1
    assert groups[0].source_group_no == 1
    assert [question.depth for question in groups[0].questions] == [0, 1]
    assert groups[0].questions[1].question_type == "follow_up"
    assert groups[0].questions[1].answer_text == "因为统一接入成本更低。"


def test_mock_extractor_does_not_treat_database_as_evidence() -> None:
    turns = [
        TranscriptTurnPreview(
            sequence_no=1,
            speaker_label="教授",
            speaker_role="professor",
            text="为什么把预约冲突控制放在数据库事务里？",
        ),
    ]

    groups = MockQuestionExtractor().extract_groups(turns)

    assert groups[0].questions[0].intent_codes == ["decision_basis"]
