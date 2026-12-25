"""Deduplication utilities: exact, normalized, and optional semantic matching.

Important: different utterances sharing an intent are linguistically valuable and must
not be removed by semantic dedup unless they are genuine near-duplicates (high embedding
similarity). Semantic dedup is optional and requires an embedding function.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Sequence

from src.processing.normalize import normalize_text


def _get(record: Any, field_name: str) -> Any:
    if isinstance(record, dict):
        return record.get(field_name)
    return getattr(record, field_name)


def _record_id(record: Any) -> str | None:
    if isinstance(record, dict):
        value = record.get("id")
    else:
        value = getattr(record, "id", None)
    return str(value) if value is not None else None


def _conflict(record: Any, first: Any) -> bool:
    for field_name in ("intent", "variation"):
        if _get(record, field_name) != _get(first, field_name):
            return True
    return False


@dataclass
class DeduplicationReport:
    input_count: int
    kept: list[Any] = field(default_factory=list)
    dropped: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        reasons = Counter(item["reason"] for item in self.dropped)
        return {
            "input_count": self.input_count,
            "kept_count": len(self.kept),
            "dropped_count": len(self.dropped),
            "by_reason": dict(sorted(reasons.items())),
            "dropped": [
                {key: value for key, value in item.items() if key != "record"}
                for item in self.dropped
            ],
        }


def _dedupe_by_key(
    records: Iterable[Any],
    key_fn: Callable[[Any], str],
    reason: str,
    text_field: str = "text",
) -> tuple[list[Any], list[dict[str, Any]]]:
    seen: dict[str, Any] = {}
    kept: list[Any] = []
    dropped: list[dict[str, Any]] = []

    for record in records:
        key = key_fn(record)
        if key in seen:
            first = seen[key]
            dropped.append(
                {
                    "record": record,
                    "id": _record_id(record),
                    "duplicate_of": _record_id(first),
                    "reason": f"{reason}_conflict" if _conflict(record, first) else reason,
                    "text": _get(record, text_field),
                }
            )
            continue
        seen[key] = record
        kept.append(record)
    return kept, dropped


def deduplicate_exact(
    records: Iterable[Any],
    text_field: str = "text",
) -> tuple[list[Any], list[dict[str, Any]]]:
    """Remove records with identical original text, keeping the first occurrence."""
    return _dedupe_by_key(
        records,
        key_fn=lambda record: _get(record, text_field) or "",
        reason="exact_duplicate",
        text_field=text_field,
    )


def deduplicate_normalized(
    records: Iterable[Any],
    text_field: str = "text",
    normalize_fn: Callable[[str], str] = normalize_text,
    casefold: bool = True,
) -> tuple[list[Any], list[dict[str, Any]]]:
    """Remove records whose NFC-normalized text matches an earlier record."""

    def key(record: Any) -> str:
        value = normalize_fn(_get(record, text_field) or "")
        return value.casefold() if casefold else value

    return _dedupe_by_key(
        records,
        key_fn=key,
        reason="normalized_duplicate",
        text_field=text_field,
    )


def semantic_duplicate_pairs(
    records: Sequence[Any],
    embed_fn: Callable[[Sequence[str]], Sequence[Sequence[float]]],
    threshold: float = 0.95,
    text_field: str = "text",
) -> list[dict[str, Any]]:
    """Find pairs of records whose embedding cosine similarity >= ``threshold``.

    ``embed_fn`` receives a batch of texts and must return one vector per text.
    """
    if not records:
        return []
    texts = [str(_get(record, text_field) or "") for record in records]
    vectors = [list(map(float, vec)) for vec in embed_fn(texts)]
    if len(vectors) != len(records):
        raise ValueError("embed_fn must return one embedding per record")

    def cosine(a: Sequence[float], b: Sequence[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(y * y for y in b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot / (norm_a * norm_b)

    pairs: list[dict[str, Any]] = []
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            similarity = cosine(vectors[i], vectors[j])
            if similarity >= threshold:
                pairs.append(
                    {
                        "id_a": _record_id(records[i]),
                        "id_b": _record_id(records[j]),
                        "similarity": similarity,
                        "reason": "semantic_duplicate",
                    }
                )
    return pairs


def deduplicate_records(
    records: Iterable[Any],
    *,
    text_field: str = "text",
    run_normalized: bool = True,
    run_semantic: bool = False,
    embed_fn: Callable[[Sequence[str]], Sequence[Sequence[float]]] | None = None,
    semantic_threshold: float = 0.95,
) -> DeduplicationReport:
    """Run exact, normalized, and optionally semantic deduplication in order."""
    items = list(records)
    report = DeduplicationReport(input_count=len(items))

    kept, dropped = deduplicate_exact(items, text_field=text_field)
    report.dropped.extend(dropped)

    if run_normalized:
        kept, dropped = deduplicate_normalized(kept, text_field=text_field)
        report.dropped.extend(dropped)

    if run_semantic:
        if embed_fn is None:
            raise ValueError("run_semantic=True requires embed_fn")
        pairs = semantic_duplicate_pairs(
            kept,
            embed_fn=embed_fn,
            threshold=semantic_threshold,
            text_field=text_field,
        )
        removed_ids: set[int] = set()
        for pair in pairs:
            id_b = pair["id_b"]
            index = next(
                (i for i, record in enumerate(kept) if _record_id(record) == id_b),
                None,
            )
            if index is None or index in removed_ids:
                continue
            removed_ids.add(index)
            record = kept[index]
            report.dropped.append(
                {
                    "record": record,
                    "id": _record_id(record),
                    "duplicate_of": pair["id_a"],
                    "reason": "semantic_duplicate",
                    "similarity": pair["similarity"],
                    "text": _get(record, text_field),
                }
            )
        kept = [record for index, record in enumerate(kept) if index not in removed_ids]

    report.kept = kept
    return report
