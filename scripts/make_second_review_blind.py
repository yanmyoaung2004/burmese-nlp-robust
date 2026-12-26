"""Create a stratified 200-example blind second-reviewer sheet from the independent test set."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl  # noqa: E402
from src.validation.schema import INTENTS, VARIATIONS  # noqa: E402


def main() -> int:
    source = ROOT / "data" / "independent_eval" / "independent_test_human_verified.jsonl"
    output = ROOT / "research" / "second_review_blind_200.csv"
    records = load_jsonl(source)
    buckets: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for record in records:
        buckets[(record["intent"], record["variation"])].append(record)
    for key in buckets:
        buckets[key].sort(key=lambda r: r["id"])

    selected = []
    for intent_index, intent in enumerate(INTENTS):
        extra_variation = VARIATIONS[intent_index % len(VARIATIONS)]
        for variation in VARIATIONS:
            take = 7 if variation == extra_variation else 6
            pool = buckets[(intent, variation)]
            if len(pool) < take:
                raise ValueError(f"not enough records for {(intent, variation)}: need {take}, have {len(pool)}")
            selected.extend(pool[:take])
    selected.sort(key=lambda r: r["id"])
    if len(selected) != 200:
        raise ValueError(f"expected 200 selected, got {len(selected)}")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["id", "text", "reviewer_intent", "reviewer_variation", "reviewer_notes"],
        )
        writer.writeheader()
        for record in selected:
            writer.writerow(
                {
                    "id": record["id"],
                    "text": record["text"],
                    "reviewer_intent": "",
                    "reviewer_variation": "",
                    "reviewer_notes": "",
                }
            )
    print(f"Wrote {len(selected)} blind rows to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
