from app.providers.base import QuestionExtractionError
from app.providers.schemas import QUESTION_ROLES, QuestionGroupDraft
from app.schemas.transcript import TranscriptTurnPreview


def validate_extracted_groups(
    groups: list[QuestionGroupDraft],
    turns: list[TranscriptTurnPreview],
) -> None:
    """Reject model output that cannot be tied back to real transcript turns."""
    if not groups:
        raise QuestionExtractionError("模型没有返回可复盘的问题。")

    by_sequence = {turn.sequence_no: turn for turn in turns}
    seen_questions: set[int] = set()
    seen_group_numbers: set[int] = set()

    for fallback_group_no, group in enumerate(groups, start=1):
        group_no = group.source_group_no or fallback_group_no
        if group_no in seen_group_numbers:
            raise QuestionExtractionError("模型返回的问题组编号重复，请重试。")
        seen_group_numbers.add(group_no)

        previous_source_turn = 0
        for position, question in enumerate(group.questions):
            if question.source_turn_no in seen_questions:
                raise QuestionExtractionError("模型重复引用了同一发言，请重试。")
            seen_questions.add(question.source_turn_no)

            turn = by_sequence.get(question.source_turn_no)
            if turn is None or turn.speaker_role not in QUESTION_ROLES:
                raise QuestionExtractionError("模型引用了不存在的评审方发言，请重试。")
            if question.asker_role != turn.speaker_role:
                raise QuestionExtractionError("模型改写了提问者角色，请重试。")
            if question.question_text != turn.text.strip():
                raise QuestionExtractionError("模型改写或补写了问题原文，请重试。")
            if question.source_turn_no <= previous_source_turn:
                raise QuestionExtractionError("模型返回的问题顺序不正确，请重试。")
            previous_source_turn = question.source_turn_no

            expected_type = "main" if position == 0 else "follow_up"
            if question.question_type != expected_type or question.depth != position:
                raise QuestionExtractionError("模型返回的追问链不连续，请重试。")

            context = (
                turns
                if turn.group_no is None
                else [item for item in turns if item.group_no == turn.group_no]
            )
            turn_index = next(
                index for index, item in enumerate(context) if item.sequence_no == turn.sequence_no
            )
            next_turn = context[turn_index + 1] if turn_index + 1 < len(context) else None
            if next_turn is not None and next_turn.speaker_role == "user":
                if question.answer_turn_no is None:
                    question.answer_turn_no = next_turn.sequence_no
                    question.answer_text = next_turn.text.strip()
                elif (
                    question.answer_turn_no != next_turn.sequence_no
                    or question.answer_text != next_turn.text.strip()
                ):
                    raise QuestionExtractionError("模型改写了回答原文或关联，请重试。")
            elif question.answer_turn_no is not None:
                raise QuestionExtractionError("模型关联了不对应的回答，请重试。")

        group.severity = max(question.severity for question in group.questions)
