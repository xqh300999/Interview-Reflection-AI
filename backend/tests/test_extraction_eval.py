import json

import pytest
from pydantic import ValidationError

from app.evaluation.extraction import (
    DEFAULT_BASELINE_PATH,
    ExtractionCase,
    ExtractionDataset,
    evaluate_dataset,
    load_dataset,
    main,
)


def test_extraction_eval_matches_committed_baseline() -> None:
    report = evaluate_dataset(load_dataset())
    baseline = json.loads(DEFAULT_BASELINE_PATH.read_text(encoding="utf-8"))

    assert report == baseline
    aggregate = report["aggregate"]
    assert aggregate["cases_total"] == 3
    assert aggregate["cases_passed"] == 3
    assert aggregate["expected_total"] == 10
    assert aggregate["follow_up_total"] == 4
    assert aggregate["all_checks_passed"] is True


def test_extraction_eval_reports_missing_questions() -> None:
    case = load_dataset().cases[2]
    missing_text = "一个没有出现在转写中的期望问题？"
    missing = case.expected[0].model_copy(update={"question_text": missing_text})
    reduced = case.model_copy(update={"expected": [missing, *case.expected[1:]]})
    report = evaluate_dataset(
        ExtractionDataset(
            version=1,
            description="missing-question unit test",
            cases=[reduced],
        )
    )
    case_report = report["cases"][0]

    assert case_report["metrics"]["question_recall"] == 0.6667
    assert case_report["metrics"]["question_precision"] == 0.6667
    assert case_report["metrics"]["follow_up_chain_accuracy"] is None
    assert case_report["metrics"]["all_checks_passed"] is False
    assert case_report["missing_expected_questions"] == [missing_text]
    assert report["aggregate"]["all_checks_passed"] is False


def test_extraction_eval_reports_unexpected_questions() -> None:
    case = load_dataset().cases[0]
    reduced = case.model_copy(update={"expected": case.expected[2:]})
    report = evaluate_dataset(
        ExtractionDataset(
            version=1,
            description="unexpected-question unit test",
            cases=[reduced],
        )
    )
    case_report = report["cases"][0]

    assert case_report["metrics"]["question_recall"] == 1.0
    assert case_report["metrics"]["question_precision"] == 0.5
    assert case_report["unexpected_questions"] == [
        case.expected[0].question_text,
        case.expected[1].question_text,
    ]


def test_extraction_dataset_rejects_unresolved_parent() -> None:
    payload = load_dataset().cases[0].model_dump()
    payload["expected"][1]["parent_text"] = "不存在的父问题"

    with pytest.raises(ValidationError, match="parent_text must match"):
        ExtractionCase.model_validate(payload)


def test_extraction_eval_cli_returns_success(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    assert '"all_checks_passed": true' in capsys.readouterr().out
