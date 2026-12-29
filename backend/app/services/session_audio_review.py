"""Apply a user-approved transcript review draft to an audio session."""

from datetime import UTC, datetime

from pydantic import ValidationError

from app.models.session import (
    Answer,
    DefenseSession,
    Question,
    QuestionGroup,
    ReviewTask,
    SessionAudio,
    TranscriptTurn,
)
from app.providers.base import QuestionExtractionError
from app.providers.schemas import QuestionGroupDraft
from app.schemas.transcript import TranscriptTurnPreview
from app.services.extraction_validation import validate_extracted_groups
from app.services.transcript_parser import parse_transcript


class AudioReviewDraftError(Exception):
    """The saved draft cannot be applied without a fresh review."""


def validate_audio_review_draft(
    audio: SessionAudio,
) -> tuple[str, list[QuestionGroupDraft], list[TranscriptTurnPreview]]:
    """Return the parsed draft, or reject it before any write/call."""
    cleaned_transcript = (audio.review_cleaned_transcript or "").strip()
    if not cleaned_transcript:
        raise AudioReviewDraftError("审核草稿缺少整理后的转写。")

    try:
        turns = parse_transcript(cleaned_transcript)
        drafts = [
            QuestionGroupDraft.model_validate(item)
            for item in (audio.review_question_groups or [])
        ]
        if not turns or not drafts:
            raise AudioReviewDraftError("审核草稿没有可应用的问题。")
        validate_extracted_groups(drafts, turns)
    except (ValidationError, QuestionExtractionError) as exc:
        raise AudioReviewDraftError("审核草稿已失效，请重新审核。") from exc
    return cleaned_transcript, drafts, turns


def apply_audio_review_draft(
    session: DefenseSession,
    audio: SessionAudio,
) -> None:
    """Replace an empty audio session's content with its approved draft."""
    cleaned_transcript, drafts, turns = validate_audio_review_draft(audio)

    session.raw_text = cleaned_transcript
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

    now = datetime.now(UTC)
    session.status = "ready"
    session.updated_at = now
    audio.review_applied_at = now
