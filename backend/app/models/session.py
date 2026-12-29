from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class DefenseSession(Base):
    __tablename__ = "defense_sessions"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(String(200))
    session_type: Mapped[str] = mapped_column(String(50), default="defense")
    status: Mapped[str] = mapped_column(String(30), default="ready")
    raw_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    budget_limit: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 6),
        nullable=True,
    )

    turns: Mapped[list["TranscriptTurn"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="TranscriptTurn.sequence_no",
    )
    question_groups: Mapped[list["QuestionGroup"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="QuestionGroup.group_no",
    )
    model_usages: Mapped[list["ModelUsage"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="ModelUsage.created_at",
    )
    diagnosis: Mapped["SessionDiagnosis | None"] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        uselist=False,
    )
    audio: Mapped["SessionAudio | None"] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        uselist=False,
    )

    @property
    def is_diagnosed(self) -> bool:
        return self.diagnosis is not None


class SessionAudio(Base):
    """One imported audio file and its durable, chunked transcription state."""

    __tablename__ = "session_audios"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("defense_sessions.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    original_filename: Mapped[str] = mapped_column(String(255))
    stored_name: Mapped[str] = mapped_column(String(255), unique=True)
    media_type: Mapped[str] = mapped_column(String(100))
    byte_size: Mapped[int] = mapped_column(Integer)
    duration_ms: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(
        String(30), default="queued", server_default="queued"
    )
    progress_percent: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0"
    )
    processed_ms: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    transcript: Mapped[str] = mapped_column(Text, default="", server_default="")
    segments: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    provider: Mapped[str | None] = mapped_column(String(50), nullable=True)
    model_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    review_is_reasonable: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True
    )
    review_issues: Mapped[list[str]] = mapped_column(
        JSON, default=list, server_default="'[]'"
    )
    review_cleaned_transcript: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    review_question_groups: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, default=list, server_default="'[]'"
    )
    review_provider: Mapped[str | None] = mapped_column(String(50), nullable=True)
    review_model_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    review_applied_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    session: Mapped[DefenseSession] = relationship(back_populates="audio")

    @property
    def has_file(self) -> bool:
        return bool(self.stored_name)


class SessionDiagnosis(Base):
    __tablename__ = "session_diagnoses"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("defense_sessions.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    summary: Mapped[str] = mapped_column(Text)
    strengths: Mapped[list[str]] = mapped_column(JSON, default=list)
    priority_gaps: Mapped[list[str]] = mapped_column(JSON, default=list)
    next_actions: Mapped[list[str]] = mapped_column(JSON, default=list)
    question_findings: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    provider: Mapped[str] = mapped_column(String(50))
    model_name: Mapped[str] = mapped_column(String(100))
    input_tokens: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    output_tokens: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    estimated_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 6), default=Decimal("0.000000"), server_default="0"
    )
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    review_tasks_created: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0"
    )
    analyzed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, server_default=func.now()
    )

    session: Mapped[DefenseSession] = relationship(back_populates="diagnosis")


class TranscriptTurn(Base):
    __tablename__ = "transcript_turns"
    __table_args__ = (
        UniqueConstraint("session_id", "sequence_no", name="uq_turn_session_sequence"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("defense_sessions.id", ondelete="CASCADE"),
        index=True,
    )
    sequence_no: Mapped[int] = mapped_column(Integer)
    speaker_role: Mapped[str] = mapped_column(String(50))
    speaker_label: Mapped[str] = mapped_column(String(100))
    text: Mapped[str] = mapped_column(Text)
    turn_type: Mapped[str] = mapped_column(String(30), default="statement")

    session: Mapped[DefenseSession] = relationship(back_populates="turns")


class QuestionGroup(Base):
    __tablename__ = "question_groups"
    __table_args__ = (
        UniqueConstraint("session_id", "group_no", name="uq_group_session_number"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("defense_sessions.id", ondelete="CASCADE"),
        index=True,
    )
    group_no: Mapped[int] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(String(300))
    severity: Mapped[int] = mapped_column(Integer, default=3)
    status: Mapped[str] = mapped_column(String(30), default="open")
    is_user_edited: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, onupdate=utc_now, server_default=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    session: Mapped[DefenseSession] = relationship(back_populates="question_groups")
    questions: Mapped[list["Question"]] = relationship(
        back_populates="group",
        cascade="all, delete-orphan",
        order_by="Question.depth",
    )


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    group_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("question_groups.id", ondelete="CASCADE"),
        index=True,
    )
    parent_question_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    source_turn_no: Mapped[int] = mapped_column(Integer)
    depth: Mapped[int] = mapped_column(Integer, default=0)
    question_text: Mapped[str] = mapped_column(Text)
    asker_role: Mapped[str] = mapped_column(String(50))
    question_type: Mapped[str] = mapped_column(String(30), default="main")
    intent_codes: Mapped[list[str]] = mapped_column(JSON, default=list)
    severity: Mapped[int] = mapped_column(Integer, default=3)
    is_user_edited: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, onupdate=utc_now, server_default=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    group: Mapped[QuestionGroup] = relationship(back_populates="questions")
    parent: Mapped["Question | None"] = relationship(
        remote_side=[id],
        back_populates="children",
    )
    children: Mapped[list["Question"]] = relationship(back_populates="parent")
    answer: Mapped["Answer | None"] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        uselist=False,
    )
    review_task: Mapped["ReviewTask | None"] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        uselist=False,
    )
    review_events: Mapped[list["ReviewEvent"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
    )
    retry_answers: Mapped[list["RetryAnswer"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="RetryAnswer.attempt_no",
    )
    reflection: Mapped["Reflection | None"] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        uselist=False,
    )


class Answer(Base):
    __tablename__ = "answers"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    source_turn_no: Mapped[int | None] = mapped_column(Integer)
    answer_text: Mapped[str | None] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    is_user_edited: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, onupdate=utc_now, server_default=func.now()
    )

    question: Mapped[Question] = relationship(back_populates="answer")


class ReviewTask(Base):
    __tablename__ = "review_tasks"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(30), default="pending", server_default="pending"
    )
    due_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, server_default=func.now()
    )
    last_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_self_rating: Mapped[int | None] = mapped_column(Integer, nullable=True)
    interval_days: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, onupdate=utc_now, server_default=func.now()
    )

    question: Mapped[Question] = relationship(back_populates="review_task")

    @property
    def group(self) -> QuestionGroup:
        return self.question.group

    @property
    def session(self) -> DefenseSession:
        return self.question.group.session


class ReviewEvent(Base):
    __tablename__ = "review_events"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        index=True,
    )
    result: Mapped[str] = mapped_column(String(30))
    self_rating: Mapped[int | None] = mapped_column(Integer, nullable=True)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    interval_days: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        server_default=func.now(),
        index=True,
    )

    question: Mapped[Question] = relationship(back_populates="review_events")

    @property
    def group(self) -> QuestionGroup:
        return self.question.group

    @property
    def session(self) -> DefenseSession:
        return self.question.group.session


class RetryAnswer(Base):
    __tablename__ = "retry_answers"
    __table_args__ = (
        UniqueConstraint(
            "question_id",
            "attempt_no",
            name="uq_retry_question_attempt",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        index=True,
    )
    attempt_no: Mapped[int] = mapped_column(Integer)
    audio_reference: Mapped[str | None] = mapped_column(Text, nullable=True)
    answer_text: Mapped[str] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    comparison: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, onupdate=utc_now, server_default=func.now()
    )

    question: Mapped[Question] = relationship(back_populates="retry_answers")


class Reflection(Base):
    __tablename__ = "reflections"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    question_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    audio_reference: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcript: Mapped[str] = mapped_column(Text)
    self_rating: Mapped[int | None] = mapped_column(Integer, nullable=True)
    key_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    next_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, onupdate=utc_now, server_default=func.now()
    )

    question: Mapped[Question] = relationship(back_populates="reflection")


class ModelUsage(Base):
    __tablename__ = "model_usages"
    __table_args__ = (
        Index("ix_model_usages_session_created_at", "session_id", "created_at"),
        Index("ix_model_usages_task_type_status", "task_type", "status"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    session_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("defense_sessions.id", ondelete="CASCADE"),
        index=True,
        nullable=True,
    )
    task_type: Mapped[str] = mapped_column(String(50))
    provider: Mapped[str] = mapped_column(String(50))
    model_name: Mapped[str] = mapped_column(String(100))
    input_tokens: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    output_tokens: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    estimated_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 6), default=Decimal("0.000000"), server_default="0"
    )
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    status: Mapped[str] = mapped_column(
        String(30), default="success", server_default="success"
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, server_default=func.now()
    )

    session: Mapped[DefenseSession | None] = relationship(back_populates="model_usages")


class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"
    __table_args__ = (
        UniqueConstraint(
            "operation",
            "key",
            name="uq_idempotency_records_operation_key",
        ),
        Index("ix_idempotency_records_created_at", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    operation: Mapped[str] = mapped_column(String(50))
    key: Mapped[str] = mapped_column(String(200))
    request_hash: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(
        String(20), default="pending", server_default="pending"
    )
    attempt_count: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    result_session_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True), nullable=True, index=True
    )
    response_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now, onupdate=utc_now, server_default=func.now()
    )
