from app.services.transcript_parser import (
    count_question_turns,
    deduplicate_turns,
    parse_speaker_blocks,
    parse_structured_qa,
    parse_transcript,
)


def test_parse_speaker_blocks() -> None:
    raw_text = """
用户
我们采用模块化单体。

AI 评审
为什么不用微服务？

用户
因为团队规模小，成本更低。
""".strip()

    turns = parse_speaker_blocks(raw_text)

    assert len(turns) == 3
    assert turns[0].speaker_role == "user"
    assert turns[1].speaker_label == "AI 评审"
    assert turns[1].speaker_role == "reviewer"
    assert count_question_turns(turns) == 1


def test_parse_unknown_format_returns_empty() -> None:
    assert parse_speaker_blocks("一段没有角色标签的文字") == []


def test_parse_structured_qa_groups_follow_up() -> None:
    raw_text = """问答记录

Q
为什么选择模块化单体？

教授 · 第 1 题

A
因为团队规模小。

Q
追问
多设备接入为什么是决定性依据？

教授 · 第 1 题

A
因为统一接入成本更低。
"""

    turns = parse_structured_qa(raw_text)

    assert len(turns) == 4
    assert [turn.group_no for turn in turns] == [1, 1, 1, 1]
    assert turns[0].speaker_role == "professor"
    assert turns[1].speaker_role == "user"
    assert turns[2].text.startswith("多设备接入")


def test_deduplicate_turns_removes_exact_repeated_answer() -> None:
    raw_text = """用户
我们采用模块化单体，因为团队规模较小，需要稳定的本地事务。

教授
为什么不用微服务？

用户
我们采用模块化单体，因为团队规模较小，需要稳定的本地事务。
"""
    turns = parse_speaker_blocks(raw_text)

    deduplicated = deduplicate_turns(turns)
    parsed = parse_transcript(raw_text)

    assert len(turns) == 3
    assert len(deduplicated) == 2
    assert len(parsed) == 2
