# Second Reviewer Package — Independent Test Set

To measure annotation reliability for the 400-example independent human-authored test
set, a second fluent Burmese reviewer should independently annotate a **200-example
stratified subset** without seeing the original labels.

## Files

- `research/second_review_blind_200.csv` — original blank blind sheet (200 examples:
  only `id`, `text`, and blank reviewer fields). Original labels are held separately in
  `data/independent_eval/independent_test_human_verified.jsonl`.
- `research/reviews/reviewer2_blind_200.csv` — copy for independent reviewer 2.
- `research/reviews/reviewer3_blind_200.csv` — optional copy for independent reviewer 3.
- `research/reviews/reviewer_cheatsheet.md` — one-page allowed labels + boundary rules
  to give each reviewer.
- `research/annotation_guidelines.md` — full label/variation/domain rules.
- `research/reviews/README.md` — file-handling rules (do not share original labels or
  other reviewers' annotations).

## Reviewer instructions

1. Read `research/reviews/reviewer_cheatsheet.md` (and optionally
   `research/annotation_guidelines.md`) first.
2. For every row, fill:
   - `reviewer_intent` — one of: `information_request`, `explanation_request`,
     `recommendation_request`, `comparison_request`, `help_request`, `complaint`,
     `opinion_expression`, `definition_request`.
   - `reviewer_variation` — one of: `standard`, `conversational`, `code_switched`,
     `informal`.
   - `reviewer_notes` — optional brief reason for any difficulty/uncertainty.
3. Do not look at the original labels, model predictions, or another reviewer's labels
   before finishing.
4. Save the completed CSV as UTF-8, preserving the header, `id`, and row count (200).

## Multiple independent reviewers

- **Recommended:** two additional reviewers (R2 and R3) independently annotate the same
  200 rows (easy to do with the two copies in `research/reviews/`).
- Do not let them see each other's labels until both are finished.
- For the primary agreement analysis, compare each reviewer against the original labels
  separately; optionally also compute pairwise R2–R3 agreement.
- If only one second reviewer is available, R2 alone satisfies the minimum second-review
  requirement; disclose that only one additional reviewer was used.

## After completion

Put completed files in `research/reviews/` (e.g. `reviewer2_completed.csv`,
`reviewer3_completed.csv`) and tell me. I will run for each reviewer:

```powershell
.venv\Scripts\python.exe scripts\compute_agreement.py research\reviews\reviewer2_completed.csv --reference data\independent_eval\independent_test_human_verified.jsonl --report data\independent_eval\reviewer2_agreement.json --adjudication research\reviews\reviewer2_adjudication.csv
```

This produces:
- `data/independent_eval/reviewer2_agreement.json` — percent agreement, Cohen's kappa for
  intent and variation, confusion pairs, disagreement count.
- `research/reviews/reviewer2_adjudication.csv` — rows where the reviewer disagreed,
  preserving both original and second-reviewer labels for documented adjudication.

Original labels are never silently overwritten. Disagreements are adjudicated separately
with documented notes; any label changes, if justified, will be kept as a separate
adjudicated version with history preserved.

## Sampling

The 200 examples are stratified: 25 per intent (total 200) and 50 per variation
(total 200), selected deterministically from the 400 independent test examples.
