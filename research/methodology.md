# Methodology — BurmeseNLP-Robust

**Version:** 1.0 (2026-12-25)
**Plan reference:** `plan.md`
**Companion docs:** `research/literature_review.md`, `research/research_gap.md`, `research/annotation_guidelines.md`

## 1. Task and Scope (v1)

- **Primary task:** Single-label Burmese intent classification.
- **Out of scope for v1:** sentiment analysis, NER, QA, and training a new Burmese LLM.
- **Language:** Burmese (Myanmar script), with code-switched Burmese-English as one
  variation category.

### Labels (`configs/labels.yaml`)

| Label | Description |
|---|---|
| `information_request` | Request for factual or general information |
| `explanation_request` | Request to explain a concept, process, or subject |
| `recommendation_request` | Request for suggestions or recommendations |
| `comparison_request` | Request to compare two or more things |
| `help_request` | Request for practical assistance |
| `complaint` | Expression of dissatisfaction about an issue |
| `opinion_expression` | Expression of a personal view or judgment |
| `definition_request` | Request for the meaning of a term or concept |

Ambiguous boundaries (e.g., `information_request` vs `explanation_request` vs
`definition_request`) are resolved by `research/annotation_guidelines.md` before
generation.

### Linguistic variations (`configs/variations.yaml`)

1. `standard` — grammatically conventional written Burmese.
2. `conversational` — natural everyday conversational expressions.
3. `code_switched` — Burmese-English mixed naturally (not translation into English).
4. `informal` — informal spelling, contractions, colloquial expressions.

Each record has one **primary** variation label based on the dominant characteristic.
Categories may overlap in real language; multilabel annotations are future work. Invalid
Unicode sequences are never deliberately introduced as a variation.

### Domains (`configs/domains.yaml`)

`technology`, `education`, `daily_life`, `finance`, `shopping`, `travel`.

### Dataset size target

Initial target: **2,400 synthetic candidate examples** (600 per variation; ~75 per
intent within each variation), generated across the 6 domains. 2,400 is an initial
candidate target, not a guaranteed final publication size; accepted counts depend on
validation and human review.

## 2. Record Schema

Implemented in `src/validation/schema.py` (Pydantic). Required fields follow `plan.md`
§4.3:

- `id` — unique ID (`mmir-000001`, ...)
- `text` — original text, never silently modified
- `intent` — one of the 8 labels
- `variation` — one of the 4 variations
- `domain` — one of the 6 domains
- `source` — `synthetic` or `human`
- `generator_model` — actual model identifier/version (`None` for human-authored)
- `semantic_group_id` — ties variants of the same scenario (`scenario-000001`, ...)
- `generation_version` — pipeline version (`v1`)
- `review_status` — `pending`, `machine_reviewed`, `human_verified`, or `rejected`

Normalized text is stored separately (optional `normalized_text` field / processing
artifact) so the original `text` remains unchanged.

## 3. Generation Architecture

Implemented in `src/generation/`:

1. **Canonical generation** (`prompts/generate_base.txt`): for each
   intent × domain × scenario, generate natural standard Burmese utterances.
2. **Variant generation** (`prompts/generate_variants.txt`): for each canonical
   sentence, generate equivalent conversational, code-switched, and informal variants
   preserving meaning and intent. All four variants share `semantic_group_id`.
3. **Batch processing:** 50–100 canonical scenarios per batch; variants generated in
   separate batches; each batch validated separately. Never request all 2,400 examples in
   one API call. For the PoC, generation was performed by 8 parallel subagent sessions
   (one intent each, 6–7 scenarios per intent), self-validated per batch, and then
   independently machine-reviewed by separate subagent sessions; repairs were applied
   for flagged records before final acceptance.
4. **Metadata logging:** every batch writes a JSON metadata record with provider, model
   ID/version, prompt version, settings, timestamp, requested count, accepted count, and
   rejected count (`data/raw/generation_metadata.jsonl`, copied to `metadata/`).

Provider abstraction (`src/generation/provider.py`): supports an OpenAI-compatible chat
completions endpoint plus a deterministic `mock` provider for tests/plumbing only. API
keys are loaded from `.env` via `python-dotenv` and never stored in source or datasets.

## 4. Validation and Quality Assurance

Validation is an independent pipeline (`src/validation/`, `src/processing/`):

### 4.1 Structural validation (`src/validation/structural.py`)

- Enforce the Pydantic schema; reject missing fields, invalid labels/variations/domains,
  empty or too-short text, invalid types, duplicate IDs, and missing semantic-group IDs.
- Batch-level validation: collect all errors per record rather than stopping on first.

### 4.2 Unicode validation (`src/processing/normalize.py`, `src/validation/structural.py`)

- NFC normalization with whitespace collapsing into a separate normalized field.
- Checks for unexpected control characters, replacement characters (`U+FFFD`),
  suspicious character sequences, unexpected whitespace, and Myanmar script sanity.
- Store normalized text separately; never overwrite original `text`. NFC is a technical
  normalization step, not a complete Burmese orthographic correction system.

### 4.3 Deduplication (`src/processing/deduplicate.py`)

Three levels:
1. **Exact matching** on original text (per variation/intent; or global exact duplicates).
2. **Normalized matching** after NFC + whitespace collapse.
3. **Semantic near-duplicate detection** via multilingual sentence embeddings (optional;
   embeddings must be installed/configured separately).

Do not collapse different utterances that merely share an intent; preserve linguistic
diversity. Semantic dedup thresholds are configurable and must be documented when used.

### 4.4 Semantic validation (`src/validation/semantic.py`)

- Use an **independent reviewer model** (`prompts/quality_review.txt`), separate from the
  generator, to check: intent correctness, variation correctness, meaning preservation,
  naturalness, ambiguity.
- LLM agreement is not proof of correctness; human review is required for Burmese
  linguistic quality.

### 4.5 Human verification

- Review rubric: Naturalness (Natural/Unnatural), Intent correctness
  (Correct/Incorrect/Ambiguous), Variation correctness (Correct/Incorrect), Meaning
  preservation (Preserved/Changed), Final decision (Accept/Reject/Revise).
- Review every synthetic example if possible; second independent reviewer on a subset;
  measure Cohen's kappa; document disagreement resolution rules.
- If a second reviewer is unavailable, disclose that limitation rather than claiming
  independent agreement.
- **Human-verification outcome:** the project owner reviewed the 200-record PoC subset
  first (preserved in `data/validated/poc_human_verified.jsonl` and
  `metadata/human_review_log_poc.json`) and then reviewed all 2,400 records, accepting
  them; all 2,400 are `human_verified` in `data/validated/full_human_verified.jsonl`
  with the final log in `metadata/human_review_log.json`. The independent 400-example
  human-authored test set was likewise reviewed and accepted by the project owner
  (`data/independent_eval/independent_test_human_verified.jsonl`;
  `data/independent_eval/human_review_log.json`). The 2,400 synthetic records remain
  single-reviewer verified (per-field rubric ratings not separately recorded). For the
  independent test set, two additional reviewers blind second-reviewed a stratified
  200-example subset (25/intent, 50/variation) and matched original labels on all 200
  examples for intent and variation (Cohen's kappa = 1.000 each; pairwise = 1.000;
  `research/reviewer_agreement_report.md`). This perfect-agreement ceiling effect and the
  fact that 200/400 examples were second-reviewed are disclosed; no disagreements
  required adjudication.

### 4.6 Quality reports

Generate reports from actual validation results only. Report schema validity, Unicode
validity, duplicates, label consistency, and review status counts (generated candidates,
accepted, rejected, pending). Never publish invented or estimated quality statistics.

## 5. Splitting and Leakage Prevention

- Group-based splitting on `semantic_group_id` using `GroupShuffleSplit`
  (implemented in `src/processing/split.py`).
- All variants of the same scenario stay in the same split.
- Target split ratio for synthetic development data: 70% train / 15% validation / 15% test
  (applied to accepted data, not to unfiltered candidates). The pipeline splits groups
  within each `intent` stratum (`--stratify-field intent`) so every split contains all
  eight intents; verify no `semantic_group_id` overlap.
- Actual PoC split (seed 42): 50 groups -> 34 train / 8 validation / 8 test groups
  (136 / 32 / 32 records), with all four variations and all eight intents in each split.
- Actual full-dataset split (seed 42): 600 groups -> 424 train / 88 validation / 88 test
  groups (1,696 / 352 / 352 records; 53 / 11 / 11 scenarios per intent), balanced across
  all eight intents and four variations in every split with no semantic-group overlap.
- **Independent human test set:** 400 human-authored examples, balanced across intents
  (48–52 per intent), variations (100 each), and domains (64–68 each), written
  independently of the synthetic pipeline and kept separate from synthetic training data
  and the public synthetic HF release (`data/independent_eval/independent_test_human_verified.jsonl`).
  Validation confirmed 400/400 valid and 0 overlap with the synthetic dataset; all 400
  are `human_verified` by a single reviewer.

## 6. Evaluation Framework

### Models

- Encoders: XLM-RoBERTa (`FacebookAI/xlm-roberta-base`), mBERT
  (`google-bert/bert-base-multilingual-cased`), optionally MyanBERTa.
- Instruction-tuned: Qwen-family checkpoint (verify tokenizer/license/hardware) or
  SEA-LION regional model.

### Experiments

| ID | Training data | Purpose |
|---|---|---|
| E1 | No fine-tuning (zero-shot / protocol-documented baseline) | Baseline |
| E2 | Synthetic standard Burmese only | Standard-only training |
| E3 | Synthetic all variations | Variation-aware training |
| E4 | Synthetic standard + code-switching | Targeted robustness |
| E5 | Synthetic standard + all variations | Combined variation training |

Evaluate each model separately per variation, plus cross-variation generalization
(train standard → test each other variation; train mixed → test each other variation)
and human-set generalization (Evaluation B).

Notation: do not present a fine-tuned baseline as a true zero-shot result; document the
classification head/protocol.

### Metrics (`src/evaluation/metrics.py`)

- Accuracy, macro precision/recall/F1.
- Per-class precision/recall/F1; classification report.
- Per-variation macro F1.
- Confusion matrices.
- Semantic-group consistency.
- Confidence intervals (e.g., paired bootstrap) and multiple random seeds for
  fine-tuning.
- Do not claim improvement from a single higher score; report uncertainty and statistical
  comparison.

## 7. Publication and Reproducibility

- Pin dependency versions in `requirements.txt`; record Python/PyTorch/CUDA versions and
  run configuration per experiment.
- Publish Hugging Face dataset as **private first**, verify release, then make public.
- Dataset card (`README.md`) covers description, motivation, intended use, structure,
  label definitions, variation categories, generation methodology, human verification,
  split methodology, evaluation results, limitations, ethics, license, citation.
- Published public synthetic release at
  https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust after private-first
  verification (`data/train.parquet`, `data/validation.parquet`, `data/test.parquet`,
  metadata, dataset card, CC-BY-4.0 LICENSE). The independent human test set is kept
  separately controlled (`data/independent_eval/`) and is not included in the synthetic
  HF release.

## 8. Ethical and Validity Considerations

- Do not claim the synthetic dataset represents all Myanmar speakers or regional Burmese
  varieties; that requires representative sampling.
- Avoid personal/sensitive information in prompts and generated text.
- Disclose synthetic data limitations, generator/annotator bias, and any missing second
  human reviewer.
- Keep Unicode corruption, normalization differences, and spelling variation as
  separate phenomena from the four natural writing-style categories.
