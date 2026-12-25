# Quality Report — Dataset

Generated from actual pipeline artifacts. All counts below are
computed from validation/review outputs; no statistics are estimated.

## Generation
- Batches: 56
- Requested candidates: 2400
- Initial independent-review flags: 49
- Batches requiring repair: 28

## Validation
- Raw candidates: 2400
- Schema + Unicode accepted: 2400
- Rejected: 0
- Warnings: 0
- Duplicates removed (exact + normalized): 0
- Semantic groups: 600
- Incomplete groups: 0

### Distribution (validated records)
- **by_intent:** {"comparison_request": 300, "complaint": 300, "definition_request": 300, "explanation_request": 300, "help_request": 300, "information_request": 300, "opinion_expression": 300, "recommendation_request": 300}
- **by_variation:** {"code_switched": 600, "conversational": 600, "informal": 600, "standard": 600}
- **by_domain:** {"daily_life": 400, "education": 400, "finance": 400, "shopping": 400, "technology": 400, "travel": 400}

## Independent Machine Review
- Reviewer: opencode-go/deepseek-v4.1-flash (separate review subagent sessions)
- Reviewed: 2200 / 2400
- Machine accepted: 2200
- Machine rejected: 0
- Status counts after machine review (before full human verification): {"human_verified": 200, "machine_reviewed": 2200}

> **Limitation:** Machine review is assistive only. The machine reviewer used
> separate subagent sessions of the same model family, not an independently
> trained reviewer model.

## Human Verification
- Reviewer: project owner (user)
- Timestamp: 2026-12-25T15:42:08.595221+00:00
- Decision: accept
- Records updated: 2400
- Final status counts: {"human_verified": 2400}
- Per-field rubric ratings recorded: False
- Second reviewer / inter-annotator agreement: False

> **Limitation:** Human verification was performed by a single reviewer; no independent second reviewer or Cohen's kappa is available. An independently human-written
> test set is still required for RQ4.
