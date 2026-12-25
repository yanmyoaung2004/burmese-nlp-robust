# Annotation Guidelines — BurmeseNLP-Robust v1

**Purpose:** Define label boundaries, variation assignment, domain assignment, and human
review rules *before* generation, so synthetic and human annotations follow the same
protocol.

## 1. General Principles

1. Assign exactly **one** intent, **one** primary variation, and **one** domain per
   record.
2. Annotate the **primary communicative function** of the utterance, not the topic or
   the expected answer.
3. Prefer the most specific label when an utterance matches two labels, following the
   decision rules below. If still unclear after the rules, mark the example **Ambiguous**
   and exclude it from the accepted dataset.
4. Do not infer hidden context that is not present in the text.
5. Keep original `text` unchanged; record normalized text separately.

## 2. Intent Decision Rules

| Confusable pair | Rule |
|---|---|
| `definition_request` vs `explanation_request` | If the utterance asks *what X means / what X is* (a term or concept), use `definition_request`. If it asks *how X works / why X happens / to explain a process or subject*, use `explanation_request`. |
| `definition_request` vs `information_request` | A request for the meaning of a specific term/concept is `definition_request`; a general factual question not about a term's meaning is `information_request`. |
| `information_request` vs `explanation_request` | A simple factual lookup (who/when/where/how many) is `information_request`. A request to clarify a concept, mechanism, or process (why/how it works) is `explanation_request`. |
| `recommendation_request` vs `comparison_request` | If the speaker asks *which one should I choose / suggest something*, use `recommendation_request`. If the speaker asks *how A and B differ / compare A and B* without asking for a choice, use `comparison_request`. If both are explicit, label by the dominant request; if tied, mark Ambiguous. |
| `recommendation_request` vs `information_request` | A request for suggestions or advice is `recommendation_request`, even if worded as a question (e.g., asking for a good option). A request for neutral facts is `information_request`. |
| `help_request` vs `information_request` | If the speaker asks for practical assistance/action (fix this, write this, do this for me), use `help_request`. If they only ask for information, use `information_request`. |
| `help_request` vs `explanation_request` | Asking someone to perform a task is `help_request`; asking them to explain something is `explanation_request`. |
| `complaint` vs `opinion_expression` | Expression of dissatisfaction about a specific issue/service/product is `complaint`. A general personal judgment or stance without a complaint is `opinion_expression`. |
| `complaint` vs `help_request` | If a complaint includes an explicit request for resolution/assistance as its dominant function, use `help_request`; if the dominant function is expressing dissatisfaction, use `complaint`. |
| `opinion_expression` vs `information_request` | A statement of the speaker's view/judgment is `opinion_expression`; a question seeking facts is `information_request`. |

### Intent definitions quick reference

- `information_request`: asks for factual or general information.
- `explanation_request`: asks to explain a concept, process, or subject.
- `recommendation_request`: asks for suggestions or recommendations.
- `comparison_request`: asks to compare two or more things.
- `help_request`: asks for practical assistance.
- `complaint`: expresses dissatisfaction about an issue.
- `opinion_expression`: expresses a personal view or judgment.
- `definition_request`: asks for the meaning of a term or concept.

## 3. Variation Assignment Rules

Assign the **primary** variation based on the dominant characteristic:

| Variation | Assign when... | Avoid |
|---|---|---|
| `standard` | Grammatically conventional written Burmese; formal register; no intentional mixing or colloquial contractions. | Not just "sounds polite"; conversational polite forms still belong to `conversational` if natural everyday speech. |
| `conversational` | Natural everyday conversational Burmese (spoken-style particles, casual register), with no substantial English mixing and no strong informal contractions/slang. | Do not label code-switched or heavy slang as conversational. |
| `code_switched` | Burmese and English are mixed within the utterance naturally (English words/phrases embedded in Burmese structure). | Do not translate the whole utterance into English; do not just include a single proper noun/technical brand name unless it is a natural code-switch. |
| `informal` | Informal writing patterns, contractions, colloquial/slang expressions, relaxed orthography common in chat/social media. | Do not inject invalid Unicode sequences, typos, or encoding corruption to create this category. |

- If both code-switching and informal style are present, assign the dominant
  characteristic and document the secondary trait in review notes (future multilabel
  extension).
- Never assign a different intent across variants of the same semantic scenario.

## 4. Domain Assignment Rules

Assign the domain of the **topic/context** of the utterance:

- `technology`: software, devices, internet, AI, programming.
- `education`: studying, schools, courses, learning, exams.
- `daily_life`: routine life, food, family, health, home, social plans.
- `finance`: money, banking, payments, budgeting, investing.
- `shopping`: buying products, prices, stores, delivery, returns.
- `travel`: trips, transport, booking, destinations, directions.

If the topic spans two domains, choose the one most central to the utterance; if truly
indeterminate, mark Ambiguous for domain and send to adjudication (do not guess).

## 5. Semantic Group Rules

- All variants generated from the same canonical scenario share one
  `semantic_group_id` (e.g., `scenario-000001`).
- The variants must preserve the original meaning and intent; only the writing style
  changes.
- Do not create a new semantic group for stylistic variants of the same scenario.
- Do not merge different scenarios into one group just because they share an intent or
  domain.

## 6. Human Review Rubric

For each example reviewer records:

| Field | Possible values |
|---|---|
| Naturalness | Natural / Unnatural |
| Intent correctness | Correct / Incorrect / Ambiguous |
| Variation correctness | Correct / Incorrect |
| Meaning preservation | Preserved / Changed |
| Final decision | Accept / Reject / Revise |

### Acceptance

Accept only if all of:
- Naturalness = Natural
- Intent correctness = Correct
- Variation correctness = Correct
- Meaning preservation = Preserved
- Final decision = Accept

Revise when a small edit fixes the issue and the revision is documented. Reject
unnatural, mislabeled, ambiguous, or corrupted records.

### Second Reviewer and Agreement

- A subset (at least 10–20% of the accepted set, if feasible) is independently reviewed
  by a second reviewer.
- Compute Cohen's kappa on categorical decisions (especially Final decision and Intent
  correctness) and report it with the dataset.
- If no second reviewer is available, disclose this limitation explicitly; do not claim
  independent inter-annotator agreement.

## 7. Machine Review (Assistive Only)

- The independent reviewer model (`prompts/quality_review.txt`) flags possible issues.
- Machine review cannot replace human verification and must not be reported as proof of
  linguistic correctness.
- Reviewer model must be independent of the generation model.
