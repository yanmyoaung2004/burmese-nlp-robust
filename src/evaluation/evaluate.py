"""Evaluation runner utilities for prediction files.

Expected prediction records (JSONL or CSV) contain at least:
``id`` (optional), ``y_true``, ``y_pred``, ``variation``, and optionally
``semantic_group_id``.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Sequence

from src.evaluation.metrics import (
    bootstrap_confidence_interval,
    confusion_matrix_report,
    evaluate_predictions,
    semantic_group_consistency,
)
from src.evaluation.robustness import variation_breakdown
from src.validation.schema import INTENTS


def load_prediction_records(path: str | Path) -> list[dict[str, Any]]:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        records = []
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid JSON on line {line_number}: {exc}") from exc
                if not isinstance(item, dict):
                    raise ValueError(f"line {line_number} is not a JSON object")
                records.append(item)
        return records
    if suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and isinstance(data.get("records"), list):
            return data["records"]
        raise ValueError("JSON prediction file must be a list or have a 'records' list")
    raise ValueError(f"unsupported prediction file format: {suffix}")


def evaluate_prediction_records(
    records: Sequence[dict[str, Any]],
    *,
    labels: Sequence[str] | None = None,
    baseline_variation: str = "standard",
    n_resamples: int = 1000,
    seed: int = 42,
) -> dict[str, Any]:
    if not records:
        raise ValueError("no prediction records to evaluate")

    required = {"y_true", "y_pred", "variation"}
    for index, record in enumerate(records):
        missing = required - set(record)
        if missing:
            raise ValueError(f"record {index} missing fields: {sorted(missing)}")

    y_true = [record["y_true"] for record in records]
    y_pred = [record["y_pred"] for record in records]
    variations = [str(record["variation"]) for record in records]
    label_list = list(labels) if labels is not None else list(INTENTS)

    overall = evaluate_predictions(y_true, y_pred, labels=label_list)
    breakdown = variation_breakdown(
        variations,
        y_true,
        y_pred,
        labels=label_list,
        baseline_variation=baseline_variation,
    )
    report: dict[str, Any] = {
        "overall": overall,
        "variation_breakdown": breakdown,
        "confusion_matrix": confusion_matrix_report(
            y_true, y_pred, labels=label_list
        ),
        "bootstrap_ci": {
            "accuracy": bootstrap_confidence_interval(
                y_true,
                y_pred,
                metric_fn=lambda truth, pred: evaluate_predictions(truth, pred, labels=label_list)["accuracy"],
                n_resamples=n_resamples,
                seed=seed,
            ),
            "macro_f1": bootstrap_confidence_interval(
                y_true,
                y_pred,
                n_resamples=n_resamples,
                seed=seed,
            ),
        },
    }

    if all(record.get("semantic_group_id") for record in records):
        report["semantic_group_consistency"] = semantic_group_consistency(
            [str(record["semantic_group_id"]) for record in records],
            y_true,
            y_pred,
        )
    return report


def evaluate_prediction_file(
    path: str | Path,
    *,
    labels: Sequence[str] | None = None,
    output_path: str | Path | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    records = load_prediction_records(path)
    report = evaluate_prediction_records(records, labels=labels, **kwargs)
    if output_path is not None:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return report
