from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.session import get_db_session
from app.models.session import (
    DefenseSession,
    Question,
    QuestionGroup,
    ReviewEvent,
    ReviewTask,
)
from app.schemas.review import (
    ReviewFocusResponse,
    ReviewHistoryEntryResponse,
    ReviewStatus,
    ReviewTaskResponse,
    ReviewTopicResponse,
    ReviewUpdateRequest,
)
from app.schemas.session import QuestionType
from app.services.review_focus import summarize_review_focus
from app.services.review_topics import summarize_review_topics

router = APIRouter()
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


def _load_options() -> tuple:
    return (
        selectinload(ReviewTask.question)
        .selectinload(Question.group)
        .selectinload(QuestionGroup.session),
    )


def _load_event_options() -> tuple:
    return (
        selectinload(ReviewEvent.question)
        .selectinload(Question.group)
        .selectinload(QuestionGroup.session),
    )


def _active_tasks_statement():
    return (
        select(ReviewTask)
        .join(ReviewTask.question)
        .join(Question.group)
        .join(QuestionGroup.session)
        .where(
            DefenseSession.deleted_at.is_(None),
            Question.deleted_at.is_(None),
            QuestionGroup.deleted_at.is_(None),
        )
    )


def _active_events_statement():
    return (
        select(ReviewEvent)
        .join(ReviewEvent.question)
        .join(Question.group)
        .join(QuestionGroup.session)
        .where(
            DefenseSession.deleted_at.is_(None),
            Question.deleted_at.is_(None),
            QuestionGroup.deleted_at.is_(None),
        )
    )


@router.get("/review-tasks", response_model=list[ReviewTaskResponse])
async def list_review_tasks(
    db: DbSession,
    status: ReviewStatus | None = None,
    question_type: QuestionType | None = None,
    min_severity: int | None = Query(default=None, ge=1, le=5),
) -> list[ReviewTask]:
    statement = _active_tasks_statement().options(*_load_options())
    if status is not None:
        statement = statement.where(ReviewTask.status == status)
    if question_type is not None:
        statement = statement.where(Question.question_type == question_type)
    if min_severity is not None:
        statement = statement.where(Question.severity >= min_severity)

    statement = statement.order_by(
        Question.severity.desc(),
        ReviewTask.due_at.asc(),
        ReviewTask.created_at.asc(),
        ReviewTask.id.asc(),
    )
    result = await db.execute(statement)
    return list(result.scalars().all())


@router.get("/review/topics", response_model=list[ReviewTopicResponse])
async def list_review_topics(
    db: DbSession,
    min_sessions: int = Query(default=2, ge=1, le=20),
    limit: int = Query(default=6, ge=1, le=20),
) -> list[ReviewTopicResponse]:
    statement = (
        select(Question.intent_codes, QuestionGroup.session_id)
        .join(Question.group)
        .join(QuestionGroup.session)
        .where(
            DefenseSession.deleted_at.is_(None),
            Question.deleted_at.is_(None),
            QuestionGroup.deleted_at.is_(None),
        )
    )
    result = await db.execute(statement)
    return summarize_review_topics(
        result.all(),
        min_sessions=min_sessions,
        limit=limit,
    )


@router.get("/review/focus", response_model=list[ReviewFocusResponse])
async def list_review_focus(
    db: DbSession,
    limit: int = Query(default=5, ge=1, le=20),
) -> list[ReviewFocusResponse]:
    statement = (
        select(
            Question.intent_codes,
            ReviewTask.status,
            Question.severity,
            QuestionGroup.session_id,
        )
        .join(ReviewTask, ReviewTask.question_id == Question.id)
        .join(Question.group)
        .join(QuestionGroup.session)
        .where(
            DefenseSession.deleted_at.is_(None),
            Question.deleted_at.is_(None),
            QuestionGroup.deleted_at.is_(None),
        )
    )
    result = await db.execute(statement)
    return summarize_review_focus(result.all(), limit=limit)


@router.get("/review/history", response_model=list[ReviewHistoryEntryResponse])
async def list_review_history(
    db: DbSession,
    limit: int = Query(default=20, ge=1, le=50),
) -> list[ReviewEvent]:
    statement = (
        _active_events_statement()
        .options(*_load_event_options())
        .order_by(ReviewEvent.reviewed_at.desc(), ReviewEvent.id.desc())
        .limit(limit)
    )
    result = await db.execute(statement)
    return list(result.scalars().all())


@router.post(
    "/questions/{question_id}/review",
    response_model=ReviewTaskResponse,
)
async def update_review_task(
    question_id: UUID,
    payload: ReviewUpdateRequest,
    db: DbSession,
) -> ReviewTask:
    question_result = await db.execute(
        select(Question)
        .join(Question.group)
        .join(QuestionGroup.session)
        .where(
            Question.id == question_id,
            DefenseSession.deleted_at.is_(None),
            Question.deleted_at.is_(None),
            QuestionGroup.deleted_at.is_(None),
        )
    )
    question = question_result.scalar_one_or_none()
    if question is None:
        raise HTTPException(status_code=404, detail="问题不存在或已删除。")

    task_result = await db.execute(
        select(ReviewTask).where(ReviewTask.question_id == question_id)
    )
    task = task_result.scalar_one_or_none()
    if task is None:
        task = ReviewTask(question=question)
        db.add(task)

    now = datetime.now(UTC)
    task.status = payload.result
    if payload.result in {"completed", "skipped"}:
        task.last_reviewed_at = now
        task.due_at = now + timedelta(days=1)
    else:
        task.due_at = now
    if payload.result == "completed":
        task.last_self_rating = payload.self_rating
    elif payload.result == "skipped":
        task.last_self_rating = None
    task.updated_at = now
    db.add(
        ReviewEvent(
            question_id=question_id,
            result=payload.result,
            self_rating=payload.self_rating if payload.result == "completed" else None,
            due_at=task.due_at,
            interval_days=task.interval_days,
            reviewed_at=now,
        )
    )
    await db.commit()

    reloaded = await db.execute(
        select(ReviewTask)
        .where(ReviewTask.id == task.id)
        .options(*_load_options())
        .execution_options(populate_existing=True)
    )
    return reloaded.scalar_one()
