# AGENTS.md

## Repo State
- `plan.md` is the authoritative spec and execution plan for **BurmeseNLP-Robust** (synthetic Burmese intent-classification dataset, validation pipeline, evaluation framework, research paper). Read it before design/scope decisions; follow its directory layout and exact identifiers.
- Research foundation is done: `research/literature_review.md` + `.csv` (24 sources), `research_gap.md`, `methodology.md`, `annotation_guidelines.md`. Configs/prompts and the Python pipeline are scaffolded under `configs/`, `prompts/`, `src/`, `scripts/`, `tests/`.
- No synthetic dataset has been generated yet (no LLM credentials in `.env`); no experimental results exist. `data/` contents are gitignored.

## Verified Commands
- Python 3.12 virtualenv at `.venv` (dependencies from `requirements.txt`; exact installed versions in `requirements.lock.txt`):
  - Tests: `.venv\Scripts\python.exe -m pytest -q` (39 passing as of scaffold)
  - Validate JSONL: `.venv\Scripts\python.exe scripts\validate_dataset.py <input.jsonl> --output <accepted.jsonl> --report <report.json>`
  - Grouped splits: `.venv\Scripts\python.exe scripts\build_splits.py <validated.jsonl> --output-dir data/final`
  - Evaluate predictions: `.venv\Scripts\python.exe scripts\evaluate_predictions.py <preds.jsonl> --output <report.json>`
  - Generate PoC (~200 candidates for 50 scenarios): `.venv\Scripts\python.exe scripts\generate_poc.py --scenarios 50` (requires `LLM_BASE_URL`/`LLM_API_KEY`/`LLM_MODEL` in `.env`; `--provider mock` is plumbing-only and must not produce research data)
  - Fine-tune encoder: `.venv\Scripts\python.exe scripts\train_classifier.py --model-name ... --train-path ... --validation-path ... --output-dir ...`
- `transformers` is 5.x; ML imports in `src/evaluation/train.py` are lazy so core tests run without torch.

## Non-Negotiable Project Rules
- Scope is v1 Burmese intent classification only; do not add sentiment/NER/QA tasks or train a Burmese LLM.
- Follow staged workflow: proof of concept (~200 candidates) -> validation + human review -> scale. Do not bulk-generate before PoC passes review.
- Never overwrite original `text`; store NFC-normalized text separately (`normalized_text`). Do not inject invalid Unicode as a variation category. Unicode critical checks live in `src/processing/normalize.py`.
- `src/validation/schema.py` literals must stay in sync with `configs/{labels,domains,variations}.yaml` (enforced by `tests/test_schema.py`).
- Splits must be grouped by `semantic_group_id`; all variants of a scenario stay in one split. Never random-split variants.
- Semantic review (`src/validation/semantic.py`) uses an independent reviewer model and only sets `machine_reviewed`/`rejected`; never `human_verified`. LLM agreement is not proof of correctness.
- Generation metadata (provider, model, prompt version/hash, settings, timestamp, requested/accepted/rejected counts) is appended to `data/raw/generation_metadata.jsonl` per batch.
- Keep the independent human-written test set separate from synthetic data; do not claim real-world robustness (RQ4) without it.
- Every quality report/result table must be computed from actual runs; never invent metrics or claim unconfirmed contributions.
- Secrets belong in `.env` (see `.env.example`); never commit keys or put them in datasets. Publish HF dataset private-first.

## Gotchas
- `scripts/*.py` insert repo root into `sys.path`; run them from the repo root.
- `data/` and `.firecrawl/` are gitignored; `.venv/` is gitignored.
- Human review rubric and label/variation/domain ambiguity rules are in `research/annotation_guidelines.md`.
