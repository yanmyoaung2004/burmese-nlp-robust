# BurmeseNLP-Robust

**A Synthetic Benchmark for Burmese Linguistic Variation and NLP Robustness**

**Hugging Face dataset (public):** https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust
**Source code:** https://github.com/yanmyoaung2004/burmese-nlp-robust
**Zenodo DOI (v1.0.0):** https://doi.org/10.5281/zenodo.25653922 (concept DOI: https://doi.org/10.5281/zenodo.25653921)

Research project investigating how multilingual NLP models classify Burmese user intents
across Standard, Conversational, Code-switched, and Informal writing styles, and whether
synthetic variation-aware training improves robustness on independently written Burmese.

> **Status:** Full synthetic dataset generated (600 scenarios / 2,400 records: 300 per
> intent, 600 per variation, 400 per domain), validated (2,400/2,400), machine-reviewed,
> and split into grouped stratified 1,696 / 352 / 352 train/validation/test sets. All
> 2,400 synthetic records are `human_verified` by the project owner as single reviewer
> (per-field rubric ratings not recorded for synthetic records). An independent
> 400-example human-authored test set is also collected and `human_verified`; two
> additional reviewers blind second-reviewed a stratified 200-example subset and matched
> all original intent/variation labels (Cohen's kappa = 1.000 each; pairwise = 1.000).
> RQ4 results show substantial degradation vs. same-pipeline synthetic scores, and the
> controlled equal-budget E5 experiment shows the E2→E3 gain is confounded by training
> budget. See `plan.md` for the full execution plan and `research/` for literature
> review, research gap, methodology, annotation guidelines, quality reports, reviewer
> agreement report, and draft paper.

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

## Dataset artifacts

- `data/validated/full_validated.jsonl` — 2,400 schema/Unicode-valid records (600 scenarios)
- `data/validated/full_reviewed.jsonl` — machine-review history (200 `human_verified` PoC + 2,200 `machine_reviewed`)
- `data/validated/full_human_verified.jsonl` — all 2,400 `human_verified` records (final status)
- `data/validated/full_validation_report.json`, `full_review_report.json`, `full_quality_report.json`
- `data/validated/poc_human_verified.jsonl` — 200 `human_verified` PoC records
- `data/validated/{validation_report,review_report,quality_report}.json` — PoC reports
- `metadata/human_review_log.json` — final single-reviewer human verification log (2,400 records)
- `metadata/human_review_log_poc.json` — earlier PoC-only human verification log (200 records)
- `metadata/provenance_manifest.json` — sanitized public provenance summary (uploaded to HF)
- `research/technical_audit.md` — 31/31 automated invariant checks passed (`scripts/audit_dataset.py`)
- `research/second_reviewer_guide.md` + `research/second_review_blind_200.csv` — blind 200-example second-reviewer package
- `scripts/compute_agreement.py` — Cohen's kappa intent/variation agreement + adjudication CSV
- `research/taxonomy_v2_proposal.md` — proposed finer-grained variation subtypes (not applied to v1)
- `CHANGELOG.md`, `VERSION` (1.0.0), `.zenodo.json`, `research/zenodo_release_guide.md`, `.github/workflows/ci.yml`
- `metadata/generation_metadata.jsonl` — 56 generation batches (8 PoC + 48 full cells)
- `data/final/{train,validation,test}.jsonl` — grouped stratified splits (1,696 / 352 / 352)
- `data/release/{train,validation,test}.parquet` — full local release splits (retain `generator_model`, `generation_version`)
- `data/release_public/{train,validation,test}.parquet` — public Hugging Face splits with only `id, text, intent, variation, domain, semantic_group_id` (2,400 total)
- `metadata/{labels,domains,variations,release_summary}.json`
- `research/full_quality_report.md`, `research/quality_report.md`, `research/report_draft.md`,
  `research/human_review_sheet.csv` (blank review sheet for human annotators)
- `research/independent_test_set_guide.md`, `research/independent_test_set_howto.md`,
  `research/independent_test_set_template.csv`, `research/independent_test_set_fillable.csv`
  — workflow/templates for the independent human-written evaluation set (RQ4)
- `NEXT_STEPS.md` — checklist of remaining manual/optional actions (arXiv submission, venue, declarations)
- `paper/main.tex`, `paper/references.bib`, `paper/acl_latex_overleaf.zip` — ACL/ARR-style
  LaTeX manuscript with 24 BibTeX references, figures, and anonymous-review toggle;
  compiled PDFs at `paper/main.pdf` (preprint) and `paper/main_anonymous.pdf`;
  arXiv-ready source at `paper/arxiv_source.zip` with upload steps in
  `paper/arxiv_submission_guide.md`
- `research/Burmese_Synthetic_Pilot_400.csv` — 400-example independent human-authored test set (legacy filename)
- `data/independent_eval/independent_test_human_verified.jsonl` — 400 `human_verified` independent test records
- `data/independent_eval/human_review_log.json`, `validation_report.json`
- `experiments/independent_eval/` — RQ4 evaluation results on the independent test set
- `dataset_card.md` + `LICENSE` (CC-BY-4.0) — Hugging Face dataset card and license
- `experiments/poc_baselines/` — PoC baseline summaries, predictions, evaluation reports
- `experiments/full_baselines/` — full-dataset baseline runs (E2/E3)
- `experiments/full_e4/` — full-dataset E4 (standard + code-switched) runs
- `experiments/full_e5_matched/` — controlled equal-budget E5 (424 balanced mixed records)
- `experiments/full_seed123/` — E3 seed-123 replication
- `experiments/independent_eval/` — E2/E3/E4/E5 on independent human test set
- `data/final/train_mixed_424.jsonl` — controlled E5 subset (424 records/424 scenarios, balanced variations)

### Full-dataset baseline results (test n = 352; seed 42; CPU; 1 epoch; max_length 64)

| Model | Condition | Test accuracy | Test macro F1 | Macro F1 95% bootstrap CI |
|---|---|---:|---:|---|
| XLM-RoBERTa-base | E2 standard only (424) | 0.1278 | 0.0333 | [0.023, 0.046] |
| XLM-RoBERTa-base | E3 all variations (1,696) | 0.9318 | 0.9305 | [0.902, 0.953] |
| XLM-RoBERTa-base | E4 standard + code-switched (848) | 0.6278 | 0.5543 | [0.514, 0.587] |
| XLM-RoBERTa-base | E5 balanced mixed (424) | 0.1307 | 0.0388 | [0.025, 0.058] |
| mBERT | E2 standard only (424) | 0.3153 | 0.2474 | [0.207, 0.286] |
| mBERT | E3 all variations (1,696) | 0.8693 | 0.8654 | [0.829, 0.899] |
| mBERT | E4 standard + code-switched (848) | 0.6193 | 0.6108 | [0.562, 0.656] |
| mBERT | E5 balanced mixed (424) | 0.2500 | 0.2047 | [0.171, 0.235] |

**Controlled comparison caveat:** E2 (424 records) and E3 (1,696 records) differ in
training budget. The equal-budget E5 control (424 balanced mixed records, same 424
scenarios) did **not** improve over E2 (XLM-R +0.0055 [−0.0111, 0.0230]; mBERT −0.0427
[−0.0940, 0.0106]), while E3−E5 remains large (XLM-R +0.8918; mBERT +0.6607). The E2→E3
gain therefore cannot be attributed solely to variation coverage; training budget is a
major confound. On the independent human test set E5 is also low (XLM-R 0.0268, mBERT
0.1115); E3 drops to 0.5568 / 0.4526.

Per-variation macro F1 (E3): XLM-R standard 0.9073, conversational 0.9162,
code-switched 0.9424, informal 0.9564; mBERT standard 0.7418, conversational 0.8840,
code-switched 0.9658, informal 0.8629. E4 per-variation (synthetic): XLM-R standard
0.6117, conversational 0.5440, code-switched 0.6484, informal 0.3772; mBERT 0.5844,
0.5189, 0.8544, 0.3941. PoC pilot results (n=32) are in `experiments/poc_baselines/`.

**Second-seed E3 (seed 123):** XLM-R macro F1 0.9687 / accuracy 0.9688; mBERT 0.8421 /
0.8466. Two-seed E3 mean macro F1: XLM-R **0.9496** (0.9305–0.9687), mBERT **0.8537**
(0.8421–0.8654).

These are synthetic-only, in-distribution results and likely optimistic; on the
independent human-written test set, E3 macro F1 drops to 0.5568 (XLM-R) and 0.4526
(mBERT), showing that synthetic held-out scores do not establish real-world robustness.
Also see `research/reviewer_response.md` for the honest methodological correction.

## Review follow-up commands

```powershell
# Automated dataset/split/release invariant audit -> research/technical_audit.md
.venv\Scripts\python.exe scripts\audit_dataset.py

# Sanitized public provenance manifest
.venv\Scripts\python.exe scripts\build_provenance_manifest.py

# Controlled equal-budget experiment: 424 balanced mixed examples (same budget as E2)
.venv\Scripts\python.exe scripts\build_matched_mixed_subset.py
.venv\Scripts\python.exe scripts\run_baseline_experiments.py --conditions E5_balanced_mixed_424 --epochs 1 --max-length 64 --batch-size 16 --seed 42 --output-dir experiments\full_e5_matched

# Second reviewer blind sheet and Cohen's kappa after annotation
.venv\Scripts\python.exe scripts\make_second_review_blind.py
.venv\Scripts\python.exe scripts\compute_agreement.py research\second_review_blind_200.csv --reference data\independent_eval\independent_test_human_verified.jsonl
```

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

## Independent human-written test set (RQ4)

Follow `research/independent_test_set_guide.md` and fill
`research/independent_test_set_template.csv`. Then:

```powershell
.venv\Scripts\python.exe scripts\validate_independent_test.py research\independent_test_set_template.csv --output data\independent_eval\independent_test_validated.jsonl --report data\independent_eval\validation_report.json
.venv\Scripts\python.exe scripts\apply_human_review.py --input data\independent_eval\independent_test_validated.jsonl --output data\independent_eval\independent_test_human_verified.jsonl --log data\independent_eval\human_review_log.json
.venv\Scripts\python.exe scripts\run_independent_eval.py data\independent_eval\independent_test_human_verified.jsonl --models experiments\full_baselines\FacebookAI_xlm-roberta-base\E3_all_variations\seed_42\model experiments\full_baselines\google-bert_bert-base-multilingual-cased\E3_all_variations\seed_42\model --output-dir experiments\independent_eval
```

## Hugging Face publication (private-first)

Requires authentication (`hf auth login` or `HF_TOKEN` in `.env`). After verifying the
release, publish:

```powershell
.venv\Scripts\python.exe scripts\publish_hf.py YOUR_USERNAME/burmese-nlp-robust
# After checking the private repo, publish publicly:
.venv\Scripts\python.exe scripts\publish_hf.py YOUR_USERNAME/burmese-nlp-robust --public
```

## Independent human-written test set (400 examples; human_verified)

`research/Burmese_Synthetic_Pilot_400.csv` (legacy filename) is an independently
human-authored 400-example test set (`source=human`, `generator_model=None`,
`generation_version=human-v1`, 0 overlap with the main dataset). All 400 records are
`human_verified` by the project owner (`data/independent_eval/independent_test_human_verified.jsonl`;
log `data/independent_eval/human_review_log.json`). Two additional identical blind
reviewers independently annotated a stratified 200-example subset; both agreed with
original labels on 200/200 intent and 200/200 variation (Cohen's kappa = **1.000** each;
pairwise kappa = **1.000**; no disagreements/adjudication needed; ceiling effect caveat;
200/400 second-reviewed). Details: `research/reviewer_agreement_report.md`.
Validation: 400/400, balanced across all intents/variations/domains. Evaluation
(`experiments/independent_eval/`):

| Model | E2 macro F1 | E3 macro F1 | E4 macro F1 |
|---|---:|---:|---:|
| XLM-RoBERTa-base | 0.0531 | 0.5568 | 0.3636 |
| mBERT | 0.0827 | 0.4526 | 0.2636 |

E3 per-variation macro F1: XLM-R standard 0.6575 / conversational 0.4998 /
code-switched 0.5606 / informal 0.4612; mBERT 0.4120 / 0.4806 / 0.5125 / 0.3414.
Informal is weakest under E3/E4. Performance drops substantially versus same-pipeline
synthetic test performance (XLM-R E3 0.9305 -> 0.5568; mBERT 0.8654 -> 0.4526).

## Human verification status

All 2,400 synthetic records are `human_verified` (reviewer: project owner; single
reviewer; decision: accept; logged in `metadata/human_review_log.json`). Machine review
history remains in `data/validated/full_reviewed.jsonl`, `full_review_report.json`,
`data/validated/poc_reviewed.jsonl`, and `review_report.json`. Per-field rubric ratings
were not recorded for the synthetic dataset, and no second review was performed on the
2,400 synthetic records. The independent human-written test set (400 examples) is kept
separate from the synthetic release and has second-reviewer agreement on a blind
200-example subset (Cohen's kappa = 1.000; two additional reviewers; ceiling effect).

## Evaluations planned

- **Evaluation A:** synthetic held-out test.
- **Evaluation B:** independent human-written Burmese test set (400 examples, human_verified; see RQ4 results above).
- **Baselines:** XLM-RoBERTa, mBERT, and an instruction-tuned model (checkpoint to be
  chosen after verifying tokenizer support, license, and hardware).
- **Conditions:** E1 no fine-tuning; E2 standard only; E3 all variations; E4 standard +
  code-switching; E5 controlled equal-budget balanced mixed 424 (same budget/scenarios as E2).
- **Metrics:** accuracy, macro F1, per-class and per-variation metrics, confusion
  matrices, semantic-group consistency, confidence intervals, multiple seeds.

No results are reported yet; result tables must be populated only from actual runs.

## Known limitations and ethics

- Synthetic data does not represent all Myanmar speakers or regional Burmese varieties.
- Human verification is required; machine review and LLM agreement are not proof of
  correctness.
- Unicode normalization/corruption is kept separate from the four natural writing-style
  categories.
- The independent human test set is kept separate from the synthetic pipeline and HF release; its original labels were second-reviewed on a blind 200/400 subset by two additional reviewers (perfect agreement; kappa = 1.000), while synthetic records remain single-reviewer verified.

## Documentation

- `plan.md` — authoritative execution plan
- `research/literature_review.md` / `.csv` — 24 reviewed sources
- `research/research_gap.md` — documented gap and research questions
- `research/methodology.md` — full methodology
- `research/annotation_guidelines.md` — label/variation/domain decision rules
- `AGENTS.md` — instructions for OpenCode agents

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

Update author list, paper title, and venue before formal submission.
