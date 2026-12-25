# Research Gap — BurmeseNLP-Robust

**Project:** BurmeseNLP-Robust — A Synthetic Benchmark for Burmese Linguistic Variation and NLP Robustness
**Version:** 1.0 (2026-12-25)
**Evidence base:** `research/literature_review.md` / `research/literature_review.csv` (24 sources)

---

## 1. Background

Burmese (Myanmar) is a low-resource, tonal, Sino-Tibetan language with limited publicly
available NLP resources. Recent work has produced Burmese pre-trained language models
(MyanmarBERT, MyanBERTa, Burmese BERT/ELECTRA; L03–L05), component corpora for POS tagging
and NER (myPOS, myNER; L06–L07), and evaluation benchmarks for NLI and LLM capabilities
(myXNLI, BURMESE-SAN; L01–L02). Sentence classification datasets exist for specific tasks
such as hate speech, news classification, and ethnic language identification (L08), but
there is no controlled benchmark for **user intent classification across Burmese writing
styles**.

Burmese speakers express the same intent differently depending on register and context:
formal written Burmese, everyday conversational Burmese, Burmese-English code-switching,
and informal spelling/expressions. Understanding whether multilingual models handle these
variations is important for practical NLP systems serving Burmese users.

## 2. Existing Burmese NLP Resources

| Resource | Task / Content | Gap relevant to this project |
|---|---|---|
| Myanmar XNLI / myXNLI (L01) | NLI; 7,500 human-translated dev/test pairs + MT training data; community + expert verification | NLI only; no intent classification or controlled writing-style variation; training data is machine-translated |
| BURMESE-SAN (L02) | Seven subtasks (QA, sentiment, toxicity, causal reasoning, NLI, summarization, MT) | Broad LLM benchmark; not intent classification; no per-variation robustness analysis |
| MyanmarBERT / MyanBERTa / Burmese BERT+ELECTRA (L03–L05) | Monolingual pre-trained encoders and corpora | Standard monolingual text; evaluated on POS/NER/segmentation; no writing-style robustness evaluation |
| myPOS (L06) | 11,000 sentences manually segmented and POS-tagged; later extended | Wikipedia-style standard text; not conversational/code-switched; no intent labels |
| myNER (L07) | Word-level NER corpus with 7-tag scheme and POS; benchmarked with CRF/BiLSTM-CRF | NER only; strong class imbalance (macro F1 0.7429 vs weighted F1 0.9811) |
| KAConvText datasets (L08) | Hate speech (binary), news classification, ethnic language ID | Task-specific datasets; no shared taxonomy across writing styles; intent classification absent |
| Burmese Speech Corpus + FST normalization (L09) | Speech corpus, text normalization, G2P for TTS | Speech/TTS focus; confirms normalization is nontrivial but not a variation benchmark |
| Burmese-English Code-Mixed Corpus (L11) | 1,111 human-curated code-mixed sentences | Unlabeled text only; no intent, domain, variation, or review metadata; small |
| MEASR (L12) | ~10 hours of Myanmar-English code-switched speech from IT teaching | Speech only; limited domain; no text intent annotations |
| SEA-LION (L13) | Multilingual LLM family supporting Burmese among 11 SEA languages | General model; no controlled Burmese variation/intent evaluation |

**Summary:** Resources are fragmented across tasks, and none connects intent, domain,
writing-style variation, and semantic-equivalence grouping.

## 3. Existing Research on Burmese-English Code-Switching

- General code-switching benchmarks (GLUECoS, LinCE; L17–L18) cover pairs such as
  English-Hindi, English-Spanish, Nepali-English, and Arabic-English, but **do not include
  Burmese**.
- Prior work suggests multilingual pre-trained models do not automatically handle
  code-switching well (L19), and artificial code-switched augmentation can help (L17).
- Burmese-English resources found are either small and unlabeled (1,111-sentence corpus;
  L11) or speech-only (MEASR; L12). No public text dataset annotates intent across
  Burmese-English code-switched utterances.

## 4. Existing Research on Orthographic Variation and Normalization

- Myanmar Unicode requires script-specific storage order and handling of vowels/diacritics
  and medials; visual order can differ from storage order (UTN #11; L10).
- Practical Burmese text normalization and G2P have been implemented with finite-state
  grammars (L09), showing normalization is a language-specific engineering problem.
- Multilingual robustness work shows typographical noise and real-world noise degrade
  multilingual models, especially for lower-resource languages (L23–L24), and noise
  robustness can be improved with augmentation/contrastive pretraining (L24).
- **Important distinction:** Unicode corruption, normalization differences, and spelling
  variation are separate phenomena. This project will not deliberately inject invalid
  Unicode sequences to create a variation category (per `plan.md` §3.3). Original `text`
  is preserved and NFC-normalized text is stored separately.

## 5. Limitations in Current Datasets and Evaluation Methods

1. **No multi-variation Burmese intent benchmark.** Existing Burmese classification data
   either target other tasks or do not annotate writing style.
2. **No semantic-group control.** Equivalent utterances in different styles are not
   linked, so random splits can leak the same underlying scenario across train/test.
3. **Limited human verification.** Machine-translated and LLM-generated Burmese data can
   contain translation artifacts, unnatural phrasing, and label noise; existing work
   (L01) shows expert verification materially matters.
4. **Evaluation often reports only aggregate accuracy.** Per-variation macro F1,
   confusion matrices, semantic-group consistency, and confidence intervals are needed to
   diagnose robustness.
5. **No independent human-written test set for Burmese intent classification.** Without
   it, synthetic held-out performance cannot establish real-world generalization (RQ4).
6. **Model coverage for Burmese is uneven.** Multilingual encoders (XLM-R, mBERT), regional
   instruction-tuned models (SEA-LION), and general LLMs (Qwen3) must be checked for
   tokenizer coverage, license, and compute requirements before selection.

## 6. Proposed Contribution (to be validated by experiments)

If the work succeeds, the project aims to contribute:

1. A documented **synthetic Burmese linguistic-variation benchmark** for intent
   classification with eight intent labels, four primary variation labels, six domains,
   semantic-group IDs, and reproducible generation metadata.
2. An empirical comparison of multilingual NLP models (XLM-R, mBERT, and an
   instruction-tuned model) across Standard, Conversational, Code-switched, and Informal
   Burmese.
3. An investigation of whether synthetic variation-aware fine-tuning improves
   generalization to an independently written, human-verified Burmese test set.

These are prospective contributions, not established results; they will only be claimed
if the experiments confirm them.

## 7. Research Questions

- **RQ1:** How accurately do multilingual NLP models classify Burmese user intents across
  different linguistic variations?
- **RQ2:** Which types of Burmese linguistic variation cause the greatest reduction in
  classification performance?
- **RQ3:** Can synthetic Burmese training data improve model robustness across linguistic
  variations?
- **RQ4:** Does training with synthetic data generalize to independently written,
  human-validated Burmese examples?
