"""Hierarchical synthetic data generation for BurmeseNLP-Robust.

Flow:
1. Generate canonical Standard Burmese examples for an intent/domain.
2. For each canonical example, generate conversational, code-switched, and informal
   variants that share the same ``semantic_group_id``.
3. Record batch metadata for reproducibility.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from string import Template
from typing import Any

from src.generation.provider import BaseProvider, ProviderError
from src.processing.normalize import normalize_text
from src.utils import JsonExtractionError, extract_json_object, load_yaml
from src.validation.schema import DatasetExample
from src.validation.structural import validate_record

VARIANT_VARIATIONS = ("conversational", "code_switched", "informal")


@dataclass
class BatchResult:
    records: list[DatasetExample] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _prompt_version(path: Path, text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
    return f"{path.name}:{digest}"


class SyntheticGenerator:
    """Generate canonical examples and linguistic variants via a provider."""

    def __init__(
        self,
        provider: BaseProvider,
        *,
        config_path: str | Path = "configs/generation.yaml",
        labels_path: str | Path = "configs/labels.yaml",
        domains_path: str | Path = "configs/domains.yaml",
        variations_path: str | Path = "configs/variations.yaml",
        base_dir: str | Path = ".",
        metadata_path: str | Path | None = None,
        generation_version: str | None = None,
        id_prefix: str = "mmir",
        scenario_prefix: str = "scenario",
        start_example_index: int = 0,
        start_scenario_index: int = 0,
    ) -> None:
        self.provider = provider
        self.base_dir = Path(base_dir)
        self.config = load_yaml(self._resolve(config_path))
        self.labels = load_yaml(self._resolve(labels_path)).get("labels", {})
        self.domains = load_yaml(self._resolve(domains_path)).get("domains", {})
        self.variations = load_yaml(self._resolve(variations_path)).get("variations", {})
        self.generation_version = str(
            generation_version or self.config.get("generation_version", "v1")
        )
        self.id_prefix = id_prefix
        self.scenario_prefix = scenario_prefix
        self._example_counter = int(start_example_index)
        self._scenario_counter = int(start_scenario_index)

        if metadata_path is None:
            metadata_path = self.config.get("paths", {}).get(
                "generation_metadata", "data/raw/generation_metadata.jsonl"
            )
        self.metadata_path = self._resolve(metadata_path)

        self._base_prompt_path = self._resolve(
            self.config.get("prompts", {}).get(
                "generate_base", "prompts/generate_base.txt"
            )
        )
        self._variants_prompt_path = self._resolve(
            self.config.get("prompts", {}).get(
                "generate_variants", "prompts/generate_variants.txt"
            )
        )
        self._base_prompt_template = self._base_prompt_path.read_text(encoding="utf-8")
        self._variants_prompt_template = self._variants_prompt_path.read_text(
            encoding="utf-8"
        )

    def _resolve(self, path: str | Path) -> Path:
        path = Path(path)
        return path if path.is_absolute() else self.base_dir / path

    def _next_example_id(self) -> str:
        self._example_counter += 1
        return f"{self.id_prefix}-{self._example_counter:06d}"

    def _next_scenario_id(self) -> str:
        self._scenario_counter += 1
        return f"{self.scenario_prefix}-{self._scenario_counter:06d}"

    def _prompt_settings(self) -> dict[str, Any]:
        provider_cfg = self.config.get("provider", {})
        return {
            "temperature": getattr(self.provider, "temperature", provider_cfg.get("temperature")),
            "top_p": getattr(self.provider, "top_p", provider_cfg.get("top_p")),
            "max_tokens": getattr(self.provider, "max_tokens", provider_cfg.get("max_tokens")),
        }

    def _append_metadata(self, metadata: dict[str, Any]) -> None:
        self.metadata_path.parent.mkdir(parents=True, exist_ok=True)
        with self.metadata_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(metadata, ensure_ascii=False) + "\n")

    def _intent_definition(self, intent: str) -> str:
        info = self.labels.get(intent)
        if not isinstance(info, dict) or not info.get("description"):
            raise ValueError(f"unknown intent or missing description: {intent}")
        return str(info["description"]).strip()

    def _domain_description(self, domain: str) -> str:
        info = self.domains.get(domain)
        if not isinstance(info, dict) or not info.get("description"):
            raise ValueError(f"unknown domain or missing description: {domain}")
        return str(info["description"]).strip()

    def _variation_definitions(self) -> str:
        lines = []
        for name in VARIANT_VARIATIONS:
            info = self.variations.get(name)
            if not isinstance(info, dict) or not info.get("description"):
                raise ValueError(f"missing variation description: {name}")
            lines.append(f"- {name}: {str(info['description']).strip()}")
        return "\n".join(lines)

    def _variation_definition(self, variation: str) -> str:
        info = self.variations.get(variation)
        if not isinstance(info, dict) or not info.get("description"):
            raise ValueError(f"missing variation description: {variation}")
        return str(info["description"]).strip()

    def _make_record(
        self,
        *,
        text: str,
        intent: str,
        variation: str,
        domain: str,
        semantic_group_id: str,
        example_id: str | None = None,
    ) -> DatasetExample:
        data = {
            "id": example_id or self._next_example_id(),
            "text": text,
            "intent": intent,
            "variation": variation,
            "domain": domain,
            "source": "synthetic",
            "generator_model": self.provider.model,
            "semantic_group_id": semantic_group_id,
            "generation_version": self.generation_version,
            "review_status": "pending",
        }
        example, errors, _warnings = validate_record(data)
        if example is None:
            raise ValueError(errors)
        return example.model_copy(
            update={"normalized_text": normalize_text(example.text)}
        )

    def generate_canonical(
        self,
        *,
        intent: str,
        domain: str,
        count: int,
        batch_id: str | None = None,
    ) -> BatchResult:
        """Generate ``count`` canonical Standard Burmese examples."""
        if count <= 0:
            raise ValueError("count must be positive")
        batch_id = batch_id or f"base-{uuid.uuid4().hex[:8]}"
        timestamp = _utc_now()
        intent_definition = self._intent_definition(intent)
        domain_description = self._domain_description(domain)

        prompt = Template(self._base_prompt_template).substitute(
            count=count,
            intent=intent,
            intent_definition=intent_definition,
            domain=domain,
            domain_description=domain_description,
        )

        errors: list[dict[str, Any]] = []
        raw = self.provider.complete(prompt)
        examples: list[Any] = []
        try:
            parsed = extract_json_object(raw)
            examples = parsed.get("examples", [])
            if not isinstance(examples, list):
                errors.append({"reason": "invalid_response", "detail": "examples is not a list"})
                examples = []
        except JsonExtractionError as exc:
            errors.append({"reason": "invalid_json", "detail": str(exc)})

        records: list[DatasetExample] = []
        seen_normalized: set[str] = set()
        for index, item in enumerate(examples):
            if not isinstance(item, dict) or not isinstance(item.get("text"), str):
                errors.append({"index": index, "reason": "invalid_item"})
                continue
            text = item["text"]
            try:
                record = self._make_record(
                    text=text,
                    intent=intent,
                    variation="standard",
                    domain=domain,
                    semantic_group_id=self._next_scenario_id(),
                )
            except ValueError as exc:
                errors.append({"index": index, "reason": "validation_failed", "detail": str(exc)})
                continue
            key = (record.normalized_text or "").casefold()
            if key in seen_normalized:
                errors.append({"index": index, "reason": "duplicate_in_batch", "id": record.id})
                continue
            seen_normalized.add(key)
            records.append(record)

        metadata = {
            "batch_id": batch_id,
            "stage": "generate_base",
            "timestamp": timestamp,
            "provider": self.provider.name,
            "model": self.provider.model,
            "prompt_version": _prompt_version(
                self._base_prompt_path, self._base_prompt_template
            ),
            "settings": self._prompt_settings(),
            "intent": intent,
            "domain": domain,
            "requested_count": count,
            "raw_returned_count": len(examples),
            "accepted_count": len(records),
            "rejected_count": max(count, len(examples)) - len(records),
            "errors": errors,
        }
        self._append_metadata(metadata)
        return BatchResult(records=records, metadata=metadata)

    def generate_variants(
        self,
        canonical: DatasetExample,
        *,
        batch_id: str | None = None,
    ) -> BatchResult:
        """Generate conversational, code-switched, and informal variants."""
        batch_id = batch_id or f"variants-{uuid.uuid4().hex[:8]}"
        timestamp = _utc_now()
        intent_definition = self._intent_definition(canonical.intent)
        variation_definitions = self._variation_definitions()

        prompt = Template(self._variants_prompt_template).substitute(
            original_text=canonical.text,
            intent=canonical.intent,
            intent_definition=intent_definition,
            domain=canonical.domain,
            variation_definitions=variation_definitions,
        )

        errors: list[dict[str, Any]] = []
        raw = self.provider.complete(prompt)
        variants: list[Any] = []
        try:
            parsed = extract_json_object(raw)
            variants = parsed.get("variants", [])
            if not isinstance(variants, list):
                errors.append({"reason": "invalid_response", "detail": "variants is not a list"})
                variants = []
        except JsonExtractionError as exc:
            errors.append({"reason": "invalid_json", "detail": str(exc)})

        records: list[DatasetExample] = []
        seen_normalized: set[str] = {
            (canonical.normalized_text or normalize_text(canonical.text)).casefold()
        }
        for index, item in enumerate(variants):
            if not isinstance(item, dict):
                errors.append({"index": index, "reason": "invalid_item"})
                continue
            variation = item.get("variation")
            text = item.get("text")
            if variation not in VARIANT_VARIATIONS or not isinstance(text, str):
                errors.append(
                    {
                        "index": index,
                        "reason": "invalid_variation_or_text",
                        "variation": variation,
                    }
                )
                continue
            try:
                record = self._make_record(
                    text=text,
                    intent=canonical.intent,
                    variation=variation,
                    domain=canonical.domain,
                    semantic_group_id=canonical.semantic_group_id,
                )
            except ValueError as exc:
                errors.append({"index": index, "reason": "validation_failed", "detail": str(exc)})
                continue
            key = (record.normalized_text or "").casefold()
            if key in seen_normalized:
                errors.append(
                    {
                        "index": index,
                        "reason": "duplicate_variant",
                        "id": record.id,
                        "variation": variation,
                    }
                )
                continue
            seen_normalized.add(key)
            records.append(record)

        metadata = {
            "batch_id": batch_id,
            "stage": "generate_variants",
            "timestamp": timestamp,
            "provider": self.provider.name,
            "model": self.provider.model,
            "prompt_version": _prompt_version(
                self._variants_prompt_path, self._variants_prompt_template
            ),
            "settings": self._prompt_settings(),
            "intent": canonical.intent,
            "domain": canonical.domain,
            "source_example_id": canonical.id,
            "semantic_group_id": canonical.semantic_group_id,
            "requested_count": len(VARIANT_VARIATIONS),
            "raw_returned_count": len(variants),
            "accepted_count": len(records),
            "rejected_count": max(len(VARIANT_VARIATIONS), len(variants)) - len(records),
            "errors": errors,
        }
        self._append_metadata(metadata)
        return BatchResult(records=records, metadata=metadata)
