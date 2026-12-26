# Evaluating Linguistic Robustness in Burmese NLP: A Synthetic Benchmark for Code-Switching and Orthographic Variation

> **Draft status (2026-12-25):** Working paper draft. Dataset construction, validation,
> machine-review, single-reviewer human verification of all 2,400 records, full-data
> baseline results, and an independently human-authored 400-example test set (reviewed
> and human-verified by the project owner as single reviewer) are actual pipeline
> outputs. No independent second reviewer or inter-annotator agreement is available.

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
as a single reviewer (no second reviewer or inter-annotator agreement available). On the
grouped synthetic test split
(n=352), training with all four variations (E3) achieved macro F1 of 0.931 for
XLM-RoBERTa and 0.865 for mBERT, versus 0.033 and 0.247 for standard-only training (E2)
in single-seed CPU runs, with paired-bootstrap confidence intervals excluding zero. On
the independent human-authored, human-verified test set (400 examples), E3 macro F1
drops to 0.557 (XLM-RoBERTa) and 0.453 (mBERT), with informal and conversational styles
weakest. Multiple seeds and instruction-tuned baselines remain future work.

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
correctness, meaning preservation, final decision). For the PoC, the project owner
reviewed all 200 records and accepted them as a single reviewer (`human_verified` logged
in `metadata/human_review_log.json`); no second reviewer or Cohen's kappa is available.

### 3.4 Splitting

Splits are group-based by `semantic_group_id` using scikit-learn `GroupShuffleSplit`,
keeping all variants of a scenario in the same split. The planned synthetic split ratio is
70% train / 15% validation / 15% test. An independently human-authored 400-example test
set was collected separately (`data/independent_eval/independent_test_human_verified.jsonl`)
and is not part of the synthetic generation pipeline or public synthetic release.

## 4. Methodology

### 4.1 Models

Planned baselines include multilingual encoders XLM-RoBERTa (Conneau et al., 2020) and
mBERT (Devlin et al., 2019), plus an instruction-tuned model (e.g., Qwen3; Yang et al.,
2025) or a regional model (SEA-LION; Ng et al., 2025) after verifying tokenizer support,
license, and compute requirements.

### 4.2 Training conditions

| ID | Training data |
|---|---|
| E1 | No fine-tuning (zero-shot / documented baseline protocol) |
| E2 | Synthetic standard Burmese only |
| E3 | Synthetic examples across all variations |
| E4 | Standard Burmese + code-switching |
| E5 | Standard Burmese + all variations |

### 4.3 Metrics and statistics

Metrics include accuracy, macro precision/recall/F1, per-class metrics, per-variation
macro F1, confusion matrices, semantic-group consistency, bootstrap confidence intervals,
paired bootstrap comparisons, and multiple random seeds where feasible. Evaluation
includes synthetic held-out test (Evaluation A) and the independent human-authored
human-verified test set (Evaluation B, 400 examples).

## 5. Results

Results below come from actual validation, review, and evaluation artifacts
(`data/validated/`, `experiments/poc_baselines/`). They are preliminary proof-of-concept
results, not a full-scale benchmark.

### 5.1 Dataset validation results

Actual pipeline output for the full 600-scenario / 2,400-record dataset:
- Raw candidate records: 2,400
- Structurally/Unicode-valid records: 2,400 (0 rejected, 0 warnings)
- Duplicate records removed (exact + normalized): 0
- Semantic groups: 600 (all complete, 4 variations each)
- Per variation: 600 standard, 600 conversational, 600 code-switched, 600 informal
- Per intent: 300 each across 8 intents; per domain: 400 each across 6 domains
- Machine review: 2,200 new records reviewed (33 initial flags repaired and re-reviewed)
- Human verification: all 2,400 `human_verified` (project owner, single reviewer; no
  second reviewer / inter-annotator agreement)
- Grouped stratified split: 1,696 train / 352 validation / 352 test records (424 / 88 /
  88 scenarios), balanced across all 8 intents and 4 variations in every split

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
| mBERT | E2 standard only | 0.3153 | 0.3581 | 0.3153 | 0.2474 | [0.207, 0.286] |
| mBERT | E3 all variations | 0.8693 | 0.8730 | 0.8693 | 0.8654 | [0.829, 0.899] |
| mBERT | E4 standard + code-switched | 0.6193 | 0.6901 | 0.6193 | 0.6108 | [0.562, 0.656] |

**Per-variation macro F1 (full test set, 88 records per variation):**

| Model | Condition | Standard | Conversational | Code-switched | Informal |
|---|---|---:|---:|---:|---:|
| XLM-RoBERTa-base | E2 standard only | 0.0489 | 0.0278 | 0.0281 | 0.0281 |
| XLM-RoBERTa-base | E3 all variations | 0.9073 | 0.9162 | 0.9424 | 0.9564 |
| XLM-RoBERTa-base | E4 standard + code-switched | 0.6117 | 0.5440 | 0.6484 | 0.3772 |
| mBERT | E2 standard only | 0.3560 | 0.2454 | 0.1443 | 0.1759 |
| mBERT | E3 all variations | 0.7418 | 0.8840 | 0.9658 | 0.8629 |
| mBERT | E4 standard + code-switched | 0.5844 | 0.5189 | 0.8544 | 0.3941 |

**Paired bootstrap difference (E3 − E2 macro F1, 1000 resamples, full test set):**

| Model | Point difference | 95% CI | Probability E3 better |
|---|---:|---|---:|
| XLM-RoBERTa-base | +0.8972 | [0.8658, 0.9258] | 1.000 |
| mBERT | +0.6180 | [0.5641, 0.6720] | 1.000 |

**PoC pilot results** (n = 32 test; seed 42; 3 epochs; max length 96; CPU; stored in
`experiments/poc_baselines/`) showed the same direction: XLM-R E2 0.0286 vs E3 0.2658
macro F1; mBERT E2 0.1561 vs E3 0.3514 macro F1.

### 5.3 Human evaluation results

Single-reviewer human verification of the full dataset was completed: the project owner
checked all 2,400 records and accepted them (`human_verified`, final log in
`metadata/human_review_log.json`; PoC-only log preserved in
`metadata/human_review_log_poc.json`). Per-field rubric ratings were not separately
recorded, and no second reviewer or Cohen's kappa is available; no inter-annotator
agreement is reported.

### 5.4 Independent human-written test set (400 examples; human-verified)

An independently authored 400-example file (`research/Burmese_Synthetic_Pilot_400.csv`,
legacy filename) was provided by the project owner. The file originally carried
placeholder metadata from a template/export; the author corrected the records to
`source=human`, `generator_model=None`, `generation_version=human-v1`, IDs
`indep-000001`...`indep-000400`, and semantic groups
`indep-scenario-000001`...`indep-scenario-000100`. It passed validation (400/400
schema/Unicode-valid; 0 overlap with the main synthetic dataset) and is balanced across
all intents, variations, and domains. All 400 records are `human_verified`
(`data/independent_eval/independent_test_human_verified.jsonl`; single reviewer, project
owner; log `data/independent_eval/human_review_log.json`; no second reviewer or kappa).

| Model | Condition | Accuracy | Macro F1 | 95% bootstrap CI |
|---|---|---:|---:|---|
| XLM-RoBERTa-base | E2 standard only | 0.1225 | 0.0531 | [0.037, 0.070] |
| XLM-RoBERTa-base | E3 all variations | 0.5825 | 0.5568 | [0.522, 0.590] |
| XLM-RoBERTa-base | E4 standard + code-switched | 0.4125 | 0.3636 | [0.326, 0.397] |
| mBERT | E2 standard only | 0.1875 | 0.0827 | [0.067, 0.096] |
| mBERT | E3 all variations | 0.4850 | 0.4526 | [0.415, 0.489] |
| mBERT | E4 standard + code-switched | 0.3225 | 0.2636 | [0.225, 0.299] |

E3 per-variation macro F1 on the independent test set — XLM-R: standard 0.6575,
conversational 0.4998, code-switched 0.5606, informal 0.4612; mBERT: standard 0.4120,
conversational 0.4806, code-switched 0.5125, informal 0.3414. Performance drops
substantially relative to the same-pipeline synthetic test split (e.g., XLM-R E3 macro
F1 0.9305 -> 0.5568), and informal is weakest for both models under E3/E4. This
confirms that the same-pipeline synthetic results are optimistic and demonstrates the
value of independent human-authored evaluation.

## 6. Discussion

**RQ1 (accuracy across variations):** On the synthetic held-out full test split (n=352),
E3 (all variations) achieved high in-distribution accuracy/macro F1 for XLM-R
(0.9318 accuracy; 0.9305 macro F1) and mBERT (0.8693 accuracy; 0.8654 macro F1), whereas
E2 (standard-only training) performed much worse overall (XLM-R 0.0333 macro F1; mBERT
0.2474 macro F1). The high E3 scores are synthetic-only, single-seed results and likely
benefit from shared generation distribution/templates; they do not establish real-world
accuracy.

**RQ2 (which variation causes the largest drop):** Under E2, code-switched and informal
variations were weakest for mBERT (0.1443 and 0.1759 macro F1 vs 0.3560 standard); XLM-R
E2 was near chance across all variations. E4 (standard + code-switched) transferred
strongly to code-switched test examples (XLM-R 0.6484; mBERT 0.8544) but remained weak
on unseen informal style (XLM-R 0.3772; mBERT 0.3941), showing that variation coverage
during training matters more than a generic "multilingual" advantage. Under E3, per-
variation differences were small and did not consistently single out code-switching
(XLM-R worst: standard 0.9073; mBERT worst: standard 0.7418, with code-switched highest
at 0.9658). These patterns are likely affected by the synthetic generation/template
distribution and must not be interpreted as intrinsic linguistic difficulty without
human-written evaluation.

**RQ3 (synthetic data for robustness):** E3 improved macro F1 over E2 for both encoders
with large paired-bootstrap intervals excluding zero (XLM-R +0.8972; mBERT +0.6180),
while E4 was intermediate (XLM-R 0.5543; mBERT 0.6108 macro F1). This demonstrates that
variation-aware synthetic training is necessary to handle variations within this
synthetic benchmark, but it is an in-distribution result on synthetic data and does not
yet establish robustness to independently written Burmese.

**RQ4 (generalization to human-written data):** Evaluation on the independently
human-authored, human-verified 400-example test set (Section 5.4) shows substantial
degradation relative to the same-pipeline synthetic test: E3 macro F1 is 0.5568 for
XLM-R and 0.4526 for mBERT, with informal weakest (0.4612 and 0.3414). This supports
the concern that synthetic held-out scores are optimistic and demonstrates that
synthetic variation-aware training does not by itself guarantee generalization to
independently written Burmese.

## 7. Limitations

- Synthetic data does not represent all Myanmar speakers or regional Burmese varieties.
- Human verification covers all 2,400 records but was performed by a single reviewer
  (project owner); no independent second reviewer or inter-annotator agreement exists,
  and per-field rubric ratings were not separately recorded.
- Machine review was performed by separate subagent sessions of the same model family,
  not an independently trained reviewer model, and is assistive only.
- Human verification of the 400-example independent test set was also performed by a
  single reviewer (project owner); no independent second reviewer or kappa is available.
- Full-dataset baselines are preliminary and CPU-limited: single seed (42), 1 epoch,
  max length 64, batch size 16, no instruction-tuned baseline. The high synthetic E3
  scores likely reflect same-pipeline synthetic distribution overlap rather than
  real-world generalization.
- Unicode corruption and normalization differences are intentionally kept separate from
  natural writing-style variation.

## 8. Conclusion

The current artifact provides a documented research gap, annotation guidelines, taxonomy,
a reproducible generation/validation/evaluation pipeline, a validated and
human-verified (single reviewer) 2,400-record synthetic benchmark (600 complete
scenarios), grouped stratified splits, release artifacts, and full-data XLM-R/mBERT
baseline results. The dataset is publicly available at
https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust; the independent
human-written test set is kept separately (`data/independent_eval/`) and is not included
in the synthetic release. RQ4 evaluation shows that synthetic in-distribution scores
overstate performance on independently written Burmese (E3 macro F1 drops to 0.557 for
XLM-R and 0.453 for mBERT). Experiments should be repeated across multiple seeds,
instruction-tuned models, and independent second reviewers.
