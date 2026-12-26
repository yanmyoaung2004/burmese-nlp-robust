# Changelog

## 1.0.0 — 2026-12-26

### Added
- Synthetic Burmese intent-classification dataset: 2,400 records, 600 scenarios,
  8 intents, 4 writing-style variations, 6 domains, with `semantic_group_id`.
- Grouped, intent-stratified splits: 1,696 train / 352 validation / 352 test records.
- Reproducible generation/validation/review/splitting/evaluation pipeline and tests
  (40 passing).
- Single-reviewer human verification of the synthetic dataset (2,400 records) and
  independent human-authored test set (400 records).
- Full baseline experiments for XLM-RoBERTa-base and mBERT (E2, E3, E4), E3 second seed
  (123), and independent-test evaluation (RQ4).
- Public Hugging Face release with minimal public columns and metadata:
  https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust
- Public code repository: https://github.com/yanmyoaung2004/burmese-nlp-robust
- Research documentation, quality reports, results tables, figures, paper draft, and
  sanitized `metadata/provenance_manifest.json`.
- Second-reviewer blind 200-example package and Cohen's kappa script.
- Taxonomy v2 proposal (not applied to v1 data).
- Automated dataset audit (`scripts/audit_dataset.py`) and GitHub Actions CI.

### Known limitations
- Human verification is single-reviewer only; no second reviewer or Cohen's kappa yet.
- No independently trained reviewer model; machine review was assistive.
- CPU-limited experiments (1 epoch, max length 64, batch 16); no instruction-tuned
  baseline; multi-seed coverage is limited to E3 (seeds 42 and 123).
- Independent test set is not included in the public synthetic dataset release.

### Planned / v1.1+
- Apply controlled equal-budget variation experiments (E5 balanced mixed 424) and
  multi-seed E2/E4 runs.
- Complete second-reviewer annotation and agreement report.
- Expand taxonomy annotations after independent linguistic verification.
- Instruction-tuned baseline (Qwen / SEA-LION) on GPU.
- Zenodo DOI and tagged release.
