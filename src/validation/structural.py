"""Structural and Unicode validation for dataset batches."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Iterable

from pydantic import ValidationError

from src.processing.normalize import CRITICAL_UNICODE_ISSUES, find_unicode_issues
from src.validation.schema import DatasetExample


def _format_validation_error(exc: ValidationError) -> list[dict[str, Any]]:
    formatted = []
    for error in exc.errors():
        formatted.append(
            {
                "loc": ".".join(str(part) for part in error.get("loc", ())),
                "msg": error.get("msg", ""),
                "type": error.get("type", ""),
            }
        )
    return formatted


def validate_record(
    data: dict[str, Any] | DatasetExample,
) -> tuple[DatasetExample | None, list[dict[str, Any]], list[str]]:
    """Validate a single record.

    Returns ``(example_or_none, errors, warnings)``. ``warnings`` currently includes
    ``not_nfc`` when the raw text is not already NFC-normalized (raw text is preserved
    and normalization is stored separately).
    """
    errors: list[dict[str, Any]] = []
    warnings: list[str] = []

    if isinstance(data, DatasetExample):
        example = data
    else:
        try:
            example = DatasetExample.model_validate(data)
        except ValidationError as exc:
            return None, _format_validation_error(exc), warnings

    issues = find_unicode_issues(example.text)
    critical = [issue for issue in issues if issue in CRITICAL_UNICODE_ISSUES]
    if "not_nfc" in issues:
        warnings.append("not_nfc")
    if critical:
        errors.append(
            {
                "loc": "text",
                "msg": f"Unicode validation failed: {', '.join(critical)}",
                "type": "unicode_validation",
                "issues": critical,
            }
        )
        return None, errors, warnings

    return example, errors, warnings


@dataclass
class ValidationReport:
    input_count: int
    accepted: list[DatasetExample] = field(default_factory=list)
    rejected: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[dict[str, Any]] = field(default_factory=list)

    @property
    def accepted_count(self) -> int:
        return len(self.accepted)

    @property
    def rejected_count(self) -> int:
        return len(self.rejected)

    def to_dict(self) -> dict[str, Any]:
        error_types = Counter(
            error.get("type", "unknown")
            for item in self.rejected
            for error in item.get("errors", [])
        )
        return {
            "input_count": self.input_count,
            "accepted_count": self.accepted_count,
            "rejected_count": self.rejected_count,
            "warning_count": len(self.warnings),
            "error_types": dict(sorted(error_types.items())),
            "accepted_by_intent": dict(
                sorted(Counter(r.intent for r in self.accepted).items())
            ),
            "accepted_by_variation": dict(
                sorted(Counter(r.variation for r in self.accepted).items())
            ),
            "accepted_by_domain": dict(
                sorted(Counter(r.domain for r in self.accepted).items())
            ),
            "accepted_by_review_status": dict(
                sorted(Counter(r.review_status for r in self.accepted).items())
            ),
            "rejected": [
                {
                    "index": item.get("index"),
                    "id": item.get("id"),
                    "errors": item.get("errors", []),
                }
                for item in self.rejected
            ],
            "warnings": self.warnings,
        }


def validate_batch(records: Iterable[dict[str, Any] | DatasetExample]) -> ValidationReport:
    """Validate a batch of records, rejecting invalid records and duplicate IDs."""
    items = list(records)
    report = ValidationReport(input_count=len(items))
    seen_ids: set[str] = set()

    for index, item in enumerate(items):
        record_id = item.get("id") if isinstance(item, dict) else getattr(item, "id", None)
        example, errors, warnings = validate_record(item)
        if example is None:
            report.rejected.append(
                {"index": index, "id": record_id, "errors": errors}
            )
            continue

        if example.id in seen_ids:
            report.rejected.append(
                {
                    "index": index,
                    "id": example.id,
                    "errors": [
                        {
                            "loc": "id",
                            "msg": f"duplicate id: {example.id}",
                            "type": "duplicate_id",
                        }
                    ],
                }
            )
            continue

        seen_ids.add(example.id)
        report.accepted.append(example)
        if warnings:
            report.warnings.append({"index": index, "id": example.id, "warnings": warnings})

    return report
