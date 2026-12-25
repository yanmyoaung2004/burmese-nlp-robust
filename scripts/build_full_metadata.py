"""Build full-dataset generation metadata from actual cell/review artifacts."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl  # noqa: E402


def is_flagged(review: dict) -> bool:
    return (
        review.get("naturalness") != "natural"
        or review.get("intent_correct") != "correct"
        or review.get("variation_correct") != "correct"
        or bool(review.get("is_ambiguous"))
    )


def main() -> int:
    plan = json.loads(
        (ROOT / "data" / "raw" / "full_generation_plan.json").read_text(
            encoding="utf-8"
        )
    )
    reviews_dir = ROOT / "data" / "raw" / "full_reviews"
    parts_dir = ROOT / "data" / "raw" / "full_parts"

    repair_files = sorted(reviews_dir.glob("review_repairs_*.jsonl"))
    repair_events: dict[int, set[str]] = {}
    repaired_ids_by_cell: dict[int, set[str]] = {}
    for repair_file in repair_files:
        for review in load_jsonl(repair_file):
            record_id = str(review.get("id", ""))
            try:
                numeric = int(record_id.split("-")[-1])
            except ValueError:
                continue
            for cell_index, cell in enumerate(plan, start=1):
                if cell["record_start"] <= numeric <= cell["record_end"]:
                    repair_events.setdefault(cell_index, set()).add(repair_file.name)
                    repaired_ids_by_cell.setdefault(cell_index, set()).add(record_id)
                    break

    timestamp = datetime.now(timezone.utc).isoformat()
    full_entries = []
    for cell_index, cell in enumerate(plan, start=1):
        cell_name = f"cell_{cell_index:02d}"
        part_path = parts_dir / f"{cell_name}.jsonl"
        records = load_jsonl(part_path)
        review_path = reviews_dir / f"review_{cell_name}.jsonl"
        reviews = load_jsonl(review_path)
        initial_flags = sum(1 for review in reviews if is_flagged(review))
        repair_rounds = len(repair_events.get(cell_index, set()))
        full_entries.append(
            {
                "batch_id": f"full-{cell_name}",
                "stage": "generate_base+variants",
                "timestamp": timestamp,
                "provider": "opencode-subagent",
                "model": "opencode-go/deepseek-v4.1-flash",
                "prompt_version": "full-subagent-generation-v1",
                "settings": {
                    "temperature": None,
                    "top_p": None,
                    "max_tokens": None,
                    "note": "opencode subagent session defaults",
                },
                "intent": cell["intent"],
                "domain": cell["domain"],
                "scenarios": cell["scenarios"],
                "requested_count": cell["scenarios"] * 4,
                "accepted_count": len(records),
                "rejected_count": 0,
                "initial_review_flags": initial_flags,
                "repair_rounds": repair_rounds,
                "repaired_record_count": len(repaired_ids_by_cell.get(cell_index, set())),
                "file": f"data/raw/full_parts/{cell_name}.jsonl",
            }
        )

    full_metadata_path = ROOT / "data" / "raw" / "full_generation_metadata.jsonl"
    full_metadata_path.write_text(
        "\n".join(json.dumps(entry, ensure_ascii=False) for entry in full_entries) + "\n",
        encoding="utf-8",
    )

    poc_metadata_path = ROOT / "data" / "raw" / "generation_metadata.jsonl"
    poc_entries = load_jsonl(poc_metadata_path) if poc_metadata_path.exists() else []
    combined = poc_entries + full_entries
    metadata_dir = ROOT / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    (metadata_dir / "generation_metadata.jsonl").write_text(
        "\n".join(json.dumps(entry, ensure_ascii=False) for entry in combined) + "\n",
        encoding="utf-8",
    )
    total_initial_flags = sum(entry["initial_review_flags"] for entry in full_entries)
    total_repair_rounds = sum(entry["repair_rounds"] for entry in full_entries)
    print(
        json.dumps(
            {
                "full_batches": len(full_entries),
                "combined_metadata_records": len(combined),
                "total_initial_review_flags": total_initial_flags,
                "total_repair_rounds": total_repair_rounds,
                "full_metadata": str(full_metadata_path),
                "combined_metadata": str(metadata_dir / "generation_metadata.jsonl"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
