"""Robustness analysis helpers: per-variation breakdown and robustness gaps."""

from __future__ import annotations

from typing import Any, Sequence

from src.evaluation.metrics import per_variation_metrics


def variation_breakdown(
    variations: Sequence[str],
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    *,
    labels: Sequence[str] | None = None,
    baseline_variation: str = "standard",
) -> dict[str, Any]:
    """Return per-variation metrics, worst variation, and drops vs baseline."""
    metrics = per_variation_metrics(variations, y_true, y_pred, labels=labels)
    if not metrics:
        return {"variations": {}, "worst_variation": None, "drops_vs_baseline": {}}

    worst_variation = min(
        metrics, key=lambda name: (metrics[name]["macro_f1"], name)
    )
    baseline_f1 = (
        metrics[baseline_variation]["macro_f1"]
        if baseline_variation in metrics
        else None
    )
    drops: dict[str, float] = {}
    if baseline_f1 is not None:
        for name, values in metrics.items():
            drops[name] = baseline_f1 - values["macro_f1"]

    return {
        "variations": metrics,
        "worst_variation": worst_variation,
        "worst_macro_f1": metrics[worst_variation]["macro_f1"],
        "drops_vs_baseline": drops,
    }


def format_comparison_table(
    model_variation_metrics: dict[str, dict[str, dict[str, Any]]],
    *,
    metric: str = "macro_f1",
    variations: Sequence[str] | None = None,
) -> str:
    """Render a Markdown comparison table from actual computed metrics only."""
    if not model_variation_metrics:
        return "No results available."
    variation_names = list(
        variations
        or sorted(
            {
                name
                for model_metrics in model_variation_metrics.values()
                for name in model_metrics
            }
        )
    )
    header = "| Model | " + " | ".join(variation_names) + " |"
    separator = "|---|" + "|".join("---:" for _ in variation_names) + "|"
    lines = [header, separator]
    for model_name in sorted(model_variation_metrics):
        cells = []
        for variation in variation_names:
            value = model_variation_metrics[model_name].get(variation, {}).get(metric)
            cells.append("—" if value is None else f"{value:.4f}")
        lines.append(f"| {model_name} | " + " | ".join(cells) + " |")
    return "\n".join(lines)
