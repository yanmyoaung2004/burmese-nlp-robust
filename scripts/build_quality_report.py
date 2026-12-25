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
        "--human-review-log",
        type=Path,
        default=ROOT / "metadata" / "human_review_log.json",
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
    human_review = (
        json.loads(args.human_review_log.read_text(encoding="utf-8"))
        if args.human_review_log.exists()
        else None
    )
    batches = load_jsonl(args.generation_metadata) if args.generation_metadata.exists() else []

    total_requested = sum(int(b.get("requested_count", 0)) for b in batches)
    initial_flags = sum(int(b.get("initial_review_flags", 0)) for b in batches)
    repaired_batches = sum(1 for b in batches if int(b.get("repair_rounds", 0)) > 0)

    validation_section = validation.get("validation") or validation.get("new_validation", {})
    base_count = int(validation.get("base_count", 0))
    raw_count = validation.get("raw_count")
    if raw_count is None:
        raw_count = base_count + int(validation.get("new_raw_count", 0))
    accepted_count = validation_section.get("accepted_count")
    if accepted_count is not None and base_count:
        accepted_count = int(accepted_count) + base_count
    if accepted_count is None:
        accepted_count = validation.get("validated_count")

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
            "raw_count": raw_count,
            "accepted_count": accepted_count,
            "rejected_count": validation_section.get("rejected_count"),
            "warning_count": validation_section.get("warning_count"),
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
        "human_review": (
            {
                "timestamp": human_review.get("timestamp"),
                "reviewer": human_review.get("reviewer"),
                "decision": human_review.get("decision"),
                "record_count": human_review.get("record_count"),
                "status_counts": human_review.get("status_counts", {}),
                "final_status_counts": human_review.get("status_counts", {}),
                "by_intent": human_review.get("by_intent", {}),
                "by_variation": human_review.get("by_variation", {}),
                "per_field_rubric_ratings_recorded": human_review.get(
                    "per_field_rubric_ratings_recorded"
                ),
                "second_reviewer_or_inter_annotator_agreement": human_review.get(
                    "second_reviewer_or_inter_annotator_agreement"
                ),
                "limitation": human_review.get("limitation"),
            }
            if human_review
            else None
        ),
        "limitations": [
            "Machine review was assistive only; final human_verified status comes from the human-review log.",
            "The machine reviewer used separate subagent sessions of the same model family, not an independently trained reviewer model.",
            "Human verification was performed by a single reviewer; no independent second reviewer or Cohen's kappa is available.",
            "An independently human-written test set remains required before real-world generalization (RQ4) claims.",
        ],
    }

    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        "# Quality Report — Dataset",
        "",
        "Generated from actual pipeline artifacts. All counts below are",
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
        f"- Status counts after machine review (before full human verification): {json.dumps(report['review']['status_counts'], ensure_ascii=False)}",
        "",
        "> **Limitation:** Machine review is assistive only. The machine reviewer used",
        "> separate subagent sessions of the same model family, not an independently",
        "> trained reviewer model.",
        "",
        "## Human Verification",
    ]
    human = report.get("human_review")
    if human:
        lines += [
            f"- Reviewer: {human['reviewer']}",
            f"- Timestamp: {human['timestamp']}",
            f"- Decision: {human['decision']}",
            f"- Records updated: {human['record_count']}",
            f"- Final status counts: {json.dumps(human['status_counts'], ensure_ascii=False)}",
            f"- Per-field rubric ratings recorded: {human['per_field_rubric_ratings_recorded']}",
            f"- Second reviewer / inter-annotator agreement: {human['second_reviewer_or_inter_annotator_agreement']}",
            "",
            f"> **Limitation:** {human['limitation']} An independently human-written",
            "> test set is still required for RQ4.",
            "",
        ]
    else:
        lines += [
            "- No human-review log found; records remain at machine review status.",
            "",
        ]
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {args.json_output} and {args.markdown_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
