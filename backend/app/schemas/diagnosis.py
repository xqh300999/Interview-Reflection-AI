from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DiagnosisQuestionFinding(BaseModel):
    """One persisted, prompt-independent diagnosis finding."""

    model_config = ConfigDict(from_attributes=True)

    question_id: UUID
    group_title: str
    question_text: str
    gap_kind: str
    gap: str
    next_step: str


class SessionDiagnosisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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
