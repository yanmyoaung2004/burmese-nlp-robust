---
license: cc-by-4.0
language:
- my
- en
task_categories:
- text-classification
tags:
- burmese
- myanmar
- intent-classification
- code-switching
- linguistic-variation
- synthetic
- robustness
pretty_name: BurmeseNLP-Robust
size_categories:
- 1K<n<10K
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train.parquet
  - split: validation
    path: data/validation.parquet
  - split: test
    path: data/test.parquet
---

# BurmeseNLP-Robust

**A Synthetic Benchmark for Burmese Linguistic Variation and NLP Robustness**

**Zenodo DOI (v1.0.0):** [10.5281/zenodo.25653922](https://doi.org/10.5281/zenodo.25653922)  
**Concept DOI (all versions):** [10.5281/zenodo.25653921](https://doi.org/10.5281/zenodo.25653921)

## Dataset description

BurmeseNLP-Robust is a synthetic Burmese intent-classification benchmark for
evaluating multilingual NLP models across four writing-style variations:

- `standard` — conventional written Burmese
- `conversational` — natural everyday conversational Burmese
- `code_switched` — natural Burmese-English code-switching
- `informal` — informal/colloquial Burmese expressions

The dataset contains **2,400 records** from **600 semantic scenarios** (4 variants per
scenario), balanced across 8 intents (300 records each), 4 variations (600 records
each), and 6 domains (400 records each). All synthetic records are `human_verified` by
the project owner as a single reviewer. Separately, the independent 400-example
human-authored test set was blind second-reviewed on 200 examples by two additional
reviewers with 100% agreement with original labels (Cohen's kappa = 1.000).

## Research motivation

Burmese is a low-resource language with limited public NLP resources, and existing
benchmarks do not systematically evaluate intent classification under natural Burmese
writing-style variation. This benchmark is designed to study:

- **RQ1:** How accurately do multilingual NLP models classify Burmese user intents across
  different linguistic variations?
- **RQ2:** Which types of Burmese linguistic variation cause the greatest reduction in
  classification performance?
- **RQ3:** Can synthetic Burmese training data improve model robustness across linguistic
  variations?
- **RQ4:** Does training with synthetic data generalize to independently written,
  human-validated Burmese examples?

## Intended use

- Research on Burmese intent classification, code-switching, and linguistic robustness.
- Benchmarking multilingual encoders and instruction-tuned models on controlled writing
  styles.
- Training and evaluating variation-aware classification models.

**Out of scope:** sentiment analysis, NER, question answering, training a new Burmese
LLM, or treating this synthetic dataset as representative of all Myanmar speakers or
regional varieties.

## Dataset structure

- `data/train.parquet` — 1,696 records (424 scenarios)
- `data/validation.parquet` — 352 records (88 scenarios)
- `data/test.parquet` — 352 records (88 scenarios)
- `metadata/labels.json` — 8 intent labels and descriptions
- `metadata/domains.json` — 6 domains
- `metadata/variations.json` — 4 variation categories
- `metadata/provenance_manifest.json` — sanitized public provenance summary
  (generator/provider/prompt version, counts, validation, review procedure)

Detailed internal artifacts (`generation_metadata.jsonl`, review logs,
`release_summary.json`) are kept in the project's local artifacts and summarized in
`provenance_manifest.json`. All public synthetic records have `source=synthetic` and
`review_status=human_verified` (single reviewer).

### Record schema

| Field | Description |
|---|---|
| `id` | Unique ID (`mmir-000001` ... `mmir-002400`) |
| `text` | Original Burmese text (preserved unchanged) |
| `intent` | One of 8 intent labels |
| `variation` | One of 4 primary variation labels |
| `domain` | One of 6 domains |
| `semantic_group_id` | Links the 4 variants of the same scenario |

The public parquet files contain only these six fields. Full local artifacts retain
additional internal fields (`source`, `review_status`, `normalized_text`,
`generator_model`, `generation_version`) and batch-level provenance/review logs.

### Intent labels

`information_request`, `explanation_request`, `recommendation_request`,
`comparison_request`, `help_request`, `complaint`, `opinion_expression`,
`definition_request`.

### Domains

`technology`, `education`, `daily_life`, `finance`, `shopping`, `travel`.

## Generation methodology

Generation was hierarchical: canonical standard Burmese scenarios were produced per
intent/domain, then equivalent conversational, code-switched, and informal variants
were generated for each scenario sharing one `semantic_group_id`. Batches were produced
by separate generation sessions with explicit schema/variation rules, validated for
schema and Unicode correctness, independently machine-reviewed, and repaired when
flagged. A sanitized public provenance summary is provided in
`metadata/provenance_manifest.json`; full generation metadata is retained in the
project's local artifacts.

## Validation and human verification

- Structural/Unicode validation: 2,400/2,400 accepted, 0 rejected, 0 duplicates.
- All 600 semantic groups contain exactly one record per variation.
- Machine review initially flagged 49 records (16 PoC + 33 full cells); all were repaired
  and re-reviewed.
- Human verification: all 2,400 synthetic records `human_verified` by the project owner
  as a single reviewer (review log kept in the project's local artifacts). Per-field
  rubric ratings were not separately recorded for the synthetic data. The independent
  400-example human-authored test set had a blind 200-example second review by two
  additional reviewers: 200/200 intent and variation agreement, Cohen's kappa = 1.000
  (each reviewer and pairwise). This is a ceiling effect; 200/400 were second-reviewed.

## Splitting methodology

Splits are grouped by `semantic_group_id` (all four variants of a scenario stay in one
split) and stratified by `intent` so every split contains all 8 intents and all 4
variations. No semantic group appears in more than one split. Split sizes: 1,696 / 352 /
352 records (424 / 88 / 88 scenarios).

## Baseline results (actual runs; synthetic test n = 352; CPU; 1 epoch; max length 64; E3 has two seeds 42/123, others seed 42)

| Model | Condition | Training size | Accuracy | Macro F1 | 95% bootstrap CI |
|---|---|---:|---:|---:|---|
| XLM-RoBERTa-base | E2 standard only | 424 | 0.1278 | 0.0333 | [0.023, 0.046] |
| XLM-RoBERTa-base | E3 all variations | 1,696 | 0.9318 | 0.9305 | [0.902, 0.953] |
| XLM-RoBERTa-base | E4 standard + code-switched | 848 | 0.6278 | 0.5543 | [0.514, 0.587] |
| XLM-RoBERTa-base | E5 balanced mixed | 424 | 0.1307 | 0.0388 | [0.025, 0.058] |
| mBERT | E2 standard only | 424 | 0.3153 | 0.2474 | [0.207, 0.286] |
| mBERT | E3 all variations | 1,696 | 0.8693 | 0.8654 | [0.829, 0.899] |
| mBERT | E4 standard + code-switched | 848 | 0.6193 | 0.6108 | [0.562, 0.656] |
| mBERT | E5 balanced mixed | 424 | 0.2500 | 0.2047 | [0.171, 0.235] |

E3 per-variation macro F1 — XLM-R: standard 0.9073, conversational 0.9162,
code-switched 0.9424, informal 0.9564; mBERT: standard 0.7418, conversational 0.8840,
code-switched 0.9658, informal 0.8629.

Paired bootstrap E3−E2 macro F1: XLM-R +0.8972 [0.8658, 0.9258]; mBERT +0.6180
[0.5641, 0.6720]. A second E3 seed (123) gave macro F1 0.9687 for XLM-RoBERTa and
0.8421 for mBERT (two-seed means 0.9496 and 0.8537).

**Controlled equal-budget caveat:** E2 (424 standard records) and E3 (1,696 records)
differ in training budget. E5 (424 balanced mixed records from the same 424 scenarios
as E2) did not outperform E2 (XLM-R 0.0388 vs 0.0333; mBERT 0.2047 vs 0.2474; paired
differences include zero), while E3−E5 remains large. The E2→E3 gain therefore cannot be
attributed solely to variation coverage; training budget is a major confound.

These are synthetic-only in-distribution results and are likely optimistic; they do not
establish generalization to independently written human Burmese.

**External human-written evaluation:** an independent 400-example human-authored test
set was collected separately (not included in this repository), validated (0 overlap
with this dataset), and human-verified. On a blind stratified 200-example subset, two
additional independent reviewers matched the original labels on all 200 examples for
both intent and variation (Cohen's kappa = 1.000 each; pairwise = 1.000). On the test set,
E3 macro F1 drops to 0.5568 for XLM-RoBERTa and 0.4526 for mBERT (informal weakest:
0.4612 / 0.3414), demonstrating that synthetic in-distribution scores overstate
performance on independently written Burmese.

## Known limitations

- Synthetic data does not represent all Myanmar speakers or regional Burmese varieties.
- Human verification of the 2,400 synthetic records was performed by a single reviewer;
  no second review was performed on the synthetic records.
- The independent 400-example human-authored test set is kept separate from this
  repository; its labels were verified by the original annotator and second-reviewed for
  two additional reviewers on 200 examples (perfect agreement/ceiling effect), not all
  400. Performance drops substantially on it (E3 macro F1 0.5568 XLM-RoBERTa / 0.4526
  mBERT vs. synthetic in-distribution 0.9305 / 0.8654).
- Baseline experiments are CPU-limited: E3 has two seeds (42, 123), while E2/E4/E5 use
  seed 42 only; 1 epoch, max length 64, and no instruction-tuned baseline. The E2→E3
  gain is confounded by training budget; the controlled equal-budget E5 did not beat E2.
- Unicode corruption/normalization differences are intentionally kept separate from the
  four natural writing-style variation categories.

## Ethical considerations

- No personal or sensitive information is intentionally included.
- Synthetic data may contain generator biases; human verification does not eliminate
  all linguistic or cultural bias.
- Intended for research; users should validate suitability before deployment.

## License

CC-BY-4.0. See `LICENSE`.

## Citation

```bibtex
@dataset{aung_2026_burmese_nlp_robust,
  author       = {Yan Myo Aung},
  title        = {BurmeseNLP-Robust: A Synthetic Benchmark for Burmese Linguistic Variation and NLP Robustness},
  year         = {2026},
  publisher    = {Hugging Face},
  howpublished = {Hugging Face Datasets},
  url          = {https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust},
  doi          = {10.5281/zenodo.25653922},
  note         = {Concept DOI: 10.5281/zenodo.25653921; code and working paper: https://github.com/yanmyoaung2004/burmese-nlp-robust}
}
```

Please update the author list, paper title, and venue before formal submission.
