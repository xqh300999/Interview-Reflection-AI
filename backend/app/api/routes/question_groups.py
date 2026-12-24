from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.session import get_db_session
from app.models.session import Answer, DefenseSession, Question, QuestionGroup
from app.schemas.session import QuestionGroupResponse, QuestionGroupUpdateRequest

router = APIRouter(prefix="/question-groups")
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


def _load_options() -> tuple:
    return (
        selectinload(QuestionGroup.questions).selectinload(Question.answer),
    )


async def _load_group(
    db: AsyncSession,
    group_id: UUID,
    *,
    include_deleted: bool = False,
) -> QuestionGroup | None:
    statement = (
        select(QuestionGroup)
        .join(QuestionGroup.session)
        .where(QuestionGroup.id == group_id)
        .options(*_load_options())
    )
    statement = statement.where(DefenseSession.deleted_at.is_(None))
    if not include_deleted:
        statement = statement.where(QuestionGroup.deleted_at.is_(None))
    result = await db.execute(statement)
    return result.scalar_one_or_none()


async def _reload_group(db: AsyncSession, group_id: UUID) -> QuestionGroup:
    result = await db.execute(
        select(QuestionGroup)
        .where(QuestionGroup.id == group_id)
        .options(*_load_options())
        .execution_options(populate_existing=True)
    )
    return result.scalar_one()


@router.delete("/{group_id}", response_model=QuestionGroupResponse)
async def delete_question_group(
    group_id: UUID,
    db: DbSession,
) -> QuestionGroup:
    group = await _load_group(db, group_id, include_deleted=True)
    if group is None:
        raise HTTPException(status_code=404, detail="问题组不存在。")
    if group.deleted_at is not None:
        return group

    now = datetime.now(UTC)
    group.deleted_at = now
    group.updated_at = now
    await db.commit()
    return await _reload_group(db, group.id)


@router.post("/{group_id}/restore", response_model=QuestionGroupResponse)
async def restore_question_group(
    group_id: UUID,
    db: DbSession,
) -> QuestionGroup:
    group = await _load_group(db, group_id, include_deleted=True)
    if group is None:
        raise HTTPException(status_code=404, detail="问题组不存在。")
    if group.deleted_at is None:
        return group

    now = datetime.now(UTC)
    group.deleted_at = None
    group.updated_at = now
    await db.commit()
    return await _reload_group(db, group.id)


@router.delete(
    "/{group_id}/questions/{question_id}",
    response_model=QuestionGroupResponse,
)
async def delete_question(
    group_id: UUID,
    question_id: UUID,
    db: DbSession,
) -> QuestionGroup:
    group = await _load_group(db, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="问题组不存在。")

    question = next((item for item in group.questions if item.id == question_id), None)
    if question is None:
        raise HTTPException(status_code=404, detail="问题不存在或不属于该问题组。")
    if question.deleted_at is not None:
        return group
    if any(
        child.parent_question_id == question.id and child.deleted_at is None
        for child in group.questions
    ):
        raise HTTPException(
            status_code=409,
            detail="该问题仍有未删除的追问，请先删除追问。",
        )

    now = datetime.now(UTC)
    question.deleted_at = now
    question.updated_at = now
    group.updated_at = now
    await db.commit()
    return await _reload_group(db, group.id)


@router.post(
    "/{group_id}/questions/{question_id}/restore",
    response_model=QuestionGroupResponse,
)
async def restore_question(
    group_id: UUID,
    question_id: UUID,
    db: DbSession,
) -> QuestionGroup:
    group = await _load_group(db, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="问题组不存在。")

    question = next((item for item in group.questions if item.id == question_id), None)
    if question is None:
        raise HTTPException(status_code=404, detail="问题不存在或不属于该问题组。")
    if question.deleted_at is None:
        return group

    parent = next(
        (item for item in group.questions if item.id == question.parent_question_id),
        None,
    )
    if question.parent_question_id is not None and (
        parent is None or parent.deleted_at is not None
    ):
        raise HTTPException(
            status_code=409,
            detail="请先恢复上一级问题。",
        )

    now = datetime.now(UTC)
    question.deleted_at = None
    question.updated_at = now
    group.updated_at = now
    await db.commit()
    return await _reload_group(db, group.id)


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
        if questions_by_id[update.id].deleted_at is not None:
            raise HTTPException(
                status_code=409,
                detail="问题已删除，请先恢复后再编辑。",
            )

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

        if update.question_type is not None and update.question_type != question.question_type:
            question.question_type = update.question_type
            question.is_user_edited = True
            question.updated_at = now
            changed = True

        if (
            update.intent_codes is not None
            and update.intent_codes != question.intent_codes
        ):
            question.intent_codes = list(update.intent_codes)
            question.is_user_edited = True
            question.updated_at = now
            changed = True

        if update.severity is not None and update.severity != question.severity:
            question.severity = update.severity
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
    return await _reload_group(db, group.id)
