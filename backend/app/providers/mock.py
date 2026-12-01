import re

from app.providers.schemas import QuestionDraft, QuestionGroupDraft
from app.schemas.transcript import TranscriptTurnPreview

QUESTION_ROLES = {"reviewer", "professor", "expert"}

INTENT_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("decision_basis", re.compile(r"为什么|依据|原因|选型|区别|方案|比较")),
    ("evidence", re.compile(r"数据|测试|多少|阈值|指标|并发|延迟|样本")),
    ("ownership", re.compile(r"你|个人|负责|贡献|谁")),
    ("operations", re.compile(r"运维|SLA|巡检|维护|人力|值班")),
    ("failure_boundary", re.compile(r"故障|容灾|降级|单点|失败|兜底|恢复")),
    ("theory", re.compile(r"理论|原则|模式|DDD|演进|依据")),
]


class MockQuestionExtractor:
    """Deterministic extractor used to validate the product workflow without an LLM."""

    def extract_groups(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> list[QuestionGroupDraft]:
        groups: list[QuestionGroupDraft] = []

        for index, turn in enumerate(turns):
            if turn.speaker_role not in QUESTION_ROLES:
                continue
            if "?" not in turn.text and "？" not in turn.text:
                continue

            intents = [
                code for code, pattern in INTENT_RULES if pattern.search(turn.text)
            ] or ["general"]
            severity = 5 if any(
                code in intents
                for code in ("operations", "failure_boundary", "evidence")
            ) else 4 if any(
                code in intents for code in ("decision_basis", "theory")
            ) else 3

            answer_text: str | None = None
            answer_turn_no: int | None = None
            if index + 1 < len(turns) and turns[index + 1].speaker_role == "user":
                answer_text = turns[index + 1].text
                answer_turn_no = turns[index + 1].sequence_no

            title = turn.text.strip().replace("\n", " ")[:80]
            if len(turn.text.strip()) > 80:
                title += "..."

            groups.append(
                QuestionGroupDraft(
                    title=title,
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
