"""Dataset schema for BurmeseNLP-Robust (v1).

Field names follow the specification in plan.md (Section 4.3). Original ``text`` is
never modified by validation; normalized text may be stored separately in
``normalized_text``.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

INTENTS = (
    "information_request",
    "explanation_request",
    "recommendation_request",
    "comparison_request",
    "help_request",
    "complaint",
    "opinion_expression",
    "definition_request",
)

VARIATIONS = (
    "standard",
    "conversational",
    "code_switched",
    "informal",
)

DOMAINS = (
    "technology",
    "education",
    "daily_life",
    "finance",
    "shopping",
    "travel",
)

SOURCES = ("synthetic", "human")

REVIEW_STATUSES = (
    "pending",
    "machine_reviewed",
    "human_verified",
    "rejected",
)

Intent = Literal[
    "information_request",
    "explanation_request",
    "recommendation_request",
    "comparison_request",
    "help_request",
    "complaint",
    "opinion_expression",
    "definition_request",
]

Variation = Literal[
    "standard",
    "conversational",
    "code_switched",
    "informal",
]

Domain = Literal[
    "technology",
    "education",
    "daily_life",
    "finance",
    "shopping",
    "travel",
]

Source = Literal["synthetic", "human"]

ReviewStatus = Literal[
    "pending",
    "machine_reviewed",
    "human_verified",
    "rejected",
]


class DatasetExample(BaseModel):
    """One validated record in the dataset."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)

    id: str = Field(min_length=1)
    text: str = Field(min_length=3)
    intent: Intent
    variation: Variation
    domain: Domain
    source: Source
    generator_model: str | None = None
    semantic_group_id: str = Field(min_length=1)
    generation_version: str = Field(min_length=1)
    review_status: ReviewStatus
    normalized_text: str | None = None

    @field_validator("id", "semantic_group_id", "generation_version")
    @classmethod
    def identifier_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be empty or whitespace-only")
        return value

    @field_validator("text")
    @classmethod
    def text_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be empty or whitespace-only")
        return value

    @model_validator(mode="after")
    def synthetic_records_require_generator_model(self) -> "DatasetExample":
        if self.source == "synthetic" and not (
            self.generator_model and self.generator_model.strip()
        ):
            raise ValueError("synthetic records require a non-empty generator_model")
        return self
