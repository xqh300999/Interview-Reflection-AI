from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.providers.schemas import (
    INTENT_CODE_ORDER,
    INTENT_CODES,
    QuestionGroupDraft,
)
from app.schemas.diagnosis import SessionDiagnosisResponse

QuestionType = Literal["main", "follow_up", "clarification"]


class SessionImportRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    session_type: str = Field(default="defense", max_length=50)
    raw_text: str = Field(min_length=1, max_length=500_000)
    language: str = "zh-CN"


class AudioSegmentResponse(BaseModel):
    start_ms: int
    end_ms: int
    text: str


class SessionAudioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    original_filename: str
    media_type: str
    byte_size: int
    duration_ms: int
    status: str
    progress_percent: int
    processed_ms: int
    transcript: str
    segments: list[AudioSegmentResponse]
    provider: str | None
    model_name: str | None
    error_message: str | None
    has_file: bool
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    review_is_reasonable: bool | None
    review_issues: list[str]
    review_cleaned_transcript: str | None
    review_question_groups: list[QuestionGroupDraft]
    review_provider: str | None
    review_model_name: str | None
    reviewed_at: datetime | None
    review_applied_at: datetime | None


class SessionAudioReviewRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=500_000)

    @field_validator("transcript")
    @classmethod
    def _trim_transcript(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("转写文本不能为空。")
        return cleaned


class AnswerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source_turn_no: int | None
    answer_text: str | None
    summary: str | None
    is_user_edited: bool
    updated_at: datetime


class QuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    parent_question_id: UUID | None
    source_turn_no: int
    depth: int
    question_text: str
    asker_role: str
    question_type: str
    intent_codes: list[str]
    severity: int
    is_user_edited: bool
    updated_at: datetime
    deleted_at: datetime | None
    answer: AnswerResponse | None


class QuestionGroupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_no: int
    title: str
    severity: int
    status: str
    is_user_edited: bool
    updated_at: datetime
    deleted_at: datetime | None
    questions: list[QuestionResponse]


class QuestionCardUpdate(BaseModel):
    id: UUID
    question_text: str | None = Field(default=None, min_length=1, max_length=50_000)
    answer_text: str | None = Field(default=None, max_length=50_000)
    question_type: QuestionType | None = None
    intent_codes: list[str] | None = None
    severity: int | None = Field(default=None, ge=1, le=5)

    @field_validator("question_text")
    @classmethod
    def _trim_question_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("问题文本不能为空。")
        return cleaned

    @field_validator("answer_text")
    @classmethod
    def _trim_answer_text(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @field_validator("intent_codes")
    @classmethod
    def _validate_intent_codes(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        cleaned = [code.strip() for code in value]
        if not cleaned or any(not code for code in cleaned):
            raise ValueError("至少选择一个考察方向，且不能包含空值。")
        unique_codes = list(dict.fromkeys(cleaned))
        if any(code not in INTENT_CODES for code in unique_codes):
            raise ValueError("包含不支持的考察方向。")
        return [code for code in INTENT_CODE_ORDER if code in unique_codes]


class QuestionGroupUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    questions: list[QuestionCardUpdate] | None = None

    @field_validator("title")
    @classmethod
    def _trim_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("问题组标题不能为空。")
        return cleaned

    @model_validator(mode="after")
    def _validate_changes(self) -> "QuestionGroupUpdateRequest":
        if self.title is None and self.questions is None:
            raise ValueError("至少提供问题组标题或问题修改。")
        if self.questions is not None:
            if not self.questions:
                raise ValueError("问题列表不能为空。")
            question_ids = [question.id for question in self.questions]
            if len(question_ids) != len(set(question_ids)):
                raise ValueError("同一问题不能重复提交。")
            if any(
                question.question_text is None
                and question.answer_text is None
                and question.question_type is None
                and question.intent_codes is None
                and question.severity is None
                for question in self.questions
            ):
                raise ValueError(
                    "每个问题修改至少包含问题类型、问题文本、回答文本、考察方向或严重度。"
                )
        return self


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    session_type: str
    status: str
    created_at: datetime
    deleted_at: datetime | None
    question_groups: list[QuestionGroupResponse]
    diagnosis: SessionDiagnosisResponse | None = None
    audio: SessionAudioResponse | None = None


class SessionListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    session_type: str
    status: str
    created_at: datetime
    deleted_at: datetime | None
    diagnosis: SessionDiagnosisResponse | None = None


class ModelUsageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    session_id: UUID | None
    task_type: str
    provider: str
    model_name: str
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal
    latency_ms: int
    status: str
    error_message: str | None
    created_at: datetime


class SessionUsageResponse(BaseModel):
    session_id: UUID
    call_count: int
    success_count: int
    failed_count: int
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal
    total_latency_ms: int
    budget_limit: Decimal | None = None
    budget_exceeded: bool | None = None
    model_call_limit: int
    model_cost_limit: Decimal
    total_demo_budget: Decimal
    total_demo_estimated_cost: Decimal
    next_model_call_allowed: bool
    next_model_call_block_reason: str | None
    calls: list[ModelUsageResponse]


class ModelUsageFailureListResponse(BaseModel):
    total: int
    failures: list[ModelUsageResponse]


class ModelUsageTaskSummary(BaseModel):
    task_type: str
    call_count: int
    success_count: int
    failed_count: int
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal
    total_latency_ms: int


class ModelUsageSummaryResponse(BaseModel):
    call_count: int
    success_count: int
    failed_count: int
    session_count: int
    input_tokens: int
    output_tokens: int
    estimated_cost: Decimal
    total_latency_ms: int
    total_demo_budget: Decimal
    remaining_demo_budget: Decimal
    demo_budget_reached: bool
    by_task_type: list[ModelUsageTaskSummary]


class SessionBudgetUpdateRequest(BaseModel):
    budget_limit: Decimal | None = Field(
        ...,
        ge=Decimal("0"),
        max_digits=12,
        decimal_places=6,
        allow_inf_nan=False,
    )


class SessionPurgeRequest(BaseModel):
    confirm_title: str = Field(min_length=1, max_length=200)

    @field_validator("confirm_title")
    @classmethod
    def _reject_blank_confirm_title(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("确认标题不能为空白。")
        return value


class SessionPurgeResponse(BaseModel):
    session_id: UUID
    purged: bool
