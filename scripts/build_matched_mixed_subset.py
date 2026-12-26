"""Build a matched-size balanced mixed-variation training subset (424 records).

E2 standard-only training uses 424 records from 424 semantic scenarios (one standard
variant per scenario). This script builds E5_balanced_mixed_424 with the same 424
training-example budget and 424 distinct scenarios, selecting one variation per scenario
balanced across the four variations (106 each) and across intents (53 each).
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl, write_jsonl  # noqa: E402
from src.validation.schema import INTENTS, VARIATIONS  # noqa: E402


def main() -> int:
    train_path = ROOT / "data" / "final" / "train.jsonl"
    out_path = ROOT / "data" / "final" / "train_mixed_424.jsonl"
    manifest_path = ROOT / "data" / "final" / "train_mixed_424_manifest.json"
    records = load_jsonl(train_path)

    groups: dict[str, dict[str, dict]] = defaultdict(dict)
    group_intent: dict[str, str] = {}
    for record in records:
        groups[record["semantic_group_id"]][record["variation"]] = record
        if record["semantic_group_id"] in group_intent:
            assert group_intent[record["semantic_group_id"]] == record["intent"]
        group_intent[record["semantic_group_id"]] = record["intent"]

    by_intent: dict[str, list[str]] = defaultdict(list)
    for group_id, intent in group_intent.items():
        by_intent[intent].append(group_id)
    for intent in by_intent:
        by_intent[intent].sort()

    selected: list[dict] = []
    assigned: dict[str, str] = {}
    for intent_index, intent in enumerate(INTENTS):
        for group_index, group_id in enumerate(by_intent[intent]):
            variation = VARIATIONS[(group_index + intent_index) % len(VARIATIONS)]
            if variation not in groups[group_id]:
                raise ValueError(f"group {group_id} has no {variation!r} variant")
            selected.append(groups[group_id][variation])
            assigned[group_id] = variation

    write_jsonl(out_path, selected)
    manifest = {
        "source": str(train_path),
        "output": str(out_path),
        "total_records": len(selected),
        "distinct_scenarios": len(assigned),
        "by_intent": dict(sorted(Counter(r["intent"] for r in selected).items())),
        "by_variation": dict(
            sorted(Counter(r["variation"] for r in selected).items())
        ),
        "by_domain": dict(sorted(Counter(r["domain"] for r in selected).items())),
        "construction": (
            "One record per semantic scenario; variation assigned round-robin within "
            "intent with intent-dependent offset to balance variations; same 424-example "
            "budget and 424-scenario diversity as E2 standard-only."
        ),
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
