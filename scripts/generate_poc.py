"""Generate a small proof-of-concept batch (canonical examples + variants).

Do not scale up generation until the proof of concept passes validation and human review.
"""

from __future__ import annotations

import argparse
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.generation.generator import SyntheticGenerator  # noqa: E402
from src.generation.provider import (  # noqa: E402
    MockProvider,
    ProviderError,
    load_provider_from_config,
)
from src.utils import write_jsonl  # noqa: E402
from src.validation.schema import DOMAINS, INTENTS  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenarios",
        type=int,
        default=50,
        help="Number of canonical scenarios to generate (default: 50; ~200 records)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "raw" / "poc_candidates.jsonl",
    )
    parser.add_argument(
        "--provider",
        choices=["openai_compatible", "mock"],
        default=None,
        help="Override provider name from configs/generation.yaml",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=ROOT,
        help="Project root for resolving relative config/prompt paths",
    )
    args = parser.parse_args()

    if args.scenarios <= 0:
        parser.error("--scenarios must be positive")

    try:
        if args.provider == "mock":
            print(
                "WARNING: mock provider is for plumbing checks only; "
                "do not use its output as research data.",
                file=sys.stderr,
            )
            provider = MockProvider()
        else:
            provider = load_provider_from_config(
                args.base_dir / "configs" / "generation.yaml",
                role="provider",
                env_path=args.base_dir / ".env",
            )
    except ProviderError as exc:
        print(f"Provider configuration error: {exc}", file=sys.stderr)
        return 2

    generator = SyntheticGenerator(
        provider,
        base_dir=args.base_dir,
        metadata_path=args.base_dir / "data" / "raw" / "generation_metadata.jsonl",
    )

    pairs = list(product(INTENTS, DOMAINS))
    per_pair: dict[tuple[str, str], int] = {}
    for index in range(args.scenarios):
        pair = pairs[index % len(pairs)]
        per_pair[pair] = per_pair.get(pair, 0) + 1

    all_records = []
    canonical_records = []
    for (intent, domain), count in per_pair.items():
        result = generator.generate_canonical(
            intent=intent,
            domain=domain,
            count=count,
            batch_id=f"poc-base-{intent}-{domain}",
        )
        canonical_records.extend(result.records)
        all_records.extend(result.records)

    for canonical in canonical_records:
        result = generator.generate_variants(
            canonical, batch_id=f"poc-variants-{canonical.id}"
        )
        all_records.extend(result.records)

    write_jsonl(args.output, [record.model_dump() for record in all_records])
    print(
        f"Wrote {len(all_records)} records "
        f"({len(canonical_records)} canonical, "
        f"{len(all_records) - len(canonical_records)} variants) to {args.output}"
    )
    print(f"Metadata appended to {generator.metadata_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
