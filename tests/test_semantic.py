from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.generation.provider import MockProvider, ProviderError
from src.validation.schema import DatasetExample
from src.validation.semantic import SemanticReviewer
from tests.conftest import make_record

ROOT = Path(__file__).resolve().parents[1]

ACCEPT_RESPONSE = json.dumps(
    {
        "naturalness": "natural",
        "intent_correct": "correct",
        "variation_correct": "correct",
        "is_ambiguous": False,
        "confidence": 0.9,
        "notes": "looks fine",
    }
)

REJECT_RESPONSE = json.dumps(
    {
        "naturalness": "unnatural",
        "intent_correct": "incorrect",
        "variation_correct": "incorrect",
        "is_ambiguous": True,
        "confidence": 0.2,
        "notes": "bad",
    }
)


def test_semantic_reviewer_accepts_and_sets_machine_reviewed():
    provider = MockProvider(model="reviewer-model", responses=[ACCEPT_RESPONSE])
    reviewer = SemanticReviewer(provider, base_dir=ROOT, generation_model="generator-model")
    example = DatasetExample.model_validate(make_record())
    reviewed, review = reviewer.review_example(example)
    assert review.intent_correct == "correct"
    assert reviewed.review_status == "machine_reviewed"
    assert reviewed.text == example.text
    assert reviewed.review_status != "human_verified"


def test_semantic_reviewer_rejects_and_never_marks_human_verified():
    provider = MockProvider(model="reviewer-model", responses=[REJECT_RESPONSE])
    reviewer = SemanticReviewer(provider, base_dir=ROOT)
    example = DatasetExample.model_validate(make_record())
    reviewed, review = reviewer.review_example(example)
    assert reviewed.review_status == "rejected"


def test_semantic_reviewer_requires_independent_model():
    provider = MockProvider(model="same-model", responses=[ACCEPT_RESPONSE])
    with pytest.raises(ProviderError):
        SemanticReviewer(provider, base_dir=ROOT, generation_model="same-model")


def test_semantic_review_batch_reports_counts():
    provider = MockProvider(
        model="reviewer-model",
        responses=[ACCEPT_RESPONSE, REJECT_RESPONSE],
    )
    reviewer = SemanticReviewer(provider, base_dir=ROOT)
    examples = [
        DatasetExample.model_validate(make_record()),
        DatasetExample.model_validate(make_record(id="mmir-000002")),
    ]
    updated, report = reviewer.review_batch(examples)
    assert [r.review_status for r in updated] == ["machine_reviewed", "rejected"]
    assert report["machine_accepted_count"] == 1
    assert report["machine_rejected_count"] == 1
    assert report["review_failures"] == []
