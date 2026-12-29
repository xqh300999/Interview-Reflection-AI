from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

RetryAssessment = Literal["better", "same", "worse"]


class RetryQuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    question_text: str
    question_type: str
    severity: int


class RetryGroupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_no: int
    title: str


class RetrySessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str


class RetryAnswerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    question_id: UUID
    attempt_no: int
    audio_reference: str | None
    answer_text: str
    summary: str | None
    comparison: dict | None
    created_at: datetime
    updated_at: datetime


class RetryWorkspaceResponse(BaseModel):
    question: RetryQuestionResponse
    group: RetryGroupResponse
    session: RetrySessionResponse
    original_answer_text: str | None
    retries: list[RetryAnswerResponse]


class RetryCreateRequest(BaseModel):
    answer_text: str = Field(min_length=1, max_length=50_000)
    summary: str | None = Field(default=None, max_length=500)

    @field_validator("answer_text")
    @classmethod
    def _trim_answer_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("重答文本不能为空。")
        return cleaned

    @field_validator("summary")
    @classmethod
    def _trim_summary(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class RetryComparisonDimension(BaseModel):
    assessment: RetryAssessment
    note: str = Field(default="", max_length=500)
    helpful: bool = False

    @field_validator("note")
    @classmethod
    def _trim_note(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def _require_helpful_note(self) -> "RetryComparisonDimension":
        if self.helpful and not self.note:
            raise ValueError("标记为更有帮助时请写明具体变化。")
        return self


class RetryComparisonRequest(BaseModel):
    conclusion: RetryComparisonDimension
    evidence: RetryComparisonDimension
    boundary: RetryComparisonDimension
