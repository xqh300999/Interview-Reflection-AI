from __future__ import annotations

import argparse
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Literal, Self
from unicodedata import normalize

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.providers.mock import MockQuestionExtractor
from app.providers.schemas import QuestionDraft, QuestionGroupDraft
from app.services.transcript_parser import parse_transcript

BACKEND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CASES_PATH = BACKEND_ROOT / "evaluation" / "extraction_cases.json"
DEFAULT_BASELINE_PATH = BACKEND_ROOT / "evaluation" / "extraction_baseline.json"

_WHITESPACE = re.compile(r"\s+")
_RATE_FIELDS = (
    "question_recall",
    "question_precision",
    "question_f1",
    "group_label_accuracy",
    "follow_up_chain_accuracy",
    "answer_link_accuracy",
    "intent_exact_match_rate",
    "severity_accuracy",
)


def _normalize_text(text: str) -> str:
    return _WHITESPACE.sub(" ", normalize("NFKC", text)).strip()


class ExpectedQuestion(BaseModel):
    """The expected extraction result for one synthetic transcript question."""

    model_config = ConfigDict(extra="forbid")

    question_text: str = Field(min_length=1)
    group_no: int = Field(ge=1)
    question_type: Literal["main", "follow_up"]
    depth: int = Field(ge=0)
    intent_codes: list[str] = Field(min_length=1)
    severity: int = Field(ge=1, le=5)
    answer_text: str = Field(min_length=1)
    parent_text: str | None = None

    @model_validator(mode="after")
    def _validate_shape(self) -> Self:
        if len(self.intent_codes) != len(set(self.intent_codes)):
            raise ValueError("intent_codes must not contain duplicates")
        if self.question_type == "main":
            if self.depth != 0:
                raise ValueError("main questions must have depth 0")
            if self.parent_text is not None:
                raise ValueError("main questions must not have parent_text")
        else:
            if self.depth < 1:
                raise ValueError("follow-up questions must have depth >= 1")
            if not self.parent_text:
                raise ValueError("follow-up questions require parent_text")
        return self


class ExtractionCase(BaseModel):
    """One synthetic transcript and its hand-written expected extraction."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    transcript: str = Field(min_length=1)
    expected: list[ExpectedQuestion] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_parents(self) -> Self:
        by_text = {
            _normalize_text(question.question_text): question
            for question in self.expected
        }
        if len(by_text) != len(self.expected):
            raise ValueError("expected question_text values must be unique")
        for question in self.expected:
            if question.parent_text is None:
                continue
            parent = by_text.get(_normalize_text(question.parent_text))
            if parent is None:
                raise ValueError("parent_text must match another expected question")
            if parent.group_no != question.group_no:
                raise ValueError("parent_text must be in the same expected group")
            if parent.depth >= question.depth:
                raise ValueError("parent depth must be less than follow-up depth")
        return self


class ExtractionDataset(BaseModel):
    """A versioned set of synthetic extraction cases."""

    model_config = ConfigDict(extra="forbid")

    version: int = Field(ge=1)
    description: str = Field(min_length=1)
    cases: list[ExtractionCase] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_ids(self) -> Self:
        if len({case.id for case in self.cases}) != len(self.cases):
            raise ValueError("case ids must be unique")
        return self


def load_dataset(path: Path = DEFAULT_CASES_PATH) -> ExtractionDataset:
    return ExtractionDataset.model_validate_json(path.read_text(encoding="utf-8"))


def _rate(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return round(numerator / denominator, 4)


def _build_metrics(
    *,
    expected_total: int,
    extracted_total: int,
    matched_total: int,
    group_correct: int,
    follow_up_total: int,
    follow_up_correct: int,
    answer_correct: int,
    intent_correct: int,
    severity_correct: int,
) -> dict[str, Any]:
    return {
        "expected_total": expected_total,
        "extracted_total": extracted_total,
        "matched_total": matched_total,
        "question_recall": _rate(matched_total, expected_total),
        "question_precision": _rate(matched_total, extracted_total),
        "question_f1": _rate(2 * matched_total, expected_total + extracted_total),
        "group_label_accuracy": _rate(group_correct, matched_total),
        "follow_up_total": follow_up_total,
        "follow_up_chain_accuracy": _rate(follow_up_correct, follow_up_total),
        "answer_link_accuracy": _rate(answer_correct, matched_total),
        "intent_exact_match_rate": _rate(intent_correct, matched_total),
        "severity_accuracy": _rate(severity_correct, matched_total),
    }


def _all_checks_passed(metrics: dict[str, Any], group_sets_match: bool) -> bool:
    return group_sets_match and all(
        metrics[field] is None or metrics[field] == 1.0 for field in _RATE_FIELDS
    )


def _flatten_predictions(
    groups: list[QuestionGroupDraft],
) -> list[tuple[int, QuestionDraft, QuestionDraft | None]]:
    """Return (group id, draft, previous shallower draft) in extractor order."""
    flattened: list[tuple[int, QuestionDraft, QuestionDraft | None]] = []
    for fallback_group_no, group in enumerate(groups, start=1):
        group_no = (
            group.source_group_no
            if group.source_group_no is not None
            else fallback_group_no
        )
        for index, question in enumerate(group.questions):
            parent = next(
                (
                    candidate
                    for candidate in reversed(group.questions[:index])
                    if candidate.depth < question.depth
                ),
                None,
            )
            flattened.append((group_no, question, parent))
    return flattened


def evaluate_dataset(dataset: ExtractionDataset) -> dict[str, Any]:
    """Evaluate parsing plus mock extraction, returning a deterministic report."""
    case_reports: list[dict[str, Any]] = []
    totals = {
        "expected_total": 0,
        "extracted_total": 0,
        "matched_total": 0,
        "group_correct": 0,
        "follow_up_total": 0,
        "follow_up_correct": 0,
        "answer_correct": 0,
        "intent_correct": 0,
        "severity_correct": 0,
    }

    extractor = MockQuestionExtractor()
    for case in dataset.cases:
        turns = parse_transcript(case.transcript)
        groups = extractor.extract_groups(turns)
        predictions = _flatten_predictions(groups)
        predicted_by_text: dict[
            str, tuple[int, QuestionDraft, QuestionDraft | None]
        ] = {}
        for entry in predictions:
            predicted_by_text.setdefault(_normalize_text(entry[1].question_text), entry)

        expected_by_text = {
            _normalize_text(question.question_text): question
            for question in case.expected
        }
        matched_keys = expected_by_text.keys() & predicted_by_text.keys()

        group_correct = sum(
            1
            for key in matched_keys
            if predicted_by_text[key][0] == expected_by_text[key].group_no
        )
        follow_up_total = sum(
            1 for question in case.expected if question.question_type == "follow_up"
        )
        follow_up_correct = 0
        answer_correct = 0
        intent_correct = 0
        severity_correct = 0
        for key in matched_keys:
            expected = expected_by_text[key]
            group_no, predicted, predicted_parent = predicted_by_text[key]

            if (
                expected.answer_text is not None
                and predicted.answer_text is not None
                and _normalize_text(expected.answer_text)
                == _normalize_text(predicted.answer_text)
            ):
                answer_correct += 1
            if set(expected.intent_codes) == set(predicted.intent_codes):
                intent_correct += 1
            if expected.severity == predicted.severity:
                severity_correct += 1

            if expected.question_type != "follow_up" or expected.parent_text is None:
                continue
            parent_entry = predicted_by_text.get(_normalize_text(expected.parent_text))
            if parent_entry is None or predicted_parent is None:
                continue
            parent_group_no, parent, _ = parent_entry
            if (
                predicted.question_type == "follow_up"
                and predicted.depth == expected.depth
                and group_no == parent_group_no
                and predicted_parent is parent
            ):
                follow_up_correct += 1

        metrics = _build_metrics(
            expected_total=len(case.expected),
            extracted_total=len(predictions),
            matched_total=len(matched_keys),
            group_correct=group_correct,
            follow_up_total=follow_up_total,
            follow_up_correct=follow_up_correct,
            answer_correct=answer_correct,
            intent_correct=intent_correct,
            severity_correct=severity_correct,
        )
        group_sets_match = {q.group_no for q in case.expected} == {
            group_no for group_no, _, _ in predictions
        }
        metrics["group_sets_match"] = group_sets_match
        metrics["all_checks_passed"] = _all_checks_passed(metrics, group_sets_match)

        case_reports.append(
            {
                "id": case.id,
                "title": case.title,
                "metrics": metrics,
                "missing_expected_questions": [
                    expected_by_text[key].question_text
                    for key in expected_by_text
                    if key not in predicted_by_text
                ],
                "unexpected_questions": [
                    question.question_text
                    for _, question, _ in predictions
                    if _normalize_text(question.question_text) not in expected_by_text
                ],
            }
        )

        totals["expected_total"] += len(case.expected)
        totals["extracted_total"] += len(predictions)
        totals["matched_total"] += len(matched_keys)
        totals["group_correct"] += group_correct
        totals["follow_up_total"] += follow_up_total
        totals["follow_up_correct"] += follow_up_correct
        totals["answer_correct"] += answer_correct
        totals["intent_correct"] += intent_correct
        totals["severity_correct"] += severity_correct

    aggregate = _build_metrics(**totals)
    cases_passed = sum(
        1 for report in case_reports if report["metrics"]["all_checks_passed"]
    )
    aggregate["cases_total"] = len(case_reports)
    aggregate["cases_passed"] = cases_passed
    aggregate["all_checks_passed"] = cases_passed == len(case_reports) and all(
        aggregate[field] is None or aggregate[field] == 1.0
        for field in _RATE_FIELDS
    )

    return {
        "report_version": 1,
        "benchmark": "mock-extraction-regression",
        "dataset_version": dataset.version,
        "dataset_description": dataset.description,
        "interpretation": (
            "合成固定样本上的确定性回归基线；"
            "不代表真实答辩、真实 LLM 或语义质量。"
        ),
        "aggregate": aggregate,
        "cases": case_reports,
    }


def _serialize_report(report: dict[str, Any]) -> str:
    return json.dumps(report, ensure_ascii=False, indent=2) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate mock extraction against fixed synthetic cases."
    )
    parser.add_argument(
        "--write-baseline",
        action="store_true",
        help="write the current report to evaluation/extraction_baseline.json",
    )
    args = parser.parse_args(argv)

    report = evaluate_dataset(load_dataset())
    serialized = _serialize_report(report)
    if args.write_baseline:
        DEFAULT_BASELINE_PATH.write_text(serialized, encoding="utf-8", newline="\n")
    print(serialized, end="")
    if args.write_baseline:
        return 0
    return 0 if report["aggregate"]["all_checks_passed"] else 1
