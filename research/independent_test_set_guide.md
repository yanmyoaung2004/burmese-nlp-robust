# Independent Human-Written Evaluation Set Guide

The plan (`plan.md` §6.3) requires a separate evaluation set of approximately **400–600
human-written Burmese examples** for RQ4. These examples must be written independently
of the synthetic generation pipeline and reviewed by Burmese speakers.

## Requirements

1. **Independence:** Write new examples from scratch. Do not copy or paraphrase
   synthetic records from `data/validated/full_human_verified.jsonl`.
2. **Balance:** Target roughly equal coverage across the 8 intents, 4 variations, and 6
   domains (e.g., ~50–75 examples per intent; ~100–150 per variation).
3. **Format:** Fill `research/independent_test_set_template.csv` or provide JSONL with
   the dataset schema fields:
   - `id` (e.g. `indep-000001`)
   - `text` (original Burmese, valid Unicode, no leading/trailing/double spaces)
   - `intent` (one of the 8 labels)
   - `variation` (one of the 4 variations)
   - `domain` (one of the 6 domains)
   - `source` = `human`
   - `generator_model` = empty / `None`
   - `semantic_group_id` (e.g. `indep-scenario-000001`; variants of the same scenario
     share a group)
   - `generation_version` = `human-v1`
   - `review_status` = `pending` initially, then `human_verified` after review
4. **Review:** Follow `research/annotation_guidelines.md`. If possible, have a second
   reviewer independently review a subset and report Cohen's kappa; otherwise disclose
   the single-reviewer limitation.

## Workflow

1. Read `research/independent_test_set_howto.md` for exact format/allowed values. Fill
   `research/independent_test_set_fillable.csv` (400 pre-structured rows, UTF-8, one
   example per row) or use `research/independent_test_set_template.csv` if starting from
   a blank sheet.
2. Validate and check independence/balance:
   ```powershell
   .venv\Scripts\python.exe scripts\validate_independent_test.py research\independent_test_set_template.csv --output data\independent_eval\independent_test_validated.jsonl --report data\independent_eval\validation_report.json
   ```
   The validator rejects overlaps with the synthetic dataset and reports balance across
   intents/variations/domains.
3. Record human review decisions using `scripts/apply_human_review.py` (with
   `--input data\independent_eval\independent_test_validated.jsonl --output
   data\independent_eval\independent_test_human_verified.jsonl`).
4. Evaluate saved models on the independent test set:
   ```powershell
   .venv\Scripts\python.exe scripts\run_independent_eval.py data\independent_eval\independent_test_human_verified.jsonl --models experiments\full_baselines\FacebookAI_xlm-roberta-base\E3_all_variations\seed_42\model experiments\full_baselines\google-bert_bert-base-multilingual-cased\E3_all_variations\seed_42\model --output-dir experiments\independent_eval
   ```

## Note on AI-generated drafts

An LLM-generated draft is **not** human-written. If any machine-authored candidates are
used as a starting point, keep them clearly labeled (e.g. `source: synthetic`,
`review_status: pending`) and do not claim they are the independently human-written test
set or use them to claim RQ4 without genuine human authorship and verification.
