import re
from decimal import Decimal
from time import perf_counter

from app.providers.base import QuestionExtractionError
from app.providers.schemas import (
    GAP_KIND_ORDER,
    QUESTION_ROLES,
    DiagnosisInput,
    DiagnosisPayload,
    DiagnosisQuestionDraft,
    ExtractionResult,
    QuestionDraft,
    QuestionGroupDraft,
    SessionDiagnosisResult,
    TranscriptReviewInput,
    TranscriptReviewPayload,
    TranscriptReviewResult,
)
from app.schemas.transcript import TranscriptTurnPreview
from app.services.extraction_validation import validate_extracted_groups
from app.services.model_usage import (
    MOCK_MODEL_NAME,
    MOCK_PROVIDER,
    estimate_tokens,
    extraction_input_text,
    extraction_output_text,
)
from app.services.transcript_parser import parse_transcript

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


GAP_COPY: dict[str, tuple[str, str]] = {
    "missing_conclusion": (
        "回答没有先用一句话讲清结论，听者需要自行归纳。",
        "先用一句话回答结论，再补充两到三个依据。",
    ),
    "missing_evidence": (
        "回答缺少数据、测试结果或可核对的证据。",
        "补充一个指标、测试结果或具体样本，并说明它如何支持结论。",
    ),
    "missing_tradeoff": (
        "回答没有说明方案取舍和关键约束。",
        "补充一个被放弃的方案、它的代价以及当前选择的依据。",
    ),
    "missing_boundary": (
        "回答没有讲清失败边界、降级方式或恢复路径。",
        "补充一个故障场景，并说明系统如何降级、兜底和恢复。",
    ),
    "missing_ownership": (
        "回答没有讲清个人负责的部分和贡献边界。",
        "用第一人称说明自己负责的工作、具体产出和协作边界。",
    ),
    "missing_operations": (
        "回答没有覆盖上线后的监控、维护或成本约束。",
        "补充监控、值班、扩容或成本控制中的一项具体做法。",
    ),
    "missing_theory": (
        "回答没有联系学过的原则解释为什么这样做。",
        "用一个原理或模式，说明当前设计为什么成立以及何时会失效。",
    ),
    "other": (
        "回答还可以更具体，关键事实之间的联系不够清楚。",
        "补充一个具体细节，并把它和结论直接联系起来。",
    ),
}
GAP_BY_INTENT: dict[str, str] = {
    "decision_basis": "missing_tradeoff",
    "evidence": "missing_evidence",
    "ownership": "missing_ownership",
    "operations": "missing_operations",
    "failure_boundary": "missing_boundary",
    "theory": "missing_theory",
    "general": "missing_conclusion",
}


class MockSessionDiagnoser:
    """Deterministic, zero-cost diagnosis used for the local workflow."""

    provider_name = MOCK_PROVIDER
    model_name = MOCK_MODEL_NAME

    async def diagnose(
        self,
        diagnosis_input: DiagnosisInput,
    ) -> SessionDiagnosisResult:
        started_at = perf_counter()
        gap_counts: dict[str, int] = {}
        drafts: list[DiagnosisQuestionDraft] = []
        for question in diagnosis_input.questions:
            intents, severity = _analyze_question(question.question_text)
            gap_kind = GAP_BY_INTENT.get(intents[0], "other")
            gap, next_step = GAP_COPY[gap_kind]
            gap_counts[gap_kind] = gap_counts.get(gap_kind, 0) + 1
            drafts.append(
                DiagnosisQuestionDraft(
                    question_ref=question.question_ref,
                    gap_kind=gap_kind,
                    gap=gap,
                    next_step=next_step,
                    intent_codes=intents,
                    severity=severity,
                )
            )

        ranked_kinds = sorted(
            gap_counts,
            key=lambda kind: (-gap_counts[kind], GAP_KIND_ORDER.index(kind)),
        )
        priority_gaps = [
            f"{GAP_COPY[kind][0]}（涉及 {gap_counts[kind]} 题）"
            for kind in ranked_kinds[:3]
        ]
        next_actions = [GAP_COPY[kind][1] for kind in ranked_kinds[:3]]
        payload = DiagnosisPayload(
            summary=(
                f"本次诊断覆盖 {len(drafts)} 道活跃问题。"
                "先补齐出现频次最高的缺口，再用一句话结论和具体证据重新作答。"
            ),
            strengths=["已保留原始问答和问题组结构，可以据此继续复盘。"],
            priority_gaps=priority_gaps,
            next_actions=next_actions,
            questions=drafts,
        )
        return SessionDiagnosisResult(
            provider=self.provider_name,
            model_name=self.model_name,
            input_tokens=estimate_tokens(diagnosis_input.model_dump_json()),
            output_tokens=estimate_tokens(payload.model_dump_json()),
            estimated_cost=Decimal("0.000000"),
            latency_ms=round((perf_counter() - started_at) * 1000),
            summary=payload.summary,
            strengths=payload.strengths,
            priority_gaps=payload.priority_gaps,
            next_actions=payload.next_actions,
            questions=payload.questions,
        )


class MockTranscriptReviewer:
    """Deterministic, zero-cost transcript audit for the local workflow."""

    provider_name = MOCK_PROVIDER
    model_name = MOCK_MODEL_NAME

    async def review(
        self,
        review_input: TranscriptReviewInput,
    ) -> TranscriptReviewResult:
        started_at = perf_counter()
        transcript = review_input.transcript.replace("\r\n", "\n").strip()
        turns = parse_transcript(transcript)
        issues: list[str] = []
        groups: list[QuestionGroupDraft] = []

        if not turns:
            issues.append(
                "没有识别到独占一行的说话人标签。请按“评审”下一行放问题、"
                "“用户”下一行放回答的格式整理转写，再重新审核。"
            )
            is_reasonable = False
        else:
            groups = MockQuestionExtractor().extract_groups(turns)
            if not groups:
                issues.append(
                    "已识别到发言人，但没有找到带问号的评审方问题。"
                    "请补充完整的问题和回答后再审核。"
                )
                is_reasonable = False
            else:
                try:
                    validate_extracted_groups(groups, turns)
                except QuestionExtractionError as exc:
                    issues.append(str(exc))
                    groups = []
                    is_reasonable = False
                else:
                    is_reasonable = True
                    for group in groups:
                        for question in group.questions:
                            if question.answer_text is None:
                                issues.append(
                                    f"“{question.question_text[:40]}”之后没有识别到"
                                    "用户回答，请确认转写是否完整。"
                                )

        payload = TranscriptReviewPayload(
            is_reasonable=is_reasonable,
            issues=issues,
            cleaned_transcript=transcript,
            question_groups=groups if is_reasonable else [],
        )
        return TranscriptReviewResult(
            provider=self.provider_name,
            model_name=self.model_name,
            input_tokens=estimate_tokens(review_input.model_dump_json()),
            output_tokens=estimate_tokens(payload.model_dump_json()),
            estimated_cost=Decimal("0.000000"),
            latency_ms=round((perf_counter() - started_at) * 1000),
            is_reasonable=payload.is_reasonable,
            issues=payload.issues,
            cleaned_transcript=payload.cleaned_transcript,
            question_groups=payload.question_groups,
        )
