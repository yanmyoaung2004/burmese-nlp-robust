"""Evaluation metrics for Burmese intent classification."""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Any, Callable, Sequence

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)


def _validate_inputs(y_true: Sequence[Any], y_pred: Sequence[Any]) -> None:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length")
    if len(y_true) == 0:
        raise ValueError("y_true and y_pred must not be empty")


def macro_f1_score(y_true: Sequence[Any], y_pred: Sequence[Any]) -> float:
    _validate_inputs(y_true, y_pred)
    _precision, _recall, f1, _support = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    return float(f1)


def evaluate_predictions(
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    *,
    labels: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Compute accuracy, macro precision/recall/F1, per-class metrics, and report."""
    _validate_inputs(y_true, y_pred)
    label_list = list(labels) if labels is not None else None

    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=label_list,
        average="macro",
        zero_division=0,
    )
    class_precision, class_recall, class_f1, class_support = (
        precision_recall_fscore_support(
            y_true,
            y_pred,
            labels=label_list,
            average=None,
            zero_division=0,
        )
    )
    target_labels = label_list or sorted(set(y_true) | set(y_pred))
    per_class = {
        str(label): {
            "precision": float(class_precision[i]),
            "recall": float(class_recall[i]),
            "f1": float(class_f1[i]),
            "support": int(class_support[i]),
        }
        for i, label in enumerate(target_labels)
    }

    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_precision": float(precision),
        "macro_recall": float(recall),
        "macro_f1": float(f1),
        "support": int(len(y_true)),
        "per_class": per_class,
        "classification_report": classification_report(
            y_true,
            y_pred,
            labels=label_list,
            zero_division=0,
        ),
    }


def per_variation_metrics(
    variations: Sequence[str],
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    *,
    labels: Sequence[str] | None = None,
) -> dict[str, dict[str, Any]]:
    """Compute accuracy and macro F1 separately for each linguistic variation."""
    if not (len(variations) == len(y_true) == len(y_pred)):
        raise ValueError("variations, y_true, and y_pred must have the same length")
    buckets: dict[str, list[int]] = defaultdict(list)
    for index, variation in enumerate(variations):
        buckets[str(variation)].append(index)

    results: dict[str, dict[str, Any]] = {}
    for variation in sorted(buckets):
        indices = buckets[variation]
        metrics = evaluate_predictions(
            [y_true[i] for i in indices],
            [y_pred[i] for i in indices],
            labels=labels,
        )
        results[variation] = {
            "accuracy": metrics["accuracy"],
            "macro_precision": metrics["macro_precision"],
            "macro_recall": metrics["macro_recall"],
            "macro_f1": metrics["macro_f1"],
            "support": metrics["support"],
        }
    return results


def confusion_matrix_report(
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    *,
    labels: Sequence[str] | None = None,
) -> dict[str, Any]:
    _validate_inputs(y_true, y_pred)
    label_list = list(labels) if labels is not None else sorted(set(y_true) | set(y_pred))
    matrix = confusion_matrix(y_true, y_pred, labels=label_list)
    return {"labels": label_list, "matrix": matrix.tolist()}


def semantic_group_consistency(
    group_ids: Sequence[str],
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
) -> dict[str, Any]:
    """Measure whether variants of a semantic scenario receive consistent predictions."""
    if not (len(group_ids) == len(y_true) == len(y_pred)):
        raise ValueError("group_ids, y_true, and y_pred must have the same length")
    if not group_ids:
        raise ValueError("group_ids must not be empty")

    groups: dict[str, list[int]] = defaultdict(list)
    for index, group_id in enumerate(group_ids):
        groups[str(group_id)].append(index)

    consistent_groups = 0
    all_correct_groups = 0
    group_accuracies: list[float] = []
    for indices in groups.values():
        predictions = [y_pred[i] for i in indices]
        truths = [y_true[i] for i in indices]
        if len(set(predictions)) == 1:
            consistent_groups += 1
        correct = sum(1 for truth, pred in zip(truths, predictions) if truth == pred)
        if correct == len(indices):
            all_correct_groups += 1
        group_accuracies.append(correct / len(indices))

    return {
        "group_count": len(groups),
        "prediction_consistency": consistent_groups / len(groups),
        "all_correct_group_rate": all_correct_groups / len(groups),
        "mean_group_accuracy": sum(group_accuracies) / len(group_accuracies),
    }


def _percentile(sorted_values: Sequence[float], quantile: float) -> float:
    if not sorted_values:
        raise ValueError("cannot compute percentile of empty sequence")
    position = (len(sorted_values) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    weight = position - lower
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight


def bootstrap_confidence_interval(
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    *,
    metric_fn: Callable[[Sequence[Any], Sequence[Any]], float] = macro_f1_score,
    n_resamples: int = 1000,
    confidence: float = 0.95,
    seed: int = 42,
) -> dict[str, float]:
    """Percentile bootstrap confidence interval for a metric."""
    _validate_inputs(y_true, y_pred)
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be between 0 and 1")
    rng = random.Random(seed)
    n = len(y_true)
    point = float(metric_fn(y_true, y_pred))
    samples: list[float] = []
    for _ in range(n_resamples):
        indices = [rng.randrange(n) for _ in range(n)]
        samples.append(
            float(
                metric_fn(
                    [y_true[i] for i in indices],
                    [y_pred[i] for i in indices],
                )
            )
        )
    samples.sort()
    alpha = (1.0 - confidence) / 2.0
    return {
        "point": point,
        "lower": _percentile(samples, alpha),
        "upper": _percentile(samples, 1.0 - alpha),
        "confidence": confidence,
        "n_resamples": n_resamples,
    }


def paired_bootstrap_difference(
    y_true: Sequence[Any],
    y_pred_a: Sequence[Any],
    y_pred_b: Sequence[Any],
    *,
    metric_fn: Callable[[Sequence[Any], Sequence[Any]], float] = macro_f1_score,
    n_resamples: int = 1000,
    confidence: float = 0.95,
    seed: int = 42,
) -> dict[str, float]:
    """Paired bootstrap for metric(A) - metric(B) on the same examples."""
    _validate_inputs(y_true, y_pred_a)
    _validate_inputs(y_true, y_pred_b)
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be between 0 and 1")

    rng = random.Random(seed)
    n = len(y_true)
    point = float(metric_fn(y_true, y_pred_a) - metric_fn(y_true, y_pred_b))
    diffs: list[float] = []
    for _ in range(n_resamples):
        indices = [rng.randrange(n) for _ in range(n)]
        truths = [y_true[i] for i in indices]
        preds_a = [y_pred_a[i] for i in indices]
        preds_b = [y_pred_b[i] for i in indices]
        diffs.append(float(metric_fn(truths, preds_a) - metric_fn(truths, preds_b)))
    diffs.sort()
    alpha = (1.0 - confidence) / 2.0
    prob_a_better = sum(1 for value in diffs if value > 0) / len(diffs)
    return {
        "point_difference": point,
        "lower": _percentile(diffs, alpha),
        "upper": _percentile(diffs, 1.0 - alpha),
        "confidence": confidence,
        "prob_a_better": prob_a_better,
        "n_resamples": n_resamples,
    }
