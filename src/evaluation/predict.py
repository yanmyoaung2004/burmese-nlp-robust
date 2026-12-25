"""Inference helper for fine-tuned sequence classifiers (lazy ML imports)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

from src.validation.schema import INTENTS


def predict_records(
    model_dir: str | Path,
    records: Sequence[dict[str, Any]],
    *,
    text_field: str = "text",
    batch_size: int = 32,
    max_length: int = 128,
    device: int = -1,
) -> list[dict[str, Any]]:
    """Run a fine-tuned classifier on records and return prediction dicts."""
    from transformers import pipeline

    classifier = pipeline(
        "text-classification",
        model=str(model_dir),
        tokenizer=str(model_dir),
        truncation=True,
        max_length=max_length,
        batch_size=batch_size,
        device=device,
        top_k=1,
    )
    texts = [str(record[text_field]) for record in records]
    outputs = classifier(texts)
    predictions: list[dict[str, Any]] = []
    for record, output in zip(records, outputs):
        item = output[0] if isinstance(output, list) else output
        label = item["label"]
        if label not in INTENTS:
            # Model config may use LABEL_0 style; map numerically if possible.
            try:
                label_index = int(str(label).split("_")[-1])
                label = INTENTS[label_index]
            except (ValueError, IndexError):
                pass
        predictions.append(
            {
                "id": record.get("id"),
                "text": record.get(text_field),
                "intent": record.get("intent"),
                "variation": record.get("variation"),
                "semantic_group_id": record.get("semantic_group_id"),
                "y_true": record.get("intent"),
                "y_pred": label,
                "score": float(item.get("score", 0.0)),
            }
        )
    return predictions
