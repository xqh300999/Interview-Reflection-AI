import asyncio
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from time import perf_counter
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    Header,
    HTTPException,
    Request,
    Response,
    UploadFile,
)
from fastapi.responses import FileResponse
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.core.config import get_settings
from app.db.session import get_db_session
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
    SessionAudio,
    SessionDiagnosis,
    TranscriptTurn,
)
from app.providers.base import (
    QuestionExtractionError,
    SessionDiagnosisError,
    TranscriptReviewError,
)
from app.providers.factory import (
    build_question_extractor,
    build_session_diagnoser,
    build_transcript_reviewer,
)
from app.providers.schemas import TranscriptReviewInput
from app.schemas.session import (
    SessionAudioReviewRequest,
    SessionBudgetUpdateRequest,
    SessionImportRequest,
    SessionListItem,
    SessionPurgeRequest,
    SessionPurgeResponse,
    SessionResponse,
    SessionUsageResponse,
)
from app.schemas.session_backup import SessionBackupImport
from app.schemas.transcript import (
    TranscriptPreviewRequest,
    TranscriptPreviewResponse,
)
from app.services.audio_transcription import (
    AudioProcessingError,
    audio_file_path,
    probe_audio_duration_ms,
    transcribe_session_audio,
    validate_audio_duration,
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
    get_total_estimated_cost,
    model_budget_block_reason,
)
from app.services.model_usage import (
    build_diagnosis_usage,
    build_extraction_usage,
    build_failed_usage,
    build_transcript_review_usage,
)
from app.services.session_audio_review import (
    AudioReviewDraftError,
    apply_audio_review_draft,
    validate_audio_review_draft,
)
from app.services.session_backup_import import import_session_backup as restore_session_backup
from app.services.session_diagnosis import (
    apply_session_diagnosis,
    build_diagnosis_input,
)
from app.services.session_export import render_session_json, render_session_markdown
from app.services.transcript_parser import count_question_turns, parse_transcript

router = APIRouter(prefix="/sessions")
DbSession = Annotated[AsyncSession, Depends(get_db_session)]
SESSION_IMPORT_OPERATION = "session_import"
SESSION_DIAGNOSIS_OPERATION = "session_diagnosis"
SESSION_AUDIO_REVIEW_OPERATION = "session_audio_review"
SESSION_AUDIO_REVIEW_APPLY_OPERATION = "session_audio_review_apply"
_AUDIO_SUFFIXES = {
    ".aac",
    ".amr",
    ".flac",
    ".m4a",
    ".mp3",
    ".mp4",
    ".ogg",
    ".opus",
    ".wav",
    ".webm",
}
_AUDIO_MEDIA_TYPES = {
    ".aac": "audio/aac",
    ".amr": "audio/amr",
    ".flac": "audio/flac",
    ".m4a": "audio/mp4",
    ".mp3": "audio/mpeg",
    ".mp4": "audio/mp4",
    ".ogg": "audio/ogg",
    ".opus": "audio/ogg",
    ".wav": "audio/wav",
    ".webm": "audio/webm",
}


def _session_load_options(include_deleted: bool = False) -> tuple:
    turn_loader = selectinload(DefenseSession.turns)
    diagnosis_loader = selectinload(DefenseSession.diagnosis)
    audio_loader = selectinload(DefenseSession.audio)
    group_loader = selectinload(
        DefenseSession.question_groups
    ).selectinload(QuestionGroup.questions).selectinload(Question.answer)
    if include_deleted:
        return (turn_loader, diagnosis_loader, audio_loader, group_loader)
    return (
        turn_loader,
        diagnosis_loader,
        audio_loader,
        with_loader_criteria(
            QuestionGroup,
            QuestionGroup.deleted_at.is_(None),
            include_aliases=True,
        ),
        with_loader_criteria(
            Question,
            Question.deleted_at.is_(None),
            include_aliases=True,
        ),
        group_loader,
    )


def _session_full_export_load_options() -> tuple:
    return (
        selectinload(DefenseSession.diagnosis),
        selectinload(DefenseSession.audio),
        selectinload(DefenseSession.turns),
        selectinload(DefenseSession.model_usages),
        selectinload(DefenseSession.question_groups)
        .selectinload(QuestionGroup.questions)
        .selectinload(Question.answer),
        selectinload(DefenseSession.question_groups)
        .selectinload(QuestionGroup.questions)
        .selectinload(Question.review_task),
        selectinload(DefenseSession.question_groups)
        .selectinload(QuestionGroup.questions)
        .selectinload(Question.retry_answers),
        selectinload(DefenseSession.question_groups)
        .selectinload(QuestionGroup.questions)
        .selectinload(Question.reflection),
        selectinload(DefenseSession.question_groups)
        .selectinload(QuestionGroup.questions)
        .selectinload(Question.review_events),
    )


async def _reload_session(db: AsyncSession, session_id: UUID) -> DefenseSession:
    result = await db.execute(
        select(DefenseSession)
        .where(DefenseSession.id == session_id)
        .options(*_session_load_options())
        .execution_options(populate_existing=True)
    )
    return result.scalar_one()


@router.post("/preview-text", response_model=TranscriptPreviewResponse)
async def preview_text(payload: TranscriptPreviewRequest) -> TranscriptPreviewResponse:
    turns = parse_transcript(payload.raw_text)
    if not turns:
        raise HTTPException(
            status_code=422,
            detail=(
                "没有识别到有效发言。请使用“用户 / AI 评审 / 教授 / 专家”等发言标签，"
                "并将内容放在标签下一行。"
            ),
        )

    speaker_labels = list(dict.fromkeys(turn.speaker_label for turn in turns))
    return TranscriptPreviewResponse(
        total_turns=len(turns),
        question_turns=count_question_turns(turns),
        speaker_labels=speaker_labels,
        preview=turns[:8],
    )


@router.post("/import", response_model=SessionResponse, status_code=201)
async def import_session(
    payload: SessionImportRequest,
    db: DbSession,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> DefenseSession:
    turns = parse_transcript(payload.raw_text)
    if not turns:
        raise HTTPException(status_code=422, detail="没有识别到有效发言。")

    settings = get_settings()
    request_hash = request_fingerprint(payload.model_dump(mode="json"))
    try:
        existing, replayed = await inspect_idempotency(
            db,
            operation=SESSION_IMPORT_OPERATION,
            raw_key=idempotency_key,
            request_hash=request_hash,
        )
    except IdempotencyError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    if replayed:
        if existing is None or existing.result_session_id is None:
            raise HTTPException(
                status_code=409,
                detail="该 Idempotency-Key 已成功处理，但找不到对应的复盘。",
            )
        result = await db.execute(
            select(DefenseSession)
            .where(DefenseSession.id == existing.result_session_id)
            .options(*_session_load_options(include_deleted=True))
            .execution_options(populate_existing=True)
        )
        replayed_session = result.scalar_one_or_none()
        if replayed_session is None:
            raise HTTPException(
                status_code=409,
                detail="该 Idempotency-Key 对应的复盘已不存在，请更换 Idempotency-Key 后重试。",
            )
        return replayed_session

    try:
        await ensure_model_call_allowed(db, settings)
    except ModelBudgetExceeded as exc:
        raise HTTPException(
            status_code=429,
            detail=str(exc),
        ) from exc

    try:
        extractor = build_question_extractor(settings)
    except QuestionExtractionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    record = None
    if idempotency_key is not None:
        try:
            record = await claim_idempotency(
                db,
                operation=SESSION_IMPORT_OPERATION,
                raw_key=idempotency_key,
                request_hash=request_hash,
                existing=existing,
            )
        except IdempotencyError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    started_at = perf_counter()
    try:
        extraction = await extractor.extract(turns)
    except QuestionExtractionError as exc:
        db.add(
            build_failed_usage(
                task_type="extraction",
                provider=getattr(extractor, "provider_name", settings.llm_provider),
                model_name=getattr(extractor, "model_name", settings.llm_model),
                latency_ms=round((perf_counter() - started_at) * 1000),
                error_message=str(exc),
            )
        )
        mark_idempotency_failed(record, str(exc))
        await db.commit()
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    drafts = extraction.groups
    if not drafts:
        db.add(build_extraction_usage(extraction))
        mark_idempotency_failed(record, "没有识别到可复盘的问题。")
        await db.commit()
        raise HTTPException(status_code=422, detail="没有识别到可复盘的问题。")

    session = DefenseSession(
        title=payload.title,
        session_type=payload.session_type,
        status="ready",
        raw_text=payload.raw_text,
    )
    session.model_usages.append(build_extraction_usage(extraction))
    session.turns = [
        TranscriptTurn(
            sequence_no=turn.sequence_no,
            speaker_role=turn.speaker_role,
            speaker_label=turn.speaker_label,
            text=turn.text,
            turn_type="question"
            if turn.speaker_role in {"reviewer", "professor", "expert"}
            and ("?" in turn.text or "？" in turn.text)
            else "answer"
            if turn.speaker_role == "user"
            else "statement",
        )
        for turn in turns
    ]

    for fallback_group_no, draft in enumerate(drafts, start=1):
        group = QuestionGroup(
            group_no=draft.source_group_no or fallback_group_no,
            title=draft.title,
            severity=draft.severity,
            status="open",
        )
        previous_question: Question | None = None
        for question_draft in draft.questions:
            question = Question(
                source_turn_no=question_draft.source_turn_no,
                depth=question_draft.depth,
                question_text=question_draft.question_text,
                asker_role=question_draft.asker_role,
                question_type=question_draft.question_type,
                intent_codes=question_draft.intent_codes,
                severity=question_draft.severity,
                parent=previous_question,
                review_task=ReviewTask(),
            )
            if question_draft.answer_text:
                question.answer = Answer(
                    source_turn_no=question_draft.answer_turn_no,
                    answer_text=question_draft.answer_text,
                )
            group.questions.append(question)
            previous_question = question
        session.question_groups.append(group)

    db.add(session)
    await db.flush()
    mark_idempotency_succeeded(record, result_session_id=session.id)
    await db.commit()

    result = await db.execute(
        select(DefenseSession)
        .where(DefenseSession.id == session.id)
        .options(*_session_load_options())
    )
    return result.scalar_one()


@router.post("/import-backup", response_model=SessionResponse, status_code=201)
async def import_session_backup(
    payload: SessionBackupImport,
    db: DbSession,
) -> DefenseSession:
    session = await restore_session_backup(db, payload)
    return await _reload_session(db, session.id)


@router.post("/import-audio", response_model=SessionResponse, status_code=201)
async def import_audio_session(
    background_tasks: BackgroundTasks,
    request: Request,
    db: DbSession,
    file: Annotated[UploadFile, File()],
    title: Annotated[str | None, Form()] = None,
    session_type: Annotated[str, Form()] = "defense",
) -> DefenseSession:
    settings = get_settings()
    original_filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1].strip()
    original_filename = original_filename[:255] or "audio"
    suffix = Path(original_filename).suffix.lower()
    if suffix not in _AUDIO_SUFFIXES:
        raise HTTPException(
            status_code=415,
            detail="不支持的音频格式；请上传 mp3、m4a、wav、ogg、webm 等常见音频文件。",
        )

    data = await file.read(settings.audio_max_bytes + 1)
    await file.close()
    if not data:
        raise HTTPException(status_code=400, detail="音频文件为空，请重新选择。")
    if len(data) > settings.audio_max_bytes:
        raise HTTPException(status_code=413, detail="音频文件过大，请压缩或分段后上传。")

    clean_title = (title or "").strip() or Path(original_filename).stem.strip()[:200]
    if not clean_title:
        clean_title = "音频复盘"
    if len(clean_title) > 200:
        raise HTTPException(status_code=422, detail="复盘名称不能超过 200 个字符。")
    clean_session_type = session_type.strip() or "defense"
    if len(clean_session_type) > 50:
        raise HTTPException(status_code=422, detail="场次类型不能超过 50 个字符。")

    try:
        await ensure_model_call_allowed(db, settings)
    except ModelBudgetExceeded as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc

    stored_name = f"{uuid4().hex}{suffix}"
    path = audio_file_path(stored_name, settings)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    try:
        duration_ms = await asyncio.to_thread(probe_audio_duration_ms, path)
        validate_audio_duration(duration_ms, settings)
    except AudioProcessingError as exc:
        path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    session = DefenseSession(
        title=clean_title,
        session_type=clean_session_type,
        status="transcribing",
        raw_text="",
    )
    session.audio = SessionAudio(
        original_filename=original_filename,
        stored_name=stored_name,
        media_type=_AUDIO_MEDIA_TYPES[suffix],
        byte_size=len(data),
        duration_ms=duration_ms,
        status="queued",
    )
    db.add(session)
    await db.flush()
    session_id = session.id
    await db.commit()

    background_tasks.add_task(
        transcribe_session_audio,
        session_id,
        request.app.state.session_factory,
    )
    return await _reload_session(db, session_id)


@router.post("/{session_id}/diagnose", response_model=SessionResponse)
async def diagnose_session(
    session_id: UUID,
    db: DbSession,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> DefenseSession:
    result = await db.execute(
        select(DefenseSession)
        .where(
            DefenseSession.id == session_id,
            DefenseSession.deleted_at.is_(None),
        )
        .options(*_session_load_options())
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    if not any(group.questions for group in session.question_groups):
        raise HTTPException(status_code=422, detail="这场复盘没有可诊断的问题。")

    settings = get_settings()
    diagnosis_input = build_diagnosis_input(session)
    # Diagnosis mutates intent/severity, so replay identity must use only the
    # addressed session; the request has no body and the frontend changes its
    # key when the editable session content changes.
    request_hash = request_fingerprint({"session_id": str(session.id)})
    try:
        existing, replayed = await inspect_idempotency(
            db,
            operation=SESSION_DIAGNOSIS_OPERATION,
            raw_key=idempotency_key,
            request_hash=request_hash,
        )
    except IdempotencyError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    if replayed:
        if existing is None or existing.result_session_id != session.id:
            raise HTTPException(
                status_code=409,
                detail="该 Idempotency-Key 已成功处理，但找不到对应的复盘诊断。",
            )
        return session

    try:
        await ensure_model_call_allowed(db, settings, session_id=session.id)
    except ModelBudgetExceeded as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc

    try:
        diagnoser = build_session_diagnoser(settings)
    except QuestionExtractionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    record = None
    if idempotency_key is not None:
        try:
            record = await claim_idempotency(
                db,
                operation=SESSION_DIAGNOSIS_OPERATION,
                raw_key=idempotency_key,
                request_hash=request_hash,
                existing=existing,
            )
        except IdempotencyError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    started_at = perf_counter()
    try:
        diagnosis_result = await diagnoser.diagnose(diagnosis_input)
    except SessionDiagnosisError as exc:
        db.add(
            build_failed_usage(
                session_id=session.id,
                task_type="diagnosis",
                provider=getattr(diagnoser, "provider_name", settings.llm_provider),
                model_name=getattr(diagnoser, "model_name", settings.llm_model),
                latency_ms=round((perf_counter() - started_at) * 1000),
                error_message=str(exc),
            )
        )
        mark_idempotency_failed(record, str(exc))
        await db.commit()
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    await apply_session_diagnosis(db, session, diagnosis_input, diagnosis_result)
    usage = build_diagnosis_usage(diagnosis_result)
    usage.session_id = session.id
    db.add(usage)
    mark_idempotency_succeeded(record, result_session_id=session.id)
    await db.commit()
    return await _reload_session(db, session.id)


@router.post("/{session_id}/audio/review", response_model=SessionResponse)
async def review_session_audio(
    session_id: UUID,
    payload: SessionAudioReviewRequest,
    db: DbSession,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> DefenseSession:
    result = await db.execute(
        select(DefenseSession)
        .where(
            DefenseSession.id == session_id,
            DefenseSession.deleted_at.is_(None),
        )
        .options(*_session_load_options())
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    audio = session.audio
    if audio is None:
        raise HTTPException(status_code=422, detail="这场复盘没有可审核的音频转写。")
    if audio.status != "completed":
        raise HTTPException(
            status_code=409,
            detail="音频尚未转写完成，请等待转写完成后再审核。",
        )
    if audio.review_applied_at is not None:
        raise HTTPException(status_code=409, detail="本次音频转写已应用，不能再次审核。")
    if not (audio.transcript or "").strip():
        raise HTTPException(status_code=422, detail="没有可审核的转写文本。")
    if session.question_groups or session.turns:
        raise HTTPException(
            status_code=409,
            detail="这场复盘已有问题卡，不能重复应用音频转写草稿。",
        )

    settings = get_settings()
    request_hash = request_fingerprint(
        {"session_id": str(session.id), "transcript": payload.transcript}
    )
    try:
        existing, replayed = await inspect_idempotency(
            db,
            operation=SESSION_AUDIO_REVIEW_OPERATION,
            raw_key=idempotency_key,
            request_hash=request_hash,
        )
    except IdempotencyError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    if replayed:
        if existing is None or existing.result_session_id != session.id:
            raise HTTPException(
                status_code=409,
                detail="该 Idempotency-Key 已成功处理，但找不到对应的转写审核。",
            )
        return session

    try:
        await ensure_model_call_allowed(db, settings, session_id=session.id)
    except ModelBudgetExceeded as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc

    try:
        reviewer = build_transcript_reviewer(settings)
    except QuestionExtractionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    record = None
    if idempotency_key is not None:
        try:
            record = await claim_idempotency(
                db,
                operation=SESSION_AUDIO_REVIEW_OPERATION,
                raw_key=idempotency_key,
                request_hash=request_hash,
                existing=existing,
            )
        except IdempotencyError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    started_at = perf_counter()
    try:
        review_result = await reviewer.review(
            TranscriptReviewInput(transcript=payload.transcript)
        )
    except TranscriptReviewError as exc:
        db.add(
            build_failed_usage(
                session_id=session.id,
                task_type="transcript_review",
                provider=getattr(reviewer, "provider_name", settings.llm_provider),
                model_name=getattr(reviewer, "model_name", settings.llm_model),
                latency_ms=round((perf_counter() - started_at) * 1000),
                error_message=str(exc),
            )
        )
        mark_idempotency_failed(record, str(exc))
        await db.commit()
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    now = datetime.now(UTC)
    audio.review_is_reasonable = review_result.is_reasonable
    audio.review_issues = list(review_result.issues)
    audio.review_cleaned_transcript = review_result.cleaned_transcript
    audio.review_question_groups = [
        group.model_dump(mode="json") for group in review_result.question_groups
    ]
    audio.review_provider = review_result.provider
    audio.review_model_name = review_result.model_name
    audio.reviewed_at = now
    session.updated_at = now

    usage = build_transcript_review_usage(review_result)
    usage.session_id = session.id
    db.add(usage)
    mark_idempotency_succeeded(record, result_session_id=session.id)
    await db.commit()
    return await _reload_session(db, session.id)


@router.post("/{session_id}/audio/review/apply", response_model=SessionResponse)
async def apply_session_audio_review(
    session_id: UUID,
    db: DbSession,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> DefenseSession:
    result = await db.execute(
        select(DefenseSession)
        .where(
            DefenseSession.id == session_id,
            DefenseSession.deleted_at.is_(None),
        )
        .options(*_session_load_options())
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    audio = session.audio
    if audio is None:
        raise HTTPException(status_code=422, detail="这场复盘没有音频审核草稿。")

    request_hash = request_fingerprint({"session_id": str(session.id)})
    try:
        existing, replayed = await inspect_idempotency(
            db,
            operation=SESSION_AUDIO_REVIEW_APPLY_OPERATION,
            raw_key=idempotency_key,
            request_hash=request_hash,
        )
    except IdempotencyError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    if replayed:
        if existing is None or existing.result_session_id != session.id:
            raise HTTPException(
                status_code=409,
                detail="该 Idempotency-Key 已成功处理，但找不到对应的音频复盘。",
            )
        return session
    if audio.review_applied_at is not None:
        raise HTTPException(status_code=409, detail="审核草稿已经应用到这场复盘。")
    if audio.reviewed_at is None:
        raise HTTPException(status_code=409, detail="请先完成转写审核再应用。")
    if audio.review_is_reasonable is not True:
        raise HTTPException(
            status_code=409,
            detail="当前转写审核未通过，请修改转写并重新审核后再应用。",
        )
    if not audio.review_question_groups:
        raise HTTPException(status_code=409, detail="审核草稿没有可应用的问题卡。")
    if session.question_groups or session.turns:
        raise HTTPException(
            status_code=409,
            detail="这场复盘已有问题卡，不能重复应用音频转写草稿。",
        )

    try:
        validate_audio_review_draft(audio)
    except AudioReviewDraftError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    record = None
    if idempotency_key is not None:
        try:
            record = await claim_idempotency(
                db,
                operation=SESSION_AUDIO_REVIEW_APPLY_OPERATION,
                raw_key=idempotency_key,
                request_hash=request_hash,
                existing=existing,
            )
        except IdempotencyError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    try:
        apply_audio_review_draft(session, audio)
    except AudioReviewDraftError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    mark_idempotency_succeeded(record, result_session_id=session.id)
    await db.commit()
    return await _reload_session(db, session.id)


@router.get("", response_model=list[SessionListItem])
async def list_sessions(
    db: DbSession,
    include_deleted: bool = False,
) -> list[DefenseSession]:
    statement = (
        select(DefenseSession)
        .options(selectinload(DefenseSession.diagnosis))
        .order_by(DefenseSession.created_at.desc())
    )
    if not include_deleted:
        statement = statement.where(DefenseSession.deleted_at.is_(None))
    result = await db.execute(statement)
    return list(result.scalars().all())


@router.get("/{session_id}/export")
async def export_session(
    session_id: UUID,
    db: DbSession,
    format: Literal["markdown", "json"] = "markdown",
) -> Response:
    options = (
        _session_full_export_load_options()
        if format == "json"
        else _session_load_options()
    )
    result = await db.execute(
        select(DefenseSession)
        .where(
            DefenseSession.id == session_id,
            DefenseSession.deleted_at.is_(None),
        )
        .options(*options)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")

    if format == "json":
        return Response(
            content=render_session_json(session),
            media_type="application/json; charset=utf-8",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="session-{session.id}.json"'
                )
            },
        )

    filename = f"session-{session.id}.md"
    return Response(
        content=render_session_markdown(session),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


async def _session_usage_response(
    db: AsyncSession,
    session: DefenseSession,
) -> SessionUsageResponse:
    result = await db.execute(
        select(ModelUsage)
        .where(ModelUsage.session_id == session.id)
        .order_by(ModelUsage.created_at.desc(), ModelUsage.id.desc())
    )
    usages = list(result.scalars().all())
    estimated_cost = sum(
        (usage.estimated_cost for usage in usages),
        start=Decimal("0.000000"),
    )
    budget_exceeded = (
        None if session.budget_limit is None else estimated_cost > session.budget_limit
    )
    settings = get_settings()
    total_estimated_cost = await get_total_estimated_cost(db)
    block_reason = model_budget_block_reason(
        settings,
        session_call_count=len(usages),
        session_estimated_cost=estimated_cost,
        total_estimated_cost=total_estimated_cost,
    )
    return SessionUsageResponse(
        session_id=session.id,
        call_count=len(usages),
        success_count=sum(1 for usage in usages if usage.status == "success"),
        failed_count=sum(1 for usage in usages if usage.status == "failed"),
        input_tokens=sum(usage.input_tokens for usage in usages),
        output_tokens=sum(usage.output_tokens for usage in usages),
        estimated_cost=estimated_cost,
        total_latency_ms=sum(usage.latency_ms for usage in usages),
        budget_limit=session.budget_limit,
        budget_exceeded=budget_exceeded,
        model_call_limit=settings.max_model_calls_per_session,
        model_cost_limit=settings.max_model_cost_per_session,
        total_demo_budget=settings.total_demo_budget,
        total_demo_estimated_cost=total_estimated_cost,
        next_model_call_allowed=block_reason is None,
        next_model_call_block_reason=block_reason,
        calls=usages,
    )


@router.get("/{session_id}/usage", response_model=SessionUsageResponse)
async def get_session_usage(
    session_id: UUID,
    db: DbSession,
) -> SessionUsageResponse:
    session = await db.scalar(
        select(DefenseSession).where(
            DefenseSession.id == session_id,
            DefenseSession.deleted_at.is_(None),
        )
    )
    if session is None:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    return await _session_usage_response(db, session)


@router.put("/{session_id}/usage/budget", response_model=SessionUsageResponse)
async def update_session_budget(
    session_id: UUID,
    payload: SessionBudgetUpdateRequest,
    db: DbSession,
) -> SessionUsageResponse:
    session = await db.scalar(
        select(DefenseSession).where(
            DefenseSession.id == session_id,
            DefenseSession.deleted_at.is_(None),
        )
    )
    if session is None:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    session.budget_limit = payload.budget_limit
    await db.commit()
    return await _session_usage_response(db, session)


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: UUID,
    db: DbSession,
    include_deleted: bool = False,
) -> DefenseSession:
    result = await db.execute(
        select(DefenseSession)
        .where(
            DefenseSession.id == session_id,
            DefenseSession.deleted_at.is_(None),
        )
        .options(*_session_load_options(include_deleted=include_deleted))
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    return session


@router.get("/{session_id}/audio")
async def get_session_audio_file(
    session_id: UUID,
    db: DbSession,
) -> FileResponse:
    audio = await db.scalar(
        select(SessionAudio)
        .join(DefenseSession)
        .where(
            SessionAudio.session_id == session_id,
            DefenseSession.deleted_at.is_(None),
        )
    )
    if audio is None or not audio.has_file:
        raise HTTPException(status_code=404, detail="这场复盘没有可播放的音频。")
    try:
        path = audio_file_path(audio.stored_name, get_settings())
    except AudioProcessingError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if not path.is_file():
        raise HTTPException(status_code=404, detail="音频文件不存在，可能已被删除。")
    return FileResponse(path, media_type=audio.media_type)


@router.delete("/{session_id}", response_model=SessionResponse)
async def delete_session(session_id: UUID, db: DbSession) -> DefenseSession:
    result = await db.execute(
        select(DefenseSession)
        .where(DefenseSession.id == session_id)
        .options(*_session_load_options())
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    if session.deleted_at is not None:
        return session

    now = datetime.now(UTC)
    session.deleted_at = now
    session.updated_at = now
    await db.commit()
    return await _reload_session(db, session.id)


@router.post("/{session_id}/restore", response_model=SessionResponse)
async def restore_session(session_id: UUID, db: DbSession) -> DefenseSession:
    result = await db.execute(
        select(DefenseSession)
        .where(DefenseSession.id == session_id)
        .options(*_session_load_options())
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    if session.deleted_at is None:
        return session

    now = datetime.now(UTC)
    session.deleted_at = None
    session.updated_at = now
    await db.commit()
    return await _reload_session(db, session.id)


@router.post("/{session_id}/purge", response_model=SessionPurgeResponse)
async def purge_session(
    session_id: UUID,
    payload: SessionPurgeRequest,
    db: DbSession,
) -> SessionPurgeResponse:
    result = await db.execute(
        select(DefenseSession).where(DefenseSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="复盘场次不存在。")
    if session.deleted_at is None:
        raise HTTPException(
            status_code=409,
            detail="只能永久擦除已删除的场次；请先删除该场次。",
        )
    if payload.confirm_title != session.title:
        raise HTTPException(
            status_code=400,
            detail="场次标题不一致，未执行永久擦除。",
        )

    group_ids = list(
        (
            await db.scalars(
                select(QuestionGroup.id).where(
                    QuestionGroup.session_id == session_id
                )
            )
        ).all()
    )
    question_ids: list[UUID] = []
    if group_ids:
        question_ids = list(
            (
                await db.scalars(
                    select(Question.id).where(Question.group_id.in_(group_ids))
                )
            ).all()
        )

    if question_ids:
        for child_model in (
            ReviewEvent,
            RetryAnswer,
            Reflection,
            ReviewTask,
            Answer,
        ):
            await db.execute(
                delete(child_model).where(child_model.question_id.in_(question_ids))
            )
        await db.execute(delete(Question).where(Question.id.in_(question_ids)))

    if group_ids:
        await db.execute(delete(QuestionGroup).where(QuestionGroup.id.in_(group_ids)))

    audio = await db.scalar(
        select(SessionAudio).where(SessionAudio.session_id == session_id)
    )
    audio_path: Path | None = None
    if audio is not None and audio.has_file:
        try:
            audio_path = audio_file_path(audio.stored_name, get_settings())
        except AudioProcessingError:
            audio_path = None

    await db.execute(
        delete(TranscriptTurn).where(TranscriptTurn.session_id == session_id)
    )
    await db.execute(
        update(ModelUsage)
        .where(ModelUsage.session_id == session_id)
        .values(session_id=None, error_message=None)
    )
    await db.execute(
        delete(SessionDiagnosis).where(SessionDiagnosis.session_id == session_id)
    )
    await db.execute(delete(SessionAudio).where(SessionAudio.session_id == session_id))
    await db.execute(delete(DefenseSession).where(DefenseSession.id == session_id))
    await db.commit()
    if audio_path is not None:
        try:
            audio_path.unlink(missing_ok=True)
        except OSError:
            # The database record is already gone; a failed unlink must not undo the purge.
            pass
    return SessionPurgeResponse(session_id=session_id, purged=True)
