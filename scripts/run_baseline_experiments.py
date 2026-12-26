"""Train and evaluate encoder baselines on grouped synthetic splits."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.evaluation.evaluate import evaluate_prediction_records  # noqa: E402
from src.evaluation.predict import predict_records  # noqa: E402
from src.evaluation.robustness import format_comparison_table  # noqa: E402
from src.evaluation.train import TrainingConfig, run_training  # noqa: E402
from src.utils import load_jsonl, write_jsonl  # noqa: E402
from src.validation.schema import INTENTS  # noqa: E402

CONDITIONS = {
    "E2_standard": {"variation_filter": "standard"},
    "E3_all_variations": {"variation_filter": None},
    "E4_standard_code_switched": {"variation_filter": "standard,code_switched"},
    "E5_balanced_mixed_424": {
        "variation_filter": None,
        "train_file": "train_mixed_424.jsonl",
    },
}


def _slug(model_name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", model_name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data" / "final")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "experiments" / "poc_baselines",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=[
            "FacebookAI/xlm-roberta-base",
            "google-bert/bert-base-multilingual-cased",
        ],
    )
    parser.add_argument(
        "--conditions",
        nargs="+",
        default=list(CONDITIONS),
        choices=list(CONDITIONS),
    )
    parser.add_argument("--epochs", type=float, default=3.0)
    parser.add_argument("--learning-rate", type=float, default=3e-5)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--max-length", type=int, default=96)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    train_path = args.data_dir / "train.jsonl"
    validation_path = args.data_dir / "validation.jsonl"
    test_path = args.data_dir / "test.jsonl"
    for path in (train_path, validation_path, test_path):
        if not path.exists():
            print(f"Missing split file: {path}", file=sys.stderr)
            return 1
    test_records = load_jsonl(test_path)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary: dict[str, dict[str, dict]] = {}
    for model_name in args.models:
        model_slug = _slug(model_name)
        summary[model_slug] = {}
        for condition in args.conditions:
            condition_cfg = CONDITIONS[condition]
            variation_filter = condition_cfg.get("variation_filter")
            train_for_condition = args.data_dir / condition_cfg.get(
                "train_file", "train.jsonl"
            )
            if not train_for_condition.exists():
                print(f"Missing condition train file: {train_for_condition}", file=sys.stderr)
                return 1
            run_dir = args.output_dir / model_slug / condition / f"seed_{args.seed}"
            config = TrainingConfig(
                model_name=model_name,
                train_path=str(train_for_condition),
                validation_path=str(validation_path),
                output_dir=str(run_dir),
                variation_filter=variation_filter,
                epochs=args.epochs,
                learning_rate=args.learning_rate,
                batch_size=args.batch_size,
                max_length=args.max_length,
                seed=args.seed,
            )
            print(f"=== Training {model_slug} / {condition} ===", flush=True)
            training_result = run_training(config)
            print(
                f"validation: {json.dumps(training_result['validation_metrics'])}",
                flush=True,
            )
            model_dir = run_dir / "model"
            predictions = predict_records(
                model_dir,
                test_records,
                max_length=args.max_length,
            )
            predictions_path = run_dir / "test_predictions.jsonl"
            write_jsonl(predictions_path, predictions)
            eval_report = evaluate_prediction_records(
                predictions,
                labels=list(INTENTS),
                n_resamples=500,
                seed=args.seed,
            )
            (run_dir / "test_evaluation.json").write_text(
                json.dumps(eval_report, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            summary[model_slug][condition] = {
                "training": training_result,
                "test_overall": {
                    key: eval_report["overall"][key]
                    for key in (
                        "accuracy",
                        "macro_precision",
                        "macro_recall",
                        "macro_f1",
                        "support",
                    )
                },
                "test_variations": eval_report["variation_breakdown"]["variations"],
                "worst_variation": eval_report["variation_breakdown"]["worst_variation"],
                "test_accuracy_ci": eval_report["bootstrap_ci"]["accuracy"],
                "test_macro_f1_ci": eval_report["bootstrap_ci"]["macro_f1"],
            }
            (args.output_dir / "summary.json").write_text(
                json.dumps(summary, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            print(
                f"test macro_f1={eval_report['overall']['macro_f1']:.4f} "
                f"accuracy={eval_report['overall']['accuracy']:.4f}",
                flush=True,
            )

    # Render per-model comparison tables from actual metrics only.
    lines = ["# Baseline Experiment Summary", ""]
    lines.append(f"Seed: {args.seed}; epochs: {args.epochs}; max_length: {args.max_length}")
    lines.append("")
    for condition in args.conditions:
        lines.append(f"## {condition}")
        lines.append("")
        model_variation_metrics = {
            model_slug: summary[model_slug][condition]["test_variations"]
            for model_slug in summary
            if condition in summary[model_slug]
        }
        lines.append(
            format_comparison_table(
                model_variation_metrics,
                variations=["standard", "conversational", "code_switched", "informal"],
            )
        )
        lines.append("")
    (args.output_dir / "comparison.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print(f"Wrote summary to {args.output_dir / 'summary.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
