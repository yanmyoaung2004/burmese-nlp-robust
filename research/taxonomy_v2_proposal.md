# Linguistic Variation Taxonomy v2 — Proposal (Not Applied to v1)

This document proposes finer-grained linguistic annotations for a future dataset version
(v2). **Do not add these fields retrospectively to v1.0.0 records without actually
reviewing and annotating each example.**

## Motivation

The v1 taxonomy uses four primary variation categories: `standard`, `conversational`,
`code_switched`, `informal`. These are useful for controlled evaluation, but each
category covers heterogeneous phenomena. Finer annotations would let researchers analyze
which specific linguistic features drive model errors.

## Proposed code-switching subtypes (`code_switch_type`)

| Subtype | Description | Illustrative pattern |
|---|---|---|
| `technical_term_insertion` | English technical term/name embedded in Burmese | Burmese frame + `Python` / `Wi-Fi` |
| `english_verb_insertion` | English verb/verb phrase inside Burmese syntax | Burmese + `explain` / `download` + Burmese auxiliary |
| `english_noun_phrase` | Multi-word English NP inside a Burmese clause | Burmese + English NP + Burmese particle |
| `mixed_grammar` | Both languages contribute grammatical structure | English clause + Burmese connective |
| `english_clause_alternation` | Whole English clause alternates with Burmese clauses | Burmese sentence + English clause |
| `transliterated_loanword` | Established loanword written in Burmese script | Burmese-script loanword |
| `proper_name_mixing` | Mostly proper names/product names in English | Burmese + `Android` / `Yangon` |

Additional fields for verification:
- `switching_level`: `intra_sentential` | `inter_sentential` | `lexical_only`
- `english_token_count`: integer
- `code_switch_type_confidence`: reviewer confidence

## Proposed informal subtypes (`informal_features`)

Multi-label list, annotated by a human reviewer:
- `colloquial_particle` (e.g., `ကွာ`, `ကွ`, `ဟ`, `ဟေ့`)
- `relaxed_spelling_or_contraction`
- `colloquial_vocabulary_or_slang`
- `subject_or_particle_drop`
- `informal_address_term` (e.g., `ငါ`, `ဟေ့`)
- `chat_style_punctuation_or_spacing`

Do **not** include typos, invalid Unicode, or corrupted sequences as informal features;
typos remain validation defects and are rejected.

## Proposed conversational subtypes (`conversational_features`)

Optional multi-label features:
- `spoken_particle`
- `casual_pronoun_or_address`
- `reduced_form` (e.g., contracted spoken forms)
- `discourse_marker`

## Standard features

Standard records can be annotated for:
- `formality_marker` (formal literary particles `သည်/သော/၍`)
- `technical_lexicon` (established Burmese-script technical terms)

## Annotation plan for v2

1. Draft subtype definitions and positive/negative examples.
2. Pilot-annotate at least 100 examples with two Burmese-speaking annotators.
3. Compute Cohen's kappa per subtype; refine guidelines where agreement is low.
4. Only then annotate the full dataset; keep original v1 labels unchanged and version the
   expanded schema as `v2`.
5. Publish inter-annotator agreement and disagreement adjudication with the release.

## Example record for v2

```json
{
  "id": "mmir-000003",
  "text": "Python အကြောင်း explain လုပ်ပေးပါ။",
  "intent": "explanation_request",
  "variation": "code_switched",
  "domain": "technology",
  "semantic_group_id": "scenario-000001",
  "v2_annotations": {
    "code_switch_type": "english_verb_insertion",
    "switching_level": "intra_sentential",
    "english_token_count": 2,
    "annotation_status": "pending_human_verification"
  }
}
```

## v1 freeze

Version 1.0.0 stays frozen with the four primary variations. The v2 proposal does not
modify the public v1.0.0 files.
