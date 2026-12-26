# Evaluating Linguistic Robustness in Burmese NLP: A Synthetic Benchmark for Code-Switching and Orthographic Variation

**Author:** Yan Myo Aung (project owner)
**Year:** 2026
**Keywords:** Burmese NLP, Myanmar, intent classification, code-switching, linguistic variation, synthetic data, robustness, benchmark

> **Draft status (2026-12-25):** Working paper draft (all reported numbers are actual
> pipeline outputs). Dataset construction, validation, machine-review, single-reviewer
> human verification of all 2,400 synthetic records, human verification of the
> 400-example independent human-authored test set plus blind 200-example second review
> by two additional reviewers (Cohen's kappa = 1.000 for intent and variation), full-data
> baseline results, and RQ1–RQ4 analysis are included. The synthetic 2,400 records remain
> single-reviewer verified. Author name/affiliation and venue formatting should be
> confirmed before submission.

## Abstract

Burmese (Myanmar) is a low-resource language with limited NLP resources, and existing
benchmarks do not systematically evaluate how multilingual models handle natural
linguistic variation in user intent classification. We present **BurmeseNLP-Robust**, a
synthetic benchmark design for Burmese intent classification across four primary
variations (Standard, Conversational, Burmese-English code-switched, and Informal) and
six domains. The benchmark uses eight intent categories, links equivalent variants via
semantic group IDs, enforces stratified group-based splits to prevent scenario leakage,
and includes a reproducible generation, validation, and evaluation pipeline. The full
dataset contains 2,400 synthetic records (600 scenarios; 300 records per intent, 600 per
variation, 400 per domain) that passed structural/Unicode validation, normalized
deduplication, independent machine review, and human verification by the project owner
as a single reviewer. The independent 400-example human-authored test set was additionally
second-reviewed on a blind 200-example subset by two additional reviewers, who matched
all original intent and variation labels (Cohen's kappa = 1.000 each; pairwise = 1.000).
On the grouped synthetic test split
(n=352), training with all four variations (E3; 1,696 records) achieved macro F1 of 0.931
for XLM-RoBERTa and 0.865 for mBERT (seed 42; two-seed means 0.950 and 0.854), versus
0.033 and 0.247 for standard-only training (E2; 424 records) in CPU runs. However, a
controlled equal-budget experiment (E5; 424 balanced mixed records from 424 scenarios)
did not outperform E2 (macro F1 0.039 vs 0.033 for XLM-RoBERTa; 0.205 vs 0.247 for
mBERT), showing that the E2→E3 gain is confounded by the 4× training budget. On the
independent human-authored, human-verified test set (400 examples), E3 macro F1 drops to
0.557 (XLM-RoBERTa) and 0.453 (mBERT), with informal and conversational styles weakest.
Multiple seeds, equal-step/budget controls, and instruction-tuned baselines remain
future work.

## 1. Introduction

Burmese speakers express the same intent differently across formal writing, everyday
conversation, code-switching with English, and informal chat styles. Multilingual NLP
models may degrade under such variation, but existing Burmese resources focus on other
tasks or standard monolingual text: myXNLI extends NLI to Myanmar (Htet & Dras, 2025),
BURMESE-SAN evaluates LLMs on seven broad subtasks (Aung et al., 2026), and resources
such as myPOS and myNER target POS tagging and named entity recognition (Htike et al.,
2017; Thant et al., 2025). Burmese-English code-switching resources are scarce and either
unlabeled (Heinn, 2026) or speech-only (Aye et al., 2025).

This project asks four research questions:
- **RQ1:** How accurately do multilingual NLP models classify Burmese user intents across
  different linguistic variations?
- **RQ2:** Which types of Burmese linguistic variation cause the greatest reduction in
  classification performance?
- **RQ3:** Can synthetic Burmese training data improve model robustness across linguistic
  variations?
- **RQ4:** Does training with synthetic data generalize to independently written,
  human-validated Burmese examples?

## 2. Related Work

Burmese pre-trained encoders include MyanmarBERT (Win & Pa Pa, 2021), Burmese BERT/ELECTRA
(Jiang et al., 2021), and MyanBERTa (Hlaing & Pa Pa, 2022). Evaluation resources include
myXNLI with community construction plus expert verification (Htet & Dras, 2025) and
BURMESE-SAN (Aung et al., 2026). Burmese sentence classification datasets exist for hate
speech, news classification, and ethnic language identification (Thu et al., 2025), but
not for a controlled intent taxonomy across writing styles.

Code-switching benchmarks such as GLUECoS (Khanuja et al., 2020) and LinCE (Aguilar et
al., 2020) do not cover Burmese, and prior work shows multilingual models do not
automatically handle code-switching well (Winata et al., 2021). Synthetic data can help
low-resource classification and translation (Pecher et al., 2026; de Gibert et al., 2025;
Panahi et al., 2026), while multilingual robustness studies show noise and typographical
errors disproportionately affect lower-resource languages (Zhao et al., 2026; Stickland
et al., 2023). Our project separates Unicode normalization/corruption from natural writing
style variation and evaluates variation-aware training with human verification as a
prerequisite for real-world claims.

## 3. Dataset Construction

### 3.1 Taxonomy and schema

The dataset uses eight intents (`information_request`, `explanation_request`,
`recommendation_request`, `comparison_request`, `help_request`, `complaint`,
`opinion_expression`, `definition_request`), four primary variations (`standard`,
`conversational`, `code_switched`, `informal`), and six domains (`technology`,
`education`, `daily_life`, `finance`, `shopping`, `travel`). Each record follows a
Pydantic-enforced schema with `id`, `text`, `intent`, `variation`, `domain`, `source`,
`generator_model`, `semantic_group_id`, `generation_version`, and `review_status`.
Original `text` is preserved; NFC-normalized text is stored separately.

Ambiguous label boundaries (e.g., `information_request` vs `explanation_request` vs
`definition_request`, and `complaint` vs `opinion_expression`) are governed by
`research/annotation_guidelines.md`.

### 3.2 Generation

The proof of concept targeted 50 semantic scenarios (200 records); after single-reviewer
human verification it was scaled to the full target of 600 scenarios / 2,400 records.
The full dataset is balanced: 300 records per intent (75 scenarios × 4 variations), 600
records per variation, and 400 records per domain (100 scenarios × 4). Generation used
48 parallel intent×domain cell batches (plus the original 8 PoC batches) with each batch
validated for schema, Unicode, duplicate text, and semantic-group completeness. Across
all 600 semantic groups, every group contains exactly one standard, conversational,
code-switched, and informal variant. All 2,400 records passed structural/Unicode
validation and normalization deduplication. Machine review initially flagged 49 records
(16 in the PoC + 33 in the full cells), all of which were repaired and re-reviewed.
Human verification was completed by the project owner as a single reviewer for all
2,400 records (`human_verified`).

### 3.3 Validation and review pipeline

Validation checks include Pydantic schema enforcement, duplicate ID detection, Unicode
checks (replacement characters, control/format/surrogate code points, unexpected
whitespace, Myanmar script presence, leading combining marks), exact/normalized
deduplication, and optional semantic near-duplicate detection. Machine review uses a
separate reviewer prompt/session and sets only `machine_reviewed` or `rejected`; it never
sets `human_verified`. Human review follows the rubric in
`research/annotation_guidelines.md` (naturalness, intent correctness, variation
correctness, meaning preservation, final decision). The project owner reviewed all
2,400 synthetic records (first the 200-record PoC subset, then the full set) and accepted
them as a single reviewer (`human_verified`; logs in `metadata/human_review_log.json`
and `metadata/human_review_log_poc.json`); the synthetic records remain single-reviewer
verified. Separately, 200 of the 400 independent test examples were blind second-reviewed
by two additional reviewers (Section 5.4; Cohen's kappa = 1.000). The public Hugging Face
release exposes only the six essential columns
(`id`, `text`, `intent`, `variation`, `domain`, `semantic_group_id`); internal fields
(`source`, `review_status`, `normalized_text`, `generator_model`, `generation_version`)
and provenance/review logs remain local.

### 3.4 Splitting

Splits are group-based by `semantic_group_id` using scikit-learn `GroupShuffleSplit`,
keeping all variants of a scenario in the same split. The planned synthetic split ratio is
70% train / 15% validation / 15% test. An independently human-authored 400-example test
set was collected separately (`data/independent_eval/independent_test_human_verified.jsonl`)
and is not part of the synthetic generation pipeline or public synthetic release.

## 4. Methodology

### 4.1 Models

We fine-tune two multilingual encoders: XLM-RoBERTa-base (Conneau et al., 2020) and
mBERT (Devlin et al., 2019). Instruction-tuned baselines (e.g., Qwen3; Yang et al.,
2025; SEA-LION; Ng et al., 2025) were planned but not run because the available compute
was CPU-only; they remain future work.

### 4.2 Training conditions

| ID | Training data |
|---|---|
| E1 | No fine-tuning / zero-shot baseline (not run; needs an instruction-tuned model or documented protocol) |
| E2 | Synthetic standard Burmese only |
| E3 | Synthetic examples across all variations |
| E4 | Standard Burmese + code-switching (848 records) |
| E5 | Controlled equal-budget balanced mixed 424 records (424 scenarios; 106 per variation, 53 per intent) |

All reported full-data runs use seed 42, 1 epoch, max sequence length 64, batch size 16,
and CPU training, except the E3 seed-123 replication in `experiments/full_seed123/`.

**Controlled comparison design.** E2 uses 424 records from 424 scenarios (standard only).
E3 uses all 1,696 training records (4× budget). To isolate variation coverage from
training budget, E5 uses the same 424-example budget and 424 distinct scenarios as E2,
selecting one variation per scenario balanced across the four variations and intents
(`data/final/train_mixed_424.jsonl`). Any difference between E2 and E5 is therefore not
explained by training-set size or scenario count.

### 4.3 Metrics and statistics

Metrics include accuracy, macro precision/recall/F1, per-class metrics, per-variation
macro F1, confusion matrices, semantic-group consistency, bootstrap confidence intervals,
paired bootstrap comparisons, and multiple random seeds where feasible. Evaluation
includes synthetic held-out test (Evaluation A) and the independent human-authored
human-verified test set (Evaluation B, 400 examples).

## 5. Results

Results below come from actual validation, review, and evaluation artifacts
(`data/validated/`, `experiments/`). Complete generated tables are in
`research/results_tables.md` and figures in `research/figures/`. Synthetic held-out
results (Evaluation A) are in-distribution and likely optimistic; the independent human
test results (Evaluation B) are the primary evidence for RQ4.

### 5.1 Dataset validation results

Actual pipeline output for the full 600-scenario / 2,400-record dataset:
- Raw candidate records: 2,400
- Structurally/Unicode-valid records: 2,400 (0 rejected, 0 warnings)
- Duplicate records removed (exact + normalized): 0
- Semantic groups: 600 (all complete, 4 variations each)
- Per variation: 600 standard, 600 conversational, 600 code-switched, 600 informal
- Per intent: 300 each across 8 intents; per domain: 400 each across 6 domains
- Machine review: 2,200 new records reviewed (33 initial flags repaired and re-reviewed)
- Human verification: all 2,400 synthetic records `human_verified` (project owner,
  single reviewer); independent test set 400 `human_verified` + blind 200-example
  second review by two additional reviewers (kappa = 1.000)
- Grouped stratified split: 1,696 train / 352 validation / 352 test records (424 / 88 /
  88 scenarios), balanced across all 8 intents and 4 variations in every split

![Dataset distribution by intent and domain](figures/fig4_dataset_distribution.png)

*Figure 1. Dataset balance across intents and domains (2,400 synthetic records).*

### 5.2 Model results

**Full-dataset runs** used the grouped stratified split (1,696 train / 352 validation /
352 test records; 424 / 88 / 88 scenarios; all 8 intents and 4 variations in each
split). Settings: seed 42, 1 epoch, max length 64, batch size 16, CPU training, single
seed. Metrics below are computed from actual test predictions
(`experiments/full_baselines/summary.json`).

**Overall full test results (n = 352):**

| Model | Condition | Accuracy | Macro precision | Macro recall | Macro F1 | Macro F1 95% bootstrap CI |
|---|---|---:|---:|---:|---:|---|
| XLM-RoBERTa-base | E2 standard only | 0.1278 | 0.0574 | 0.1278 | 0.0333 | [0.023, 0.046] |
| XLM-RoBERTa-base | E3 all variations | 0.9318 | 0.9408 | 0.9318 | 0.9305 | [0.902, 0.953] |
| XLM-RoBERTa-base | E4 standard + code-switched | 0.6278 | 0.6662 | 0.6278 | 0.5543 | [0.514, 0.587] |
| XLM-RoBERTa-base | E5 balanced mixed 424 | 0.1307 | 0.1407 | 0.1307 | 0.0388 | [0.025, 0.058] |
| mBERT | E2 standard only | 0.3153 | 0.3581 | 0.3153 | 0.2474 | [0.207, 0.286] |
| mBERT | E3 all variations | 0.8693 | 0.8730 | 0.8693 | 0.8654 | [0.829, 0.899] |
| mBERT | E4 standard + code-switched | 0.6193 | 0.6901 | 0.6193 | 0.6108 | [0.562, 0.656] |
| mBERT | E5 balanced mixed 424 | 0.2500 | 0.3246 | 0.2500 | 0.2047 | [0.171, 0.235] |

**Per-variation macro F1 (full test set, 88 records per variation):**

| Model | Condition | Standard | Conversational | Code-switched | Informal |
|---|---|---:|---:|---:|---:|
| XLM-RoBERTa-base | E2 standard only | 0.0489 | 0.0278 | 0.0281 | 0.0281 |
| XLM-RoBERTa-base | E3 all variations | 0.9073 | 0.9162 | 0.9424 | 0.9564 |
| XLM-RoBERTa-base | E4 standard + code-switched | 0.6117 | 0.5440 | 0.6484 | 0.3772 |
| XLM-RoBERTa-base | E5 balanced mixed 424 | 0.0668 | 0.0278 | 0.0278 | 0.0278 |
| mBERT | E2 standard only | 0.3560 | 0.2454 | 0.1443 | 0.1759 |
| mBERT | E3 all variations | 0.7418 | 0.8840 | 0.9658 | 0.8629 |
| mBERT | E4 standard + code-switched | 0.5844 | 0.5189 | 0.8544 | 0.3941 |
| mBERT | E5 balanced mixed 424 | 0.1493 | 0.2327 | 0.2143 | 0.1809 |

**Paired bootstrap difference (E3 − E2 macro F1, 1000 resamples, full test set):**

| Model | Point difference | 95% CI | Probability E3 better |
|---|---:|---|---:|
| XLM-RoBERTa-base | +0.8972 | [0.8658, 0.9258] | 1.000 |
| mBERT | +0.6180 | [0.5641, 0.6720] | 1.000 |

**Multi-seed E3 check (seed 123):** E3 was repeated with seed 123 (same CPU settings).
XLM-R achieved macro F1 0.9687 / accuracy 0.9688; mBERT achieved macro F1 0.8421 /
accuracy 0.8466. Across the two seeds, E3 mean macro F1 is **0.9496** (range
0.9305–0.9687) for XLM-R and **0.8537** (range 0.8421–0.8654) for mBERT, confirming the
large E2→E3 gap with modest seed variance. Per-variation seed-123 macro F1: XLM-R
standard 0.9886, conversational 0.9657, code-switched 0.9886, informal 0.9319; mBERT
standard 0.7422, conversational 0.8848, code-switched 0.9415, informal 0.7867.

**Controlled equal-budget result (E5 vs E2).** E5 (424 balanced mixed records, 424
scenarios) did not improve over E2 (424 standard records, 424 scenarios):
- XLM-RoBERTa: E5 0.0388 vs E2 0.0333 macro F1; paired difference +0.0055, 95% CI
  [−0.0111, 0.0230], probability E5 better 0.710.
- mBERT: E5 0.2047 vs E2 0.2474 macro F1; paired difference −0.0427, 95% CI
  [−0.0940, 0.0106], probability E5 better 0.052 (E2 slightly favored).
- E3 vs E5 differences are large for both models (XLM-R +0.8918 [0.8573, 0.9227];
  mBERT +0.6607 [0.6159, 0.7077]), showing that the E3 advantage coincides with its 4×
  larger training budget/steps rather than variation coverage at equal budget.

**PoC pilot results** (n = 32 test; seed 42; 3 epochs; max length 96; CPU; stored in
`experiments/poc_baselines/`) showed the same direction: XLM-R E2 0.0286 vs E3 0.2658
macro F1; mBERT E2 0.1561 vs E3 0.3514 macro F1.

![Overall macro F1 on synthetic and independent tests](figures/fig1_overall_macro_f1.png)

*Figure 2. Overall macro F1 on the synthetic held-out test (left) and the independent
human-written test set (right) across E2, E3, and E4.*

![Per-variation macro F1 for E3](figures/fig2_per_variation_e3.png)

*Figure 3. E3 per-variation macro F1 on the synthetic held-out test (left column) and
the independent human test set (right column).*

![Confusion matrices for E3 on the synthetic test](figures/fig3_confusion_e3_synthetic.png)

*Figure 4. Confusion matrices for E3 (all variations) on the synthetic held-out test.*

### 5.3 Human evaluation results

Single-reviewer human verification of the full synthetic dataset was completed: the
project owner checked all 2,400 records and accepted them (`human_verified`, final log in
`metadata/human_review_log.json`; PoC-only log preserved in
`metadata/human_review_log_poc.json`). Per-field rubric ratings were not separately
recorded for the synthetic dataset; no second review was performed on the 2,400 synthetic
records. The independent test set's second-review results are reported next.

### 5.4 Independent human-written test set (400 examples; human-verified; 200 second-reviewed)

An independently authored 400-example file (`research/Burmese_Synthetic_Pilot_400.csv`,
legacy filename) was provided by the project owner. The file originally carried
placeholder metadata from a template/export; the author corrected the records to
`source=human`, `generator_model=None`, `generation_version=human-v1`, IDs
`indep-000001`...`indep-000400`, and semantic groups
`indep-scenario-000001`...`indep-scenario-000100`. It passed validation (400/400
schema/Unicode-valid; 0 overlap with the main synthetic dataset) and is balanced across
all intents, variations, and domains. All 400 records are `human_verified`
(`data/independent_eval/independent_test_human_verified.jsonl`; project owner; log
`data/independent_eval/human_review_log.json`).

**Second-reviewer reliability.** Two additional reviewers independently annotated a
stratified blind 200-example subset (25/intent, 50/variation) without seeing original
labels, model predictions, or each other's labels. Both matched the original labels on
**200/200 examples for intent and 200/200 for variation** (Cohen's kappa = **1.000** for
each reviewer for both fields); pairwise Reviewer-2 vs Reviewer-3 agreement was also
200/200 (kappa = 1.000). No disagreements occurred, so no adjudication was required;
original labels were unchanged (`research/reviewer_agreement_report.md`). A caveat is
perfect agreement/ceiling effect, and 200 of 400 examples were second-reviewed.

| Model | Condition | Accuracy | Macro F1 | 95% bootstrap CI |
|---|---|---:|---:|---|
| XLM-RoBERTa-base | E2 standard only | 0.1225 | 0.0531 | [0.037, 0.070] |
| XLM-RoBERTa-base | E3 all variations | 0.5825 | 0.5568 | [0.522, 0.590] |
| XLM-RoBERTa-base | E4 standard + code-switched | 0.4125 | 0.3636 | [0.326, 0.397] |
| XLM-RoBERTa-base | E5 balanced mixed 424 | 0.1200 | 0.0268 | [0.021, 0.034] |
| mBERT | E2 standard only | 0.1875 | 0.0827 | [0.067, 0.096] |
| mBERT | E3 all variations | 0.4850 | 0.4526 | [0.415, 0.489] |
| mBERT | E4 standard + code-switched | 0.3225 | 0.2636 | [0.225, 0.299] |
| mBERT | E5 balanced mixed 424 | 0.2200 | 0.1115 | [0.096, 0.126] |

E3 per-variation macro F1 on the independent test set — XLM-R: standard 0.6575,
conversational 0.4998, code-switched 0.5606, informal 0.4612; mBERT: standard 0.4120,
conversational 0.4806, code-switched 0.5125, informal 0.3414. Performance drops
substantially relative to the same-pipeline synthetic test split (e.g., XLM-R E3 macro
F1 0.9305 -> 0.5568), and informal is weakest for both models under E3/E4 (Figures 2–3).
E5 on the independent test set is also low (XLM-R 0.0268; mBERT 0.1115), consistent
with the equal-budget synthetic finding. This confirms that the same-pipeline synthetic
results are optimistic and demonstrates the value of independent human-authored
evaluation.

## 6. Discussion

**RQ1 (accuracy across variations):** On the synthetic held-out full test split (n=352),
E3 (all variations) achieved high in-distribution accuracy/macro F1 for XLM-R
(0.9318 accuracy; 0.9305 macro F1 seed 42; two-seed mean 0.9496) and mBERT (0.8693
accuracy; 0.8654 macro F1 seed 42; two-seed mean 0.8537), whereas E2 (standard-only
training) performed much worse overall (XLM-R 0.0333 macro F1; mBERT 0.2474 macro F1).
The high E3 scores are synthetic-only and likely benefit from shared generation
distribution/templates; they do not establish real-world accuracy.

**RQ2 (which variation causes the largest drop):** Under E2, code-switched and informal
variations were weakest for mBERT (0.1443 and 0.1759 macro F1 vs 0.3560 standard); XLM-R
E2 was near chance across all variations. E4 (standard + code-switched, 848 records)
produced stronger code-switched synthetic scores (XLM-R 0.6484; mBERT 0.8544) but
remained weak on unseen informal style (XLM-R 0.3772; mBERT 0.3941); however, E4 also
has 2× E2's training budget, so this is not a clean budget-matched causal comparison.
Under E3, per-variation differences were small and did not consistently single out
code-switching (XLM-R worst: standard 0.9073; mBERT worst: standard 0.7418, with
code-switched highest at 0.9658). These patterns are likely affected by the synthetic
generation/template distribution and must not be interpreted as intrinsic linguistic
difficulty without human-written evaluation.

**RQ3 (synthetic data for robustness):** Although E3 improved macro F1 over E2 for both
encoders (XLM-R +0.8972; mBERT +0.6180), **this comparison is confounded by training
budget**: E3 uses 1,696 training records while E2 uses 424. The controlled equal-budget
E5 experiment (424 balanced mixed records, 424 scenarios) shows **no improvement over
E2**: synthetic macro F1 is 0.0388 vs 0.0333 for XLM-R and 0.2047 vs 0.2474 for mBERT;
on the independent human test set E5 is 0.0268 vs 0.0531 for XLM and 0.1115 vs 0.0827
for mBERT. Paired differences for E5−E2 include zero (XLM +0.0055 [−0.0111, 0.0230];
mBERT −0.0427 [−0.0940, 0.0106]). Therefore the E2→E3 gain cannot be attributed solely to
variation-aware data; it is at least largely a data-scale/optimization-budget effect.
RQ3 remains open and requires compute-matched and equal-step controls, tuned
hyperparameters, and multi-seed evaluation before claiming robustness benefits from
synthetic variation-aware training.

**RQ4 (generalization to human-written data):** Evaluation on the independently
human-authored, human-verified 400-example test set (Section 5.4) shows substantial
degradation relative to the same-pipeline synthetic test: E3 macro F1 is 0.5568 for
XLM-R and 0.4526 for mBERT, with informal weakest (0.4612 and 0.3414). This supports
the concern that synthetic held-out scores are optimistic and demonstrates that
synthetic variation-aware training does not by itself guarantee generalization to
independently written Burmese.

## 7. Limitations

- Synthetic data does not represent all Myanmar speakers or regional Burmese varieties.
- Human verification of the 2,400 synthetic records was performed by a single reviewer
  (project owner); no second review was performed on the synthetic records and per-field
  rubric ratings were not separately recorded.
- Machine review was performed by separate subagent sessions of the same model family,
  not an independently trained reviewer model, and is assistive only.
- For the 400-example independent test set, two additional reviewers independently
  second-reviewed a blind 200-example subset and matched original labels on all 200
  examples (Cohen's kappa = 1.000 intent and variation; pairwise = 1.000). This is a
  perfect-agreement ceiling effect, and the remaining 200 examples were reviewed only by
  the original annotator; reviewer qualifications/independence declarations should be
  recorded before formal submission.
- Full-dataset baselines are preliminary and CPU-limited: E3 has two seeds (42, 123),
  while E2/E4/E5 use seed 42 only; 1 epoch, max length 64, batch size 16, no
  instruction-tuned baseline. E2 and E3 differ in both variation coverage and training
  budget; the controlled equal-budget E5 did not beat E2, so the E3 gain is confounded
  with data scale/steps. E4 has 848 records and is likewise not budget-matched to E2/E5.
  The high synthetic E3 scores likely reflect same-pipeline synthetic distribution
  overlap rather than real-world generalization.
- Unicode corruption and normalization differences are intentionally kept separate from
  natural writing-style variation.

## 8. Conclusion

The current artifact provides a documented research gap, annotation guidelines, taxonomy,
a reproducible generation/validation/evaluation pipeline, a validated and
human-verified (single reviewer for synthetic records) 2,400-record synthetic benchmark
(600 complete scenarios), grouped stratified splits, release artifacts, and full-data
XLM-R/mBERT baseline results. The independent 400-example human-authored test set was
additionally blind second-reviewed on 200 examples by two reviewers, matching original
intent/variation labels on 100% of examples (kappa = 1.000). The dataset is publicly
available at
https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust; the independent
human-written test set is kept separately (`data/independent_eval/`) and is not included
in the synthetic release. RQ4 evaluation shows that synthetic in-distribution scores
overstate performance on independently written Burmese (E3 macro F1 drops to 0.557 for
XLM-R and 0.453 for mBERT). The controlled equal-budget E5 experiment also shows that
the E2→E3 gap cannot be attributed solely to variation coverage: at 424 training
examples, balanced mixed training did not beat standard-only training (0.039 vs 0.033
XLM-R; 0.205 vs 0.247 mBERT macro F1). Source code is available at
https://github.com/yanmyoaung2004/burmese-nlp-robust. Experiments should be repeated
across multiple seeds, compute-matched controls, instruction-tuned models, and
independent second reviewers.

## 9. Reproducibility and Data Availability

- **Archival DOI (v1.0.0):** https://doi.org/10.5281/zenodo.25653922 (concept DOI:
  https://doi.org/10.5281/zenodo.25653921; archived GitHub release `v1.0.0`).
- **Synthetic dataset (public):** https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust
  (CC-BY-4.0; 2,400 records; public parquet fields `id`, `text`, `intent`, `variation`,
  `domain`, `semantic_group_id`; label/domain/variation metadata included).
- **Source code:** https://github.com/yanmyoaung2004/burmese-nlp-robust
  (pipeline, validation, evaluation, experiment outputs, documentation, and this draft).
- **Independent human-written test set (400 examples):** kept separately at
  `data/independent_eval/independent_test_human_verified.jsonl`; not included in the
  public synthetic release.
- **Local-only artifacts:** full records with internal fields (`source`, `review_status`,
  `normalized_text`, `generator_model`, `generation_version`) and provenance/review logs
  remain in `data/final/`, `data/release/`, and `metadata/`.
- **Reproduction:** `scripts/process_full.py`, `scripts/apply_reviews.py`,
  `scripts/build_full_metadata.py`, `scripts/build_splits.py`,
  `scripts/run_baseline_experiments.py`, `scripts/run_independent_eval.py`,
  `scripts/compute_agreement.py`, and `scripts/build_paper_assets.py`, plus
  `scripts/audit_dataset.py` (31/31 invariant checks); environment pins in
  `requirements.lock.txt`. Second-review files and agreement report are in
  `research/reviews/` and `research/reviewer_agreement_report.md`.

## 10. References

1. Aguilar, G., Kar, S., & Solorio, T. (2020). LinCE: A Centralized Benchmark for Linguistic Code-switching Evaluation. *LREC 2020*. https://aclanthology.org/2020.lrec-1.223/
2. Aung, T., Montalan, J. R., Ngui, J. G., & Limkonchotiwat, P. (2026). BURMESE-SAN: Burmese NLP Benchmark for Evaluating Large Language Models. *arXiv:2602.18788*. https://arxiv.org/abs/2602.18788
3. Aye, T., Pa Pa, W., & Naing, H. M. S. (2025). Myanmar-English Code-Switching Speech Dataset: MEASR. *O-COCOSDA 2025*. https://ieeexplore.ieee.org/document/11385063/
4. Conneau, A., Khandelwal, K., Goyal, N., Chaudhary, V., Wenzek, G., Guzman, F., Grave, E., Ott, M., Zettlemoyer, L., & Stoyanov, V. (2020). Unsupervised Cross-lingual Representation Learning at Scale. *ACL 2020*. https://arxiv.org/abs/1911.02116
5. de Gibert, O., Attieh, J., Vahtola, T., Aulamo, M., Li, Z., Vazquez, R., Hu, T., & Tiedemann, J. (2025). Scaling Low-Resource MT via Synthetic Data Generation with LLMs. *EMNLP 2025*. https://aclanthology.org/2025.emnlp-main.1408/
6. Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. *NAACL-HLT 2019*. https://arxiv.org/abs/1810.04805
7. Heinn, K. S. (2026). Burmese-English Code-Mixed Corpus. *Hugging Face Datasets*. https://huggingface.co/datasets/DatarrX/Burmese-English-Code-Mixed-Corpus
8. Hlaing, A. M., & Pa Pa, W. (2022). MyanBERTa: A Pre-trained Language Model For Myanmar. *ICCR 2022*. https://huggingface.co/UCSYNLP/MyanBERTa
9. Hosken, M. (2012). Representing Myanmar in Unicode: Details and Examples (UTN #11, Version 4). *Unicode Technical Note #11*. https://www.unicode.org/notes/tn11/
10. Htet, A. K., & Dras, M. (2025). Myanmar XNLI: Building a Dataset and Exploring Low-resource Approaches to Natural Language Inference with Myanmar. *Language Resources and Evaluation*. https://arxiv.org/abs/2504.09645
11. Htike, K. W. W., Thu, Y. K., Zhang, Z., Pa Pa, W., Sagisaka, Y., & Iwahashi, N. (2017). Comparison of Six POS Tagging Methods on 10K Sentences Myanmar Language (Burmese) POS Tagged Corpus. *CICLING 2017*. https://github.com/ye-kyaw-thu/myPOS
12. Jiang, S., Huang, X., Cai, X., & Lin, N. (2021). Pre-trained Models and Evaluation Data for the Myanmar Language. *ICONIP 2021*.
13. Khanuja, S., Dandapat, S., Srinivasan, A., Sitaram, S., & Choudhury, M. (2020). GLUECoS: An Evaluation Benchmark for Code-Switched NLP. *ACL 2020*. https://aclanthology.org/2020.acl-main.329/
14. Ng, R., Nguyen, T. N., Huang, Y., et al. (2025). SEA-LION: Southeast Asian Languages in One Network. *IJCNLP-AACL 2025*. https://arxiv.org/abs/2504.05747
15. Oo, Y. M., Wattanavekin, T., Li, C., et al. (2020). Burmese Speech Corpus, Finite-State Text Normalization and Pronunciation Grammars with an Application to Text-to-Speech. *LREC 2020*. https://aclanthology.org/2020.lrec-1.777/
16. Panahi, S., Nedumpozhimana, V., & Kelleher, J. (2026). SynthLLM: An LLM-based Scalable Synthetic Data Generation Pipeline for Low-Resource Languages. *LREC 2026*. https://lrec.elra.info/lrec2026-main-844
17. Pecher, B., Cegin, J., Belanec, R., Srba, I., Simko, J., & Bielikova, M. (2026). Better as Generators Than Classifiers: Leveraging LLMs and Synthetic Data for Low-Resource Multilingual Classification. *Findings of EACL 2026*. https://arxiv.org/abs/2601.16278
18. Stickland, A. C., Sengupta, S., Krone, J., Mansour, S., & He, H. (2023). Robustification of Multilingual Language Models to Real-world Noise in Crosslingual Zero-shot Settings with Robust Contrastive Pretraining. *EACL 2023*. https://aclanthology.org/2023.eacl-main.100/
19. Thant, K. L., Nongpong, K., Thu, Y. K., Aung, T., Wai, K. H., & Oo, T. M. (2025). myNER: Contextualized Burmese Named Entity Recognition with Bidirectional LSTM and fastText Embeddings via Joint Training with POS Tagging. *IEEE ICCI-2025*. https://arxiv.org/abs/2504.04038
20. Thu, Y. K., Aung, T., Oo, T. M., & Supnithi, T. (2025). KAConvText: Novel Approach to Burmese Sentence Classification using Kolmogorov-Arnold Convolution. *arXiv:2507.06753*. https://arxiv.org/abs/2507.06753
21. Win, S., & Pa Pa, W. (2021). MyanmarBERT: Myanmar Pre-trained Language Model using BERT. *ICCA 2021*. http://www.nlpresearch-ucsy.edu.mm/mybert.html
22. Winata, G. I., Cahyawijaya, S., Liu, Z., Lin, Z., Madotto, A., & Fung, P. (2021). Are Multilingual Models Effective in Code-Switching? *CALCS 2021*. https://arxiv.org/abs/2103.13309
23. Yang, A., Li, A., Yang, B., et al. (2025). Qwen3 Technical Report. *arXiv:2505.09388*. https://arxiv.org/abs/2505.09388
24. Zhao, R., Liu, Y., Altinger, L., Schuetze, H., & Hedderich, M. A. (2026). Evaluating Robustness of Large Language Models Against Multilingual Typographical Errors. *ACL 2026*. https://aclanthology.org/2026.acl-long.729/
