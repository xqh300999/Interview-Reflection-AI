from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.session import get_db_session
from app.models.session import DefenseSession, Question, QuestionGroup, RetryAnswer
from app.schemas.retry import (
    RetryAnswerResponse,
    RetryComparisonRequest,
    RetryCreateRequest,
    RetryGroupResponse,
    RetryQuestionResponse,
    RetrySessionResponse,
    RetryWorkspaceResponse,
)

router = APIRouter()
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
QUESTION_NOT_FOUND = "问题不存在或已删除。"


def _question_load_options() -> tuple:
    return (
        selectinload(Question.answer),
        selectinload(Question.retry_answers),
        selectinload(Question.group).selectinload(QuestionGroup.session),
    )


async def _load_active_question(
    db: AsyncSession,
    question_id: UUID,
) -> Question | None:
    result = await db.execute(
        select(Question)
        .join(Question.group)
        .join(QuestionGroup.session)
        .where(
            Question.id == question_id,
            DefenseSession.deleted_at.is_(None),
            Question.deleted_at.is_(None),
            QuestionGroup.deleted_at.is_(None),
        )
        .options(*_question_load_options())
    )
    return result.scalar_one_or_none()


def _workspace(question: Question) -> RetryWorkspaceResponse:
    return RetryWorkspaceResponse(
        question=RetryQuestionResponse.model_validate(question),
        group=RetryGroupResponse.model_validate(question.group),
        session=RetrySessionResponse.model_validate(question.group.session),
        original_answer_text=(
            question.answer.answer_text if question.answer is not None else None
        ),
        retries=[
            RetryAnswerResponse.model_validate(retry)
            for retry in question.retry_answers
        ],
    )


@router.get(
    "/questions/{question_id}/retries",
    response_model=RetryWorkspaceResponse,
)
async def get_retry_workspace(
    question_id: UUID,
    db: DbSession,
) -> RetryWorkspaceResponse:
    question = await _load_active_question(db, question_id)
    if question is None:
        raise HTTPException(status_code=404, detail=QUESTION_NOT_FOUND)
    return _workspace(question)


@router.post(
    "/questions/{question_id}/retries",
    response_model=RetryAnswerResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_retry_answer(
    question_id: UUID,
    payload: RetryCreateRequest,
    db: DbSession,
) -> RetryAnswer:
    question = await _load_active_question(db, question_id)
    if question is None:
        raise HTTPException(status_code=404, detail=QUESTION_NOT_FOUND)

    attempt_no = max(
        (retry.attempt_no for retry in question.retry_answers),
        default=0,
    ) + 1
    retry = RetryAnswer(
        question=question,
        attempt_no=attempt_no,
        answer_text=payload.answer_text,
        summary=payload.summary,
    )
    db.add(retry)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=409,
            detail="这次重答已被保存，请刷新后重试。",
        ) from None
    await db.refresh(retry)
    return retry


@router.patch(
    "/questions/{question_id}/retries/{retry_id}/comparison",
    response_model=RetryAnswerResponse,
)
async def save_retry_comparison(
    question_id: UUID,
    retry_id: UUID,
    payload: RetryComparisonRequest,
    db: DbSession,
) -> RetryAnswer:
    result = await db.execute(
        select(RetryAnswer)
        .join(RetryAnswer.question)
        .join(Question.group)
        .join(QuestionGroup.session)
        .where(
            RetryAnswer.id == retry_id,
            RetryAnswer.question_id == question_id,
            DefenseSession.deleted_at.is_(None),
            Question.deleted_at.is_(None),
            QuestionGroup.deleted_at.is_(None),
        )
    )
    retry = result.scalar_one_or_none()
    if retry is None:
        raise HTTPException(status_code=404, detail="重答不存在或已删除。")

    retry.comparison = payload.model_dump()
    retry.updated_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(retry)
    return retry
