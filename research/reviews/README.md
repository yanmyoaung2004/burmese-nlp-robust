# Second Reviewer Working Files

Give each independent reviewer their own file:

- `research/reviews/reviewer2_blind_200.csv`
- `research/reviews/reviewer3_blind_200.csv` (optional third reviewer / second independent annotator)

Do **not** give reviewers:

- `data/independent_eval/independent_test_human_verified.jsonl` (contains original labels)
- any model predictions or experiment outputs
- another reviewer's completed file

Each reviewer should read only:

1. `research/second_reviewer_guide.md`
2. `research/annotation_guidelines.md` (or `research/reviewer_cheatsheet.md`)

They fill `reviewer_intent`, `reviewer_variation`, and optionally `reviewer_notes` for
all 200 rows and save as UTF-8 CSV with the same filename or clearly named
(`reviewer2_completed.csv` / `reviewer3_completed.csv`).
