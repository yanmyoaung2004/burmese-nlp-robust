# Response to Technical Review

**Review basis:** external review of the public Hugging Face dataset and GitHub repository (December 26, 2026).
**Status:** Point-by-point response and actions taken. Items requiring GPU/compute remain explicitly marked pending; second-reviewer agreement and Zenodo DOI are complete.

## 1. E2/E3 comparison confounded by training budget — FIXED (design + control)

**Concern:** E2 standard-only (424 training records) vs E3 all variations (1,696 records)
changes both variation coverage and dataset size/steps.

**Action taken:**
- Built controlled equal-budget subset `data/final/train_mixed_424.jsonl`: **424 records
  from 424 distinct scenarios** (one variation per scenario), balanced **106 per
  variation** and **53 per intent** (`scripts/build_matched_mixed_subset.py`).
- Ran **E5 balanced mixed 424** for XLM-RoBERTa and mBERT with the same CPU settings
  (seed 42, 1 epoch, max_length 64, batch 16) (`experiments/full_e5_matched/`).
- Evaluated E5 on the synthetic test split and the independent human test set.

**Result:**
| Model | E2 (424 std) | E5 (424 balanced mixed) | E3 (1,696 all) |
|---|---:|---:|---:|
| XLM-R synthetic macro F1 | 0.0333 | 0.0388 | 0.9305 |
| mBERT synthetic macro F1 | 0.2474 | 0.2047 | 0.8654 |
| XLM-R independent macro F1 | 0.0531 | 0.0268 | 0.5568 |
| mBERT independent macro F1 | 0.0827 | 0.1115 | 0.4526 |

- Paired bootstrap E5−E2: XLM-R +0.0055 [−0.0111, 0.0230] (P better 0.710); mBERT
  −0.0427 [−0.0940, 0.0106] (P better 0.052). E3−E5 remains large (XLM-R +0.8918;
  mBERT +0.6607).
- **Revised conclusion:** at equal 424-example budget, balanced variation diversity did
  not improve over standard-only. The E2→E3 improvement is confounded by the 4× training
  budget/steps and cannot be attributed solely to variation coverage (RQ3 remains open).
- Paper, README, dataset card, and generated tables/figures updated to state this
  correction and remove the earlier overclaim.

## 2. Independent human evaluation needs stronger verification — COMPLETED (200-example blind second review)

**Concern:** single-reviewer verification; need second independent Burmese reviewer and
inter-annotator agreement.

**Action taken:**
- Created blind stratified 200-example package (25/intent, 50/variation; original labels
  withheld) and reviewer cheat sheet/guide.
- Two additional reviewers independently annotated the blind 200-example subset
  (`research/reviews/Reviewer2_Review_200.csv`, `Reviewer3_Review_200.csv`).
- Computed Cohen's kappa (`scripts/compute_agreement.py`):
  - Reviewer 2 vs original: intent 200/200, kappa **1.000**; variation 200/200, kappa **1.000**
  - Reviewer 3 vs original: intent 200/200, kappa **1.000**; variation 200/200, kappa **1.000**
  - Reviewer 2 vs Reviewer 3: 200/200, kappa **1.000** for both fields
  - 0 disagreements; adjudication not required; original labels unchanged.
- Reviewer notes recorded on 21/200 (R2) and 20/200 (R3) rows; full report in
  `research/reviewer_agreement_report.md`; JSONs in `data/independent_eval/`.
- Caveats documented: perfect-agreement ceiling effect; only 200 of 400 independent test
  examples were second-reviewed; reviewer qualifications/independence declarations should
  be recorded before publication.

## 3. Generation provenance not sufficiently public — FIXED

**Concern:** detailed provenance/review logs were local-only; public card lacked a
sanitized manifest and field mapping.

**Action taken:**
- Created `metadata/provenance_manifest.json` via
  `scripts/build_provenance_manifest.py`: sanitized provider/generator model, prompt
  versions, settings, batch counts, requested/accepted/rejected counts, validation
  procedure, split procedure, human-review procedure, public-column mapping
  (`source=synthetic` for all public synthetic records, `review_status=human_verified`),
  privacy note.
- Uploaded manifest to the public Hugging Face dataset (`metadata/provenance_manifest.json`)
  and updated the dataset card to reference it.
- Internal logs remain in local artifacts; no credentials or personal data are exposed.

## 4. Linguistic variation taxonomy needs more precision — PROPOSED; NOT RETROFITTED

**Concern:** broad variation labels hide sub-phenomena of code-switching and informal
Burmese.

**Action taken:**
- Wrote `research/taxonomy_v2_proposal.md` with detailed code-switching subtypes
  (technical-term insertion, English verb insertion, English NP, mixed grammar, clause
  alternation, transliteration, proper-name mixing), switching level, English token count,
  and informal/conversational feature multi-labels.
- Explicitly **did not add these fields retrospectively** to v1.0.0 without real review
  and annotation, as requested.
- Next step for v2 requires pilot annotation with two Burmese reviewers and per-subtype
  agreement before scaling.

## 5. Model experiments preliminary / presentation inconsistent — IMPROVED; SOME PENDING

**Action taken:**
- E3 now has two seeds: seed 42 (XLM-R 0.9305; mBERT 0.8654) and seed 123 (0.9687;
  0.8421); two-seed means 0.9496 / 0.8537 (`experiments/full_seed123/`).
- Paper/dataset card/distinguish seed-42 rows, two-seed E3, and single-seed E2/E4/E5
  explicitly; E4 notes budget confound.
- All reported tables preserve per-class and per-variation metrics and bootstrap CIs in
  `research/results_tables.md` and experiment evaluation JSONs.

**Pending:** three+ seeds for all conditions, instruction-tuned baseline (needs GPU/API),
hyperparameter tuning on validation data. CPU-only environment documented.

## 6. Repository and release improvements — DONE

- **Technical audit:** `scripts/audit_dataset.py` — **31/31 checks pass** (schema,
  Unicode, duplicates, group completeness, split leakage, parquet columns, independent
  test overlap), written to `research/technical_audit.md`.
- **CI:** `.github/workflows/ci.yml` runs tests, audit, and independent-test validation
  on push/PR.
- **Versioning:** `VERSION` = `1.0.0`, `CHANGELOG.md` added; v1.0.0 dataset frozen.
- **Zenodo:** GitHub release `v1.0.0` archived by Zenodo — version DOI
  [10.5281/zenodo.25653922](https://doi.org/10.5281/zenodo.25653922), concept DOI
  [10.5281/zenodo.25653921](https://doi.org/10.5281/zenodo.25653921); added to
  `CITATION.cff`, `README.md`, `dataset_card.md`, and the paper.
- **GitHub:** public repository at https://github.com/yanmyoaung2004/burmese-nlp-robust.
- **HF dataset:** public minimal-column release at
  https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust.

## Overall revised position

The external review was correct on the central methodological point. With the controlled
E5 experiment, the project no longer claims that synthetic variation-aware training
alone drives the E2→E3 gain. The strongest defensible findings are now:

1. A validated, balanced 2,400-record / 600-scenario synthetic Burmese variation benchmark
   with grouped intent-stratified splits.
2. Evidence that synthetic held-out performance is highly optimistic relative to an
   independently human-authored test set (E3 macro F1 drops from 0.931/0.865 to
   0.557/0.453).
3. Evidence that the E2→E3 gain is confounded by training budget: equal-budget E5 does
   not beat E2 (0.039 vs 0.033; 0.205 vs 0.247).

The dataset is frozen at v1.0.0; further evidence requires budget-matched multi-seed
experiments, an instruction-tuned baseline, a second independent Burmese reviewer, and
human-verified taxonomy v2 annotations.
