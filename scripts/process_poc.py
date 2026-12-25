"""Merge PoC part files, validate, deduplicate, and report group integrity."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.processing.deduplicate import deduplicate_records  # noqa: E402
from src.processing.normalize import normalize_text  # noqa: E402
from src.utils import load_jsonl, write_jsonl  # noqa: E402
from src.validation.structural import validate_batch  # noqa: E402

EXPECTED_VARIATIONS = {"standard", "conversational", "code_switched", "informal"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--parts-dir",
        type=Path,
        default=ROOT / "data" / "raw" / "poc_parts",
    )
    parser.add_argument(
        "--raw-output",
        type=Path,
        default=ROOT / "data" / "raw" / "poc_candidates.jsonl",
    )
    parser.add_argument(
        "--validated-output",
        type=Path,
        default=ROOT / "data" / "validated" / "poc_validated.jsonl",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "data" / "validated" / "validation_report.json",
    )
    args = parser.parse_args()

    part_files = sorted(args.parts_dir.glob("*.jsonl"))
    if not part_files:
        print(f"No JSONL part files found in {args.parts_dir}", file=sys.stderr)
        return 1

    raw_records: list[dict] = []
    per_part: dict[str, int] = {}
    for part in part_files:
        items = load_jsonl(part)
        per_part[part.name] = len(items)
        raw_records.extend(items)

    write_jsonl(args.raw_output, raw_records)

    validation_report = validate_batch(raw_records)
    accepted_dicts = []
    for record in validation_report.accepted:
        payload = record.model_dump()
        payload["normalized_text"] = normalize_text(record.text)
        accepted_dicts.append(payload)

    dedupe_report = deduplicate_records(accepted_dicts, run_normalized=True)
    deduped = dedupe_report.kept

    groups: dict[str, list[dict]] = defaultdict(list)
    for record in deduped:
        groups[str(record["semantic_group_id"])].append(record)
    incomplete_groups = {
        group: sorted(str(item["variation"]) for item in items)
        for group, items in groups.items()
        if {str(item["variation"]) for item in items} != EXPECTED_VARIATIONS
        or len(items) != 4
    }

    write_jsonl(args.validated_output, deduped)
    report = {
        "part_files": per_part,
        "raw_count": len(raw_records),
        "validation": validation_report.to_dict(),
        "deduplication": dedupe_report.to_dict(),
        "validated_count": len(deduped),
        "semantic_group_count": len(groups),
        "incomplete_groups": incomplete_groups,
        "distribution": {
            "by_intent": dict(sorted(Counter(r["intent"] for r in deduped).items())),
            "by_variation": dict(sorted(Counter(r["variation"] for r in deduped).items())),
            "by_domain": dict(sorted(Counter(r["domain"] for r in deduped).items())),
        },
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "raw_count": report["raw_count"],
                "validation_accepted": validation_report.accepted_count,
                "validation_rejected": validation_report.rejected_count,
                "dedupe_kept": len(deduped),
                "dedupe_dropped": len(dedupe_report.dropped),
                "semantic_group_count": len(groups),
                "incomplete_group_count": len(incomplete_groups),
                "validated_output": str(args.validated_output),
                "report": str(args.report),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if validation_report.rejected_count == 0 and not incomplete_groups else 1


if __name__ == "__main__":
    raise SystemExit(main())
