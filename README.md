# BurmeseNLP-Robust

**A Synthetic Benchmark for Burmese Linguistic Variation and NLP Robustness**

Research project investigating how multilingual NLP models classify Burmese user intents
across Standard, Conversational, Code-switched, and Informal writing styles, and whether
synthetic variation-aware training improves robustness on independently written Burmese.

> **Status:** Research foundation and dataset specification stage. No final dataset or
> experimental results exist yet. See `plan.md` for the full execution plan and
> `research/` for completed literature review, research gap, methodology, and annotation
> guidelines.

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

## Pipeline status and commands

Verified entrypoints (39 tests passing):

```powershell
# Run tests
.venv\Scripts\python.exe -m pytest -q

# Generate a small proof-of-concept batch (~200 candidates for 50 scenarios)
# Requires LLM_BASE_URL / LLM_API_KEY / LLM_MODEL in .env
.venv\Scripts\python.exe scripts\generate_poc.py --scenarios 50

# Validate records (structural + Unicode checks)
.venv\Scripts\python.exe scripts\validate_dataset.py data/raw/poc_candidates.jsonl --output data/validated/poc_validated.jsonl --report data/validated/validation_report.json

# Create grouped train/validation/test splits
.venv\Scripts\python.exe scripts\build_splits.py data/validated/poc_validated.jsonl --output-dir data/final

# Evaluate prediction records (JSONL/CSV with y_true, y_pred, variation)
.venv\Scripts\python.exe scripts\evaluate_predictions.py predictions.jsonl --output data/evaluation_report.json

# Fine-tune an encoder baseline
.venv\Scripts\python.exe scripts\train_classifier.py --model-name FacebookAI/xlm-roberta-base --train-path data/final/train.jsonl --validation-path data/final/validation.jsonl --output-dir experiments/xlmr_standard
```

No synthetic data has been generated yet because provider credentials are not configured
in `.env`; the pipeline has been verified with unit tests and mock providers.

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
