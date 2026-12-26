"""Build Hugging Face-ready parquet splits and metadata JSON files."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl, load_yaml  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data" / "final")
    parser.add_argument("--release-dir", type=Path, default=ROOT / "data" / "release")
    parser.add_argument(
        "--public-release-dir",
        type=Path,
        default=ROOT / "data" / "release_public",
        help="Hugging Face release directory with local-only provenance columns removed",
    )
    parser.add_argument("--metadata-dir", type=Path, default=ROOT / "metadata")
    parser.add_argument(
        "--generation-metadata",
        type=Path,
        default=ROOT / "metadata" / "generation_metadata.jsonl",
    )
    args = parser.parse_args()

    import pandas as pd

    args.release_dir.mkdir(parents=True, exist_ok=True)
    args.public_release_dir.mkdir(parents=True, exist_ok=True)
    args.metadata_dir.mkdir(parents=True, exist_ok=True)
    local_only_columns = [
        "generator_model",
        "generation_version",
        "normalized_text",
        "source",
        "review_status",
    ]

    split_counts = {}
    for split in ("train", "validation", "test"):
        source = args.data_dir / f"{split}.jsonl"
        if not source.exists():
            print(f"Missing split: {source}", file=sys.stderr)
            return 1
        records = load_jsonl(source)
        split_counts[split] = len(records)
        frame = pd.DataFrame(records)
        frame.to_parquet(args.release_dir / f"{split}.parquet", index=False)
        public_frame = frame.drop(columns=local_only_columns, errors="ignore")
        public_frame.to_parquet(
            args.public_release_dir / f"{split}.parquet", index=False
        )

    labels = load_yaml(ROOT / "configs" / "labels.yaml")["labels"]
    domains = load_yaml(ROOT / "configs" / "domains.yaml")["domains"]
    variations = load_yaml(ROOT / "configs" / "variations.yaml")["variations"]
    (args.metadata_dir / "labels.json").write_text(
        json.dumps(labels, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (args.metadata_dir / "domains.json").write_text(
        json.dumps(domains, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (args.metadata_dir / "variations.json").write_text(
        json.dumps(variations, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if args.generation_metadata.exists():
        target = args.metadata_dir / "generation_metadata.jsonl"
        if args.generation_metadata.resolve() != target.resolve():
            shutil.copy2(args.generation_metadata, target)
    summary = {
        "split_counts": split_counts,
        "total": sum(split_counts.values()),
        "files": [
            f"{split}.parquet" for split in ("train", "validation", "test")
        ],
        "public_release_dir": str(args.public_release_dir),
        "local_only_columns_removed_from_public": local_only_columns,
    }
    (args.metadata_dir / "release_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
