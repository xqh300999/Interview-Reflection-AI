from pydantic import BaseModel


class QuestionDraft(BaseModel):
    source_turn_no: int
    question_text: str
    asker_role: str
    depth: int = 0
    question_type: str = "main"
    intent_codes: list[str]
    severity: int
    answer_text: str | None = None
    answer_turn_no: int | None = None


class QuestionGroupDraft(BaseModel):
    source_group_no: int | None = None
    title: str
    severity: int
    questions: list[QuestionDraft]
