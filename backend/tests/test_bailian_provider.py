import asyncio
import json
from collections.abc import Callable
from decimal import Decimal

import httpx
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.providers.bailian import BailianQuestionExtractor
from app.providers.base import (
    QuestionExtractionError,
    SessionDiagnosisError,
    TranscriptReviewError,
)
from app.providers.schemas import (
    DiagnosisInput,
    DiagnosisQuestionInput,
    ExtractionResult,
    QuestionDraft,
    QuestionGroupDraft,
    TranscriptReviewInput,
)
from app.schemas.transcript import TranscriptTurnPreview

TURNS = [
    TranscriptTurnPreview(
        sequence_no=1,
        group_no=1,
        speaker_label="AI 评审",
        speaker_role="reviewer",
        text="为什么没有采用微服务？",
    ),
    TranscriptTurnPreview(
        sequence_no=2,
        group_no=1,
        speaker_label="用户",
        speaker_role="user",
        text="团队规模小，先控制部署和排障成本。",
    ),
    TranscriptTurnPreview(
        sequence_no=3,
        group_no=1,
        speaker_label="教授",
        speaker_role="professor",
        text="你们如何验证延迟目标？",
    ),
    TranscriptTurnPreview(
        sequence_no=4,
        group_no=1,
        speaker_label="用户",
        speaker_role="user",
        text="先用脱敏样本做本地回归并记录耗时。",
    ),
]

EXTRACTED_GROUPS = {
    "groups": [
        {
            "source_group_no": 1,
            "title": "架构选型与延迟验证",
            "severity": 4,
            "questions": [
                {
                    "source_turn_no": 1,
                    "question_text": "为什么没有采用微服务？",
                    "asker_role": "reviewer",
                    "depth": 0,
                    "question_type": "main",
                    "intent_codes": ["decision_basis"],
                    "severity": 4,
                    "answer_turn_no": 2,
                    "answer_text": "团队规模小，先控制部署和排障成本。",
                },
                {
                    "source_turn_no": 3,
                    "question_text": "你们如何验证延迟目标？",
                    "asker_role": "professor",
                    "depth": 1,
                    "question_type": "follow_up",
                    "intent_codes": ["evidence"],
                    "severity": 5,
                    "answer_turn_no": 4,
                    "answer_text": "先用脱敏样本做本地回归并记录耗时。",
                },
            ],
        }
    ]
}

DIAGNOSIS_PAYLOAD = {
    "summary": "这一轮回答已经给出结论，但证据还不够具体。",
    "strengths": ["先说了结论。"],
    "priority_gaps": ["缺少可核对的性能证据。"],
    "next_actions": ["补充一次压测结果和样本量。"],
    "questions": [
        {
            "question_ref": 1,
            "gap_kind": "missing_evidence",
            "gap": "只说做了压测，没有给指标。",
            "next_step": "说明并发数、延迟和失败率。",
            "intent_codes": ["evidence"],
            "severity": 5,
        }
    ],
}

REVIEW_TRANSCRIPT = (
    "AI 评审\n为什么没有采用微服务？\n\n"
    "用户\n团队很小，先保证本地事务一致性。"
)

REVIEW_PAYLOAD = {
    "is_reasonable": True,
    "issues": [],
    "cleaned_transcript": REVIEW_TRANSCRIPT,
    "question_groups": [
        {
            "title": "架构选型",
            "severity": 4,
            "questions": [
                {
                    "source_turn_no": 1,
                    "question_text": "为什么没有采用微服务？",
                    "asker_role": "reviewer",
                    "depth": 0,
                    "question_type": "main",
                    "intent_codes": ["decision_basis"],
                    "severity": 4,
                    "answer_turn_no": 2,
                    "answer_text": "团队很小，先保证本地事务一致性。",
                }
            ],
        }
    ],
}


def _settings(*, api_key: str | None = "test-key") -> Settings:
    return Settings(
        _env_file=None,
        llm_provider="bailian",
        llm_model="deepseek-v4.1-flash-1214",
        llm_base_url="https://example.test/v1",
        dashscope_api_key=api_key,
        llm_timeout_seconds=1,
        llm_max_output_tokens=512,
        llm_input_price_per_million=Decimal("2"),
        llm_output_price_per_million=Decimal("8"),
    )


def _completion(
    *,
    content: str,
    usage: dict[str, int] | None = None,
) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "choices": [{"message": {"role": "assistant", "content": content}}],
            "usage": usage or {},
        },
    )


def _run_with_handler(handler: Callable[[httpx.Request], httpx.Response]):
    transport = httpx.MockTransport(handler)
    extractor = BailianQuestionExtractor(_settings(), transport=transport)
    return asyncio.run(extractor.extract(TURNS))


def _run_review_with_handler(handler: Callable[[httpx.Request], httpx.Response]):
    transport = httpx.MockTransport(handler)
    reviewer = BailianQuestionExtractor(_settings(), transport=transport)
    return asyncio.run(
        reviewer.review(TranscriptReviewInput(transcript=REVIEW_TRANSCRIPT))
    )


def test_bailian_provider_sends_json_object_request_and_records_usage() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer test-key"
        assert request.url.path == "/v1/chat/completions"
        body = json.loads(request.content)
        assert body["model"] == "deepseek-v4.1-flash-1214"
        assert body["temperature"] == 0
        assert body["response_format"] == {"type": "json_object"}
        assert body["thinking"] == {"type": "disabled"}
        assert body["stream"] is False
        user_message = json.loads(body["messages"][1]["content"].splitlines()[-1])
        assert user_message[0]["sequence_no"] == 1
        return _completion(
            content=json.dumps(EXTRACTED_GROUPS, ensure_ascii=False),
            usage={"prompt_tokens": 123, "completion_tokens": 45},
        )

    result = _run_with_handler(handler)

    assert result.provider == "bailian"
    assert result.model_name == "deepseek-v4.1-flash-1214"
    assert result.input_tokens == 123
    assert result.output_tokens == 45
    assert result.estimated_cost == Decimal("0.000606")
    assert result.latency_ms >= 0
    assert result.groups[0].severity == 5
    assert result.groups[0].questions[1].question_type == "follow_up"
    assert result.groups[0].questions[1].answer_turn_no == 4


def test_bailian_provider_requires_api_key() -> None:
    with pytest.raises(QuestionExtractionError, match="DASHSCOPE_API_KEY"):
        BailianQuestionExtractor(_settings(api_key=None))


def test_bailian_provider_rejects_rewritten_question_text() -> None:
    invalid = json.loads(json.dumps(EXTRACTED_GROUPS))
    invalid["groups"][0]["questions"][0]["question_text"] = "你被改写过的问题"

    def handler(request: httpx.Request) -> httpx.Response:
        return _completion(
            content=json.dumps(invalid, ensure_ascii=False),
            usage={"prompt_tokens": 10, "completion_tokens": 10},
        )

    with pytest.raises(QuestionExtractionError, match="改写"):
        _run_with_handler(handler)


def test_bailian_provider_translates_timeout_to_generic_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    with pytest.raises(QuestionExtractionError, match="超时"):
        _run_with_handler(handler)


def test_bailian_provider_rejects_http_failure() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": {"message": "secret details"}})

    with pytest.raises(QuestionExtractionError, match="暂时不可用"):
        _run_with_handler(handler)


def _diagnosis_input() -> DiagnosisInput:
    return DiagnosisInput(
        title="项目选型与延迟验证",
        turns=TURNS[:2],
        questions=[
            DiagnosisQuestionInput(
                question_ref=1,
                group_title="架构选型",
                question_text="为什么没有采用微服务？",
                answer_text="团队规模小，先控制部署和排障成本。",
                intent_codes=["decision_basis"],
                severity=4,
            )
        ],
    )


def test_bailian_diagnosis_sends_request_and_records_usage() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer test-key"
        assert request.url.path == "/v1/chat/completions"
        body = json.loads(request.content)
        assert body["model"] == "deepseek-v4.1-flash-1214"
        assert body["temperature"] == 0
        assert body["max_tokens"] == 8192
        assert body["response_format"] == {"type": "json_object"}
        assert body["thinking"] == {"type": "disabled"}
        assert body["stream"] is False
        system_message = body["messages"][0]["content"]
        assert "missing_evidence" in system_message
        assert "decision_basis" in system_message
        user_input = json.loads(body["messages"][1]["content"].splitlines()[-1])
        assert user_input["questions"][0]["question_ref"] == 1
        return _completion(
            content=json.dumps(DIAGNOSIS_PAYLOAD, ensure_ascii=False),
            usage={"prompt_tokens": 123, "completion_tokens": 45},
        )

    result = asyncio.run(
        BailianQuestionExtractor(
            _settings(),
            transport=httpx.MockTransport(handler),
        ).diagnose(_diagnosis_input())
    )

    assert result.provider == "bailian"
    assert result.model_name == "deepseek-v4.1-flash-1214"
    assert result.input_tokens == 123
    assert result.output_tokens == 45
    assert result.estimated_cost == Decimal("0.000606")
    assert result.summary == DIAGNOSIS_PAYLOAD["summary"]
    assert result.questions[0].gap_kind == "missing_evidence"
    assert result.questions[0].severity == 5


def test_bailian_diagnosis_rejects_unmapped_question_output() -> None:
    invalid = json.loads(json.dumps(DIAGNOSIS_PAYLOAD, ensure_ascii=False))
    invalid["questions"][0]["question_ref"] = 2

    def handler(request: httpx.Request) -> httpx.Response:
        return _completion(
            content=json.dumps(invalid, ensure_ascii=False),
            usage={"prompt_tokens": 10, "completion_tokens": 10},
        )

    with pytest.raises(SessionDiagnosisError, match="未知或重复"):
        asyncio.run(
            BailianQuestionExtractor(
                _settings(),
                transport=httpx.MockTransport(handler),
            ).diagnose(_diagnosis_input())
        )


def test_bailian_transcript_review_sends_request_and_records_usage() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer test-key"
        assert request.url.path == "/v1/chat/completions"
        body = json.loads(request.content)
        assert body["model"] == "deepseek-v4.1-flash-1214"
        assert body["temperature"] == 0
        assert body["max_tokens"] == 8192
        assert body["response_format"] == {"type": "json_object"}
        assert body["thinking"] == {"type": "disabled"}
        assert body["stream"] is False
        user_input = json.loads(body["messages"][1]["content"].splitlines()[-1])
        assert user_input == {"transcript": REVIEW_TRANSCRIPT}
        return _completion(
            content=json.dumps(REVIEW_PAYLOAD, ensure_ascii=False),
            usage={"prompt_tokens": 123, "completion_tokens": 45},
        )

    result = _run_review_with_handler(handler)

    assert result.provider == "bailian"
    assert result.model_name == "deepseek-v4.1-flash-1214"
    assert result.input_tokens == 123
    assert result.output_tokens == 45
    assert result.estimated_cost == Decimal("0.000606")
    assert result.latency_ms >= 0
    assert result.is_reasonable is True
    assert result.issues == []
    assert result.cleaned_transcript == REVIEW_TRANSCRIPT
    assert result.question_groups[0].questions[0].answer_text == (
        "团队很小，先保证本地事务一致性。"
    )


def test_bailian_transcript_review_rejects_inconsistent_payload() -> None:
    invalid = json.loads(json.dumps(REVIEW_PAYLOAD, ensure_ascii=False))
    invalid["question_groups"] = []

    def handler(request: httpx.Request) -> httpx.Response:
        return _completion(
            content=json.dumps(invalid, ensure_ascii=False),
            usage={"prompt_tokens": 10, "completion_tokens": 10},
        )

    with pytest.raises(TranscriptReviewError, match="不一致"):
        _run_review_with_handler(handler)


def test_bailian_transcript_review_rejects_rewritten_cleaned_question() -> None:
    invalid = json.loads(json.dumps(REVIEW_PAYLOAD, ensure_ascii=False))
    invalid["question_groups"][0]["questions"][0]["question_text"] = (
        "为什么没有用微服务？"
    )

    def handler(request: httpx.Request) -> httpx.Response:
        return _completion(
            content=json.dumps(invalid, ensure_ascii=False),
            usage={"prompt_tokens": 10, "completion_tokens": 10},
        )

    with pytest.raises(TranscriptReviewError, match="草稿未通过校验"):
        _run_review_with_handler(handler)


def test_bailian_transcript_review_translates_timeout_to_generic_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    with pytest.raises(TranscriptReviewError, match="超时"):
        _run_review_with_handler(handler)


class _StubExtractor:
    async def extract(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> ExtractionResult:
        return ExtractionResult(
            provider="bailian",
            model_name="deepseek-v4.1-flash-1214",
            groups=[
                QuestionGroupDraft(
                    title="为什么没有采用微服务？",
                    severity=4,
                    questions=[
                        QuestionDraft(
                            source_turn_no=turns[0].sequence_no,
                            question_text=turns[0].text,
                            asker_role="reviewer",
                            intent_codes=["decision_basis"],
                            severity=4,
                        )
                    ],
                )
            ],
            input_tokens=31,
            output_tokens=7,
            estimated_cost=Decimal("0.000118"),
            latency_ms=21,
        )


def test_import_route_persists_real_provider_usage(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "app.api.routes.sessions.build_question_extractor",
        lambda settings: _StubExtractor(),
    )
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "真实 Provider 路由测试",
            "raw_text": (
                "用户\n我们的项目采用模块化单体。\n\n"
                "AI 评审\n为什么没有选择微服务？\n\n"
                "用户\n因为团队规模小，当前更需要本地事务一致性。"
            ),
        },
    )
    assert response.status_code == 201
    session_id = response.json()["id"]
    usage_response = client.get(f"/api/v1/sessions/{session_id}/usage")
    assert usage_response.status_code == 200
    usage = usage_response.json()
    assert usage["call_count"] == 1
    assert usage["input_tokens"] == 31
    assert usage["output_tokens"] == 7
    assert Decimal(str(usage["estimated_cost"])) == Decimal("0.000118")
    call = usage["calls"][0]
    assert call["provider"] == "bailian"
    assert call["model_name"] == "deepseek-v4.1-flash-1214"
    assert call["latency_ms"] == 21


class _FailingExtractor:
    async def extract(
        self,
        turns: list[TranscriptTurnPreview],
    ) -> ExtractionResult:
        raise QuestionExtractionError("模型服务暂时不可用，请稍后重试。")


def test_import_route_returns_502_and_does_not_persist_on_provider_failure(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "app.api.routes.sessions.build_question_extractor",
        lambda settings: _FailingExtractor(),
    )
    response = client.post(
        "/api/v1/sessions/import",
        json={
            "title": "失败不落场次",
            "raw_text": "用户\n我们采用模块化单体。\n\nAI 评审\n为什么不用微服务？",
        },
    )
    assert response.status_code == 502
    assert response.json() == {"detail": "模型服务暂时不可用，请稍后重试。"}
    assert client.get("/api/v1/sessions").json() == []
