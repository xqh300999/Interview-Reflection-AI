from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SessionImportRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    session_type: str = Field(default="defense", max_length=50)
    raw_text: str = Field(min_length=1, max_length=500_000)
    language: str = "zh-CN"


class AnswerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source_turn_no: int | None
    answer_text: str | None
    summary: str | None


class QuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source_turn_no: int
    depth: int
    question_text: str
    asker_role: str
    question_type: str
    intent_codes: list[str]
    severity: int
    answer: AnswerResponse | None


class QuestionGroupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    group_no: int
    title: str
    severity: int
    status: str
    questions: list[QuestionResponse]


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    session_type: str
    status: str
    created_at: datetime
    question_groups: list[QuestionGroupResponse]


class SessionListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    session_type: str
    status: str
    created_at: datetime
