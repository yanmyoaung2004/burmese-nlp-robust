# AGENTS.md

## Repo State
- `plan.md` is the authoritative spec and execution plan for **BurmeseNLP-Robust** (synthetic Burmese intent-classification dataset, validation pipeline, evaluation framework, research paper). Follow its directory layout and exact identifiers.
- Research foundation done: `research/literature_review.md` + `.csv` (24 sources), `research_gap.md`, `methodology.md`, `annotation_guidelines.md`, `quality_report.md`, `report_draft.md`.
- PoC stage done: 50 scenarios / 200 synthetic candidates generated in parallel subagent batches, validated (200/200), machine-reviewed (200), then human-verified by the project owner as single reviewer (all 200 `human_verified`; log in `metadata/human_review_log.json`). Split by `semantic_group_id` with intent stratification (`data/final/{train,validation,test}.jsonl`: 136/32/32), exported to `data/release/*.parquet` + `metadata/`.
- Baseline experiments done: `experiments/poc_baselines/summary.json`, `comparison.md`, `paired_comparison.json`, plus per-run `test_predictions.jsonl` / `test_evaluation.json`. Model checkpoints (`experiments/**/model/`) are gitignored (~1GB each).
- Human verification is single-reviewer only (no second reviewer / Cohen's kappa; per-field rubric ratings not recorded). Independent human-written test set, scaling to 2,400, and publication are still pending. No RQ4 / real-world robustness claim is allowed yet.

## Verified Commands
- Python 3.12 venv at `.venv` (deps from `requirements.txt`; exact pins in `requirements.lock.txt`; XLM-R/mBERT cached in `D:\hf_cache`):
  - Tests: `.venv\Scripts\python.exe -m pytest -q` (40 passing)
  - Rebuild validated PoC: `.venv\Scripts\python.exe scripts\process_poc.py` (reads `data/raw/poc_parts/*.jsonl`, writes `data/validated/poc_validated.jsonl` + report)
  - Apply reviews: `.venv\Scripts\python.exe scripts\apply_reviews.py data/validated/poc_validated.jsonl <review files...> --output data/validated/poc_reviewed.jsonl --report data/validated/review_report.json`
  - Quality report: `.venv\Scripts\python.exe scripts\build_quality_report.py`
  - Splits: `.venv\Scripts\python.exe scripts\build_splits.py data/validated/poc_human_verified.jsonl --output-dir data/final --seed 42` (defaults to `--stratify-field intent`)
  - Human review: `.venv\Scripts\python.exe scripts\apply_human_review.py` (writes `data/validated/poc_human_verified.jsonl` + `metadata/human_review_log.json`; only run when a human actually reviewed the records)
  - Release: `.venv\Scripts\python.exe scripts\build_release.py`; human review sheet: `.venv\Scripts\python.exe scripts\export_human_review.py data/validated/poc_human_verified.jsonl`
  - Baselines: `.venv\Scripts\python.exe scripts\run_baseline_experiments.py --epochs 3 --max-length 96 --batch-size 8 --output-dir experiments/poc_baselines`
  - Evaluate predictions: `.venv\Scripts\python.exe scripts\evaluate_predictions.py <preds.jsonl> --output <report.json>`
- `transformers` is 5.x; ML imports in `src/evaluation/{train,predict}.py` are lazy so core tests run without torch. CPU training is slow (~4 min per E3 run at max_length 96).
- `scripts/*.py` insert repo root into `sys.path`; run from repo root.

## Non-Negotiable Project Rules
- Scope is v1 Burmese intent classification only; do not add sentiment/NER/QA tasks or train a Burmese LLM.
- Follow staged workflow: PoC -> human review -> scale. Do not bulk-generate before PoC passes review.
- Never overwrite original `text`; store NFC-normalized text separately (`normalized_text`). Do not inject invalid Unicode as a variation category.
- `src/validation/schema.py` literals must stay in sync with `configs/{labels,domains,variations}.yaml` (test enforced).
- Splits must be grouped by `semantic_group_id`; all variants of a scenario stay in one split. Current split stratifies groups by `intent` so every split has all 8 intents.
- Semantic/machine review (`src/validation/semantic.py`, `scripts/apply_reviews.py`) only sets `machine_reviewed`/`rejected`; never `human_verified`. `human_verified` only comes from `scripts/apply_human_review.py` after real human review. Machine reviewer used separate subagent sessions of the same model family — not an independent model; document this limitation.
- Generation metadata (provider, model, prompt version, settings, timestamp, requested/accepted/rejected counts) is recorded in `data/raw/generation_metadata.jsonl` and copied to `metadata/`.
- Every quality report/result table must come from actual runs; never invent metrics. Current baseline results are single-seed, n=32 test, preliminary.
- Keep the independent human-written test set separate from synthetic data; do not claim RQ4 without it.
- Secrets belong in `.env`; never commit keys or put them in datasets. Publish HF dataset private-first.

## Gotchas
- `data/raw/*` and `data/processed/*` are gitignored; `data/validated/`, `data/final/`, `data/release/`, `metadata/` are tracked. `experiments/**/model/` is gitignored.
- Human review rubric and label/variation/domain ambiguity rules are in `research/annotation_guidelines.md`. Strict informal variants require colloquial markers (`ကွာ`/`ကွ`/`ဟ`), not just polite particles (`ဗျ`/`နော်`).
- `research/report_draft.md` and `README.md` contain the current actual results; update them from `experiments/poc_baselines/summary.json` if reruns change numbers.
