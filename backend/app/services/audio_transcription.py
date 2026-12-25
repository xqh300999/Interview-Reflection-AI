from __future__ import annotations

import asyncio
import re
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime
from math import ceil
from pathlib import Path
from time import perf_counter
from uuid import UUID

import imageio_ffmpeg
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import Settings, get_settings
from app.models.session import DefenseSession, SessionAudio
from app.providers.asr import AudioTranscriptionError, build_transcriber
from app.services.model_budget import ModelBudgetExceeded, ensure_model_call_allowed
from app.services.model_usage import build_asr_usage, build_failed_usage

_DURATION_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
_SEGMENT_END_RE = re.compile(r"(?<=[。！？!?；;\n])")
_CHUNK_MEDIA_TYPE = "audio/wav"


class AudioProcessingError(Exception):
    """A user-facing problem with the uploaded audio or local decoding."""


@dataclass(frozen=True)
class AudioChunk:
    index: int
    start_ms: int
    end_ms: int
    audio_bytes: bytes


def audio_directory(settings: Settings) -> Path:
    return Path(settings.audio_storage_dir)


def audio_file_path(stored_name: str, settings: Settings) -> Path:
    if Path(stored_name).name != stored_name:
        raise AudioProcessingError("音频文件名无效。")
    return audio_directory(settings) / stored_name


def probe_audio_duration_ms(path: Path) -> int:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    try:
        result = subprocess.run(
            [ffmpeg, "-hide_banner", "-i", str(path)],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AudioProcessingError("音频解析失败，请更换音频文件后重试。") from exc
    match = _DURATION_RE.search(result.stderr)
    if match is None:
        raise AudioProcessingError("无法读取音频时长，请更换为有效的音频文件。")
    total_seconds = (
        int(match.group(1)) * 3600
        + int(match.group(2)) * 60
        + float(match.group(3))
    )
    if total_seconds <= 0:
        raise AudioProcessingError("音频时长为 0，请更换为有效的音频文件。")
    return max(1, round(total_seconds * 1000))


def validate_audio_duration(duration_ms: int, settings: Settings) -> None:
    maximum_ms = settings.audio_chunk_seconds * 1000 * settings.audio_max_chunks
    if duration_ms > maximum_ms:
        minutes = maximum_ms / 60_000
        raise AudioProcessingError(
            f"音频过长；本版本最多支持约 {minutes:g} 分钟，请先在本地分段后上传。"
        )


def _decode_chunk(path: Path, start_ms: int, end_ms: int) -> bytes:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    try:
        result = subprocess.run(
            [
                ffmpeg,
                "-v",
                "error",
                "-i",
                str(path),
                "-ss",
                f"{start_ms / 1000:.3f}",
                "-t",
                f"{(end_ms - start_ms) / 1000:.3f}",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                "-f",
                "wav",
                "pipe:1",
            ],
            capture_output=True,
            timeout=120,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AudioProcessingError("音频解码失败，请更换音频文件后重试。") from exc
    if result.returncode != 0 or not result.stdout:
        raise AudioProcessingError("音频解码失败，请更换音频文件后重试。")
    return result.stdout


def build_audio_chunks(
    path: Path,
    duration_ms: int,
    settings: Settings,
) -> list[AudioChunk]:
    validate_audio_duration(duration_ms, settings)
    chunk_ms = settings.audio_chunk_seconds * 1000
    count = max(1, ceil(duration_ms / chunk_ms))
    return [
        AudioChunk(
            index=index,
            start_ms=start_ms,
            end_ms=min(duration_ms, start_ms + chunk_ms),
            audio_bytes=_decode_chunk(
                path,
                start_ms,
                min(duration_ms, start_ms + chunk_ms),
            ),
        )
        for index in range(count)
        for start_ms in [index * chunk_ms]
    ]


def segment_transcript(text: str, start_ms: int, end_ms: int) -> list[dict[str, object]]:
    pieces = [piece.strip() for piece in _SEGMENT_END_RE.split(text) if piece.strip()]
    if not pieces:
        return []
    weights = [max(1, len(re.sub(r"\s", "", piece))) for piece in pieces]
    total = sum(weights)
    cursor = start_ms
    cumulative = 0
    segments: list[dict[str, object]] = []
    for index, (piece, weight) in enumerate(zip(pieces, weights, strict=True)):
        cumulative += weight
        piece_end = (
            end_ms
            if index == len(pieces) - 1
            else start_ms + round((end_ms - start_ms) * cumulative / total)
        )
        piece_end = max(cursor, min(end_ms, piece_end))
        segments.append({"start_ms": cursor, "end_ms": piece_end, "text": piece})
        cursor = piece_end
    return segments


async def _mark_failed(
    db: AsyncSession,
    session: DefenseSession,
    audio: SessionAudio,
    message: str,
) -> None:
    audio.status = "failed"
    audio.error_message = message
    session.status = "audio_failed"
    await db.commit()


async def transcribe_session_audio(
    session_id: UUID,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    """Transcribe chunks independently of the browser request that scheduled us."""
    settings = get_settings()
    async with session_factory() as db:
        audio = await db.scalar(
            select(SessionAudio).where(SessionAudio.session_id == session_id)
        )
        session = await db.get(DefenseSession, session_id)
        if audio is None or session is None:
            return

        audio.status = "transcribing"
        audio.started_at = audio.started_at or datetime.now(UTC)
        audio.error_message = None
        session.status = "transcribing"
        await db.commit()

        path = audio_file_path(audio.stored_name, settings)
        try:
            chunks = await asyncio.to_thread(
                build_audio_chunks,
                path,
                audio.duration_ms,
                settings,
            )
            transcriber = build_transcriber(settings)
        except (AudioProcessingError, AudioTranscriptionError) as exc:
            await _mark_failed(db, session, audio, str(exc))
            return

        for chunk in chunks:
            try:
                await ensure_model_call_allowed(db, settings, session_id=session_id)
            except ModelBudgetExceeded as exc:
                await _mark_failed(db, session, audio, str(exc))
                return

            chunk_seconds = (chunk.end_ms - chunk.start_ms) / 1000
            started_at = perf_counter()
            try:
                result = await transcriber.transcribe(
                    chunk.audio_bytes,
                    _CHUNK_MEDIA_TYPE,
                    audio_seconds=chunk_seconds,
                )
            except AudioTranscriptionError as exc:
                db.add(
                    build_failed_usage(
                        task_type="asr_transcription",
                        provider=getattr(
                            transcriber,
                            "provider_name",
                            settings.llm_provider,
                        ),
                        model_name=getattr(
                            transcriber,
                            "model_name",
                            settings.asr_model,
                        ),
                        latency_ms=round((perf_counter() - started_at) * 1000),
                        error_message=str(exc),
                        session_id=session_id,
                    )
                )
                await _mark_failed(db, session, audio, str(exc))
                return

            usage = build_asr_usage(result)
            usage.session_id = session_id
            db.add(usage)
            new_segments = segment_transcript(
                result.transcript,
                chunk.start_ms,
                chunk.end_ms,
            )
            audio.segments = [*(audio.segments or []), *new_segments]
            audio.transcript = (
                f"{audio.transcript.rstrip()}\n{result.transcript.strip()}".strip()
            )
            audio.processed_ms = chunk.end_ms
            audio.progress_percent = min(99, round(chunk.end_ms / audio.duration_ms * 100))
            audio.provider = result.provider
            audio.model_name = result.model_name
            session.raw_text = audio.transcript
            await db.commit()

        audio.status = "completed"
        audio.progress_percent = 100
        audio.processed_ms = audio.duration_ms
        audio.completed_at = datetime.now(UTC)
        session.status = "ready"
        await db.commit()
