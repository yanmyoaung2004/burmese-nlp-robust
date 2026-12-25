"""Generate quality-control reports from actual validation/review artifacts."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--validation-report",
        type=Path,
        default=ROOT / "data" / "validated" / "validation_report.json",
    )
    parser.add_argument(
        "--review-report",
        type=Path,
        default=ROOT / "data" / "validated" / "review_report.json",
    )
    parser.add_argument(
        "--generation-metadata",
        type=Path,
        default=ROOT / "data" / "raw" / "generation_metadata.jsonl",
    )
    parser.add_argument(
        "--json-output",
        type=Path,
        default=ROOT / "data" / "validated" / "quality_report.json",
    )
    parser.add_argument(
        "--markdown-output",
        type=Path,
        default=ROOT / "research" / "quality_report.md",
    )
    args = parser.parse_args()

    validation = json.loads(args.validation_report.read_text(encoding="utf-8"))
    review = json.loads(args.review_report.read_text(encoding="utf-8"))
    batches = load_jsonl(args.generation_metadata) if args.generation_metadata.exists() else []

    total_requested = sum(int(b.get("requested_count", 0)) for b in batches)
    initial_flags = sum(int(b.get("initial_review_flags", 0)) for b in batches)
    repaired_batches = sum(1 for b in batches if int(b.get("repair_rounds", 0)) > 0)

    report = {
        "source_artifacts": {
            "validation_report": str(args.validation_report),
            "review_report": str(args.review_report),
            "generation_metadata": str(args.generation_metadata),
        },
        "generation": {
            "batch_count": len(batches),
            "requested_count": total_requested,
            "initial_review_flags": initial_flags,
            "batches_with_repairs": repaired_batches,
        },
        "validation": {
            "raw_count": validation.get("raw_count"),
            "accepted_count": validation.get("validation", {}).get("accepted_count"),
            "rejected_count": validation.get("validation", {}).get("rejected_count"),
            "warning_count": validation.get("validation", {}).get("warning_count"),
            "dedupe_kept": validation.get("deduplication", {}).get("kept_count"),
            "dedupe_dropped": validation.get("deduplication", {}).get("dropped_count"),
            "semantic_group_count": validation.get("semantic_group_count"),
            "incomplete_group_count": len(validation.get("incomplete_groups", {})),
            "distribution": validation.get("distribution", {}),
        },
        "review": {
            "reviewer_model": review.get("reviewer_model"),
            "note": review.get("note"),
            "input_count": review.get("input_count"),
            "review_count": review.get("review_count"),
            "missing_review_count": review.get("missing_review_count"),
            "machine_accepted_count": review.get("machine_accepted_count"),
            "machine_rejected_count": review.get("machine_rejected_count"),
            "status_counts": review.get("status_counts", {}),
            "accepted_by_variation": review.get("accepted_by_variation", {}),
            "accepted_by_intent": review.get("accepted_by_intent", {}),
        },
        "limitations": [
            "All records are machine_reviewed only; none are human_verified.",
            "The reviewer used separate subagent sessions of the same model family, not an independently trained reviewer model.",
            "Human verification and an independently human-written test set remain required before real-world robustness claims.",
        ],
    }

    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        "# Quality Report — PoC Candidate Dataset",
        "",
        "Generated from actual pipeline artifacts on 2026-12-25. All counts below are",
        "computed from validation/review outputs; no statistics are estimated.",
        "",
        "## Generation",
        f"- Batches: {report['generation']['batch_count']}",
        f"- Requested candidates: {report['generation']['requested_count']}",
        f"- Initial independent-review flags: {report['generation']['initial_review_flags']}",
        f"- Batches requiring repair: {report['generation']['batches_with_repairs']}",
        "",
        "## Validation",
        f"- Raw candidates: {report['validation']['raw_count']}",
        f"- Schema + Unicode accepted: {report['validation']['accepted_count']}",
        f"- Rejected: {report['validation']['rejected_count']}",
        f"- Warnings: {report['validation']['warning_count']}",
        f"- Duplicates removed (exact + normalized): {report['validation']['dedupe_dropped']}",
        f"- Semantic groups: {report['validation']['semantic_group_count']}",
        f"- Incomplete groups: {report['validation']['incomplete_group_count']}",
        "",
        "### Distribution (validated records)",
    ]
    distribution = report["validation"]["distribution"]
    for key in ("by_intent", "by_variation", "by_domain"):
        lines.append(f"- **{key}:** {json.dumps(distribution.get(key, {}), ensure_ascii=False)}")
    lines += [
        "",
        "## Independent Machine Review",
        f"- Reviewer: {report['review']['reviewer_model']}",
        f"- Reviewed: {report['review']['review_count']} / {report['review']['input_count']}",
        f"- Machine accepted: {report['review']['machine_accepted_count']}",
        f"- Machine rejected: {report['review']['machine_rejected_count']}",
        f"- Status counts: {json.dumps(report['review']['status_counts'], ensure_ascii=False)}",
        "",
        "> **Limitation:** Machine review is assistive only. All records are",
        "> `machine_reviewed`, not `human_verified`. The reviewer used separate subagent",
        "> sessions of the same model family, not an independently trained reviewer model.",
        "",
    ]
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {args.json_output} and {args.markdown_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
