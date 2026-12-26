"""Publish release parquet files and metadata to the Hugging Face Hub.

Private-first by default. Requires Hugging Face authentication:
    hf auth login
or HF_TOKEN in .env / environment.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import load_jsonl  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo_id", help="Hugging Face dataset repo, e.g. username/burmese-nlp-robust")
    parser.add_argument(
        "--public",
        action="store_true",
        help="Publish publicly (default is private-first)",
    )
    parser.add_argument(
        "--release-dir",
        type=Path,
        default=ROOT / "data" / "release_public",
        help="Public parquet release directory (default: data/release_public)",
    )
    parser.add_argument(
        "--metadata-dir",
        type=Path,
        default=ROOT / "metadata",
    )
    parser.add_argument(
        "--dataset-card",
        type=Path,
        default=ROOT / "dataset_card.md",
    )
    parser.add_argument(
        "--license",
        type=Path,
        default=ROOT / "LICENSE",
    )
    parser.add_argument(
        "--verified-records",
        type=Path,
        default=ROOT / "data" / "validated" / "full_human_verified.jsonl",
    )
    parser.add_argument(
        "--skip-human-verified-check",
        action="store_true",
        help="Allow publishing even if not all records are human_verified",
    )
    args = parser.parse_args()

    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env", override=False)
    except ImportError:
        pass

    from huggingface_hub import HfApi

    api = HfApi()
    try:
        user = api.whoami()
    except Exception as exc:  # noqa: BLE001
        print(
            "Hugging Face authentication required. Run `hf auth login` or set HF_TOKEN "
            f"in .env / environment. ({exc})",
            file=sys.stderr,
        )
        return 2

    for split in ("train", "validation", "test"):
        path = args.release_dir / f"{split}.parquet"
        if not path.exists():
            print(f"Missing release file: {path}", file=sys.stderr)
            return 1
    if not args.dataset_card.exists():
        print(f"Missing dataset card: {args.dataset_card}", file=sys.stderr)
        return 1

    if not args.skip_human_verified_check and args.verified_records.exists():
        records = load_jsonl(args.verified_records)
        not_verified = sum(
            1 for record in records if record.get("review_status") != "human_verified"
        )
        if not_verified:
            print(
                f"Refusing to publish: {not_verified} records are not human_verified. "
                "Use --skip-human-verified-check to override.",
                file=sys.stderr,
            )
            return 1

    private = not args.public
    api.create_repo(
        repo_id=args.repo_id,
        repo_type="dataset",
        private=private,
        exist_ok=True,
    )
    # Remove internal-only artifacts if previously published.
    internal_paths = [
        "metadata/generation_metadata.jsonl",
        "metadata/human_review_log.json",
        "metadata/human_review_log_poc.json",
        "metadata/release_summary.json",
    ]
    try:
        api.delete_files(
            repo_id=args.repo_id,
            repo_type="dataset",
            delete_patterns=internal_paths,
            commit_message="Remove internal-only metadata from public dataset",
        )
    except Exception:
        pass
    api.upload_folder(
        repo_id=args.repo_id,
        repo_type="dataset",
        folder_path=str(args.release_dir),
        path_in_repo="data",
    )
    public_metadata_files = [
        "labels.json",
        "domains.json",
        "variations.json",
        "provenance_manifest.json",
    ]
    for filename in public_metadata_files:
        path = args.metadata_dir / filename
        if path.exists():
            api.upload_file(
                repo_id=args.repo_id,
                repo_type="dataset",
                path_or_fileobj=str(path),
                path_in_repo=f"metadata/{filename}",
            )
    api.upload_file(
        repo_id=args.repo_id,
        repo_type="dataset",
        path_or_fileobj=str(args.dataset_card),
        path_in_repo="README.md",
    )
    if args.license.exists():
        api.upload_file(
            repo_id=args.repo_id,
            repo_type="dataset",
            path_or_fileobj=str(args.license),
            path_in_repo="LICENSE",
        )
    print(
        json.dumps(
            {
                "repo_id": args.repo_id,
                "private": private,
                "published_as": user.get("name") if isinstance(user, dict) else str(user),
                "url": f"https://huggingface.co/datasets/{args.repo_id}",
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
