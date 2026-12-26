# Reviewer Cheat Sheet — 200 Blind Examples

**Task:** For each row, read `text` and assign exactly one `reviewer_intent` and one
`reviewer_variation` using your own knowledge of Burmese. Do not change `id` or `text`.
Do not look at any model predictions or other reviewers' files.

## Allowed `reviewer_intent` values (8)

```text
information_request      asks for a fact or general information
explanation_request      asks how/why something works (explain a concept/process)
recommendation_request   asks for suggestions, advice, or a good option
comparison_request       asks how two or more things differ or to compare them
help_request             asks someone to do/fix/help with a practical task
complaint                expresses dissatisfaction about a specific issue
opinion_expression       states a personal view, judgment, or stance
definition_request       asks what a term or concept means
```

Boundary reminders:
- "What does X mean?" → `definition_request`.
- "Why/how does X work?" → `explanation_request`.
- "What is/when/where/who...?" factual lookup → `information_request`.
- "Which should I choose / any suggestions?" → `recommendation_request`.
- "How are A and B different?" (no choice requested) → `comparison_request`.
- "Please [write/fix/book/do something] for me" → `help_request`.
- Dissatisfaction about a specific issue → `complaint` (not general `opinion_expression`).

## Allowed `reviewer_variation` values (4)

```text
standard          conventional formal written Burmese
conversational    natural everyday spoken Burmese (no heavy English/slang)
code_switched     natural Burmese-English mixing inside Burmese structure
informal          clear informal/colloquial writing features (e.g. ကွာ/ကွ/ဟ/ဟေ့,
                  relaxed forms); not merely polite particles (ဗျ/နော်)
```

## Output

Fill all 200 rows:

- `reviewer_intent`
- `reviewer_variation`
- `reviewer_notes` (optional; note uncertainty or ambiguity)

Save as UTF-8 CSV with the same header and row IDs.

If genuinely ambiguous between two intents or variations, choose the dominant one and
note the ambiguity in `reviewer_notes`; do not leave the label blank.
