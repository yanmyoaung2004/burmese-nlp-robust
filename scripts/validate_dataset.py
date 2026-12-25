"""Validate a JSONL/JSON dataset file (structural + Unicode checks)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl, write_jsonl  # noqa: E402
from src.validation.structural import validate_batch  # noqa: E402


def _load_input(path: Path) -> list[dict]:
    if path.suffix.lower() == ".jsonl":
        return load_jsonl(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("records"), list):
        return data["records"]
    raise ValueError("input must be JSONL, a JSON list, or a JSON object with 'records'")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSONL or JSON file to validate")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional JSONL path for accepted records",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="Optional JSON path for the full validation report",
    )
    parser.add_argument(
        "--allow-rejections",
        action="store_true",
        help="Exit 0 even when records are rejected",
    )
    args = parser.parse_args()

    records = _load_input(args.input)
    report = validate_batch(records)
    summary = report.to_dict()

    if args.output is not None:
        write_jsonl(
            args.output,
            [record.model_dump() for record in report.accepted],
        )
    if args.report is not None:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if report.rejected_count and not args.allow_rejections:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
