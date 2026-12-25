from __future__ import annotations

import unicodedata

from src.processing.deduplicate import (
    deduplicate_exact,
    deduplicate_normalized,
    deduplicate_records,
    semantic_duplicate_pairs,
)
from tests.conftest import BURMESE_SAMPLE, BURMESE_SAMPLE_2, make_record


def test_exact_deduplication_keeps_first_and_reports_conflict():
    records = [
        make_record(id="a"),
        make_record(id="b", intent="information_request"),
        make_record(id="c", text=BURMESE_SAMPLE_2),
    ]
    kept, dropped = deduplicate_exact(records)
    assert [r["id"] for r in kept] == ["a", "c"]
    assert len(dropped) == 1
    assert dropped[0]["id"] == "b"
    assert dropped[0]["reason"] == "exact_duplicate_conflict"


def test_normalized_deduplication_handles_whitespace_and_nfd():
    decomposed = unicodedata.normalize("NFD", BURMESE_SAMPLE)
    records = [
        make_record(id="a"),
        make_record(id="b", text="  " + decomposed + "  "),
        make_record(id="c", text=BURMESE_SAMPLE_2),
    ]
    kept, dropped = deduplicate_normalized(records)
    assert [r["id"] for r in kept] == ["a", "c"]
    assert dropped[0]["reason"] == "normalized_duplicate"


def test_different_texts_same_intent_are_kept():
    records = [
        make_record(id="a"),
        make_record(id="b", text=BURMESE_SAMPLE_2),
    ]
    report = deduplicate_records(records)
    assert report.to_dict()["kept_count"] == 2
    assert report.to_dict()["dropped_count"] == 0


def test_semantic_duplicate_pairs_with_fake_embeddings():
    records = [
        make_record(id="a"),
        make_record(id="b", text=BURMESE_SAMPLE_2),
        make_record(id="c", text="Python အကြောင်း explain လုပ်ပေးပါ။"),
    ]
    vectors = {"a": [1.0, 0.0], "b": [0.99, 0.01], "c": [0.0, 1.0]}

    def embed(texts):
        mapping = {
            BURMESE_SAMPLE: vectors["a"],
            BURMESE_SAMPLE_2: vectors["b"],
            "Python အကြောင်း explain လုပ်ပေးပါ။": vectors["c"],
        }
        return [mapping[text] for text in texts]

    pairs = semantic_duplicate_pairs(records, embed_fn=embed, threshold=0.95)
    assert len(pairs) == 1
    assert {pairs[0]["id_a"], pairs[0]["id_b"]} == {"a", "b"}

    report = deduplicate_records(records, run_semantic=True, embed_fn=embed)
    assert report.to_dict()["kept_count"] == 2
    assert report.to_dict()["by_reason"].get("semantic_duplicate") == 1
