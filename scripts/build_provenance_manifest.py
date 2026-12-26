"""Build a sanitized, public provenance manifest for the dataset release."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl, load_yaml  # noqa: E402


def main() -> int:
    batches = load_jsonl(ROOT / "metadata" / "generation_metadata.jsonl")
    records = load_jsonl(ROOT / "data" / "validated" / "full_human_verified.jsonl")
    validation = json.loads(
        (ROOT / "data" / "validated" / "full_validation_report.json").read_text(
            encoding="utf-8"
        )
    )
    review = json.loads(
        (ROOT / "data" / "validated" / "full_review_report.json").read_text(
            encoding="utf-8"
        )
    )
    independent = load_jsonl(
        ROOT / "data" / "independent_eval" / "independent_test_human_verified.jsonl"
    )
    models = sorted({str(b.get("model", "")) for b in batches})
    providers = sorted({str(b.get("provider", "")) for b in batches})
    prompt_versions = sorted(
        {str(b.get("prompt_version", "")) for b in batches}
    )

    manifest = {
        "dataset": "BurmeseNLP-Robust",
        "version": "1.0.0",
        "release_date": "2026-12-26",
        "license": "CC-BY-4.0",
        "hugging_face_dataset": "https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust",
        "source_code": "https://github.com/yanmyoaung2004/burmese-nlp-robust",
        "dataset_language": ["Burmese (my)", "English (en, code-switched subset)"],
        "task": "single-label intent classification",
        "generation": {
            "method": "hierarchical synthetic generation in parallel LLM subagent batches",
            "providers": providers,
            "generator_models": models,
            "prompt_versions": prompt_versions,
            "generation_settings": {
                "temperature": None,
                "top_p": None,
                "max_tokens": None,
                "note": "session defaults; not explicitly set per batch",
            },
            "batch_count": len(batches),
            "requested_examples": sum(int(b.get("requested_count", 0)) for b in batches),
            "accepted_examples": sum(int(b.get("accepted_count", 0)) for b in batches),
            "rejected_examples": sum(int(b.get("rejected_count", 0)) for b in batches),
            "initial_review_flags": sum(
                int(b.get("initial_review_flags", 0)) for b in batches
            ),
            "repair_rounds": sum(int(b.get("repair_rounds", 0)) for b in batches),
            "batches_with_repairs": sum(
                1 for b in batches if int(b.get("repair_rounds", 0)) > 0
            ),
        },
        "dataset": {
            "total_records": len(records),
            "scenarios": len({r["semantic_group_id"] for r in records}),
            "intents": load_yaml(ROOT / "configs" / "labels.yaml")["labels"],
            "variations": load_yaml(ROOT / "configs" / "variations.yaml")[
                "variations"
            ],
            "domains": load_yaml(ROOT / "configs" / "domains.yaml")["domains"],
            "records_by_intent": dict(
                sorted(Counter(r["intent"] for r in records).items())
            ),
            "records_by_variation": dict(
                sorted(Counter(r["variation"] for r in records).items())
            ),
            "records_by_domain": dict(
                sorted(Counter(r["domain"] for r in records).items())
            ),
            "splits": {"train": 1696, "validation": 352, "test": 352},
            "public_parquet_columns": [
                "id",
                "text",
                "intent",
                "variation",
                "domain",
                "semantic_group_id",
            ],
            "public_column_notes": {
                "source": "all 2,400 public synthetic records are `synthetic`",
                "review_status": "all 2,400 records are `human_verified` (single reviewer)",
                "normalized_text": "kept local only; NFC normalization can be recomputed from text",
                "generator_model": "kept local only; see generation.generator_models",
                "generation_version": "kept local only; dataset version 1.0.0",
            },
        },
        "validation": {
            "schema_and_unicode_accepted": 2400,
            "rejected": 0,
            "warnings": 0,
            "exact_or_normalized_duplicates_removed": 0,
            "complete_semantic_groups": 600,
            "incomplete_semantic_groups": 0,
            "split_strategy": "GroupShuffleSplit by semantic_group_id, stratified by intent",
            "split_overlap": "none",
        },
        "machine_review": {
            "reviewer": "independent reviewer subagent sessions (same model family)",
            "reviewed_new_records": review.get("review_count"),
            "accepted": review.get("machine_accepted_count"),
            "rejected": review.get("machine_rejected_count"),
            "note": "assistive only; not an independently trained reviewer model",
        },
        "human_review": {
            "synthetic_reviewer": "project owner (Yan Myo Aung), single reviewer",
            "synthetic_records_human_verified": 2400,
            "independent_test_reviewer": "project owner (Yan Myo Aung), single reviewer",
            "independent_test_records_human_verified": len(independent),
            "second_independent_reviewer": False,
            "inter_annotator_agreement": "not available (single reviewer)",
            "per_field_rubric_ratings_recorded": False,
        },
        "independent_human_test_set": {
            "examples": len(independent),
            "authorship": "human-authored independently of the synthetic dataset",
            "overlap_with_synthetic_dataset": 0,
            "included_in_public_synthetic_release": False,
            "by_intent": dict(
                sorted(Counter(r["intent"] for r in independent).items())
            ),
            "by_variation": dict(
                sorted(Counter(r["variation"] for r in independent).items())
            ),
        },
        "privacy": "No API credentials, personal data, or raw internal review logs are included.",
        "notes": (
            "This is a sanitized public provenance summary. Detailed local artifacts "
            "(batch metadata, review logs, internal columns) remain in the project's local "
            "files; full generation metadata is summarized here."
        ),
    }
    out = ROOT / "metadata" / "provenance_manifest.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out}")
    print(json.dumps(manifest["generation"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
