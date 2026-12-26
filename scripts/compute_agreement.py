"""Compute Cohen's kappa agreement for a second-reviewer annotation CSV."""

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

from sklearn.metrics import cohen_kappa_score  # noqa: E402

from src.utils import load_jsonl  # noqa: E402
from src.validation.schema import INTENTS, VARIATIONS  # noqa: E402


def agreement_section(original: list[str], second: list[str], labels: list[str]) -> dict:
    n = len(original)
    agree = sum(a == b for a, b in zip(original, second))
    return {
        "n": n,
        "percent_agreement": agree / n if n else 0.0,
        "cohen_kappa": float(cohen_kappa_score(original, second, labels=labels)) if n else 0.0,
        "confusion_pairs": [
            {"original": a, "second": b, "count": c}
            for (a, b), c in sorted(Counter(zip(original, second)).items())
            if a != b
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("second_csv", type=Path)
    parser.add_argument(
        "--reference",
        type=Path,
        default=ROOT / "data" / "independent_eval" / "independent_test_human_verified.jsonl",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "data" / "independent_eval" / "second_reviewer_agreement.json",
    )
    parser.add_argument(
        "--adjudication",
        type=Path,
        default=ROOT / "research" / "second_review_adjudication.csv",
    )
    parser.add_argument(
        "--compare-second",
        type=Path,
        default=None,
        help="Optional second completed reviewer CSV to compute pairwise agreement",
    )
    args = parser.parse_args()

    with args.second_csv.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    reference = {r["id"]: r for r in load_jsonl(args.reference)}

    missing = [
        r.get("id")
        for r in rows
        if not str(r.get("reviewer_intent", "")).strip()
        or not str(r.get("reviewer_variation", "")).strip()
    ]
    if missing:
        print(
            f"Incomplete second review: {len(missing)} rows missing reviewer_intent or "
            f"reviewer_variation (first IDs: {missing[:5]})",
            file=sys.stderr,
        )
        return 1

    original_intent, second_intent = [], []
    original_variation, second_variation = [], []
    disagreements = []
    for row in rows:
        rec = reference.get(row["id"])
        if rec is None:
            print(f"Unknown id: {row['id']}", file=sys.stderr)
            return 1
        oi, si = rec["intent"], row["reviewer_intent"].strip()
        ov, sv = rec["variation"], row["reviewer_variation"].strip()
        if si not in INTENTS or sv not in VARIATIONS:
            print(f"Invalid label for {row['id']}: {si!r} / {sv!r}", file=sys.stderr)
            return 1
        original_intent.append(oi)
        second_intent.append(si)
        original_variation.append(ov)
        second_variation.append(sv)
        if oi != si or ov != sv:
            disagreements.append(
                {
                    "id": row["id"],
                    "text": rec["text"],
                    "original_intent": oi,
                    "reviewer_intent": si,
                    "original_variation": ov,
                    "reviewer_variation": sv,
                    "reviewer_notes": row.get("reviewer_notes", ""),
                    "adjudicated_intent": "",
                    "adjudicated_variation": "",
                    "adjudication_notes": "",
                }
            )

    report = {
        "reviewed_examples": len(rows),
        "intent": agreement_section(original_intent, second_intent, list(INTENTS)),
        "variation": agreement_section(original_variation, second_variation, list(VARIATIONS)),
        "disagreement_count": len(disagreements),
        "adjudication_note": (
            "Original labels are preserved; disagreements are listed in the adjudication CSV "
            "and must be resolved separately with documented notes."
        ),
    }

    if args.compare_second is not None:
        with args.compare_second.open(encoding="utf-8-sig", newline="") as handle:
            other_rows = {row["id"]: row for row in csv.DictReader(handle)}
        common_ids = [row["id"] for row in rows if row["id"] in other_rows]
        if len(common_ids) != len(rows):
            print("Second-reviewer files do not cover the same IDs", file=sys.stderr)
            return 1
        this_by_id = {row["id"]: row for row in rows}
        int_a = [this_by_id[i]["reviewer_intent"].strip() for i in common_ids]
        int_b = [other_rows[i]["reviewer_intent"].strip() for i in common_ids]
        var_a = [this_by_id[i]["reviewer_variation"].strip() for i in common_ids]
        var_b = [other_rows[i]["reviewer_variation"].strip() for i in common_ids]
        report["reviewer_vs_reviewer"] = {
            "compared_with": str(args.compare_second),
            "n": len(common_ids),
            "intent": agreement_section(int_a, int_b, list(INTENTS)),
            "variation": agreement_section(var_a, var_b, list(VARIATIONS)),
        }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    args.adjudication.parent.mkdir(parents=True, exist_ok=True)
    with args.adjudication.open("w", encoding="utf-8", newline="") as handle:
        fields = [
            "id", "text", "original_intent", "reviewer_intent",
            "original_variation", "reviewer_variation", "reviewer_notes",
            "adjudicated_intent", "adjudicated_variation", "adjudication_notes",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(disagreements)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
