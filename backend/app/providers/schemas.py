from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.transcript import TranscriptTurnPreview

QUESTION_ROLES = frozenset({"reviewer", "professor", "expert"})
INTENT_CODE_ORDER = (
    "decision_basis",
    "evidence",
    "ownership",
    "operations",
    "failure_boundary",
    "theory",
    "general",
)
INTENT_CODES = frozenset(INTENT_CODE_ORDER)
GAP_KIND_ORDER = (
    "missing_conclusion",
    "missing_evidence",
    "missing_tradeoff",
    "missing_boundary",
    "missing_ownership",
    "missing_operations",
    "missing_theory",
    "other",
)
GAP_KINDS = frozenset(GAP_KIND_ORDER)


class QuestionDraft(BaseModel):
    source_turn_no: int = Field(ge=1)
    question_text: str = Field(min_length=1, max_length=50_000)
    asker_role: Literal["reviewer", "professor", "expert"]
    depth: int = Field(default=0, ge=0, le=50)
    question_type: Literal["main", "follow_up"] = "main"
    intent_codes: list[str] = Field(min_length=1)
    severity: int = Field(ge=1, le=5)
    answer_text: str | None = Field(default=None, max_length=50_000)
    answer_turn_no: int | None = Field(default=None, ge=1)

    @field_validator("question_text")
    @classmethod
    def _trim_question_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("question_text must not be blank")
        return cleaned

    @field_validator("answer_text")
    @classmethod
    def _trim_answer_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @field_validator("intent_codes")
    @classmethod
    def _validate_intent_codes(cls, value: list[str]) -> list[str]:
        cleaned = list(dict.fromkeys(value))
        if not cleaned:
            raise ValueError("intent_codes must not be empty")
        if any(code not in INTENT_CODES for code in cleaned):
            raise ValueError("intent_codes contains an unsupported code")
        return cleaned

    @model_validator(mode="after")
    def _validate_question_shape(self) -> "QuestionDraft":
        if self.question_type == "main" and self.depth != 0:
            raise ValueError("main questions must have depth 0")
        if self.question_type == "follow_up" and self.depth == 0:
            raise ValueError("follow_up questions must have depth greater than 0")
        if (self.answer_text is None) != (self.answer_turn_no is None):
            raise ValueError("answer_text and answer_turn_no must be supplied together")
        return self


class QuestionGroupDraft(BaseModel):
    source_group_no: int | None = Field(default=None, ge=1)
    title: str = Field(min_length=1, max_length=300)
    severity: int = Field(ge=1, le=5)
    questions: list[QuestionDraft] = Field(min_length=1)

    @field_validator("title")
    @classmethod
    def _trim_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("title must not be blank")
        return cleaned


class ExtractionResult(BaseModel):
    provider: str = Field(min_length=1, max_length=50)
    model_name: str = Field(min_length=1, max_length=100)
    groups: list[QuestionGroupDraft]
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    estimated_cost: Decimal = Field(default=Decimal("0.000000"), ge=0)
    latency_ms: int = Field(default=0, ge=0)


class TranscriptReviewInput(BaseModel):
    transcript: str = Field(min_length=1, max_length=500_000)

    @field_validator("transcript")
    @classmethod
    def _trim_transcript(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("transcript must not be blank")
        return cleaned


class TranscriptReviewPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_reasonable: bool
    issues: list[str] = Field(default_factory=list, max_length=20)
    cleaned_transcript: str = Field(min_length=1, max_length=500_000)
    question_groups: list[QuestionGroupDraft] = Field(default_factory=list)

    @field_validator("issues")
    @classmethod
    def _trim_issues(cls, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value]
        if any(not item for item in cleaned):
            raise ValueError("review issues must not be blank")
        return cleaned

    @field_validator("cleaned_transcript")
    @classmethod
    def _trim_cleaned_transcript(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("cleaned_transcript must not be blank")
        return cleaned


class TranscriptReviewResult(TranscriptReviewPayload):
    provider: str = Field(min_length=1, max_length=50)
    model_name: str = Field(min_length=1, max_length=100)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    estimated_cost: Decimal = Field(default=Decimal("0.000000"), ge=0)
    latency_ms: int = Field(default=0, ge=0)


class DiagnosisQuestionInput(BaseModel):
    question_ref: int = Field(ge=1)
    group_title: str = Field(min_length=1, max_length=300)
    question_text: str = Field(min_length=1, max_length=50_000)
    answer_text: str | None = Field(default=None, max_length=50_000)
    depth: int = Field(default=0, ge=0, le=50)
    intent_codes: list[str] = Field(default_factory=list)
    severity: int = Field(default=3, ge=1, le=5)


class DiagnosisInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    turns: list[TranscriptTurnPreview]
    questions: list[DiagnosisQuestionInput] = Field(min_length=1)


class DiagnosisQuestionDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question_ref: int = Field(ge=1)
    gap_kind: Literal[
        "missing_conclusion",
        "missing_evidence",
        "missing_tradeoff",
        "missing_boundary",
        "missing_ownership",
        "missing_operations",
        "missing_theory",
        "other",
    ]
    gap: str = Field(min_length=1, max_length=500)
    next_step: str = Field(min_length=1, max_length=500)
    intent_codes: list[str] = Field(min_length=1)
    severity: int = Field(ge=1, le=5)

    @field_validator("gap", "next_step")
    @classmethod
    def _trim_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("diagnosis text must not be blank")
        return cleaned

    @field_validator("intent_codes")
    @classmethod
    def _validate_intent_codes(cls, value: list[str]) -> list[str]:
        cleaned = list(dict.fromkeys(value))
        if not cleaned or any(code not in INTENT_CODES for code in cleaned):
            raise ValueError("intent_codes contains an unsupported code")
        return cleaned


class DiagnosisPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str = Field(min_length=1, max_length=2000)
    strengths: list[str] = Field(min_length=1, max_length=5)
    priority_gaps: list[str] = Field(min_length=1, max_length=5)
    next_actions: list[str] = Field(min_length=1, max_length=5)
    questions: list[DiagnosisQuestionDraft] = Field(min_length=1)

    @field_validator("summary")
    @classmethod
    def _trim_summary(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("summary must not be blank")
        return cleaned

    @field_validator("strengths", "priority_gaps", "next_actions")
    @classmethod
    def _trim_list_items(cls, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value]
        if any(not item for item in cleaned):
            raise ValueError("diagnosis list items must not be blank")
        return cleaned


class SessionDiagnosisResult(DiagnosisPayload):
    provider: str = Field(min_length=1, max_length=50)
    model_name: str = Field(min_length=1, max_length=100)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    estimated_cost: Decimal = Field(default=Decimal("0.000000"), ge=0)
    latency_ms: int = Field(default=0, ge=0)
