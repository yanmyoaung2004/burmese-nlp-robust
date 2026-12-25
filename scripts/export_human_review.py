"""Export a human-review CSV sheet from a JSONL dataset."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl  # noqa: E402

COLUMNS = [
    "id",
    "text",
    "intent",
    "variation",
    "domain",
    "semantic_group_id",
    "review_status",
    "naturalness",
    "intent_correctness",
    "variation_correctness",
    "meaning_preservation",
    "final_decision",
    "reviewer_notes",
    "reviewer_id",
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSONL dataset")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "research" / "human_review_sheet.csv",
    )
    args = parser.parse_args()

    records = load_jsonl(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for record in records:
            writer.writerow(
                {
                    "id": record.get("id", ""),
                    "text": record.get("text", ""),
                    "intent": record.get("intent", ""),
                    "variation": record.get("variation", ""),
                    "domain": record.get("domain", ""),
                    "semantic_group_id": record.get("semantic_group_id", ""),
                    "review_status": record.get("review_status", ""),
                    "naturalness": "",
                    "intent_correctness": "",
                    "variation_correctness": "",
                    "meaning_preservation": "",
                    "final_decision": "",
                    "reviewer_notes": "",
                    "reviewer_id": "",
                }
            )
    print(f"Wrote {len(records)} rows to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
