from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.diagnosis import DiagnosisQuestionFinding


class _BackupModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class BackupAnswer(_BackupModel):
    id: UUID
    question_id: UUID
    source_turn_no: int | None = None
    answer_text: str | None = None
    summary: str | None = None
    metadata_json: dict[str, Any] = Field(default_factory=dict)
    is_user_edited: bool = False
    updated_at: datetime


class BackupReviewTask(_BackupModel):
    id: UUID
    question_id: UUID
    status: str
    due_at: datetime
    last_reviewed_at: datetime | None = None
    last_self_rating: int | None = None
    interval_days: int
    created_at: datetime
    updated_at: datetime


class BackupRetryAnswer(_BackupModel):
    id: UUID
    question_id: UUID
    attempt_no: int
    audio_reference: str | None = None
    answer_text: str
    summary: str | None = None
    comparison: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime


class BackupReflection(_BackupModel):
    id: UUID
    question_id: UUID
    audio_reference: str | None = None
    transcript: str
    self_rating: int | None = None
    key_reason: str | None = None
    next_action: str | None = None
    created_at: datetime
    updated_at: datetime


class BackupReviewEvent(_BackupModel):
    id: UUID
    question_id: UUID
    result: str
    self_rating: int | None = None
    due_at: datetime
    interval_days: int
    reviewed_at: datetime


class BackupQuestion(_BackupModel):
    id: UUID
    group_id: UUID
    parent_question_id: UUID | None = None
    source_turn_no: int
    depth: int
    question_text: str
    asker_role: str
    question_type: str
    intent_codes: list[str] = Field(default_factory=list)
    severity: int
    is_user_edited: bool = False
    updated_at: datetime
    deleted_at: datetime | None = None
    answer: BackupAnswer | None = None
    review_task: BackupReviewTask | None = None
    retry_answers: list[BackupRetryAnswer] = Field(default_factory=list)
    reflection: BackupReflection | None = None
    review_events: list[BackupReviewEvent] = Field(default_factory=list)


class BackupQuestionGroup(_BackupModel):
    id: UUID
    session_id: UUID
    group_no: int
    title: str
    severity: int
    status: str
    is_user_edited: bool = False
    updated_at: datetime
    deleted_at: datetime | None = None
    questions: list[BackupQuestion] = Field(default_factory=list)


class BackupTranscriptTurn(_BackupModel):
    id: UUID
    session_id: UUID
    sequence_no: int
    speaker_role: str
    speaker_label: str
    text: str
    turn_type: str


class BackupModelUsage(_BackupModel):
    id: UUID
    session_id: UUID
    task_type: str
    provider: str
    model_name: str
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal
    latency_ms: int
    status: str
    error_message: str | None = None
    created_at: datetime


class BackupSessionDiagnosis(_BackupModel):
    id: UUID
    summary: str
    strengths: list[str]
    priority_gaps: list[str]
    next_actions: list[str]
    question_findings: list[DiagnosisQuestionFinding]
    provider: str
    model_name: str
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal
    latency_ms: int
    analyzed_at: datetime
    review_tasks_created: int


class BackupSession(_BackupModel):
    id: UUID
    title: str
    session_type: str
    status: str
    budget_limit: Decimal | None = None
    raw_text: str
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


def _require_unique(values: list[Any], label: str) -> None:
    if len(values) != len(set(values)):
        raise ValueError(f"{label}不能重复。")


class SessionBackupRecord(_BackupModel):
    session: BackupSession
    transcript_turns: list[BackupTranscriptTurn] = Field(default_factory=list)
    question_groups: list[BackupQuestionGroup] = Field(default_factory=list)
    model_usages: list[BackupModelUsage] = Field(default_factory=list)
    diagnosis: BackupSessionDiagnosis | None = None

    @model_validator(mode="after")
    def _validate_references(self) -> "SessionBackupRecord":
        session_id = self.session.id
        _require_unique(
            [turn.sequence_no for turn in self.transcript_turns],
            "转写发言序号",
        )
        if any(turn.session_id != session_id for turn in self.transcript_turns):
            raise ValueError("转写发言不属于待导入的场次。")

        _require_unique(
            [group.group_no for group in self.question_groups],
            "问题组编号",
        )
        questions_by_id: dict[UUID, BackupQuestion] = {}
        for group in self.question_groups:
            if group.session_id != session_id:
                raise ValueError("问题组不属于待导入的场次。")
            for question in group.questions:
                if question.group_id != group.id:
                    raise ValueError("问题不属于它所在的问题组。")
                if question.id in questions_by_id:
                    raise ValueError("同一场次内的问题 ID 不能重复。")
                questions_by_id[question.id] = question
                self._validate_question_children(question)

        for question in questions_by_id.values():
            seen: set[UUID] = set()
            current = question
            while current.parent_question_id is not None:
                if current.id in seen:
                    raise ValueError("问题父子关系不能成环。")
                seen.add(current.id)
                parent_id = current.parent_question_id
                if parent_id not in questions_by_id:
                    raise ValueError("问题的父问题不存在于同一场次中。")
                current = questions_by_id[parent_id]

        if any(usage.session_id != session_id for usage in self.model_usages):
            raise ValueError("模型调用记录不属于待导入的场次。")
        if self.diagnosis is not None:
            finding_ids = [
                finding.question_id for finding in self.diagnosis.question_findings
            ]
            if any(question_id not in questions_by_id for question_id in finding_ids):
                raise ValueError("诊断结果引用了不属于这场复盘的问题。")
        return self

    @staticmethod
    def _validate_question_children(question: BackupQuestion) -> None:
        question_id = question.id
        if question.answer is not None and question.answer.question_id != question_id:
            raise ValueError("回答不属于它对应的问题。")
        if (
            question.review_task is not None
            and question.review_task.question_id != question_id
        ):
            raise ValueError("复习任务不属于它对应的问题。")
        if (
            question.reflection is not None
            and question.reflection.question_id != question_id
        ):
            raise ValueError("反思不属于它对应的问题。")
        if any(retry.question_id != question_id for retry in question.retry_answers):
            raise ValueError("重答不属于它对应的问题。")
        _require_unique(
            [retry.attempt_no for retry in question.retry_answers],
            "重答次数",
        )
        if any(
            event.question_id != question_id for event in question.review_events
        ):
            raise ValueError("复习历史不属于它对应的问题。")


class SessionBackupImport(SessionBackupRecord):
    export_version: Literal[2]
    exported_at: datetime | None = None
    includes_deleted: bool = True

    @model_validator(mode="after")
    def _validate_single_session_source(self) -> "SessionBackupImport":
        if self.session.deleted_at is not None:
            raise ValueError("只能导入未删除场次的单场备份。")
        return self


class LibraryBackupImport(_BackupModel):
    export_version: Literal[2]
    exported_at: datetime | None = None
    includes_deleted_sessions: bool
    session_count: int = Field(ge=0)
    sessions: list[SessionBackupRecord]

    @model_validator(mode="after")
    def _validate_library(self) -> "LibraryBackupImport":
        if self.session_count != len(self.sessions):
            raise ValueError("session_count 必须等于 sessions 的数量。")
        _require_unique(
            [record.session.id for record in self.sessions],
            "源场次 ID",
        )
        if not self.includes_deleted_sessions and any(
            record.session.deleted_at is not None for record in self.sessions
        ):
            raise ValueError("备份未声明包含已删除场次，但 sessions 中含有已删除场次。")
        return self


class LibraryBackupImportResponse(_BackupModel):
    imported_session_count: int
    imported_deleted_session_count: int
    imported_session_ids: list[UUID]
