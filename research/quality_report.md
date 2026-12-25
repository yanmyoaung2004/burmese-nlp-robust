# Quality Report — PoC Candidate Dataset

Generated from actual pipeline artifacts on 2026-12-25. All counts below are
computed from validation/review outputs; no statistics are estimated.

## Generation
- Batches: 8
- Requested candidates: 200
- Initial independent-review flags: 16
- Batches requiring repair: 6

## Validation
- Raw candidates: 200
- Schema + Unicode accepted: 200
- Rejected: 0
- Warnings: 0
- Duplicates removed (exact + normalized): 0
- Semantic groups: 50
- Incomplete groups: 0

### Distribution (validated records)
- **by_intent:** {"comparison_request": 24, "complaint": 24, "definition_request": 24, "explanation_request": 28, "help_request": 24, "information_request": 28, "opinion_expression": 24, "recommendation_request": 24}
- **by_variation:** {"code_switched": 50, "conversational": 50, "informal": 50, "standard": 50}
- **by_domain:** {"daily_life": 32, "education": 36, "finance": 32, "shopping": 32, "technology": 36, "travel": 32}

## Independent Machine Review
- Reviewer: opencode-go/deepseek-v4.1-flash (separate review subagent sessions)
- Reviewed: 200 / 200
- Machine accepted: 200
- Machine rejected: 0
- Status counts: {"machine_reviewed": 200}

> **Limitation:** Machine review is assistive only. The machine reviewer used
> separate subagent sessions of the same model family, not an independently
> trained reviewer model.

## Human Verification
- Reviewer: project owner (user)
- Timestamp: 2026-12-25T13:44:53.171900+00:00
- Decision: accept
- Records updated: 200
- Final status counts: {"human_verified": 200}
- Per-field rubric ratings recorded: False
- Second reviewer / inter-annotator agreement: False

> **Limitation:** Human verification was performed by a single reviewer; no independent second reviewer or Cohen's kappa is available. An independently human-written
> test set is still required for RQ4.
