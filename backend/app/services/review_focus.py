from collections.abc import Iterable
from dataclasses import dataclass, field
from uuid import UUID

from app.schemas.review import ReviewFocusResponse
from app.services.review_topics import INTENT_LABELS


@dataclass
class _FocusStats:
    question_count: int = 0
    pending_count: int = 0
    skipped_count: int = 0
    completed_count: int = 0
    high_severity_unmastered_count: int = 0
    session_ids: set[UUID] = field(default_factory=set)


def summarize_review_focus(
    rows: Iterable[tuple[object, str, int, UUID]],
    *,
    limit: int = 5,
) -> list[ReviewFocusResponse]:
    """Aggregate unresolved review work by validated question intent code."""
    stats_by_code: dict[str, _FocusStats] = {}

    for raw_codes, status, severity, session_id in rows:
        if not isinstance(raw_codes, list) or status not in {
            "pending",
            "skipped",
            "completed",
        }:
            continue
        codes = {
            code.strip()
            for code in raw_codes
            if isinstance(code, str) and code.strip()
        }
        for code in codes:
            stats = stats_by_code.setdefault(code, _FocusStats())
            stats.question_count += 1
            if status == "pending":
                stats.pending_count += 1
            elif status == "skipped":
                stats.skipped_count += 1
            else:
                stats.completed_count += 1
            if status != "completed":
                stats.session_ids.add(session_id)
                if severity >= 4:
                    stats.high_severity_unmastered_count += 1

    ranked_codes = sorted(
        stats_by_code,
        key=lambda code: (
            -stats_by_code[code].high_severity_unmastered_count,
            -(stats_by_code[code].pending_count + stats_by_code[code].skipped_count),
            -stats_by_code[code].question_count,
            code,
        ),
    )
    return [
        ReviewFocusResponse(
            code=code,
            label=INTENT_LABELS.get(code, code),
            question_count=stats_by_code[code].question_count,
            pending_count=stats_by_code[code].pending_count,
            skipped_count=stats_by_code[code].skipped_count,
            completed_count=stats_by_code[code].completed_count,
            unmastered_count=(
                stats_by_code[code].pending_count + stats_by_code[code].skipped_count
            ),
            high_severity_unmastered_count=(
                stats_by_code[code].high_severity_unmastered_count
            ),
            session_count=len(stats_by_code[code].session_ids),
        )
        for code in ranked_codes
        if stats_by_code[code].pending_count + stats_by_code[code].skipped_count > 0
    ][:limit]
