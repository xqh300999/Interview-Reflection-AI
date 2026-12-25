from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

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
from app.schemas.session_backup import (
    LibraryBackupImport,
    SessionBackupImport,
    SessionBackupRecord,
)


def _build_session_copy(backup: SessionBackupRecord) -> DefenseSession:
    source = backup.session
    session = DefenseSession(
        id=uuid4(),
        title=source.title,
        session_type=source.session_type,
        status=source.status,
        raw_text=source.raw_text,
        budget_limit=source.budget_limit,
        created_at=source.created_at,
        updated_at=source.updated_at,
        deleted_at=source.deleted_at,
    )

    for source_turn in backup.transcript_turns:
        session.turns.append(
            TranscriptTurn(
                id=uuid4(),
                sequence_no=source_turn.sequence_no,
                speaker_role=source_turn.speaker_role,
                speaker_label=source_turn.speaker_label,
                text=source_turn.text,
                turn_type=source_turn.turn_type,
            )
        )

    question_map: dict[UUID, Question] = {}
    for source_group in backup.question_groups:
        group = QuestionGroup(
            id=uuid4(),
            group_no=source_group.group_no,
            title=source_group.title,
            severity=source_group.severity,
            status=source_group.status,
            is_user_edited=source_group.is_user_edited,
            updated_at=source_group.updated_at,
            deleted_at=source_group.deleted_at,
        )
        session.question_groups.append(group)
        for source_question in source_group.questions:
            question = Question(
                id=uuid4(),
                source_turn_no=source_question.source_turn_no,
                depth=source_question.depth,
                question_text=source_question.question_text,
                asker_role=source_question.asker_role,
                question_type=source_question.question_type,
                intent_codes=list(source_question.intent_codes),
                severity=source_question.severity,
                is_user_edited=source_question.is_user_edited,
                updated_at=source_question.updated_at,
                deleted_at=source_question.deleted_at,
            )
            group.questions.append(question)
            question_map[source_question.id] = question

            if source_question.answer is not None:
                question.answer = Answer(
                    id=uuid4(),
                    source_turn_no=source_question.answer.source_turn_no,
                    answer_text=source_question.answer.answer_text,
                    summary=source_question.answer.summary,
                    metadata_json=dict(source_question.answer.metadata_json),
                    is_user_edited=source_question.answer.is_user_edited,
                    updated_at=source_question.answer.updated_at,
                )
            if source_question.review_task is not None:
                task = source_question.review_task
                question.review_task = ReviewTask(
                    id=uuid4(),
                    status=task.status,
                    due_at=task.due_at,
                    last_reviewed_at=task.last_reviewed_at,
                    last_self_rating=task.last_self_rating,
                    interval_days=task.interval_days,
                    created_at=task.created_at,
                    updated_at=task.updated_at,
                )
            if source_question.reflection is not None:
                reflection = source_question.reflection
                question.reflection = Reflection(
                    id=uuid4(),
                    audio_reference=reflection.audio_reference,
                    transcript=reflection.transcript,
                    self_rating=reflection.self_rating,
                    key_reason=reflection.key_reason,
                    next_action=reflection.next_action,
                    created_at=reflection.created_at,
                    updated_at=reflection.updated_at,
                )
            for source_retry in source_question.retry_answers:
                question.retry_answers.append(
                    RetryAnswer(
                        id=uuid4(),
                        attempt_no=source_retry.attempt_no,
                        audio_reference=source_retry.audio_reference,
                        answer_text=source_retry.answer_text,
                        summary=source_retry.summary,
                        comparison=source_retry.comparison,
                        created_at=source_retry.created_at,
                        updated_at=source_retry.updated_at,
                    )
                )
            for source_event in source_question.review_events:
                question.review_events.append(
                    ReviewEvent(
                        id=uuid4(),
                        result=source_event.result,
                        self_rating=source_event.self_rating,
                        due_at=source_event.due_at,
                        interval_days=source_event.interval_days,
                        reviewed_at=source_event.reviewed_at,
                    )
                )

    for source_group in backup.question_groups:
        for source_question in source_group.questions:
            if source_question.parent_question_id is not None:
                question_map[source_question.id].parent = question_map[
                    source_question.parent_question_id
                ]

    for source_usage in backup.model_usages:
        session.model_usages.append(
            ModelUsage(
                id=uuid4(),
                task_type=source_usage.task_type,
                provider=source_usage.provider,
                model_name=source_usage.model_name,
                input_tokens=source_usage.input_tokens,
                output_tokens=source_usage.output_tokens,
                estimated_cost=source_usage.estimated_cost,
                latency_ms=source_usage.latency_ms,
                status=source_usage.status,
                error_message=source_usage.error_message,
                created_at=source_usage.created_at,
            )
        )

    if backup.diagnosis is not None:
        source_diagnosis = backup.diagnosis
        session.diagnosis = SessionDiagnosis(
            id=uuid4(),
            summary=source_diagnosis.summary,
            strengths=list(source_diagnosis.strengths),
            priority_gaps=list(source_diagnosis.priority_gaps),
            next_actions=list(source_diagnosis.next_actions),
            question_findings=[
                {
                    **finding.model_dump(mode="json"),
                    "question_id": str(question_map[finding.question_id].id),
                }
                for finding in source_diagnosis.question_findings
            ],
            provider=source_diagnosis.provider,
            model_name=source_diagnosis.model_name,
            input_tokens=source_diagnosis.input_tokens,
            output_tokens=source_diagnosis.output_tokens,
            estimated_cost=source_diagnosis.estimated_cost,
            latency_ms=source_diagnosis.latency_ms,
            analyzed_at=source_diagnosis.analyzed_at,
            review_tasks_created=source_diagnosis.review_tasks_created,
        )

    return session


async def _commit_copies(db: AsyncSession) -> None:
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise


async def import_session_backup(
    db: AsyncSession,
    backup: SessionBackupImport,
) -> DefenseSession:
    session = _build_session_copy(backup)
    db.add(session)
    await _commit_copies(db)
    return session


async def import_library_backup(
    db: AsyncSession,
    backup: LibraryBackupImport,
) -> list[DefenseSession]:
    sessions = [_build_session_copy(record) for record in backup.sessions]
    if sessions:
        db.add_all(sessions)
        await _commit_copies(db)
    return sessions
