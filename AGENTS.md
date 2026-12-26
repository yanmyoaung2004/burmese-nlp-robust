# AGENTS.md

## Repo State
- `plan.md` is the authoritative spec and execution plan for **BurmeseNLP-Robust** (synthetic Burmese intent-classification dataset, validation pipeline, evaluation framework, research paper). Follow its directory layout and exact identifiers.
- Research foundation done: `research/literature_review.md` + `.csv` (24 sources), `research_gap.md`, `methodology.md`, `annotation_guidelines.md`, `quality_report.md`, `report_draft.md` (finalized working paper with 24 references, tables, and figures in `research/figures/`; generated tables in `research/results_tables.md`).
- GitHub repo created and remote configured: `origin` -> https://github.com/yanmyoaung2004/burmese-nlp-robust (public). Data/citation: `dataset_card.md`, `CITATION.cff`, `LICENSE` (CC-BY-4.0).
- Full dataset stage done: 600 scenarios / 2,400 synthetic records (300 per intent, 600 per variation, 400 per domain) generated via 48 parallel cell batches + 8 PoC batches, validated (2,400/2,400, 600 complete groups, 0 duplicates), machine-reviewed (33 initial flags repaired and re-reviewed), then human-verified by the project owner as single reviewer (all 2,400 `human_verified`; final log `metadata/human_review_log.json`, PoC-only log preserved at `metadata/human_review_log_poc.json`). Split by `semantic_group_id` with intent stratification: `data/final/{train,validation,test}.jsonl` = 1,696 / 352 / 352 records (424 / 88 / 88 scenarios), balanced across all 8 intents and 4 variations; exported to `data/release/*.parquet` + `metadata/` (56 generation batches).
- Baseline experiments: PoC results in `experiments/poc_baselines/` (test n=32, 3 epochs, max_length 96), full-data E2/E3 in `experiments/full_baselines/`, and full-data E4 in `experiments/full_e4/` (test n=352, 1 epoch, max_length 64, batch 16, seed 42, CPU). Full test macro F1: XLM-R E2 0.0333 / E3 0.9305 / E4 0.5543; mBERT E2 0.2474 / E3 0.8654 / E4 0.6108; paired bootstrap E3−E2 XLM-R +0.8972, mBERT +0.6180. Second E3 seed (123) in `experiments/full_seed123/`: XLM-R 0.9687, mBERT 0.8421; two-seed mean 0.9496 / 0.8537. High E3 scores are synthetic-only in-distribution results, likely optimistic. Model checkpoints (`experiments/**/model/`) are gitignored (~1GB each).
- Published publicly on Hugging Face: https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust. Public parquet (`data/release_public`) contains only `id, text, intent, variation, domain, semantic_group_id`; public metadata contains only `labels.json`, `domains.json`, `variations.json` plus dataset card and CC-BY-4.0 LICENSE. Local `data/final`, `data/release`, and `metadata/` retain internal fields (`generator_model`, `generation_version`, `normalized_text`, `source`, `review_status`) and provenance/review logs; `scripts/publish_hf.py` defaults to the public view and deletes internal metadata from the HF repo.
- Human verification is complete for all 2,400 synthetic records and all 400 independent test records but is single-reviewer only (no second reviewer / Cohen's kappa; per-field rubric ratings not recorded). `research/Burmese_Synthetic_Pilot_400.csv` (legacy filename) is the independently human-authored 400-example test set (`source=human`, `generator_model=None`, `generation_version=human-v1`, IDs `indep-*`, semantic groups `indep-scenario-*`, all `human_verified` in `data/independent_eval/independent_test_human_verified.jsonl`; log `data/independent_eval/human_review_log.json`); kept separate from the public synthetic HF release. RQ4 eval in `experiments/independent_eval/`: E3 macro F1 XLM-R 0.5568, mBERT 0.4526 (worst variant: informal; vs synthetic in-distribution 0.9305 / 0.8654). Instruction-tuned baselines and multi-seed E2/E4 runs are still pending (E3 has seeds 42 and 123).

## Verified Commands
- Python 3.12 venv at `.venv` (deps from `requirements.txt`; exact pins in `requirements.lock.txt`; XLM-R/mBERT cached in `D:\hf_cache`):
  - Tests: `.venv\Scripts\python.exe -m pytest -q` (40 passing)
  - Rebuild validated PoC: `.venv\Scripts\python.exe scripts\process_poc.py` (reads `data/raw/poc_parts/*.jsonl`, writes `data/validated/poc_validated.jsonl` + report)
  - Rebuild validated full dataset: `.venv\Scripts\python.exe scripts\process_full.py` (merges `data/validated/poc_human_verified.jsonl` + `data/raw/full_parts/cell_*.jsonl` -> `data/validated/full_validated.jsonl` + report)
  - Apply reviews: `.venv\Scripts\python.exe scripts\apply_reviews.py <validated.jsonl> <review files...> --output <reviewed.jsonl> --report <report.json>` (preserves `human_verified` records)
  - Full generation metadata: `.venv\Scripts\python.exe scripts\build_full_metadata.py` (writes `data/raw/full_generation_metadata.jsonl` + combined `metadata/generation_metadata.jsonl`)
  - Quality report: `.venv\Scripts\python.exe scripts\build_quality_report.py` (pass full report paths + `--generation-metadata metadata/generation_metadata.jsonl --markdown-output research/full_quality_report.md` for full dataset)
  - Splits: `.venv\Scripts\python.exe scripts\build_splits.py data/validated/full_human_verified.jsonl --output-dir data/final --seed 42` (defaults to `--stratify-field intent`; current full split 1696/352/352)
  - Human review: `.venv\Scripts\python.exe scripts\apply_human_review.py --input <reviewed.jsonl> --output <human_verified.jsonl> --log metadata/human_review_log.json` (only run when a human actually reviewed the records; final full log covers 2,400 records, PoC-only log kept at `metadata/human_review_log_poc.json`)
  - Release: `.venv\Scripts\python.exe scripts\build_release.py`; human review sheet: `.venv\Scripts\python.exe scripts\export_human_review.py data/validated/full_human_verified.jsonl`
  - Baselines: `.venv\Scripts\python.exe scripts\run_baseline_experiments.py --conditions E2_standard E3_all_variations E4_standard_code_switched --epochs <n> --max-length <n> --batch-size <n> --output-dir experiments/<run>`
  - Evaluate predictions: `.venv\Scripts\python.exe scripts\evaluate_predictions.py <preds.jsonl> --output <report.json>`
  - Publish HF (private-first; requires `hf auth login` or `HF_TOKEN` in `.env`): `.venv\Scripts\python.exe scripts\publish_hf.py <username>/burmese-nlp-robust` (add `--public` after verification)
  - Independent test set: follow `research/independent_test_set_guide.md`; validate with `scripts/validate_independent_test.py`; evaluate saved models with `scripts/run_independent_eval.py`
  - Paper assets: `.venv\Scripts\python.exe scripts\build_paper_assets.py` (writes `research/results_tables.md` + `research/figures/*.png`); independent held-out eval is in `experiments/independent_eval/`
  - Audit: `.venv\Scripts\python.exe scripts\audit_dataset.py` (31 checks -> `research/technical_audit.md`)
  - Provenance manifest: `.venv\Scripts\python.exe scripts\build_provenance_manifest.py` -> `metadata/provenance_manifest.json` (public on HF)
  - Controlled equal-budget experiment: `scripts\build_matched_mixed_subset.py` builds `data/final/train_mixed_424.jsonl`; run condition `E5_balanced_mixed_424` (424 train records / 424 scenarios, matching E2 budget) -> `experiments/full_e5_matched/`
  - Second reviewer: `scripts\make_second_review_blind.py`, `scripts\compute_agreement.py` (Cohen's kappa; package in `research/second_reviewer_guide.md` / `research/second_review_blind_200.csv`)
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
- Every quality report/result table must come from actual runs; never invent metrics. Current full baseline results are single-seed, CPU-limited, synthetic-only, preliminary.
- Keep the independent human-written test set separate from synthetic data; do not claim RQ4 without it.
- Secrets belong in `.env`; never commit keys or put them in datasets. Publish HF dataset private-first.

## Gotchas
- `data/raw/*` and `data/processed/*` are gitignored; `data/validated/`, `data/final/`, `data/release/`, `metadata/` are tracked. `experiments/**/model/` is gitignored.
- Human review rubric and label/variation/domain ambiguity rules are in `research/annotation_guidelines.md`. Strict informal variants require colloquial markers (`ကွာ`/`ကွ`/`ဟ`), not just polite particles (`ဗျ`/`နော်`).
- `research/report_draft.md` and `README.md` contain the current actual results; update them from `experiments/poc_baselines/summary.json` if reruns change numbers.
