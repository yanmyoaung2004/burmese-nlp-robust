"""Run an automated technical audit of dataset invariants and public release files."""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.processing.normalize import is_unicode_valid, normalize_text  # noqa: E402
from src.utils import load_jsonl  # noqa: E402
from src.validation.schema import DOMAINS, INTENTS, VARIATIONS, DatasetExample  # noqa: E402


def main() -> int:
    import pandas as pd

    checks: list[tuple[str, bool, str]] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        checks.append((name, bool(condition), detail))

    full = load_jsonl(ROOT / "data" / "validated" / "full_human_verified.jsonl")
    check("full dataset has 2,400 records", len(full) == 2400, str(len(full)))

    schema_errors = 0
    unicode_errors = 0
    normalized_keys = []
    for item in full:
        try:
            DatasetExample.model_validate(item)
        except Exception:
            schema_errors += 1
        if not is_unicode_valid(item["text"]):
            unicode_errors += 1
        normalized_keys.append(normalize_text(item["text"]).casefold())
    check("all records pass Pydantic schema", schema_errors == 0, f"errors={schema_errors}")
    check("all records pass Unicode validation", unicode_errors == 0, f"errors={unicode_errors}")
    check(
        "no exact or normalized duplicate texts",
        len(set(normalized_keys)) == len(full),
        f"unique={len(set(normalized_keys))}/{len(full)}",
    )
    check("all records human_verified", all(r["review_status"] == "human_verified" for r in full))
    check("all records synthetic source", all(r["source"] == "synthetic" for r in full))

    groups: dict[str, list[dict]] = defaultdict(list)
    for r in full:
        groups[r["semantic_group_id"]].append(r)
    check("600 semantic groups", len(groups) == 600, str(len(groups)))
    check(
        "every group has all 4 variations exactly once",
        all(sorted(x["variation"] for x in items) == sorted(VARIATIONS) for items in groups.values()),
    )
    check(
        "every group has a single intent and domain",
        all(len({x["intent"] for x in items}) == 1 and len({x["domain"] for x in items}) == 1 for items in groups.values()),
    )
    check("intent distribution balanced", set(Counter(r["intent"] for r in full).values()) == {300})
    check("variation distribution balanced", set(Counter(r["variation"] for r in full).values()) == {600})
    check("domain distribution balanced", set(Counter(r["domain"] for r in full).values()) == {400})

    splits = {
        name: load_jsonl(ROOT / "data" / "final" / f"{name}.jsonl")
        for name in ("train", "validation", "test")
    }
    split_group_sets = {
        name: {r["semantic_group_id"] for r in rows} for name, rows in splits.items()
    }
    check(
        "split counts 1696/352/352",
        [len(splits[n]) for n in ("train", "validation", "test")] == [1696, 352, 352],
    )
    check(
        "no semantic_group_id leakage across splits",
        not (split_group_sets["train"] & split_group_sets["validation"])
        and not (split_group_sets["train"] & split_group_sets["test"])
        and not (split_group_sets["validation"] & split_group_sets["test"]),
    )
    check("split union equals full dataset", sum(len(v) for v in splits.values()) == len(full))
    for name, rows in splits.items():
        check(
            f"{name} split contains all 8 intents and 4 variations",
            {r["intent"] for r in rows} == set(INTENTS)
            and {r["variation"] for r in rows} == set(VARIATIONS),
        )

    local_parquet_cols = [
        "id", "text", "intent", "variation", "domain", "source",
        "generator_model", "semantic_group_id", "generation_version",
        "review_status", "normalized_text",
    ]
    public_cols = ["id", "text", "intent", "variation", "domain", "semantic_group_id"]
    for split in ("train", "validation", "test"):
        local_df = pd.read_parquet(ROOT / "data" / "release" / f"{split}.parquet")
        public_df = pd.read_parquet(ROOT / "data" / "release_public" / f"{split}.parquet")
        check(f"local parquet {split} columns", list(local_df.columns) == local_parquet_cols)
        check(f"public parquet {split} columns", list(public_df.columns) == public_cols)
        check(
            f"public parquet {split} matches split rows",
            len(public_df) == len(splits[split])
            and list(public_df["id"]) == [r["id"] for r in splits[split]],
        )

    independent = load_jsonl(
        ROOT / "data" / "independent_eval" / "independent_test_human_verified.jsonl"
    )
    check("independent test has 400 records", len(independent) == 400, str(len(independent)))
    check("independent test all human_verified", all(r["review_status"] == "human_verified" for r in independent))
    check(
        "independent test has zero normalized overlap with synthetic dataset",
        not ({normalize_text(r["text"]).casefold() for r in independent} & set(normalized_keys)),
    )
    check(
        "independent test intents/variations all present",
        {r["intent"] for r in independent} == set(INTENTS)
        and {r["variation"] for r in independent} == set(VARIATIONS),
    )

    passed = sum(1 for _, ok, _ in checks if ok)
    lines = [
        "# Technical Audit",
        "",
        f"**Automated checks passed:** {passed}/{len(checks)}",
        "",
        "| Check | Result | Detail |",
        "|---|---|---|",
    ]
    for name, ok, detail in checks:
        lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | {detail} |")
    out = ROOT / "research" / "technical_audit.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Audit: {passed}/{len(checks)} checks passed -> {out}")
    for name, ok, detail in checks:
        if not ok:
            print(f"FAILED: {name} {detail}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
