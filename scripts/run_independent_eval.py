"""Evaluate saved classifiers on an independent human-written test set."""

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
from src.utils import load_jsonl, write_jsonl  # noqa: E402
from src.validation.schema import INTENTS  # noqa: E402


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test_path", type=Path, help="Validated/human-verified independent test JSONL")
    parser.add_argument(
        "--models",
        nargs="+",
        required=True,
        help="Paths to saved model directories",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "experiments" / "independent_eval",
    )
    parser.add_argument("--max-length", type=int, default=128)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    records = load_jsonl(args.test_path)
    if not records:
        print("Independent test set is empty", file=sys.stderr)
        return 1
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary: dict[str, dict] = {}
    for model_path in args.models:
        path = Path(model_path)
        if not path.exists():
            print(f"Missing model path: {path}", file=sys.stderr)
            return 1
        name = _slug(str(path))
        predictions = predict_records(
            path,
            records,
            max_length=args.max_length,
            batch_size=args.batch_size,
        )
        out_dir = args.output_dir / name
        write_jsonl(out_dir / "predictions.jsonl", predictions)
        report = evaluate_prediction_records(
            predictions, labels=list(INTENTS), n_resamples=1000, seed=42
        )
        (out_dir / "evaluation.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        summary[str(path)] = {
            "overall": {
                key: report["overall"][key]
                for key in ("accuracy", "macro_precision", "macro_recall", "macro_f1", "support")
            },
            "variations": report["variation_breakdown"]["variations"],
            "worst_variation": report["variation_breakdown"]["worst_variation"],
            "accuracy_ci": report["bootstrap_ci"]["accuracy"],
            "macro_f1_ci": report["bootstrap_ci"]["macro_f1"],
        }
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    lines = ["# Independent Test Set Evaluation", ""]
    model_variation_metrics = {
        name: data["variations"] for name, data in summary.items()
    }
    lines.append(
        format_comparison_table(
            model_variation_metrics,
            variations=["standard", "conversational", "code_switched", "informal"],
        )
    )
    (args.output_dir / "comparison.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
