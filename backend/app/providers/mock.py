import re
from decimal import Decimal
from time import perf_counter

from app.providers.schemas import (
    QUESTION_ROLES,
    ExtractionResult,
    QuestionDraft,
    QuestionGroupDraft,
)
from app.schemas.transcript import TranscriptTurnPreview
from app.services.model_usage import (
    MOCK_MODEL_NAME,
    MOCK_PROVIDER,
    estimate_tokens,
    extraction_input_text,
    extraction_output_text,
)

INTENT_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("decision_basis", re.compile(r"为什么|依据|原因|选型|区别|方案|比较")),
    ("evidence", re.compile(r"数据(?!库)|测试|多少|阈值|指标|并发|延迟|样本")),
    ("ownership", re.compile(r"你|个人|负责|贡献|谁")),
    ("operations", re.compile(r"运维|SLA|巡检|维护|人力|值班")),
    ("failure_boundary", re.compile(r"故障|容灾|降级|单点|失败|兜底|恢复")),
    ("theory", re.compile(r"理论|原则|模式|DDD|演进|依据")),
]


class MockQuestionExtractor:
    """Deterministic extractor used to validate the product workflow without an LLM."""

    provider_name = MOCK_PROVIDER
    model_name = MOCK_MODEL_NAME

    async def extract(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> ExtractionResult:
        started_at = perf_counter()
        groups = self.extract_groups(turns)
        return ExtractionResult(
            provider=self.provider_name,
            model_name=self.model_name,
            groups=groups,
            input_tokens=estimate_tokens(extraction_input_text(turns)),
            output_tokens=estimate_tokens(extraction_output_text(groups)),
            estimated_cost=Decimal("0.000000"),
            latency_ms=round((perf_counter() - started_at) * 1000),
        )

    def extract_groups(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> list[QuestionGroupDraft]:
        if any(turn.group_no is not None for turn in turns):
            return self._extract_structured_groups(turns)
        return self._extract_flat_groups(turns)

    def _extract_structured_groups(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> list[QuestionGroupDraft]:
        grouped: dict[int, list[TranscriptTurnPreview]] = {}
        for turn in turns:
            if turn.group_no is not None:
                grouped.setdefault(turn.group_no, []).append(turn)

        groups: list[QuestionGroupDraft] = []
        for group_no in sorted(grouped):
            group_turns = grouped[group_no]
            questions: list[QuestionDraft] = []
            for index, turn in enumerate(group_turns):
                if turn.speaker_role not in QUESTION_ROLES:
                    continue
                if "?" not in turn.text and "？" not in turn.text:
                    continue

                intents, severity = _analyze_question(turn.text)
                answer_text = None
                answer_turn_no = None
                if (
                    index + 1 < len(group_turns)
                    and group_turns[index + 1].speaker_role == "user"
                ):
                    answer_text = group_turns[index + 1].text
                    answer_turn_no = group_turns[index + 1].sequence_no

                depth = len(questions)
                questions.append(
                    QuestionDraft(
                        source_turn_no=turn.sequence_no,
                        question_text=turn.text.strip(),
                        asker_role=turn.speaker_role,
                        depth=depth,
                        question_type="main" if depth == 0 else "follow_up",
                        intent_codes=intents,
                        severity=severity,
                        answer_text=answer_text,
                        answer_turn_no=answer_turn_no,
                    )
                )

            if questions:
                main = questions[0]
                title = _title_from_question(main.question_text)
                groups.append(
                    QuestionGroupDraft(
                        source_group_no=group_no,
                        title=title,
                        severity=max(question.severity for question in questions),
                        questions=questions,
                    )
                )

        return groups

    def _extract_flat_groups(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> list[QuestionGroupDraft]:
        groups: list[QuestionGroupDraft] = []

        for index, turn in enumerate(turns):
            if turn.speaker_role not in QUESTION_ROLES:
                continue
            if "?" not in turn.text and "？" not in turn.text:
                continue

            intents, severity = _analyze_question(turn.text)

            answer_text: str | None = None
            answer_turn_no: int | None = None
            if index + 1 < len(turns) and turns[index + 1].speaker_role == "user":
                answer_text = turns[index + 1].text
                answer_turn_no = turns[index + 1].sequence_no

            groups.append(
                QuestionGroupDraft(
                    title=_title_from_question(turn.text),
                    severity=severity,
                    questions=[
                        QuestionDraft(
                            source_turn_no=turn.sequence_no,
                            question_text=turn.text.strip(),
                            asker_role=turn.speaker_role,
                            intent_codes=intents,
                            severity=severity,
                            answer_text=answer_text,
                            answer_turn_no=answer_turn_no,
                        )
                    ],
                )
            )

        return groups


def _analyze_question(text: str) -> tuple[list[str], int]:
    intents = [
        code for code, pattern in INTENT_RULES if pattern.search(text)
    ] or ["general"]
    severity = 5 if any(
        code in intents for code in ("operations", "failure_boundary", "evidence")
    ) else 4 if any(
        code in intents for code in ("decision_basis", "theory")
    ) else 3
    return intents, severity


def _title_from_question(text: str) -> str:
    title = text.strip().replace("\n", " ")[:80]
    if len(text.strip()) > 80:
        title += "..."
    return title
