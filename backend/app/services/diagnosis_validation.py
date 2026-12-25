from app.providers.base import SessionDiagnosisError
from app.providers.schemas import DiagnosisInput, DiagnosisPayload


def validate_diagnosis_payload(
    payload: DiagnosisPayload,
    diagnosis_input: DiagnosisInput,
) -> None:
    """Keep model output tied to exactly the active questions sent to it."""
    expected_count = len(diagnosis_input.questions)
    if len(payload.questions) != expected_count:
        raise SessionDiagnosisError(
            "模型返回的复盘诊断没有覆盖全部问题，请稍后重试。"
        )

    references = [draft.question_ref for draft in payload.questions]
    if sorted(references) != list(range(1, expected_count + 1)):
        raise SessionDiagnosisError(
            "模型返回的复盘诊断包含未知或重复的问题编号，请稍后重试。"
        )
    if any(
        not item.strip()
        for item in payload.strengths + payload.priority_gaps + payload.next_actions
    ):
        raise SessionDiagnosisError("模型返回的复盘诊断包含空白内容，请稍后重试。")
