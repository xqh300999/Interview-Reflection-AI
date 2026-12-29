from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ReflectionSaveRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=50_000)
    self_rating: int | None = Field(default=None, ge=1, le=5)
    key_reason: str | None = Field(default=None, max_length=2_000)
    next_action: str | None = Field(default=None, max_length=2_000)

    @field_validator("transcript")
    @classmethod
    def _trim_transcript(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("反思文字不能为空。")
        return cleaned

    @field_validator("key_reason", "next_action")
    @classmethod
    def _trim_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class ReflectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    question_id: UUID
    audio_reference: str | None
    transcript: str
    self_rating: int | None
    key_reason: str | None
    next_action: str | None
    created_at: datetime
    updated_at: datetime


class ReflectionTranscriptionResponse(BaseModel):
    transcript: str
    provider: str
    model_name: str
    latency_ms: int
