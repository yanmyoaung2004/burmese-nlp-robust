# Evaluating Linguistic Robustness in Burmese NLP: A Synthetic Benchmark for Code-Switching and Orthographic Variation

> **Draft status (2026-12-25):** Working paper draft. Dataset construction, validation,
> machine-review, single-reviewer human verification, and proof-of-concept baseline
> results are actual pipeline outputs. An independent human-written test set has not
> yet been collected, so no real-world generalization (RQ4) claim is made.

## Abstract

Burmese (Myanmar) is a low-resource language with limited NLP resources, and existing
benchmarks do not systematically evaluate how multilingual models handle natural
linguistic variation in user intent classification. We present **BurmeseNLP-Robust**, a
synthetic benchmark design for Burmese intent classification across four primary
variations (Standard, Conversational, Burmese-English code-switched, and Informal) and
six domains. The benchmark uses eight intent categories, links equivalent variants via
semantic group IDs, enforces stratified group-based splits to prevent scenario leakage,
and includes a reproducible generation, validation, and evaluation pipeline. A
proof-of-concept candidate set of 200 synthetic records (50 scenarios) passed structural
and Unicode validation, normalized deduplication, independent machine review, and
single-reviewer human verification (project owner; no second reviewer or inter-annotator
agreement available). On the 32-record grouped
test split, training with all four variations (E3) improved test macro F1 over
standard-only training (E2) for XLM-RoBERTa (0.266 vs 0.029) and mBERT (0.351 vs 0.156)
in single-seed CPU runs, with paired-bootstrap confidence intervals excluding zero.
These are preliminary, small-sample results; human verification, an independent
human-written test set, multiple seeds, and instruction-tuned baselines remain future
work.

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

### 3.2 Proof-of-concept generation

The proof of concept targeted 50 semantic scenarios distributed across all intent and
domain categories, with four stylistic variants per scenario (200 candidate records).
Generation was performed in parallel batches, with each batch validated for schema,
Unicode, duplicate text, and semantic-group completeness. All 200 candidate records
passed structural/Unicode validation and normalization deduplication; all 50 semantic
groups contain exactly one record for each variation. These are synthetic candidates
pending human verification; they are not a final published dataset.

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
70% train / 15% validation / 15% test. An independently written human test set is planned
separately and is not part of the synthetic generation pipeline.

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
includes synthetic held-out test (Evaluation A) and, when available, the independent
human-written test set (Evaluation B).

## 5. Results

Results below come from actual validation, review, and evaluation artifacts
(`data/validated/`, `experiments/poc_baselines/`). They are preliminary proof-of-concept
results, not a full-scale benchmark.

### 5.1 Proof-of-concept validation results

Actual pipeline output for the initial 50-scenario candidate set:
- Raw candidate records: 200
- Structurally/Unicode-valid records: 200
- Duplicate records removed: 0
- Semantic groups: 50 (all complete, 4 variations each)
- Records per variation: 50 standard, 50 conversational, 50 code-switched, 50 informal
- Machine review: 200 `machine_reviewed`; 16 initial flags repaired and re-reviewed
- Human verification: 200 `human_verified` by project owner as single reviewer (no
  second reviewer / inter-annotator agreement)

### 5.2 Model results

Proof-of-concept baseline runs used the grouped stratified split: 136 training records
(34 scenarios), 32 validation records (8 scenarios), and 32 test records (8 scenarios;
one scenario per intent, two per variation). Runs used seed 42, 3 epochs, max length 96,
batch size 8, CPU training, and single seed. Metrics below are computed from actual test
predictions (`experiments/poc_baselines/summary.json`).

**Overall test results (n = 32):**

| Model | Condition | Accuracy | Macro precision | Macro recall | Macro F1 | Macro F1 95% bootstrap CI |
|---|---|---:|---:|---:|---:|---|
| XLM-RoBERTa-base | E2 standard only | 0.1250 | 0.0161 | 0.1250 | 0.0286 | [0.008, 0.050] |
| XLM-RoBERTa-base | E3 all variations | 0.3750 | 0.2913 | 0.3750 | 0.2658 | [0.150, 0.357] |
| mBERT | E2 standard only | 0.2500 | 0.1955 | 0.2500 | 0.1561 | [0.062, 0.236] |
| mBERT | E3 all variations | 0.4375 | 0.3289 | 0.4375 | 0.3514 | [0.232, 0.457] |

**Per-variation macro F1:**

| Model | Condition | Standard | Conversational | Code-switched | Informal |
|---|---|---:|---:|---:|---:|
| XLM-RoBERTa-base | E2 standard only | 0.0278 | 0.0278 | 0.0312 | 0.0278 |
| XLM-RoBERTa-base | E3 all variations | 0.2167 | 0.2500 | 0.1667 | 0.3958 |
| mBERT | E2 standard only | 0.2583 | 0.1190 | 0.0625 | 0.1000 |
| mBERT | E3 all variations | 0.2583 | 0.3833 | 0.2500 | 0.3750 |

**Paired bootstrap difference (E3 − E2 macro F1, 1000 resamples):**

| Model | Point difference | 95% CI | Probability E3 better |
|---|---:|---|---:|
| XLM-RoBERTa-base | +0.2372 | [0.1288, 0.3384] | 1.000 |
| mBERT | +0.1953 | [0.0387, 0.3479] | 0.993 |

### 5.3 Human evaluation results

Single-reviewer human verification of the synthetic PoC was completed: the project owner
checked all 200 records and accepted them (`human_verified`, logged in
`metadata/human_review_log.json`). Per-field rubric ratings were not separately recorded,
and no second reviewer or Cohen's kappa is available; no inter-annotator agreement is
reported. Evaluation on an independently human-written test set is still pending.

## 6. Discussion

**RQ1 (accuracy across variations):** Preliminary results on the 32-record synthetic
test split show low absolute performance, consistent with the tiny training set (34
scenarios / 136 records), CPU training for 3 epochs, and a single seed. E3 improves over
E2 for both encoders, but absolute macro F1 remains modest (0.266 XLM-R, 0.351 mBERT).

**RQ2 (which variation causes the largest drop):** Under E3, code-switched Burmese had
the lowest macro F1 for both models (XLM-R 0.1667; mBERT 0.2500), though with only 8
test records per variation these differences are noisy and should be treated as
hypotheses rather than established findings. Under mBERT E2, code-switched was also the
weakest variation (0.0625).

**RQ3 (synthetic data for robustness):** E3 (all variations) improved macro F1 over E2
(standard only) for both encoders, with paired-bootstrap intervals excluding zero in
these single-seed runs. Because the test set is small, the seed is single, and all
records are synthetic and machine-reviewed only, this is a preliminary signal rather
than a confirmed robustness improvement.

**RQ4 (generalization to human-written data):** Not tested. The independent
human-written test set has not been collected, so no real-world robustness claim is
made.

## 7. Limitations

- Synthetic data does not represent all Myanmar speakers or regional Burmese varieties.
- Proof-of-concept records are synthetic and were human-verified by a single reviewer
  (project owner); no independent second reviewer or inter-annotator agreement exists.
- Machine review was performed by separate subagent sessions of the same model family,
  not an independently trained reviewer model, and is assistive only.
- The independent human-written evaluation set has not yet been collected.
- Baseline experiments are preliminary: 32 test records, 136 training records, single
  seed (42), 3 epochs, max length 96, CPU training, and no instruction-tuned baseline.
- Unicode corruption and normalization differences are intentionally kept separate from
  natural writing-style variation.

## 8. Conclusion

The current artifact provides a documented research gap, annotation guidelines, taxonomy,
a reproducible generation/validation/evaluation pipeline, a validated and
human-verified (single reviewer) 200-record proof-of-concept candidate set, and
preliminary baseline results. Before publication or claims of real-world robustness, the
human-written test set requires independent collection, the baseline experiments should
be repeated across multiple seeds and additional model families, and the dataset should
be scaled beyond the PoC with independent second-reviewer checks on a subset.
