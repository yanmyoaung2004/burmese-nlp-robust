from __future__ import annotations

import pytest

from src.processing.split import (
    assign_group_splits,
    split_summary,
    verify_no_group_leakage,
)
from tests.conftest import BURMESE_SAMPLE, make_record

VARIATIONS = ("standard", "conversational", "code_switched", "informal")


def _records(n_groups: int = 20):
    records = []
    for group in range(n_groups):
        for variation in VARIATIONS:
            records.append(
                make_record(
                    id=f"mmir-{group:03d}-{variation}",
                    text=f"{BURMESE_SAMPLE} {group} {variation}",
                    semantic_group_id=f"scenario-{group:03d}",
                    variation=variation,
                )
            )
    return records


def test_group_split_has_no_leakage_and_keeps_variants_together():
    records = _records(20)
    splits = assign_group_splits(records, seed=42)
    assert set(splits) == {"train", "validation", "test"}
    assert verify_no_group_leakage(splits)
    assert all(len(splits[name]) > 0 for name in splits)

    group_to_split = {}
    for name, split_records in splits.items():
        for record in split_records:
            group = record["semantic_group_id"]
            assert group_to_split.setdefault(group, name) == name
    assert sum(len(split_records) for split_records in splits.values()) == len(records)

    summary = split_summary(splits)
    assert summary["train"]["count"] == 56  # 14 groups * 4 variants
    assert summary["validation"]["count"] == 12  # 3 groups * 4
    assert summary["test"]["count"] == 12  # 3 groups * 4


def test_split_is_deterministic_with_seed():
    records = _records(20)
    first = assign_group_splits(records, seed=7)
    second = assign_group_splits(records, seed=7)
    for name in first:
        assert [r["id"] for r in first[name]] == [r["id"] for r in second[name]]


def test_split_requires_at_least_three_groups():
    records = _records(2)
    with pytest.raises(ValueError, match="at least 3"):
        assign_group_splits(records)


def test_split_rejects_missing_group():
    records = _records(3)
    records[0]["semantic_group_id"] = ""
    with pytest.raises(ValueError, match="semantic_group_id"):
        assign_group_splits(records)


def test_stratified_group_split_covers_each_intent():
    records = _records(8)
    for index, record in enumerate(records):
        group_number = int(record["semantic_group_id"].split("-")[1])
        record["intent"] = (
            "explanation_request" if group_number < 4 else "complaint"
        )
    splits = assign_group_splits(records, seed=42, stratify_field="intent")
    assert verify_no_group_leakage(splits)
    for name in ("train", "validation", "test"):
        intents = {record["intent"] for record in splits[name]}
        assert intents == {"explanation_request", "complaint"}
        assert len(splits[name]) % 4 == 0
