from __future__ import annotations

import json

import pytest

from src.evaluation.evaluate import (
    evaluate_prediction_file,
    evaluate_prediction_records,
)
from src.evaluation.metrics import (
    bootstrap_confidence_interval,
    confusion_matrix_report,
    evaluate_predictions,
    paired_bootstrap_difference,
    per_variation_metrics,
    semantic_group_consistency,
)
from src.evaluation.robustness import format_comparison_table, variation_breakdown


def test_evaluate_predictions_metrics():
    y_true = ["a", "b", "a", "b"]
    y_pred = ["a", "b", "b", "b"]
    result = evaluate_predictions(y_true, y_pred, labels=["a", "b"])
    assert result["accuracy"] == pytest.approx(0.75)
    assert result["macro_f1"] == pytest.approx((2 / 3 + 0.8) / 2)
    assert result["per_class"]["a"]["support"] == 2
    assert "classification_report" in result


def test_per_variation_and_breakdown():
    variations = ["standard", "standard", "code_switched", "code_switched"]
    y_true = ["a", "b", "a", "b"]
    y_pred = ["a", "b", "a", "a"]
    metrics = per_variation_metrics(variations, y_true, y_pred, labels=["a", "b"])
    assert metrics["standard"]["macro_f1"] == 1.0
    assert metrics["code_switched"]["macro_f1"] < 1.0

    breakdown = variation_breakdown(
        variations, y_true, y_pred, labels=["a", "b"], baseline_variation="standard"
    )
    assert breakdown["worst_variation"] == "code_switched"
    assert breakdown["drops_vs_baseline"]["code_switched"] > 0


def test_confusion_matrix_and_semantic_group_consistency():
    report = confusion_matrix_report(["a", "b"], ["a", "a"], labels=["a", "b"])
    assert report["matrix"] == [[1, 0], [1, 0]]

    consistency = semantic_group_consistency(
        ["g1", "g1", "g2", "g2"],
        ["a", "a", "b", "b"],
        ["a", "a", "b", "a"],
    )
    assert consistency["group_count"] == 2
    assert consistency["prediction_consistency"] == 0.5
    assert consistency["all_correct_group_rate"] == 0.5


def test_bootstrap_and_paired_bootstrap():
    y_true = ["a", "b", "a", "b", "a", "b"]
    y_pred_a = ["a", "b", "a", "b", "a", "a"]
    y_pred_b = ["a", "b", "a", "a", "b", "a"]
    ci = bootstrap_confidence_interval(y_true, y_pred_a, n_resamples=100, seed=1)
    assert ci["lower"] <= ci["point"] <= ci["upper"]

    diff = paired_bootstrap_difference(
        y_true, y_pred_a, y_pred_b, n_resamples=100, seed=1
    )
    assert "point_difference" in diff
    assert 0.0 <= diff["prob_a_better"] <= 1.0


def test_evaluate_prediction_file(tmp_path):
    records = [
        {
            "id": "1",
            "y_true": "explanation_request",
            "y_pred": "explanation_request",
            "variation": "standard",
            "semantic_group_id": "g1",
        },
        {
            "id": "2",
            "y_true": "explanation_request",
            "y_pred": "help_request",
            "variation": "informal",
            "semantic_group_id": "g2",
        },
    ]
    path = tmp_path / "preds.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    output = tmp_path / "report.json"
    report = evaluate_prediction_file(path, output_path=output, n_resamples=20)
    assert report["overall"]["accuracy"] == 0.5
    assert "standard" in report["variation_breakdown"]["variations"]
    assert output.exists()

    records_report = evaluate_prediction_records(records, n_resamples=20)
    assert records_report["overall"]["support"] == 2


def test_format_comparison_table():
    table = format_comparison_table(
        {
            "baseline": {"standard": {"macro_f1": 0.8}, "informal": {"macro_f1": 0.5}},
            "mixed": {"standard": {"macro_f1": 0.85}, "informal": {"macro_f1": 0.7}},
        },
        variations=["standard", "informal"],
    )
    assert "| baseline | 0.8000 | 0.5000 |" in table
    assert "No results available." == format_comparison_table({})
