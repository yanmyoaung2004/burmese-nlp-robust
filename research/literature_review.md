# Literature Review — BurmeseNLP-Robust

**Compiled:** 2026-12-25  
**Sources reviewed:** 24 papers, datasets, benchmarks, and technical standards  
**Companion spreadsheet:** `research/literature_review.csv`

Scope: Burmese NLP resources, code-switching benchmarks, synthetic data generation for low-resource NLP, and multilingual robustness evaluation. Every entry below records the fields required by `plan.md` (Section 2.1). Metadata was checked against publisher pages, arXiv abstracts, ACL Anthology pages, and dataset cards on 2026-12-25.

## Coverage Summary

| Category | Count | Entries |
|---|---:|---|
| Burmese Resources | 13 | L01, L02, L03, L04, L05, L06, L07, L08, L09, L10, L11, L12, L13 |
| Models | 3 | L14, L15, L16 |
| Code-Switching | 3 | L17, L18, L19 |
| Synthetic Data | 3 | L20, L21, L22 |
| Robustness | 2 | L23, L24 |

## Burmese Resources

### L01 — Myanmar XNLI: Building a Dataset and Exploring Low-resource Approaches to Natural Language Inference with Myanmar

- **Authors:** Aung Kyaw Htet; Mark Dras
- **Year / Venue:** 2025 — Language Resources and Evaluation (Springer); arXiv:2504.09645
- **URL:** https://arxiv.org/abs/2504.09645
- **Research objective:** Extend XNLI to Myanmar and evaluate multilingual and monolingual models plus data augmentation
- **Language(s):** Burmese (Myanmar)
- **Dataset size:** 7,500 human-translated dev/test NLI pairs; machine-translated training set from MultiNLI; parallel across 15 XNLI languages
- **Methodology:** Community crowd-sourced translation followed by expert verification; fine-tuning and data augmentation experiments
- **Models / approaches:** XLM-R, mDeBERTa, monolingual RoBERTa, monolingual DeBERTa-v3, MyanBERTa
- **Limitations:** NLI task only; training data machine-translated; no code-switching informal-style or intent annotation; style variation not controlled
- **Relevance to this project:** Closest prior Burmese benchmark; demonstrates expert verification value and model baselines; leaves linguistic-variation robustness unaddressed

### L02 — BURMESE-SAN: Burmese NLP Benchmark for Evaluating Large Language Models

- **Authors:** Thura Aung; Jann Railey Montalan; Jian Gang Ngui; Peerat Limkonchotiwat
- **Year / Venue:** 2026 — arXiv:2602.18788
- **URL:** https://arxiv.org/abs/2602.18788
- **Research objective:** Build a holistic Burmese benchmark for LLM evaluation across understanding, reasoning, and generation
- **Language(s):** Burmese
- **Dataset size:** Seven subtasks: QA, sentiment analysis, toxicity detection, causal reasoning, NLI, abstractive summarization, machine translation
- **Methodology:** Native-speaker-driven data construction; large-scale evaluation of open-weight and commercial LLMs
- **Models / approaches:** Open-weight and commercial LLMs
- **Limitations:** Broad benchmark but does not target intent classification or controlled linguistic-variation categories; no robustness intervention study
- **Relevance to this project:** Shows active Burmese LLM evaluation landscape and remaining gaps in variation-aware intent benchmarks

### L03 — MyanmarBERT: Myanmar Pre-trained Language Model using BERT

- **Authors:** S. Win; W. Pa Pa
- **Year / Venue:** 2021 — ICCA 2021 (pp. 402-407)
- **URL:** http://www.nlpresearch-ucsy.edu.mm/mybert.html
- **Research objective:** Release a large monolingual Myanmar corpus (MyCorpus) and train a BERT-based Myanmar language model
- **Language(s):** Burmese
- **Dataset size:** Large monolingual Myanmar corpus MyCorpus (exact size not verified in accessible sources)
- **Methodology:** BERT pre-training on MyCorpus; fine-tuning for POS tagging and NER
- **Models / approaches:** MyanmarBERT; comparison with mBERT
- **Limitations:** Evaluated only on POS and NER; standard monolingual text; no variation robustness or intent classification
- **Relevance to this project:** Evidence that monolingual Burmese pre-training helps some tasks; motivates comparing multilingual vs Burmese-specific models

### L04 — Pre-trained Models and Evaluation Data for the Myanmar Language

- **Authors:** S. Jiang; X. Huang; X. Cai; N. Lin
- **Year / Venue:** 2021 — 28th International Conference on Neural Information Processing (ICONIP 2021)
- **Research objective:** Develop Burmese BERT and ELECTRA pre-trained models and evaluation data for Myanmar NLP
- **Language(s):** Burmese
- **Dataset size:** Burmese pre-training corpus and evaluation data for POS tagging and text classification (exact sizes not verified)
- **Methodology:** SentencePiece-based pre-training; fine-tuning on POS tagging and text classification
- **Models / approaches:** Burmese BERT; Burmese ELECTRA
- **Limitations:** Task coverage limited to POS and text classification; no fine-grained variation taxonomy or robustness analysis
- **Relevance to this project:** Shows existing Burmese pre-trained models and classification tasks but not intent classification across writing styles

### L05 — MyanBERTa: A Pre-trained Language Model For Myanmar

- **Authors:** Aye Mya Hlaing; Win Pa Pa
- **Year / Venue:** 2022 — International Conference on Communication and Computer Research (ICCR 2022)
- **URL:** https://huggingface.co/UCSYNLP/MyanBERTa
- **Research objective:** Pre-train a RoBERTa-style Myanmar language model on a large word-segmented corpus
- **Language(s):** Burmese
- **Dataset size:** 5,992,299 sentences; 136M words
- **Methodology:** Byte-level BPE tokenizer of 30,522 subword units learned after word segmentation; RoBERTa-style pre-training; fine-tuning on NER, POS, and word segmentation
- **Models / approaches:** MyanBERTa; compared with MyanmarBERT and mBERT
- **Limitations:** Corpus is standard monolingual text; no code-switching or informal-style evaluation; no intent classification
- **Relevance to this project:** Strong Burmese encoder option; confirms segmentation/tokenization quirks for Burmese

### L06 — myPOS: Myanmar Part-of-Speech Corpus

- **Authors:** Khin War War Htike; Ye Kyaw Thu; Zuping Zhang; Win Pa Pa; Yoshinori Sagisaka; Naoto Iwahashi (2017); Zar Zar Hlaing; Ye Kyaw Thu; Myat Myo Nwe Wai; Thepchai Supnithi; Ponrudee Netisopakul (2020 extension)
- **Year / Venue:** 2017 — CICLING 2017; iSAI-NLP 2020 extension; GitHub corpus
- **URL:** https://github.com/ye-kyaw-thu/myPOS
- **Research objective:** Create a manually word-segmented and POS-tagged Myanmar corpus
- **Language(s):** Burmese
- **Dataset size:** 11,000 sentences; 264,920 words (242,865 if compound words counted); later extended in v3.0
- **Methodology:** Manual word segmentation and POS tagging with six segmentation rules; corpus drawn from Wikipedia domains
- **Models / approaches:** POS tagging methods (six compared in 2017); later neural taggers
- **Limitations:** Standard Wikipedia text; not conversational or code-switched; no intent or variation labels
- **Relevance to this project:** Documents Burmese word-boundary ambiguity and annotation rules; useful segmentation conventions for Burmese text processing

### L07 — myNER: Contextualized Burmese Named Entity Recognition with Bidirectional LSTM and fastText Embeddings via Joint Training with POS Tagging

- **Authors:** Kaung Lwin Thant; Kwankamol Nongpong; Ye Kyaw Thu; Thura Aung; Khaing Hsu Wai; Thazin Myint Oo
- **Year / Venue:** 2025 — IEEE ICCI-2025; arXiv:2504.04038
- **URL:** https://arxiv.org/abs/2504.04038
- **Research objective:** Release a word-level Burmese NER corpus with a 7-tag scheme and POS tags and benchmark NER models
- **Language(s):** Burmese
- **Dataset size:** Word-level NER corpus with 7-tag scheme and POS tags (size not stated in abstract)
- **Methodology:** Corpus annotation; CRF; BiLSTM-CRF; fastText embeddings; joint training with POS
- **Models / approaches:** CRF; BiLSTM-CRF; fastText embeddings
- **Limitations:** NER/POS only; standard text; low macro F1 (0.7429) despite high weighted F1 shows class imbalance
- **Relevance to this project:** Illustrates annotation scarcity and label imbalance in Burmese tasks; supports need for human-verified data

### L08 — KAConvText: Novel Approach to Burmese Sentence Classification using Kolmogorov-Arnold Convolution

- **Authors:** Ye Kyaw Thu; Thura Aung; Thazin Myint Oo; Thepchai Supnithi
- **Year / Venue:** 2025 — arXiv:2507.06753
- **URL:** https://arxiv.org/abs/2507.06753
- **Research objective:** Evaluate Kolmogorov-Arnold convolution for three Burmese sentence classification tasks
- **Language(s):** Burmese
- **Dataset size:** Three datasets: imbalanced binary hate speech, balanced multiclass news classification, imbalanced multiclass ethnic language identification (sizes not in abstract)
- **Methodology:** Sentence classification with fastText embeddings (static and fine-tuned), CBOW/Skip-gram, CNNs, CNN-KAN, KAConvText with MLP/KAN heads
- **Models / approaches:** KAConvText; CNN; CNN-KAN; fastText embeddings
- **Limitations:** Task-specific labels; no linguistic variation annotation; standard datasets not released as a unified variation benchmark
- **Relevance to this project:** Closest Burmese sentence-classification work; shows intent classification is not yet covered and highlights balanced vs imbalanced evaluation

### L09 — Burmese Speech Corpus, Finite-State Text Normalization and Pronunciation Grammars with an Application to Text-to-Speech

- **Authors:** Yin May Oo; Theeraphol Wattanavekin; Chenfang Li; Pasindu De Silva; Supheakmungkol Sarin; Knot Pipatsrisawat; Martin Jansche; Oddur Kjartansson; Alexander Gutkin
- **Year / Venue:** 2020 — LREC 2020 (pp. 6328-6339)
- **URL:** https://aclanthology.org/2020.lrec-1.777/
- **Research objective:** Release a crowd-sourced multi-speaker Burmese speech corpus plus FST grammars for text normalization and G2P for TTS
- **Language(s):** Burmese
- **Dataset size:** Crowd-sourced multi-speaker speech corpus (size not in abstract); FST normalization and G2P grammars
- **Methodology:** Open-source FST grammars; LSTM-RNN multi-speaker TTS
- **Models / approaches:** LSTM-RNN TTS; FST normalization/G2P
- **Limitations:** Speech/TTS focus; normalization rules are not a benchmark of user writing-style variation
- **Relevance to this project:** Shows Burmese text normalization is nontrivial and requires language-specific rules; supports keeping normalization separate from variation labels

### L10 — Representing Myanmar in Unicode: Details and Examples (UTN #11, Version 4)

- **Authors:** Martin Hosken
- **Year / Venue:** 2012 — Unicode Technical Note #11
- **URL:** https://www.unicode.org/notes/tn11/
- **Research objective:** Specify how Myanmar script should be encoded and ordered in Unicode
- **Language(s):** Burmese
- **Dataset size:** Technical specification (not a dataset)
- **Methodology:** Normative guidance on Myanmar Unicode storage order and vowel/diacritic ordering
- **Models / approaches:** N/A
- **Limitations:** Technical note not an empirical model evaluation; storage-order requirements differ from visual order and cause normalization issues
- **Relevance to this project:** Ground truth for Unicode validation rules; motivates checking storage order without injecting invalid sequences

### L11 — Burmese-English Code-Mixed Corpus

- **Authors:** Khant Sint Heinn (Kalix Louis), DatarrX
- **Year / Venue:** 2026 — Hugging Face Datasets (1,111 rows; Apache-2.0)
- **URL:** https://huggingface.co/datasets/DatarrX/Burmese-English-Code-Mixed-Corpus
- **Research objective:** Provide a human-curated general-purpose Burmese-English code-mixed sentence collection
- **Language(s):** Burmese-English code-mixed
- **Dataset size:** 1,111 unique sentences
- **Methodology:** Manual curation and verification; text-only corpus
- **Models / approaches:** N/A (text generation/fill-mask style corpus)
- **Limitations:** Unlabeled text only; no intent, domain, variation, or review metadata; small (1.1K sentences)
- **Relevance to this project:** Confirms real code-mixed Burmese text exists and is scarce; our benchmark adds intent labels and domain/variation metadata with grouped splits

### L12 — Myanmar-English Code-Switching Speech Dataset: MEASR

- **Authors:** Theingi Aye; Win Pa Pa; Hay Mar Soe Naing
- **Year / Venue:** 2025 — O-COCOSDA 2025 (pp. 1-6); IEEE
- **URL:** https://ieeexplore.ieee.org/document/11385063/
- **Research objective:** Release a spontaneous Myanmar-English intra-sentential code-switching speech dataset
- **Language(s):** Myanmar-English code-switching (speech)
- **Dataset size:** About 10 hours of speech; 16 kHz, mono, 16-bit
- **Methodology:** Collected from real online IT teaching sessions
- **Models / approaches:** Speech/ASR models
- **Limitations:** Speech-only; domain limited to IT teaching; no text intent classification or variation taxonomy
- **Relevance to this project:** Evidence that Burmese-English code-switching resources are emerging but text intent resources are missing

### L13 — SEA-LION: Southeast Asian Languages in One Network

- **Authors:** Raymond Ng et al. (31 authors)
- **Year / Venue:** 2025 — IJCNLP-AACL 2025 (Main Track); arXiv:2504.05747
- **URL:** https://arxiv.org/abs/2504.05747
- **Research objective:** Build multilingual LLMs for 11 Southeast Asian languages including Burmese
- **Language(s):** 11 SEA languages including Burmese
- **Dataset size:** Model family (Llama-SEA-LION-v3-8B-IT; Gemma-SEA-LION-v3-9B-IT); benchmark data vary by evaluation
- **Methodology:** Large-scale multilingual continued pre-training plus multi-stage instruction fine-tuning, alignment, and model merging
- **Models / approaches:** SEA-LION v3 8B/9B instruction-tuned models
- **Limitations:** General multilingual benchmark results; no evaluation of controlled Burmese linguistic variation or intent robustness
- **Relevance to this project:** Regional instruction-tuned baseline option for zero/few-shot; relevant to Burmese model selection

## Models

### L14 — Unsupervised Cross-lingual Representation Learning at Scale (XLM-R)

- **Authors:** Alexis Conneau; Kartikay Khandelwal; Naman Goyal; Vishrav Chaudhary; Guillaume Wenzek; Francisco Guzman; Edouard Grave; Myle Ott; Luke Zettlemoyer; Veselin Stoyanov
- **Year / Venue:** 2020 — ACL 2020
- **URL:** https://arxiv.org/abs/1911.02116
- **Research objective:** Train a massively multilingual masked language model on CommonCrawl and evaluate cross-lingual transfer
- **Language(s):** 100 languages
- **Dataset size:** 2.5TB filtered CommonCrawl
- **Methodology:** Masked language modeling at scale; fine-tuning on classification, NER, QA, MT
- **Models / approaches:** XLM-R (base/large)
- **Limitations:** Not a Burmese-specific robustness evaluation; pretraining data coverage for Burmese may be limited; no style annotations
- **Relevance to this project:** Primary multilingual encoder baseline for Experiment B

### L15 — BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding

- **Authors:** Jacob Devlin; Ming-Wei Chang; Kenton Lee; Kristina Toutanova
- **Year / Venue:** 2019 — NAACL-HLT 2019
- **URL:** https://arxiv.org/abs/1810.04805
- **Research objective:** Introduce BERT and multilingual BERT pre-training
- **Language(s):** 104 languages (mBERT)
- **Dataset size:** Wikipedia text for 104 languages
- **Methodology:** Masked LM and next-sentence prediction; fine-tuning
- **Models / approaches:** BERT; mBERT
- **Limitations:** Multilingual Wikipedia corpus underpredicts conversational and code-switched Burmese; no robustness analysis
- **Relevance to this project:** Second multilingual encoder baseline for Experiment B

### L16 — Qwen3 Technical Report

- **Authors:** An Yang et al. (Qwen Team)
- **Year / Venue:** 2025 — arXiv:2505.09388
- **URL:** https://arxiv.org/abs/2505.09388
- **Research objective:** Release and document the Qwen3 multilingual LLM family
- **Language(s):** Multilingual
- **Dataset size:** Model family (multiple sizes; see report)
- **Methodology:** Pre-training and post-training of dense and MoE LLMs with instruction following and reasoning
- **Models / approaches:** Qwen3 family
- **Limitations:** Large model family; exact Burmese support must be verified per checkpoint/tokenizer/license/hardware
- **Relevance to this project:** Planned instruction-tuned baseline; verify tokenizer support and license before selecting checkpoint

## Code-Switching

### L17 — GLUECoS: An Evaluation Benchmark for Code-Switched NLP

- **Authors:** Simran Khanuja; Sandipan Dandapat; Anirudh Srinivasan; Sunayana Sitaram; Monojit Choudhury
- **Year / Venue:** 2020 — ACL 2020 (pp. 3575-3585)
- **URL:** https://aclanthology.org/2020.acl-main.329/
- **Research objective:** Create an evaluation benchmark for code-switched NLP in English-Hindi and English-Spanish
- **Language(s):** English-Hindi; English-Spanish
- **Dataset size:** Six tasks: language identification, POS, NER, sentiment, QA, NLI
- **Methodology:** Benchmark collection; fine-tuning multilingual models on real and artificially generated code-switched data
- **Models / approaches:** Cross-lingual embeddings; multilingual models including mBERT and XLM-R
- **Limitations:** No Burmese; not intent classification; artificial code-switched data may differ from natural mixing
- **Relevance to this project:** Design template for code-switched benchmark tasks and data augmentation; supports need for real/synthetic balance

### L18 — LinCE: A Centralized Benchmark for Linguistic Code-switching Evaluation

- **Authors:** Gustavo Aguilar; Sudipta Kar; Thamar Solorio
- **Year / Venue:** 2020 — LREC 2020 (pp. 1803-1813)
- **URL:** https://aclanthology.org/2020.lrec-1.223/
- **Research objective:** Centralize code-switching datasets into a comparable benchmark
- **Language(s):** Spanish-English; Nepali-English; Hindi-English; Modern Standard Arabic-Egyptian Arabic
- **Dataset size:** 11 corpora across 4 language pairs and 4 tasks (LID, NER, POS, sentiment)
- **Methodology:** Unified benchmark platform with submission leaderboard; baseline scores
- **Models / approaches:** LSTM; ELMo; mBERT
- **Limitations:** Burmese absent; no intent classification; task coverage limited
- **Relevance to this project:** Reference for benchmark centralization and cross-lingual variation evaluation

### L19 — Are Multilingual Models Effective in Code-Switching?

- **Authors:** Genta Indra Winata; Samuel Cahyawijaya; Zihan Liu; Zhaojiang Lin; Andrea Madotto; Pascale Fung
- **Year / Venue:** 2021 — CALCS 2021 (ACL Workshop); arXiv:2103.13309
- **URL:** https://aclanthology.org/2021.calcs-1.20/
- **Research objective:** Study whether multilingual models handle code-switching as effectively as monolingual settings
- **Language(s):** Three language pairs
- **Dataset size:** NER and POS code-switching datasets for three language pairs
- **Methodology:** Compare multilingual models with bilingual embeddings and multilingual meta-embeddings on NER and POS
- **Models / approaches:** Multilingual pretrained models; meta-embeddings
- **Limitations:** Findings show pretrained multilingual models do not guarantee high-quality CS representations; task scope limited to NER/POS
- **Relevance to this project:** Supports hypothesis that code-switching degrades multilingual performance; motivates per-variation evaluation

## Synthetic Data

### L20 — Better as Generators Than Classifiers: Leveraging LLMs and Synthetic Data for Low-Resource Multilingual Classification

- **Authors:** Branislav Pecher; Jan Cegin; Robert Belanec; Ivan Srba; Jakub Simko; Maria Bielikova
- **Year / Venue:** 2026 — Findings of EACL 2026; arXiv:2601.16278
- **URL:** https://arxiv.org/abs/2601.16278
- **Research objective:** Test whether LLM-generated synthetic classification data can train smaller multilingual models in low-resource settings
- **Language(s):** 11 languages
- **Dataset size:** Synthetic datasets for 11 languages and 4 classification tasks
- **Methodology:** Use a multilingual LLM as generator; train smaller models via fine-tuning instruction tuning or synthetic in-context examples
- **Models / approaches:** State-of-the-art multilingual LLM generators; smaller LLMs
- **Limitations:** Synthetic data quality and fidelity depend on generator; not Burmese-specific; no human verification protocol for generated labels
- **Relevance to this project:** Directly supports RQ3 (synthetic data for low-resource classification) and generator/classifier separation

### L21 — Scaling Low-Resource MT via Synthetic Data Generation with LLMs

- **Authors:** Ona de Gibert; Joseph Attieh; Teemu Vahtola; Mikko Aulamo; Zihao Li; Raul Vazquez; Tiancheng Hu; Jorg Tiedemann
- **Year / Venue:** 2025 — EMNLP 2025 (pp. 27674-27692)
- **URL:** https://aclanthology.org/2025.emnlp-main.1408/
- **Research objective:** Investigate LLM-generated synthetic data for low-resource machine translation
- **Language(s):** 7 target languages extended to 147 language pairs via pivoting
- **Dataset size:** Document-level synthetic corpus from English Europarl; SynOPUS public repository
- **Methodology:** LLM generation with pivoting; automatic and human evaluation; varied training regimes
- **Models / approaches:** LLM-based MT data generators and MT models
- **Limitations:** MT task not classification; noisy synthetic data still helps but quality assessment is nontrivial
- **Relevance to this project:** Evidence that noisy synthetic data can improve low-resource performance; motivates validation filtering

### L22 — SynthLLM: An LLM-based Scalable Synthetic Data Generation Pipeline for Low-Resource Languages

- **Authors:** Solmaz Panahi; Vasudevan Nedumpozhimana; John Kelleher
- **Year / Venue:** 2026 — LREC 2026 (pp. 10776-10791)
- **URL:** https://lrec.elra.info/lrec2026-main-844
- **Research objective:** Introduce an LLM-based generate-and-annotate pipeline for low-resource classification and analyze annotation quality
- **Language(s):** Persian (Farsi) NLI case study
- **Dataset size:** 100,000 synthetic labeled NLI instances
- **Methodology:** Smaller model generates text; stronger model annotates; compare annotators and training orders (warm-up mixing reversed)
- **Models / approaches:** GPT-4o-mini; Aya-23-35B; DeBERTa annotators
- **Limitations:** Only Farsi NLI; synthetic labels may propagate annotator noise; no human-verification estimate
- **Relevance to this project:** Supports using a separate annotator/reviewer model and warm-up training; flags label-distribution effects to monitor

## Robustness

### L23 — Evaluating Robustness of Large Language Models Against Multilingual Typographical Errors

- **Authors:** Raoyuan Zhao; Yihong Liu; Lena Altinger; Hinrich Schuetze; Michael A. Hedderich
- **Year / Venue:** 2026 — ACL 2026 (pp. 16059-16078)
- **URL:** https://aclanthology.org/2026.acl-long.729/
- **Research objective:** Evaluate LLM robustness to realistic multilingual typographical errors
- **Language(s):** Multilingual (including low-resource languages)
- **Dataset size:** MulTypo algorithm; 18 open-source LLMs; 5 tasks
- **Methodology:** Language-specific keyboard-layout typo generation; evaluation across model families and noise levels
- **Models / approaches:** 18 LLMs from 3 model families
- **Limitations:** Typos are only one type of variation; not Burmese-specific; findings show low-resource languages are generally less robust
- **Relevance to this project:** Motivates robustness evaluation across writing variation; reinforces keeping Unicode corruption separate from natural variation categories

### L24 — Robustification of Multilingual Language Models to Real-world Noise in Crosslingual Zero-shot Settings with Robust Contrastive Pretraining

- **Authors:** Asa Cooper Stickland; Sailik Sengupta; Jason Krone; Saab Mansour; He He
- **Year / Venue:** 2023 — EACL 2023
- **URL:** https://aclanthology.org/2023.eacl-main.100/
- **Research objective:** Benchmark multilingual models on noisy data and propose Robust Contrastive Pretraining (RCP)
- **Language(s):** 5 languages
- **Dataset size:** Noisy datasets covering 5 languages and 4 NLP tasks
- **Methodology:** Create noisy datasets; compare robustness methods; RCP combines augmentation and contrastive loss at pretraining
- **Models / approaches:** Multilingual models; RCP
- **Limitations:** Noisy data types vary by language; no Burmese; pretraining intervention may be expensive
- **Relevance to this project:** Supports augmentation-based robustness improvements and cross-variation experiments

## Synthesis

- **Burmese NLP has strong component resources but no variation-controlled intent benchmark.** Existing Burmese data cover NLI (L01, L02), POS/word segmentation (L06, L05, L03), NER (L07), and task-specific sentence classification such as hate speech, news, and language identification (L08). None provides a controlled taxonomy of Standard, Conversational, Code-switched, and Informal Burmese for the same intent/domain scenario.
- **Burmese-English code-switching resources are emerging but small or speech-only.** The unlabeled Burmese-English Code-Mixed Corpus has 1,111 sentences (L11), and MEASR provides ~10 hours of code-switched speech from IT teaching sessions (L12). General code-switching benchmarks (L17, L18) do not include Burmese, and prior work shows multilingual models degrade on code-switched input (L19).
- **Orthographic and Unicode issues are distinct from natural style variation.** Myanmar script has language-specific storage-order and normalization requirements (L09, L10), and typo/noise robustness studies show low-resource languages are especially fragile (L23, L24). This motivates keeping raw text immutable and NFC normalization separate from the four natural variation categories.
- **Synthetic data is promising for low-resource classification but needs validation.** Recent work shows LLM-generated data can train small multilingual classifiers effectively (L20), can improve low-resource MT despite noise (L21), and benefits from a separate generator/annotator design (L22). None of these establishes label correctness for Burmese; human verification remains necessary before claiming RQ3/RQ4 improvements.
- **Model baselines are well established.** XLM-R and mBERT (L14, L15) are standard multilingual encoders; Qwen3 (L16) and SEA-LION (L13) are candidate instruction-tuned/regional baselines. Per-variation macro F1 and group-held-out human evaluation are needed to test robustness rather than standard-form accuracy alone.
