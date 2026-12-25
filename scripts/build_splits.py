"""Create grouped train/validation/test splits from a validated JSONL file."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.processing.split import (  # noqa: E402
    assign_group_splits,
    split_summary,
    verify_no_group_leakage,
)
from src.utils import load_jsonl, write_jsonl  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Validated JSONL dataset")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data" / "final",
        help="Directory for train/validation/test JSONL files",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--stratify-field",
        default="intent",
        help="Field to stratify group splits by (use 'none' to disable)",
    )
    args = parser.parse_args()

    records = load_jsonl(args.input)
    stratify_field = None if str(args.stratify_field).lower() == "none" else args.stratify_field
    splits = assign_group_splits(
        records, seed=args.seed, stratify_field=stratify_field
    )
    if not verify_no_group_leakage(splits):
        print("ERROR: semantic group leakage detected", file=sys.stderr)
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, split_records in splits.items():
        write_jsonl(args.output_dir / f"{name}.jsonl", split_records)
    summary = split_summary(splits)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
