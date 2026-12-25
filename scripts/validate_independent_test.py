"""Validate an independently human-written evaluation set (CSV or JSONL)."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.processing.deduplicate import deduplicate_normalized  # noqa: E402
from src.processing.normalize import normalize_text  # noqa: E402
from src.utils import load_jsonl, write_jsonl  # noqa: E402
from src.validation.structural import validate_batch  # noqa: E402


def _load_input(path: Path) -> list[dict]:
    if path.suffix.lower() == ".jsonl":
        return load_jsonl(path)
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        records = []
        for row in rows:
            if not any(str(value or "").strip() for value in row.values()):
                continue
            payload = {
                key: (value if str(value or "").strip() else None)
                for key, value in row.items()
                if key in {
                    "id",
                    "text",
                    "intent",
                    "variation",
                    "domain",
                    "source",
                    "generator_model",
                    "semantic_group_id",
                    "generation_version",
                    "review_status",
                }
            }
            payload["source"] = payload.get("source") or "human"
            payload["generation_version"] = payload.get("generation_version") or "human-v1"
            payload["review_status"] = payload.get("review_status") or "pending"
            records.append(payload)
        return records
    raise ValueError("input must be .csv or .jsonl")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "independent_eval" / "independent_test_validated.jsonl",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "data" / "independent_eval" / "validation_report.json",
    )
    parser.add_argument(
        "--synthetic-reference",
        type=Path,
        default=ROOT / "data" / "validated" / "full_human_verified.jsonl",
    )
    args = parser.parse_args()

    raw_records = _load_input(args.input)
    report = validate_batch(raw_records)
    accepted = []
    for record in report.accepted:
        payload = record.model_dump()
        payload["normalized_text"] = normalize_text(record.text)
        accepted.append(payload)

    overlaps: list[dict] = []
    if args.synthetic_reference.exists():
        synthetic = load_jsonl(args.synthetic_reference)
        synthetic_keys = {
            normalize_text(item["text"]).casefold(): item.get("id")
            for item in synthetic
            if isinstance(item.get("text"), str)
        }
        kept = []
        for item in accepted:
            key = item["normalized_text"].casefold()
            if key in synthetic_keys:
                overlaps.append(
                    {
                        "id": item["id"],
                        "overlaps_synthetic_id": synthetic_keys[key],
                        "reason": "normalized_text_matches_synthetic_dataset",
                    }
                )
                continue
            kept.append(item)
        accepted = kept

    write_jsonl(args.output, accepted)
    summary = {
        "input_count": len(raw_records),
        "validation": report.to_dict(),
        "overlap_count_with_synthetic": len(overlaps),
        "overlaps": overlaps,
        "accepted_count": len(accepted),
        "distribution": {
            "by_intent": dict(sorted(Counter(r["intent"] for r in accepted).items())),
            "by_variation": dict(sorted(Counter(r["variation"] for r in accepted).items())),
            "by_domain": dict(sorted(Counter(r["domain"] for r in accepted).items())),
        },
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if report.rejected_count == 0 and not overlaps else 1


if __name__ == "__main__":
    raise SystemExit(main())
