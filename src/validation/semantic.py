"""Independent machine-assisted semantic review.

This module only produces ``machine_reviewed`` or ``rejected`` statuses. It must never
set ``human_verified``; LLM agreement is not proof of correctness.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from string import Template
from typing import Any, Iterable, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from src.generation.provider import BaseProvider, ensure_independent_reviewer
from src.utils import JsonExtractionError, extract_json_object, load_yaml
from src.validation.schema import DatasetExample


class SemanticReviewError(RuntimeError):
    """Raised when a semantic review response cannot be parsed/validated."""


class SemanticReview(BaseModel):
    model_config = ConfigDict(extra="forbid")

    naturalness: Literal["natural", "unnatural"]
    intent_correct: Literal["correct", "incorrect", "ambiguous"]
    variation_correct: Literal["correct", "incorrect"]
    is_ambiguous: bool
    confidence: float = Field(ge=0.0, le=1.0)
    notes: str = ""


class SemanticReviewer:
    """Review generated records with a model independent of the generator."""

    def __init__(
        self,
        provider: BaseProvider,
        *,
        config_path: str | Path = "configs/generation.yaml",
        labels_path: str | Path = "configs/labels.yaml",
        variations_path: str | Path = "configs/variations.yaml",
        base_dir: str | Path = ".",
        generation_model: str | None = None,
        min_confidence: float = 0.5,
    ) -> None:
        self.provider = provider
        self.base_dir = Path(base_dir)
        self.config = load_yaml(self._resolve(config_path))
        self.labels = load_yaml(self._resolve(labels_path)).get("labels", {})
        self.variations = load_yaml(self._resolve(variations_path)).get("variations", {})
        self.min_confidence = float(min_confidence)

        if generation_model:
            ensure_independent_reviewer(generation_model, provider.model)

        prompt_rel = self.config.get("prompts", {}).get(
            "quality_review", "prompts/quality_review.txt"
        )
        self.prompt_path = self._resolve(prompt_rel)
        self.prompt_template = self.prompt_path.read_text(encoding="utf-8")
        self.prompt_version = (
            f"{self.prompt_path.name}:"
            f"{hashlib.sha256(self.prompt_template.encode('utf-8')).hexdigest()[:12]}"
        )

    def _resolve(self, path: str | Path) -> Path:
        path = Path(path)
        return path if path.is_absolute() else self.base_dir / path

    def review(self, example: DatasetExample) -> SemanticReview:
        intent_info = self.labels.get(example.intent, {})
        variation_info = self.variations.get(example.variation, {})
        prompt = Template(self.prompt_template).substitute(
            text=example.text,
            intent=example.intent,
            intent_definition=str(intent_info.get("description", "")).strip(),
            variation=example.variation,
            variation_definition=str(variation_info.get("description", "")).strip(),
            domain=example.domain,
        )
        raw = self.provider.complete(prompt)
        try:
            parsed = extract_json_object(raw)
        except JsonExtractionError as exc:
            raise SemanticReviewError(f"invalid reviewer JSON: {exc}") from exc
        try:
            return SemanticReview.model_validate(parsed)
        except ValidationError as exc:
            raise SemanticReviewError(f"invalid reviewer response: {exc}") from exc

    def apply_review(
        self, example: DatasetExample, review: SemanticReview
    ) -> DatasetExample:
        accepted = (
            review.naturalness == "natural"
            and review.intent_correct == "correct"
            and review.variation_correct == "correct"
            and not review.is_ambiguous
            and review.confidence >= self.min_confidence
        )
        status = "machine_reviewed" if accepted else "rejected"
        return example.model_copy(update={"review_status": status})

    def review_example(self, example: DatasetExample) -> tuple[DatasetExample, SemanticReview]:
        review = self.review(example)
        return self.apply_review(example, review), review

    def review_batch(
        self, examples: Iterable[DatasetExample]
    ) -> tuple[list[DatasetExample], dict[str, Any]]:
        updated: list[DatasetExample] = []
        failures: list[dict[str, Any]] = []
        accepted = 0
        rejected = 0
        for example in examples:
            try:
                reviewed, review = self.review_example(example)
            except (SemanticReviewError, Exception) as exc:  # noqa: BLE001
                failures.append({"id": example.id, "error": str(exc)})
                updated.append(example)
                continue
            updated.append(reviewed)
            if reviewed.review_status == "machine_reviewed":
                accepted += 1
            else:
                rejected += 1
        report = {
            "reviewer_provider": self.provider.name,
            "reviewer_model": self.provider.model,
            "prompt_version": self.prompt_version,
            "input_count": len(updated),
            "machine_accepted_count": accepted,
            "machine_rejected_count": rejected,
            "review_failures": failures,
            "note": "Machine review is assistive only; human verification is still required.",
        }
        return updated, report
