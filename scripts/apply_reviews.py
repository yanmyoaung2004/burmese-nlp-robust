"""Apply independent machine-review JSONL results to validated dataset records.

Review JSONL lines must contain:
{"id": "...", "naturalness": "natural|unnatural", "intent_correct": "correct|incorrect|ambiguous",
 "variation_correct": "correct|incorrect", "is_ambiguous": true|false,
 "confidence": 0.0-1.0, "notes": "..."}

Only sets review_status to machine_reviewed or rejected; never human_verified.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl, write_jsonl  # noqa: E402
from src.validation.schema import DatasetExample  # noqa: E402
from src.validation.semantic import SemanticReview  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("validated", type=Path, help="Validated JSONL dataset")
    parser.add_argument(
        "reviews",
        type=Path,
        nargs="+",
        help="One or more review JSONL files",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "validated" / "poc_reviewed.jsonl",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "data" / "validated" / "review_report.json",
    )
    parser.add_argument("--reviewer-model", default="unspecified-reviewer")
    parser.add_argument("--min-confidence", type=float, default=0.5)
    parser.add_argument(
        "--preserve-human-verified",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Keep existing human_verified records unchanged (default: true)",
    )
    args = parser.parse_args()

    records = [DatasetExample.model_validate(item) for item in load_jsonl(args.validated)]

    reviews: dict[str, SemanticReview] = {}
    review_errors: list[dict] = []
    for path in args.reviews:
        for index, item in enumerate(load_jsonl(path)):
            record_id = str(item.get("id", ""))
            payload = {key: value for key, value in item.items() if key != "id"}
            try:
                reviews[record_id] = SemanticReview.model_validate(payload)
            except ValidationError as exc:
                review_errors.append(
                    {"file": str(path), "index": index, "id": record_id, "error": str(exc)}
                )

    updated_records: list[dict] = []
    missing_review: list[str] = []
    accepted = 0
    rejected = 0
    for record in records:
        if args.preserve_human_verified and record.review_status == "human_verified":
            updated_records.append(record.model_dump())
            continue
        review = reviews.get(record.id)
        if review is None:
            missing_review.append(record.id)
            updated = record
        else:
            accepted_review = (
                review.naturalness == "natural"
                and review.intent_correct == "correct"
                and review.variation_correct == "correct"
                and not review.is_ambiguous
                and review.confidence >= args.min_confidence
            )
            status = "machine_reviewed" if accepted_review else "rejected"
            if accepted_review:
                accepted += 1
            else:
                rejected += 1
            updated = record.model_copy(update={"review_status": status})
        updated_records.append(updated.model_dump())

    write_jsonl(args.output, updated_records)
    report = {
        "reviewer_model": args.reviewer_model,
        "note": "Machine review is assistive only; records are NOT human_verified.",
        "input_count": len(records),
        "review_count": len(reviews),
        "review_errors": review_errors,
        "missing_review_count": len(missing_review),
        "missing_review_ids": missing_review,
        "machine_accepted_count": accepted,
        "machine_rejected_count": rejected,
        "status_counts": dict(
            sorted(Counter(item["review_status"] for item in updated_records).items())
        ),
        "accepted_by_variation": dict(
            sorted(
                Counter(
                    item["variation"]
                    for item in updated_records
                    if item["review_status"] == "machine_reviewed"
                ).items()
            )
        ),
        "accepted_by_intent": dict(
            sorted(
                Counter(
                    item["intent"]
                    for item in updated_records
                    if item["review_status"] == "machine_reviewed"
                ).items()
            )
        ),
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not review_errors and not missing_review else 1


if __name__ == "__main__":
    raise SystemExit(main())
