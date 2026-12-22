from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.session import get_db_session
from app.models.session import Answer, Question, QuestionGroup
from app.schemas.session import QuestionGroupResponse, QuestionGroupUpdateRequest

router = APIRouter(prefix="/question-groups")
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


def _load_options() -> tuple:
    return (
        selectinload(QuestionGroup.questions).selectinload(Question.answer),
    )


async def _load_group(db: AsyncSession, group_id: UUID) -> QuestionGroup | None:
    result = await db.execute(
        select(QuestionGroup)
        .where(QuestionGroup.id == group_id)
        .options(*_load_options())
    )
    return result.scalar_one_or_none()


@router.patch("/{group_id}", response_model=QuestionGroupResponse)
async def update_question_group(
    group_id: UUID,
    payload: QuestionGroupUpdateRequest,
    db: DbSession,
) -> QuestionGroup:
    group = await _load_group(db, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="问题组不存在。")

    questions_by_id = {question.id: question for question in group.questions}
    for update in payload.questions or []:
        if update.id not in questions_by_id:
            raise HTTPException(status_code=404, detail="问题不存在或不属于该问题组。")

    changed = False
    now = datetime.now(UTC)

    if payload.title is not None and payload.title != group.title:
        group.title = payload.title
        group.is_user_edited = True
        changed = True

    for update in payload.questions or []:
        question = questions_by_id[update.id]

        if update.question_text is not None and update.question_text != question.question_text:
            question.question_text = update.question_text
            question.is_user_edited = True
            question.updated_at = now
            changed = True

        if update.answer_text is None:
            continue

        next_answer_text = update.answer_text or None
        if question.answer is None:
            if next_answer_text is None:
                continue
            question.answer = Answer(
                source_turn_no=None,
                answer_text=next_answer_text,
                is_user_edited=True,
                updated_at=now,
            )
            changed = True
        elif question.answer.answer_text != next_answer_text:
            question.answer.answer_text = next_answer_text
            question.answer.is_user_edited = True
            question.answer.updated_at = now
            changed = True

    if not changed:
        return group

    group.updated_at = now
    await db.commit()

    result = await db.execute(
        select(QuestionGroup)
        .where(QuestionGroup.id == group.id)
        .options(*_load_options())
        .execution_options(populate_existing=True)
    )
    return result.scalar_one()
