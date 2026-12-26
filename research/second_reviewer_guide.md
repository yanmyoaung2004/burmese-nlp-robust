# Second Reviewer Package — Independent Test Set

To measure annotation reliability for the 400-example independent human-authored test
set, a second fluent Burmese reviewer should independently annotate a **200-example
stratified subset** without seeing the original labels.

## Files

- `research/second_review_blind_200.csv` — 200 examples with only `id`, `text`, and
  blank `reviewer_intent`, `reviewer_variation`, `reviewer_notes`. Original labels are
  held separately in `data/independent_eval/independent_test_human_verified.jsonl`.
- `research/annotation_guidelines.md` — label/variation/domain rules.
- `research/second_reviewer_guide.md` — this guide.

## Reviewer instructions

1. Read `research/annotation_guidelines.md` first.
2. For every row, fill:
   - `reviewer_intent` — one of: `information_request`, `explanation_request`,
     `recommendation_request`, `comparison_request`, `help_request`, `complaint`,
     `opinion_expression`, `definition_request`.
   - `reviewer_variation` — one of: `standard`, `conversational`, `code_switched`,
     `informal`.
   - `reviewer_notes` — optional brief reason for any difficulty/uncertainty.
3. Do not look at the original labels or model predictions before finishing.
4. Save the completed CSV as UTF-8, preserving the header and `id` values.

## After completion

Run the agreement script (uses Cohen's kappa for intent and variation separately):

```powershell
.venv\Scripts\python.exe scripts\compute_agreement.py research\second_review_blind_200.csv --reference data\independent_eval\independent_test_human_verified.jsonl --report data\independent_eval\second_reviewer_agreement.json --adjudication research\second_review_adjudication.csv
```

This produces:
- `data/independent_eval/second_reviewer_agreement.json` — percent agreement, Cohen's
  kappa for intent and variation, per-class agreement, and disagreement counts.
- `research/second_review_adjudication.csv` — rows where the reviewer disagreed,
  preserving both original and second-reviewer labels for adjudication. Original labels
  are never overwritten; adjudication should be documented separately.

## Sampling

The 200 examples are stratified: 25 per intent (total 200) and 50 per variation
(total 200), selected deterministically from the 400 independent test examples.
