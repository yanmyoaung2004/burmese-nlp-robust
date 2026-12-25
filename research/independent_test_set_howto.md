# Independent Human-Written Test Set — File Format Guide

Fill **`research/independent_test_set_fillable.csv`** (400 pre-structured rows:
100 scenarios × 4 variations) or create your own CSV/JSONL with the same fields.

## File format

- Format: CSV, UTF-8 encoding (Excel/Google Sheets: export as CSV UTF-8).
- One example per row; keep the exact header:

```csv
id,text,intent,variation,domain,source,generator_model,semantic_group_id,generation_version,review_status,notes
```

## Columns

| Column | What to write |
|---|---|
| `id` | Already prefilled (`indep-000001` ...), or use unique sequential IDs |
| `text` | Burmese sentence, single line, valid Unicode, no leading/trailing/double spaces, no typos |
| `intent` | One of the 8 exact labels below |
| `variation` | One of the 4 exact labels below |
| `domain` | One of the 6 exact labels below |
| `source` | `human` |
| `generator_model` | Leave empty |
| `semantic_group_id` | Prefilled (`indep-scenario-000001` ...); all 4 variants of a scenario share it |
| `generation_version` | `human-v1` |
| `review_status` | `pending` (leave as-is; update after review) |
| `notes` | Optional; leave empty if none |

## Allowed values (exact spelling)

**Intents (8):**

```text
information_request
explanation_request
recommendation_request
comparison_request
help_request
complaint
opinion_expression
definition_request
```

**Variations (4):**

```text
standard
conversational
code_switched
informal
```

**Domains (6):**

```text
technology
education
daily_life
finance
shopping
travel
```

## Pre-structured fillable file

`research/independent_test_set_fillable.csv` is already prefilled with:

- 400 rows = **100 scenarios × 4 variations**
- IDs `indep-000001` ... `indep-000400`
- `semantic_group_id` `indep-scenario-000001` ... `indep-scenario-000100`
- Balanced intents (4 intents × 13 scenarios, 4 intents × 12 scenarios)
- Balanced domains (4 domains × 17 scenarios, 2 domains × 16 scenarios)
- Variation order per scenario: `standard`, `conversational`, `code_switched`, `informal`
- `source=human`, `generation_version=human-v1`, `review_status=pending`

You only need to fill the `text` column (and optionally `notes`). Keep the prefilled
labels/grouping unless you intentionally redesign the balance.

If you prefer your own layout, aim for **400–600 rows** balanced across intents,
variations, and domains, with 4 variants per semantic scenario.

## Writing rules

- Write **new** examples; do not copy or paraphrase the synthetic dataset.
- `standard`: conventional written Burmese.
- `conversational`: natural everyday spoken Burmese; no heavy English mixing or slang.
- `code_switched`: Burmese-English mixed naturally inside Burmese sentence structure
  (not a full English sentence).
- `informal`: clear informal/colloquial writing features (`ကွာ`/`ကွ`/`ဟ`/`ဟေ့`,
  relaxed/colloquial forms); not merely polite particles (`ဗျ`/`နော်`); no typos or
  invalid Unicode.
- All 4 variants of a scenario preserve the same intent and meaning.
- Follow `research/annotation_guidelines.md` for ambiguous intents:
  - `definition_request` asks the meaning of a term/concept;
  - `explanation_request` asks how/why something works;
  - `information_request` asks for a fact;
  - `complaint` expresses dissatisfaction about a specific issue;
  - `opinion_expression` states a personal view/judgment.

## Example of one 4-row scenario

```csv
indep-000001,"<standard Burmese sentence>",information_request,standard,travel,human,,indep-scenario-000001,human-v1,pending,
indep-000002,"<conversational Burmese version>",information_request,conversational,travel,human,,indep-scenario-000001,human-v1,pending,
indep-000003,"<Burmese-English code-switched version>",information_request,code_switched,travel,human,,indep-scenario-000001,human-v1,pending,
indep-000004,"<informal Burmese version>",information_request,informal,travel,human,,indep-scenario-000001,human-v1,pending,
```

Do not use newlines inside a sentence. If your sentence contains commas, wrap the text
field in double quotes (spreadsheet exports do this automatically).

## What happens after you fill it

1. You tell me the file is ready.
2. I run `scripts/validate_independent_test.py` to check schema, Unicode, balance, and
   overlap with the synthetic dataset.
3. I run `scripts/apply_human_review.py` once reviewed.
4. I run `scripts/run_independent_eval.py` on the saved XLM-R/mBERT models and update the
   report with actual RQ4 results.
