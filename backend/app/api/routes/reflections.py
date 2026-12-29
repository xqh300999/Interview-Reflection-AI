import mimetypes
from hashlib import sha256
from time import perf_counter
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Header, HTTPException, Response, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.session import get_db_session
from app.models.session import DefenseSession, Question, QuestionGroup, Reflection
from app.providers.asr import AudioTranscriptionError, build_transcriber
from app.schemas.reflection import (
    ReflectionResponse,
    ReflectionSaveRequest,
    ReflectionTranscriptionResponse,
)
from app.services.idempotency import (
    IdempotencyError,
    claim_idempotency,
    inspect_idempotency,
    mark_idempotency_failed,
    mark_idempotency_succeeded,
    request_fingerprint,
)
from app.services.model_budget import (
    ModelBudgetExceeded,
    ensure_model_call_allowed,
)
from app.services.model_usage import build_asr_usage, build_failed_usage

router = APIRouter()
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
QUESTION_NOT_FOUND = "问题不存在或已删除。"
REFLECTION_TRANSCRIPTION_OPERATION = "reflection_transcription"
AUDIO_MEDIA_TYPES = frozenset(
    {
        "audio/aac",
        "audio/aiff",
        "audio/amr",
        "audio/flac",
        "audio/mp4",
        "audio/mpeg",
        "audio/ogg",
        "audio/opus",
        "audio/wav",
        "audio/webm",
        "audio/x-aiff",
        "audio/x-flac",
        "audio/x-m4a",
        "audio/x-ms-wma",
        "audio/x-wav",
        "video/x-flv",
        "video/x-matroska",
        "video/x-msvideo",
        "video/x-ms-wmv",
        "video/webm",
    }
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
    )
    return result.scalar_one_or_none()


async def _load_reflection(
    db: AsyncSession,
    question_id: UUID,
) -> Reflection | None:
    return await db.scalar(
        select(Reflection).where(Reflection.question_id == question_id)
    )


def _resolve_audio_media_type(audio: UploadFile) -> str:
    declared = (audio.content_type or "").split(";", 1)[0].strip().lower()
    if declared in AUDIO_MEDIA_TYPES:
        return declared
    if declared not in {"", "application/octet-stream", "binary/octet-stream"}:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="不支持这种音频格式，请改用常见录音格式。",
        )
    guessed, _ = mimetypes.guess_type(audio.filename or "")
    if guessed in AUDIO_MEDIA_TYPES:
        return guessed
    raise HTTPException(
        status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
        detail="不支持这种音频格式，请改用常见录音格式。",
    )


@router.get(
    "/questions/{question_id}/reflection",
    response_model=ReflectionResponse | None,
)
async def get_reflection(
    question_id: UUID,
    db: DbSession,
) -> Reflection | None:
    question = await _load_active_question(db, question_id)
    if question is None:
        raise HTTPException(status_code=404, detail=QUESTION_NOT_FOUND)
    return await _load_reflection(db, question.id)


@router.put(
    "/questions/{question_id}/reflection",
    response_model=ReflectionResponse,
)
async def save_reflection(
    question_id: UUID,
    payload: ReflectionSaveRequest,
    db: DbSession,
) -> Reflection:
    question = await _load_active_question(db, question_id)
    if question is None:
        raise HTTPException(status_code=404, detail=QUESTION_NOT_FOUND)

    reflection = await _load_reflection(db, question.id)
    if reflection is None:
        reflection = Reflection(question_id=question.id)
        db.add(reflection)
    reflection.transcript = payload.transcript
    reflection.self_rating = payload.self_rating
    reflection.key_reason = payload.key_reason
    reflection.next_action = payload.next_action
    reflection.audio_reference = None
    await db.commit()
    await db.refresh(reflection)
    return reflection


@router.delete(
    "/questions/{question_id}/reflection",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_reflection(question_id: UUID, db: DbSession) -> Response:
    question = await _load_active_question(db, question_id)
    if question is None:
        raise HTTPException(status_code=404, detail=QUESTION_NOT_FOUND)
    reflection = await _load_reflection(db, question.id)
    if reflection is not None:
        await db.delete(reflection)
        await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/questions/{question_id}/reflection/transcribe",
    response_model=ReflectionTranscriptionResponse,
)
async def transcribe_reflection(
    question_id: UUID,
    db: DbSession,
    audio: Annotated[UploadFile, File(description="Reflection audio")],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> ReflectionTranscriptionResponse:
    question = await _load_active_question(db, question_id)
    if question is None:
        raise HTTPException(status_code=404, detail=QUESTION_NOT_FOUND)

    settings = get_settings()
    media_type = _resolve_audio_media_type(audio)
    audio_bytes = await audio.read(settings.asr_max_audio_bytes + 1)
    await audio.close()
    if not audio_bytes:
        raise HTTPException(status_code=422, detail="音频不能为空。")
    if len(audio_bytes) > settings.asr_max_audio_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="音频文件超过 10MB 限制。",
        )

    request_hash = request_fingerprint(
        {
            "question_id": str(question.id),
            "media_type": media_type,
            "audio_sha256": sha256(audio_bytes).hexdigest(),
        }
    )
    try:
        existing, replayed = await inspect_idempotency(
            db,
            operation=REFLECTION_TRANSCRIPTION_OPERATION,
            raw_key=idempotency_key,
            request_hash=request_hash,
        )
    except IdempotencyError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    if replayed:
        if existing is None or existing.response_json is None:
            raise HTTPException(
                status_code=409,
                detail="该 Idempotency-Key 已成功处理，但找不到对应的转写结果。",
            )
        return ReflectionTranscriptionResponse.model_validate(existing.response_json)

    session_id = await db.scalar(
        select(QuestionGroup.session_id).where(QuestionGroup.id == question.group_id)
    )
    if session_id is None:
        raise HTTPException(status_code=404, detail=QUESTION_NOT_FOUND)
    try:
        await ensure_model_call_allowed(db, settings, session_id=session_id)
    except ModelBudgetExceeded as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
        ) from exc

    try:
        transcriber = build_transcriber(settings)
    except AudioTranscriptionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    record = None
    if idempotency_key is not None:
        try:
            record = await claim_idempotency(
                db,
                operation=REFLECTION_TRANSCRIPTION_OPERATION,
                raw_key=idempotency_key,
                request_hash=request_hash,
                existing=existing,
            )
        except IdempotencyError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    started_at = perf_counter()
    try:
        result = await transcriber.transcribe(audio_bytes, media_type)
    except AudioTranscriptionError as exc:
        db.add(
            build_failed_usage(
                session_id=session_id,
                task_type="asr_transcription",
                provider=getattr(transcriber, "provider_name", "bailian"),
                model_name=getattr(transcriber, "model_name", settings.asr_model),
                latency_ms=round((perf_counter() - started_at) * 1000),
                error_message=str(exc),
            )
        )
        mark_idempotency_failed(record, str(exc))
        await db.commit()
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    usage = build_asr_usage(result)
    usage.session_id = session_id
    response = ReflectionTranscriptionResponse(
        transcript=result.transcript,
        provider=result.provider,
        model_name=result.model_name,
        latency_ms=result.latency_ms,
    )
    mark_idempotency_succeeded(
        record,
        response_json=response.model_dump(mode="json"),
    )
    db.add(usage)
    await db.commit()
    return response
