from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.utils import load_yaml
from src.validation.schema import (
    DOMAINS,
    INTENTS,
    VARIATIONS,
    DatasetExample,
)
from src.validation.structural import validate_batch, validate_record
from tests.conftest import BURMESE_SAMPLE, make_record


def test_valid_record_roundtrip():
    record = DatasetExample.model_validate(make_record())
    assert record.text == BURMESE_SAMPLE
    assert record.intent == "explanation_request"
    assert record.review_status == "pending"


def test_original_text_is_not_modified():
    text = "  " + BURMESE_SAMPLE + "  "
    example, errors, _warnings = validate_record(make_record(text=text))
    assert example is None
    assert any(error["type"] == "unicode_validation" for error in errors)
    record = DatasetExample.model_validate(make_record())
    assert record.text == BURMESE_SAMPLE


def test_invalid_intent_and_variation_rejected():
    with pytest.raises(ValidationError):
        DatasetExample.model_validate(make_record(intent="unknown"))
    with pytest.raises(ValidationError):
        DatasetExample.model_validate(make_record(variation="unknown"))
    with pytest.raises(ValidationError):
        DatasetExample.model_validate(make_record(domain="unknown"))


def test_empty_text_rejected():
    with pytest.raises(ValidationError):
        DatasetExample.model_validate(make_record(text=""))
    with pytest.raises(ValidationError):
        DatasetExample.model_validate(make_record(text="   "))


def test_missing_field_and_extra_field_rejected():
    data = make_record()
    del data["semantic_group_id"]
    with pytest.raises(ValidationError):
        DatasetExample.model_validate(data)

    with pytest.raises(ValidationError):
        DatasetExample.model_validate(make_record(unexpected="value"))


def test_synthetic_requires_generator_model():
    with pytest.raises(ValidationError):
        DatasetExample.model_validate(make_record(generator_model=None))

    human = make_record(
        source="human", generator_model=None, id="mmir-000002"
    )
    assert DatasetExample.model_validate(human).generator_model is None


def test_structural_validation_rejects_duplicate_ids_and_unicode_issues():
    records = [
        make_record(),
        make_record(),  # duplicate id and duplicate text
        make_record(id="mmir-000003", text="no myanmar script here"),
        make_record(id="mmir-000004", text="Python \ufffd"),
        make_record(id="mmir-000005", text="  leading space"),
    ]
    report = validate_batch(records)
    assert report.input_count == 5
    assert report.accepted_count == 1
    assert report.rejected_count == 4
    error_types = {
        error["type"]
        for item in report.rejected
        for error in item["errors"]
    }
    assert "duplicate_id" in error_types
    assert "unicode_validation" in error_types


def test_config_taxonomy_matches_schema():
    labels = load_yaml("configs/labels.yaml")["labels"]
    domains = load_yaml("configs/domains.yaml")["domains"]
    variations = load_yaml("configs/variations.yaml")["variations"]
    assert tuple(labels.keys()) == INTENTS
    assert tuple(domains.keys()) == DOMAINS
    assert tuple(variations.keys()) == VARIATIONS
