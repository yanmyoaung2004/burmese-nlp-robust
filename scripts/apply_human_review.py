"""Record a human review decision and update dataset review statuses.

Only use this when a human reviewer has actually checked the records. It writes an
explicit human-review log; it does not fabricate per-field rubric ratings or
inter-annotator agreement.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl, write_jsonl  # noqa: E402
from src.validation.schema import DatasetExample  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data" / "validated" / "poc_reviewed.jsonl",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "validated" / "poc_human_verified.jsonl",
    )
    parser.add_argument(
        "--log",
        type=Path,
        default=ROOT / "metadata" / "human_review_log.json",
    )
    parser.add_argument("--reviewer", default="project owner (user)")
    parser.add_argument(
        "--decision",
        choices=["accept", "reject"],
        default="accept",
    )
    parser.add_argument(
        "--ids",
        nargs="*",
        default=None,
        help="Optional record IDs to update; default updates all records.",
    )
    parser.add_argument(
        "--note",
        default="Reviewer checked the records and confirmed the decision.",
    )
    args = parser.parse_args()

    records = [DatasetExample.model_validate(item) for item in load_jsonl(args.input)]
    selected_ids = set(args.ids) if args.ids else {record.id for record in records}
    new_status = "human_verified" if args.decision == "accept" else "rejected"

    updated_payloads: list[dict] = []
    updated_ids: list[str] = []
    for record in records:
        if record.id in selected_ids:
            updated = record.model_copy(update={"review_status": new_status})
            updated_ids.append(record.id)
        else:
            updated = record
        updated_payloads.append(updated.model_dump())

    write_jsonl(args.output, updated_payloads)
    log = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "reviewer": args.reviewer,
        "decision": args.decision,
        "review_status_applied": new_status,
        "input": str(args.input),
        "output": str(args.output),
        "record_count": len(updated_ids),
        "record_ids": sorted(updated_ids),
        "note": args.note,
        "per_field_rubric_ratings_recorded": False,
        "second_reviewer_or_inter_annotator_agreement": False,
        "limitation": (
            "Human verification was performed by a single reviewer; no independent "
            "second reviewer or Cohen's kappa is available."
        ),
        "status_counts": dict(
            sorted(Counter(item["review_status"] for item in updated_payloads).items())
        ),
        "by_intent": dict(
            sorted(
                Counter(
                    item["intent"]
                    for item in updated_payloads
                    if item["review_status"] == new_status
                ).items()
            )
        ),
        "by_variation": dict(
            sorted(
                Counter(
                    item["variation"]
                    for item in updated_payloads
                    if item["review_status"] == new_status
                ).items()
            )
        ),
    }
    args.log.parent.mkdir(parents=True, exist_ok=True)
    args.log.write_text(
        json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "updated_count": len(updated_ids),
                "status": new_status,
                "output": str(args.output),
                "log": str(args.log),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
