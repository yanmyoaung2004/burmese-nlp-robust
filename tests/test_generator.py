from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.generation.generator import SyntheticGenerator
from src.generation.provider import (
    MockProvider,
    ProviderError,
    ensure_independent_reviewer,
)
from src.utils import JsonExtractionError, extract_json_object, load_jsonl
from tests.conftest import BURMESE_SAMPLE, BURMESE_SAMPLE_2

ROOT = Path(__file__).resolve().parents[1]


def test_extract_json_object_handles_fences_and_prose():
    assert extract_json_object('```json\n{"examples": []}\n```') == {"examples": []}
    assert extract_json_object('Here is the JSON:\n{"a": 1}') == {"a": 1}
    with pytest.raises(JsonExtractionError):
        extract_json_object("no json here")


def test_generate_canonical_records_and_metadata(tmp_path):
    response = json.dumps(
        {
            "examples": [
                {"text": BURMESE_SAMPLE},
                {"text": BURMESE_SAMPLE_2},
                {"text": BURMESE_SAMPLE},  # duplicate in batch
                {"text": "hello"},  # missing Myanmar script
            ]
        }
    )
    provider = MockProvider(model="gen-model", responses=[response])
    metadata_path = tmp_path / "metadata.jsonl"
    generator = SyntheticGenerator(
        provider,
        base_dir=ROOT,
        metadata_path=metadata_path,
    )
    result = generator.generate_canonical(
        intent="explanation_request",
        domain="technology",
        count=2,
        batch_id="test-base",
    )
    assert len(result.records) == 2
    assert all(r.variation == "standard" for r in result.records)
    assert all(r.source == "synthetic" for r in result.records)
    assert all(r.generator_model == "gen-model" for r in result.records)
    assert all(r.normalized_text for r in result.records)
    assert result.records[0].semantic_group_id != result.records[1].semantic_group_id
    assert result.metadata["requested_count"] == 2
    assert result.metadata["accepted_count"] == 2
    assert result.metadata["provider"] == "mock"
    assert result.metadata["model"] == "gen-model"
    assert result.metadata["prompt_version"].startswith("generate_base.txt:")

    saved = load_jsonl(metadata_path)
    assert len(saved) == 1
    assert saved[0]["batch_id"] == "test-base"


def test_generate_variants_shares_semantic_group_and_rejects_duplicates(tmp_path):
    canonical_provider = MockProvider(
        model="gen-model",
        responses=[json.dumps({"examples": [{"text": BURMESE_SAMPLE}]})],
    )
    generator = SyntheticGenerator(
        canonical_provider,
        base_dir=ROOT,
        metadata_path=tmp_path / "metadata.jsonl",
    )
    canonical = generator.generate_canonical(
        intent="explanation_request", domain="technology", count=1
    ).records[0]

    variants_response = json.dumps(
        {
            "variants": [
                {"variation": "conversational", "text": BURMESE_SAMPLE_2},
                {
                    "variation": "code_switched",
                    "text": "Python အကြောင်း explain လုပ်ပေးပါ။",
                },
                {"variation": "informal", "text": "Python အကြောင်း explain လုပ်ပေးပါကွာ။"},
                {"variation": "conversational", "text": BURMESE_SAMPLE_2},  # duplicate
                {"variation": "standard", "text": "Python အကြောင်း ရှင်းပြပါ။"},
            ]
        }
    )
    variant_provider = MockProvider(model="gen-model", responses=[variants_response])
    generator.provider = variant_provider
    result = generator.generate_variants(canonical, batch_id="test-variants")

    assert len(result.records) == 3
    assert {r.variation for r in result.records} == {
        "conversational",
        "code_switched",
        "informal",
    }
    assert all(r.semantic_group_id == canonical.semantic_group_id for r in result.records)
    assert all(r.intent == canonical.intent for r in result.records)
    assert all(r.domain == canonical.domain for r in result.records)
    assert result.metadata["accepted_count"] == 3
    assert any(error["reason"] == "duplicate_variant" for error in result.metadata["errors"])


def test_generate_canonical_handles_invalid_json(tmp_path):
    provider = MockProvider(model="gen-model", responses=["not json"])
    generator = SyntheticGenerator(
        provider, base_dir=ROOT, metadata_path=tmp_path / "metadata.jsonl"
    )
    result = generator.generate_canonical(
        intent="complaint", domain="shopping", count=5
    )
    assert result.records == []
    assert result.metadata["rejected_count"] == 5
    assert any(error["reason"] == "invalid_json" for error in result.metadata["errors"])


def test_provider_independence_check():
    with pytest.raises(ProviderError):
        ensure_independent_reviewer("model-a", "model-a")
    ensure_independent_reviewer("model-a", "model-b")
