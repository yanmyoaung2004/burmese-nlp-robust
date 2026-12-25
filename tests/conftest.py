from __future__ import annotations

import pytest

from src.validation.schema import DatasetExample

BURMESE_SAMPLE = "ကျေးဇူးပြု၍ Python အကြောင်း ရှင်းပြပေးပါ။"
BURMESE_SAMPLE_2 = "Python အကြောင်း ပြောပြပေးပါ။"
BURMESE_SAMPLE_3 = "Python အကြောင်း explain လုပ်ပေးပါ။"
BURMESE_SAMPLE_4 = "Python အကြောင်း explain လုပ်ပေးပါကွာ။"


def make_record(**overrides):
    data = {
        "id": "mmir-000001",
        "text": BURMESE_SAMPLE,
        "intent": "explanation_request",
        "variation": "standard",
        "domain": "technology",
        "source": "synthetic",
        "generator_model": "test-generator",
        "semantic_group_id": "scenario-000001",
        "generation_version": "v1",
        "review_status": "pending",
    }
    data.update(overrides)
    return data


@pytest.fixture
def valid_record() -> DatasetExample:
    return DatasetExample.model_validate(make_record())
