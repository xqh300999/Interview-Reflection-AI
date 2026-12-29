from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

ReviewStatus = Literal["pending", "completed", "skipped"]


class ReviewQuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    question_text: str
    question_type: str
    parent_question_id: UUID | None
    depth: int
    severity: int
    intent_codes: list[str]


class ReviewGroupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_no: int
    title: str
    severity: int
    status: str


class ReviewSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str


class ReviewTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    due_at: datetime
    last_reviewed_at: datetime | None
    last_self_rating: int | None
    interval_days: int
    created_at: datetime
    updated_at: datetime
    question: ReviewQuestionResponse
    group: ReviewGroupResponse
    session: ReviewSessionResponse


class ReviewHistoryEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    result: ReviewStatus
    self_rating: int | None
    due_at: datetime
    interval_days: int
    reviewed_at: datetime
    question: ReviewQuestionResponse
    group: ReviewGroupResponse
    session: ReviewSessionResponse


class ReviewUpdateRequest(BaseModel):
    result: ReviewStatus
    self_rating: int | None = Field(default=None, ge=1, le=5)

    @model_validator(mode="after")
    def _validate_rating(self) -> "ReviewUpdateRequest":
        if self.self_rating is not None and self.result != "completed":
            raise ValueError("只有标记已掌握时可填写自评。")
        return self


class ReviewTopicResponse(BaseModel):
    code: str
    label: str
    question_count: int
    session_count: int


class ReviewFocusResponse(BaseModel):
    code: str
    label: str
    question_count: int
    pending_count: int
    skipped_count: int
    completed_count: int
    unmastered_count: int
    high_severity_unmastered_count: int
    session_count: int
