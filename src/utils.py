"""Shared utilities for the BurmeseNLP-Robust pipeline."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


class JsonExtractionError(ValueError):
    """Raised when an LLM response does not contain a valid JSON object."""


def extract_json_object(raw: str) -> dict[str, Any]:
    """Extract and parse the first JSON object from a model response.

    Handles responses wrapped in ```json ... ``` fences or surrounded by short prose.
    """
    if not isinstance(raw, str):
        raise JsonExtractionError("response is not a string")

    text = raw.strip()
    if not text:
        raise JsonExtractionError("empty response")

    # Strip markdown code fences if present.
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    if fence_match:
        text = fence_match.group(1).strip()

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise JsonExtractionError("no JSON object found in response")
        try:
            parsed = json.loads(text[start : end + 1])
        except json.JSONDecodeError as exc:
            raise JsonExtractionError(f"invalid JSON object: {exc}") from exc

    if not isinstance(parsed, dict):
        raise JsonExtractionError("expected a JSON object at top level")
    return parsed


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML file, returning an empty dict for empty files."""
    import yaml

    with Path(path).open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    return data or {}


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    """Load a JSONL file into a list of dicts, skipping blank lines."""
    records: list[dict[str, Any]] = []
    with Path(path).open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"line {line_number} is not a JSON object")
            records.append(item)
    return records


def write_jsonl(path: str | Path, records: list[dict[str, Any]]) -> None:
    """Write dict records to JSONL with UTF-8 encoding (creating parent dirs)."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
