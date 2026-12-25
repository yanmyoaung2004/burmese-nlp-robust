"""Fine-tuning utilities for encoder baselines (XLM-R, mBERT, etc.).

Heavy ML dependencies (torch, transformers, datasets) are imported lazily so the rest of
the pipeline can be imported/tested without them.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from src.evaluation.metrics import evaluate_predictions
from src.utils import load_jsonl
from src.validation.schema import INTENTS


@dataclass
class TrainingConfig:
    model_name: str
    train_path: str
    validation_path: str
    output_dir: str
    label_field: str = "intent"
    text_field: str = "text"
    variation_filter: str | None = None
    max_length: int = 128
    learning_rate: float = 3e-5
    batch_size: int = 16
    eval_batch_size: int = 32
    epochs: float = 3.0
    weight_decay: float = 0.01
    seed: int = 42


def _filter_records(
    records: list[dict[str, Any]],
    config: TrainingConfig,
) -> list[dict[str, Any]]:
    allowed_variations = None
    if config.variation_filter:
        allowed_variations = {
            item.strip() for item in str(config.variation_filter).split(",") if item.strip()
        }
    filtered = []
    for record in records:
        if allowed_variations and record.get("variation") not in allowed_variations:
            continue
        label = record.get(config.label_field)
        if label not in INTENTS:
            raise ValueError(f"unknown label {label!r} in training data")
        if not isinstance(record.get(config.text_field), str) or not record[config.text_field].strip():
            raise ValueError(f"empty {config.text_field!r} in training data")
        filtered.append(record)
    if not filtered:
        raise ValueError("no training records remain after filtering")
    return filtered


def _tokenize_records(records: list[dict[str, Any]], tokenizer: Any, config: TrainingConfig):
    from datasets import Dataset

    label_to_id = {label: index for index, label in enumerate(INTENTS)}
    texts = [record[config.text_field] for record in records]
    labels = [label_to_id[record[config.label_field]] for record in records]
    encodings = tokenizer(
        texts,
        truncation=True,
        max_length=config.max_length,
        padding="max_length",
    )
    return Dataset.from_dict(
        {
            "input_ids": encodings["input_ids"],
            "attention_mask": encodings["attention_mask"],
            "labels": labels,
        }
    )


def run_training(config: TrainingConfig) -> dict[str, Any]:
    """Fine-tune a sequence classifier and return validation metrics."""
    from transformers import (
        AutoModelForSequenceClassification,
        AutoTokenizer,
        Trainer,
        TrainingArguments,
        set_seed,
    )

    set_seed(config.seed)
    label_to_id = {label: index for index, label in enumerate(INTENTS)}
    id_to_label = {index: label for label, index in label_to_id.items()}

    tokenizer = AutoTokenizer.from_pretrained(config.model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        config.model_name,
        num_labels=len(INTENTS),
        id2label=id_to_label,
        label2id=label_to_id,
    )

    train_records = _filter_records(load_jsonl(config.train_path), config)
    val_records = _filter_records(load_jsonl(config.validation_path), config)
    train_dataset = _tokenize_records(train_records, tokenizer, config)
    val_dataset = _tokenize_records(val_records, tokenizer, config)

    def compute_metrics(eval_pred: Any) -> dict[str, float]:
        logits, labels = eval_pred
        predictions = logits.argmax(axis=-1)
        y_true = [id_to_label[int(label)] for label in labels]
        y_pred = [id_to_label[int(pred)] for pred in predictions]
        metrics = evaluate_predictions(y_true, y_pred, labels=INTENTS)
        return {
            "accuracy": metrics["accuracy"],
            "macro_f1": metrics["macro_f1"],
            "macro_precision": metrics["macro_precision"],
            "macro_recall": metrics["macro_recall"],
        }

    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    training_args = TrainingArguments(
        output_dir=str(output_dir),
        learning_rate=config.learning_rate,
        per_device_train_batch_size=config.batch_size,
        per_device_eval_batch_size=config.eval_batch_size,
        num_train_epochs=config.epochs,
        weight_decay=config.weight_decay,
        logging_steps=25,
        save_strategy="no",
        report_to="none",
        seed=config.seed,
        data_seed=config.seed,
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        compute_metrics=compute_metrics,
    )
    trainer.train()
    validation_metrics = trainer.evaluate(val_dataset)
    model.save_pretrained(output_dir / "model")
    tokenizer.save_pretrained(output_dir / "model")

    result = {
        "config": asdict(config),
        "validation_metrics": {
            key: float(value)
            for key, value in validation_metrics.items()
            if isinstance(value, (int, float))
        },
        "train_count": len(train_records),
        "validation_count": len(val_records),
    }
    import json

    (output_dir / "training_result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return result
