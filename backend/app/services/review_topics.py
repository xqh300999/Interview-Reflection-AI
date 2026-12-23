from collections.abc import Iterable
from uuid import UUID

from app.schemas.review import ReviewTopicResponse

INTENT_LABELS = {
    "decision_basis": "决策依据",
    "evidence": "证据核验",
    "ownership": "个人贡献",
    "operations": "运维责任",
    "failure_boundary": "容灾边界",
    "theory": "架构理论",
    "general": "综合追问",
}


def summarize_review_topics(
    rows: Iterable[tuple[object, UUID]],
    *,
    min_sessions: int = 2,
    limit: int = 6,
) -> list[ReviewTopicResponse]:
    """Aggregate question intent tags without exposing question or answer text."""
    question_counts: dict[str, int] = {}
    sessions_by_code: dict[str, set[UUID]] = {}

    for raw_codes, session_id in rows:
        if not isinstance(raw_codes, list):
            continue
        codes = {
            code.strip()
            for code in raw_codes
            if isinstance(code, str) and code.strip()
        }
        for code in codes:
            question_counts[code] = question_counts.get(code, 0) + 1
            sessions_by_code.setdefault(code, set()).add(session_id)

    ranked_codes = sorted(
        question_counts,
        key=lambda code: (
            -question_counts[code],
            -len(sessions_by_code[code]),
            code,
        ),
    )
    return [
        ReviewTopicResponse(
            code=code,
            label=INTENT_LABELS.get(code, code),
            question_count=question_counts[code],
            session_count=len(sessions_by_code[code]),
        )
        for code in ranked_codes
        if len(sessions_by_code[code]) >= min_sessions
    ][:limit]
