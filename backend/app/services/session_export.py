import json
from collections.abc import Iterable
from datetime import UTC, datetime
from typing import Any

from app.models.session import (
    Answer,
    DefenseSession,
    ModelUsage,
    Question,
    QuestionGroup,
    Reflection,
    RetryAnswer,
    ReviewEvent,
    ReviewTask,
    SessionDiagnosis,
    TranscriptTurn,
)


def _inline(text: str) -> str:
    """Keep user-entered text on one Markdown heading line."""
    return " ".join(text.split())


def _question_heading(group_no: int, index: int, question: Question) -> str:
    label = "主问题" if question.depth == 0 else f"追问（第 {question.depth} 层）"
    edited = "（人工修订）" if question.is_user_edited else ""
    return f"### {group_no}.{index} {label}{edited}"


def _render_question(group_no: int, index: int, question: Question) -> list[str]:
    lines = [
        _question_heading(group_no, index, question),
        "",
        question.question_text.strip(),
        "",
        "**回答**",
        "",
    ]
    answer_text = question.answer.answer_text if question.answer else None
    if answer_text and answer_text.strip():
        lines.append(answer_text.strip())
    else:
        lines.append("_（暂无回答）_")
    lines.append("")
    return lines


def _render_group(group: QuestionGroup) -> Iterable[str]:
    edited = "是" if group.is_user_edited else "否"
    lines = [
        f"## {group.group_no}. {_inline(group.title)}",
        "",
        f"- 严重度：{group.severity}",
        f"- 状态：{group.status}",
        f"- 人工修订：{edited}",
        "",
    ]
    if group.questions:
        for index, question in enumerate(group.questions, start=1):
            lines.extend(_render_question(group.group_no, index, question))
    else:
        lines.extend(["_这个活动问题组没有活动问题。_", ""])
    return lines


def render_session_markdown(session: DefenseSession) -> str:
    """Render the active question cards as a self-contained Markdown report."""
    groups = session.question_groups
    question_count = sum(len(group.questions) for group in groups)
    lines = [
        f"# {_inline(session.title)}",
        "",
        "> 答辩错题本 · 复盘问题卡导出",
        "",
        f"- 创建时间：{session.created_at.isoformat()}",
        f"- 场次类型：{session.session_type}",
        f"- 场次状态：{session.status}",
        f"- 活动问题组：{len(groups)}",
        f"- 活动问题：{question_count}",
        "",
        "> 本文件只包含当前活动的问题组与问题。已删除内容、原始转写和内部标识不在导出范围内。",
        "",
    ]
    if not groups:
        lines.extend(["没有可导出的活动问题组。", ""])
    else:
        for group in groups:
            lines.extend(_render_group(group))
    return "\n".join(lines).rstrip() + "\n"


def _iso_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _render_answer(answer: Answer) -> dict[str, Any]:
    return {
        "id": str(answer.id),
        "question_id": str(answer.question_id),
        "source_turn_no": answer.source_turn_no,
        "answer_text": answer.answer_text,
        "summary": answer.summary,
        "metadata_json": answer.metadata_json,
        "is_user_edited": answer.is_user_edited,
        "updated_at": _iso_datetime(answer.updated_at),
    }


def _render_review_task(task: ReviewTask) -> dict[str, Any]:
    return {
        "id": str(task.id),
        "question_id": str(task.question_id),
        "status": task.status,
        "due_at": _iso_datetime(task.due_at),
        "last_reviewed_at": _iso_datetime(task.last_reviewed_at),
        "last_self_rating": task.last_self_rating,
        "interval_days": task.interval_days,
        "created_at": _iso_datetime(task.created_at),
        "updated_at": _iso_datetime(task.updated_at),
    }


def _render_retry_answer(retry: RetryAnswer) -> dict[str, Any]:
    return {
        "id": str(retry.id),
        "question_id": str(retry.question_id),
        "attempt_no": retry.attempt_no,
        "audio_reference": retry.audio_reference,
        "answer_text": retry.answer_text,
        "summary": retry.summary,
        "comparison": retry.comparison,
        "created_at": _iso_datetime(retry.created_at),
        "updated_at": _iso_datetime(retry.updated_at),
    }


def _render_reflection(reflection: Reflection) -> dict[str, Any]:
    return {
        "id": str(reflection.id),
        "question_id": str(reflection.question_id),
        "audio_reference": reflection.audio_reference,
        "transcript": reflection.transcript,
        "self_rating": reflection.self_rating,
        "key_reason": reflection.key_reason,
        "next_action": reflection.next_action,
        "created_at": _iso_datetime(reflection.created_at),
        "updated_at": _iso_datetime(reflection.updated_at),
    }


def _render_review_event(event: ReviewEvent) -> dict[str, Any]:
    return {
        "id": str(event.id),
        "question_id": str(event.question_id),
        "result": event.result,
        "self_rating": event.self_rating,
        "due_at": _iso_datetime(event.due_at),
        "interval_days": event.interval_days,
        "reviewed_at": _iso_datetime(event.reviewed_at),
    }


def _render_question_json(question: Question) -> dict[str, Any]:
    return {
        "id": str(question.id),
        "group_id": str(question.group_id),
        "parent_question_id": (
            str(question.parent_question_id)
            if question.parent_question_id is not None
            else None
        ),
        "source_turn_no": question.source_turn_no,
        "depth": question.depth,
        "question_text": question.question_text,
        "asker_role": question.asker_role,
        "question_type": question.question_type,
        "intent_codes": list(question.intent_codes or []),
        "severity": question.severity,
        "is_user_edited": question.is_user_edited,
        "updated_at": _iso_datetime(question.updated_at),
        "deleted_at": _iso_datetime(question.deleted_at),
        "answer": _render_answer(question.answer) if question.answer is not None else None,
        "review_task": (
            _render_review_task(question.review_task)
            if question.review_task is not None
            else None
        ),
        "retry_answers": [
            _render_retry_answer(retry) for retry in question.retry_answers
        ],
        "reflection": (
            _render_reflection(question.reflection)
            if question.reflection is not None
            else None
        ),
        "review_events": [
            _render_review_event(event)
            for event in sorted(
                question.review_events,
                key=lambda event: (event.reviewed_at, str(event.id)),
            )
        ],
    }


def _render_group_json(group: QuestionGroup) -> dict[str, Any]:
    return {
        "id": str(group.id),
        "session_id": str(group.session_id),
        "group_no": group.group_no,
        "title": group.title,
        "severity": group.severity,
        "status": group.status,
        "is_user_edited": group.is_user_edited,
        "updated_at": _iso_datetime(group.updated_at),
        "deleted_at": _iso_datetime(group.deleted_at),
        "questions": [
            _render_question_json(question) for question in group.questions
        ],
    }


def _render_transcript_turn(turn: TranscriptTurn) -> dict[str, Any]:
    return {
        "id": str(turn.id),
        "session_id": str(turn.session_id),
        "sequence_no": turn.sequence_no,
        "speaker_role": turn.speaker_role,
        "speaker_label": turn.speaker_label,
        "text": turn.text,
        "turn_type": turn.turn_type,
    }


def _render_model_usage(usage: ModelUsage) -> dict[str, Any]:
    return {
        "id": str(usage.id),
        "session_id": str(usage.session_id),
        "task_type": usage.task_type,
        "provider": usage.provider,
        "model_name": usage.model_name,
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "estimated_cost": str(usage.estimated_cost),
        "latency_ms": usage.latency_ms,
        "status": usage.status,
        "error_message": usage.error_message,
        "created_at": _iso_datetime(usage.created_at),
    }


def _render_session_diagnosis(diagnosis: SessionDiagnosis) -> dict[str, Any]:
    return {
        "id": str(diagnosis.id),
        "summary": diagnosis.summary,
        "strengths": list(diagnosis.strengths or []),
        "priority_gaps": list(diagnosis.priority_gaps or []),
        "next_actions": list(diagnosis.next_actions or []),
        "question_findings": diagnosis.question_findings or [],
        "provider": diagnosis.provider,
        "model_name": diagnosis.model_name,
        "input_tokens": diagnosis.input_tokens,
        "output_tokens": diagnosis.output_tokens,
        "estimated_cost": str(diagnosis.estimated_cost),
        "latency_ms": diagnosis.latency_ms,
        "analyzed_at": _iso_datetime(diagnosis.analyzed_at),
        "review_tasks_created": diagnosis.review_tasks_created,
    }


def _render_session_record(session: DefenseSession) -> dict[str, Any]:
    return {
        "session": {
            "id": str(session.id),
            "title": session.title,
            "session_type": session.session_type,
            "status": session.status,
            "budget_limit": (
                str(session.budget_limit)
                if session.budget_limit is not None
                else None
            ),
            "raw_text": session.raw_text,
            "created_at": _iso_datetime(session.created_at),
            "updated_at": _iso_datetime(session.updated_at),
            "deleted_at": _iso_datetime(session.deleted_at),
        },
        "transcript_turns": [
            _render_transcript_turn(turn) for turn in session.turns
        ],
        "question_groups": [
            _render_group_json(group) for group in session.question_groups
        ],
        "model_usages": [
            _render_model_usage(usage) for usage in session.model_usages
        ],
        "diagnosis": (
            _render_session_diagnosis(session.diagnosis)
            if session.diagnosis is not None
            else None
        ),
    }


def render_session_json(session: DefenseSession) -> str:
    """Render every record of one session as a versioned, read-only backup."""
    payload = {
        "export_version": 2,
        "exported_at": _iso_datetime(datetime.now(UTC)),
        "includes_deleted": True,
        **_render_session_record(session),
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def render_library_json(
    sessions: Iterable[DefenseSession],
    *,
    includes_deleted_sessions: bool,
    exported_at: datetime | None = None,
) -> str:
    """Render every supplied session as one versioned, read-only backup."""
    records = [_render_session_record(session) for session in sessions]
    payload = {
        "export_version": 2,
        "exported_at": _iso_datetime(exported_at or datetime.now(UTC)),
        "includes_deleted_sessions": includes_deleted_sessions,
        "session_count": len(records),
        "sessions": records,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
