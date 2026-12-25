from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.session import DefenseSession, Question, ReviewTask, SessionDiagnosis
from app.providers.schemas import (
    DiagnosisInput,
    DiagnosisQuestionInput,
    SessionDiagnosisResult,
)
from app.schemas.transcript import TranscriptTurnPreview


def _active_question_pairs(session: DefenseSession) -> list[tuple[Question, str]]:
    return [
        (question, group.title)
        for group in session.question_groups
        for question in group.questions
    ]


def build_diagnosis_input(session: DefenseSession) -> DiagnosisInput:
    pairs = _active_question_pairs(session)
    questions = [
        DiagnosisQuestionInput(
            question_ref=index,
            group_title=group_title,
            question_text=question.question_text,
            answer_text=(
                None
                if question.answer is None
                else question.answer.summary or question.answer.answer_text
            ),
            depth=question.depth,
            intent_codes=list(question.intent_codes),
            severity=question.severity,
        )
        for index, (question, group_title) in enumerate(pairs, start=1)
    ]
    turns = [
        TranscriptTurnPreview(
            sequence_no=turn.sequence_no,
            speaker_label=turn.speaker_label,
            speaker_role=turn.speaker_role,
            text=turn.text,
        )
        for turn in session.turns
    ]
    return DiagnosisInput(title=session.title, turns=turns, questions=questions)


async def apply_session_diagnosis(
    db: AsyncSession,
    session: DefenseSession,
    diagnosis_input: DiagnosisInput,
    result: SessionDiagnosisResult,
) -> SessionDiagnosis:
    """Apply one validated diagnosis while keeping existing review progress."""
    now = datetime.now(UTC)
    pairs = _active_question_pairs(session)
    finding_by_ref = {draft.question_ref: draft for draft in result.questions}
    findings: list[dict[str, object]] = []

    for index, (question, group_title) in enumerate(pairs, start=1):
        draft = finding_by_ref[index]
        if not question.is_user_edited:
            question.intent_codes = list(draft.intent_codes)
            question.severity = draft.severity
        findings.append(
            {
                "question_id": str(question.id),
                "group_title": group_title,
                "question_text": question.question_text,
                "gap_kind": draft.gap_kind,
                "gap": draft.gap,
                "next_step": draft.next_step,
            }
        )

    active_question_ids = [question.id for question, _ in pairs]
    existing_task_ids = set()
    if active_question_ids:
        existing_task_ids = set(
            (
                await db.scalars(
                    select(ReviewTask.question_id).where(
                        ReviewTask.question_id.in_(active_question_ids)
                    )
                )
            ).all()
        )
    new_tasks = [
        ReviewTask(question_id=question.id)
        for question in (question for question, _ in pairs)
        if question.id not in existing_task_ids
    ]
    if new_tasks:
        db.add_all(new_tasks)

    diagnosis = session.diagnosis
    if diagnosis is None:
        diagnosis = SessionDiagnosis(session_id=session.id)
        session.diagnosis = diagnosis

    diagnosis.summary = result.summary
    diagnosis.strengths = list(result.strengths)
    diagnosis.priority_gaps = list(result.priority_gaps)
    diagnosis.next_actions = list(result.next_actions)
    diagnosis.question_findings = findings
    diagnosis.provider = result.provider
    diagnosis.model_name = result.model_name
    diagnosis.input_tokens = result.input_tokens
    diagnosis.output_tokens = result.output_tokens
    diagnosis.estimated_cost = result.estimated_cost
    diagnosis.latency_ms = result.latency_ms
    diagnosis.review_tasks_created = len(new_tasks)
    diagnosis.analyzed_at = now
    session.updated_at = now
    await db.flush()
    return diagnosis
