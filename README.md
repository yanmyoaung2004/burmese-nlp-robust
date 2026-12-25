# BurmeseNLP-Robust

**A Synthetic Benchmark for Burmese Linguistic Variation and NLP Robustness**

Research project investigating how multilingual NLP models classify Burmese user intents
across Standard, Conversational, Code-switched, and Informal writing styles, and whether
synthetic variation-aware training improves robustness on independently written Burmese.

> **Status:** Proof-of-concept stage complete. The research foundation, dataset design,
> generation/validation/evaluation pipeline, a 200-record synthetic candidate set
> (50 scenarios; all 200 `human_verified` by the project owner as single reviewer),
> grouped splits, release artifacts, and preliminary XLM-R/mBERT baselines are done.
> No independent second reviewer / inter-annotator agreement exists, and an independent
> human-written test set is still pending. See `plan.md` for the full execution plan and
> `research/` for literature review, research gap, methodology, annotation guidelines,
> quality report, and draft paper.

## Project outputs

1. High-quality synthetic Burmese NLP dataset (v1: intent classification).
2. Automated data-generation and validation pipeline.
3. Reproducible model evaluation and benchmarking framework.
4. Research report documenting findings.

## Repository structure

```text
configs/        Label, domain, variation, and generation configuration
prompts/        Generation, variant-generation, and quality-review prompts
research/       Literature review, research gap, methodology, annotation guidelines
src/
  generation/   Provider abstraction and hierarchical generator
  processing/   Normalization, deduplication, grouped splitting
  validation/   Pydantic schema, structural, and semantic validation
  evaluation/   Metrics and robustness analysis
data/           raw / processed / validated / final (generated artifacts not committed)
experiments/    Experiment configs and outputs
scripts/        CLI entrypoints
tests/          Unit tests
```

## Task design (v1)

- **Task:** Single-label Burmese intent classification.
- **Intents (8):** `information_request`, `explanation_request`,
  `recommendation_request`, `comparison_request`, `help_request`, `complaint`,
  `opinion_expression`, `definition_request`.
- **Variations (4):** `standard`, `conversational`, `code_switched`, `informal`.
- **Domains (6):** `technology`, `education`, `daily_life`, `finance`, `shopping`,
  `travel`.
- **Initial candidate target:** 2,400 synthetic examples (600 per variation), subject to
  validation and human review.

Records use a Pydantic-validated schema with `semantic_group_id` linking stylistic
variants of the same scenario. Splits are group-based so variants never cross
train/validation/test.

## Setup

```powershell
uv venv --python 3.12 .venv
.venv\Scripts\activate
pip install -r requirements.txt
# For exact reproducibility use the pinned versions: pip install -r requirements.lock.txt
Copy-Item .env.example .env  # fill in provider credentials
```

## Proof-of-concept artifacts

- `data/validated/poc_validated.jsonl` — 200 schema/Unicode-valid candidates
- `data/validated/poc_reviewed.jsonl` — 200 `machine_reviewed` records (machine-review history)
- `data/validated/poc_human_verified.jsonl` — 200 `human_verified` records (final status)
- `data/validated/{validation_report,review_report,quality_report}.json`
- `metadata/human_review_log.json` — single-reviewer human verification log
- `data/final/{train,validation,test}.jsonl` — grouped stratified splits (136/32/32)
- `data/release/{train,validation,test}.parquet` — Hugging Face-ready splits
- `metadata/{labels,domains,variations,generation_metadata,release_summary}.json*`
- `research/quality_report.md`, `research/report_draft.md`,
  `research/human_review_sheet.csv` (blank review sheet for human annotators)
- `experiments/poc_baselines/` — baseline summaries, predictions, evaluation reports

### Preliminary PoC baseline results (test n = 32; seed 42; CPU; 3 epochs)

| Model | Condition | Test accuracy | Test macro F1 | Macro F1 95% bootstrap CI |
|---|---|---:|---:|---|
| XLM-RoBERTa-base | E2 standard only | 0.1250 | 0.0286 | [0.008, 0.050] |
| XLM-RoBERTa-base | E3 all variations | 0.3750 | 0.2658 | [0.150, 0.357] |
| mBERT | E2 standard only | 0.2500 | 0.1561 | [0.062, 0.236] |
| mBERT | E3 all variations | 0.4375 | 0.3514 | [0.232, 0.457] |

Paired bootstrap E3−E2 macro F1: XLM-R +0.2372 [0.1288, 0.3384]; mBERT +0.1953
[0.0387, 0.3479]. These are single-seed, small-sample, machine-reviewed-only results;
they are preliminary and do not establish real-world robustness (RQ4 untested).

## Pipeline commands

Verified entrypoints (40 tests passing):

```powershell
# Run tests
.venv\Scripts\python.exe -m pytest -q

# Merge/validate/dedupe PoC parts
.venv\Scripts\python.exe scripts\process_poc.py

# Apply independent machine reviews
.venv\Scripts\python.exe scripts\apply_reviews.py data/validated/poc_validated.jsonl data/raw/poc_reviews\review_part_*.jsonl data/raw/poc_reviews\review_repairs*.jsonl --output data/validated/poc_reviewed.jsonl --report data/validated/review_report.json

# Quality report, human-review sheet, grouped splits, release artifacts
.venv\Scripts\python.exe scripts\build_quality_report.py
.venv\Scripts\python.exe scripts\export_human_review.py data/validated/poc_reviewed.jsonl
.venv\Scripts\python.exe scripts\build_splits.py data/validated/poc_reviewed.jsonl --output-dir data/final --seed 42
.venv\Scripts\python.exe scripts\build_release.py

# Run baselines (E2 standard-only, E3 all-variations) for XLM-R and mBERT
.venv\Scripts\python.exe scripts\run_baseline_experiments.py --epochs 3 --max-length 96 --batch-size 8 --output-dir experiments/poc_baselines

# Generic tools
.venv\Scripts\python.exe scripts\validate_dataset.py <input.jsonl> --output <accepted.jsonl> --report <report.json>
.venv\Scripts\python.exe scripts\evaluate_predictions.py <preds.jsonl> --output <report.json>
.venv\Scripts\python.exe scripts\train_classifier.py --model-name <hf-model> --train-path data/final/train.jsonl --validation-path data/final/validation.jsonl --output-dir experiments/<run>
```

## Human verification status

All 200 PoC records are `human_verified` (reviewer: project owner; single reviewer;
decision: accept; logged in `metadata/human_review_log.json`). Machine review history
remains in `data/validated/poc_reviewed.jsonl` and `review_report.json`. No independent
second reviewer or Cohen's kappa is available; per-field rubric ratings were not recorded.
An independent human-written test set is still required for RQ4.

## Evaluations planned

- **Evaluation A:** synthetic held-out test.
- **Evaluation B:** independent human-written Burmese test set.
- **Baselines:** XLM-RoBERTa, mBERT, and an instruction-tuned model (checkpoint to be
  chosen after verifying tokenizer support, license, and hardware).
- **Conditions:** E1 no fine-tuning; E2 standard only; E3 all variations; E4 standard +
  code-switching; E5 standard + all variations.
- **Metrics:** accuracy, macro F1, per-class and per-variation metrics, confusion
  matrices, semantic-group consistency, confidence intervals, multiple seeds.

No results are reported yet; result tables must be populated only from actual runs.

## Known limitations and ethics

- Synthetic data does not represent all Myanmar speakers or regional Burmese varieties.
- Human verification is required; machine review and LLM agreement are not proof of
  correctness.
- Unicode normalization/corruption is kept separate from the four natural writing-style
  categories.
- The independent human test set must be written separately from the synthetic pipeline.

## Documentation

- `plan.md` — authoritative execution plan
- `research/literature_review.md` / `.csv` — 24 reviewed sources
- `research/research_gap.md` — documented gap and research questions
- `research/methodology.md` — full methodology
- `research/annotation_guidelines.md` — label/variation/domain decision rules
- `AGENTS.md` — instructions for OpenCode agents

## License

To be finalized before dataset publication.
