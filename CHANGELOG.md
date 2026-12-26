# Changelog

## Unreleased — review follow-up (2026-12-26)

### Added
- Controlled equal-budget E5 (424 balanced mixed records / 424 scenarios) for XLM-R and
  mBERT, with synthetic and independent human-test evaluations.
- Sanitized public provenance manifest (`metadata/provenance_manifest.json`).
- Automated dataset audit (`scripts/audit_dataset.py`; 31 checks) and
  `research/technical_audit.md`.
- Blind 200-example second-reviewer package and Cohen's kappa/adjudication script.
- Completed independent second review by two additional reviewers on the blind
  200-example subset: 100% agreement with original intent and variation labels
  (Cohen's kappa 1.000 each; pairwise 1.000; no disagreements/adjudication;
  `research/reviewer_agreement_report.md`).
- Taxonomy v2 proposal (not retrofitted to v1 data).
- GitHub Actions CI, `VERSION` 1.0.0, `.zenodo.json`, Zenodo release guide, and
  `research/reviewer_response.md`.
- Zenodo archival of GitHub release `v1.0.0`: version DOI
  `10.5281/zenodo.25653922` (concept DOI `10.5281/zenodo.25653921`).
- ACL/ARR-style LaTeX manuscript (`paper/main.tex`, `references.bib`, official ACL
  style files, figures, compiled preprint/anonymous PDFs, Overleaf zip).
- arXiv-ready source bundle (`paper/arxiv_source.zip`) and upload guide
  (`paper/arxiv_submission_guide.md`); submission requires the owner's arXiv account.
- Polished preprint wording (removed "project owner"/internal-draft phrasing).
- `NEXT_STEPS.md` handoff checklist for arXiv submission and optional confirmations.

### Corrected
- **E2 vs E3 confound:** E2 (424 records) and E3 (1,696 records) differ in training
  budget. E5 equal-budget balanced mixed training did **not** beat E2 (synthetic macro
  F1: XLM-R 0.0388 vs 0.0333; mBERT 0.2047 vs 0.2474; independent: 0.0268 vs 0.0531;
  0.1115 vs 0.0827). Claims that E2→E3 gains are due to variation coverage alone were
  removed/qualified; RQ3 remains open pending budget-matched controls.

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
- The 2,400 synthetic records were verified by a single reviewer; the independent test
  set had two additional reviewers on a blind 200/400 subset (perfect agreement; kappa
  1.000; ceiling effect).
- No independently trained reviewer model; machine review was assistive.
- CPU-limited experiments (1 epoch, max length 64, batch 16); no instruction-tuned
  baseline; multi-seed coverage is limited to E3 (seeds 42 and 123).
- Independent test set is not included in the public synthetic dataset release.

### Planned / v1.1+
- Run multi-seed E2/E4/E5 and compute-matched equal-step controls (E5 seed 42 completed;
  see Unreleased entry).
- Complete second-reviewer annotation and agreement report.
- Expand taxonomy annotations after independent linguistic verification.
- Instruction-tuned baseline (Qwen / SEA-LION) on GPU.
- Zenodo DOI and tagged release.
