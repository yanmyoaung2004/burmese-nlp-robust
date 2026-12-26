# arXiv Submission Guide

**Status:** Package prepared — **not submitted**. Uploading requires your arXiv
account (and possibly endorsement for a first-time submitter).

## Files to use

- `paper/arxiv_source.zip` — LaTeX source bundle for arXiv (contains `main.tex`,
  `references.bib`, compiled `main.bbl`, `acl.sty`, `acl_natbib.bst`, and `figures/`)
- `paper/main.pdf` — compiled preprint PDF (non-anonymous; optional fallback upload)

`main.tex` is in non-anonymous preprint mode (`\reviewsubmissionfalse`), which is what
you want for arXiv. Do **not** set `\reviewsubmissiontrue` for arXiv.

## Before you start

1. Create/log in to an arXiv account at https://arxiv.org/user (free).
2. Use your **university email** if you have one — arXiv says institutional email and
   claimed papers can reduce endorsement requirements.
3. If this is your first arXiv submission to `cs.CL`, arXiv may require **endorsement**
   by an existing arXiv author (often a professor/supervisor/colleague). Start a new
   submission, select `cs.CL`, and follow the endorsement request email if prompted.
   More info: https://info.arxiv.org/help/endorsement.html

## Step-by-step

1. Go to https://arxiv.org/user → **START NEW SUBMISSION**.
2. Choose primary category **cs.CL (Computation and Language)**. Optional cross-list:
   **cs.AI**. Do not over-cross-list.
3. License: choose one accepted by arXiv. **CC BY 4.0** matches the dataset license and
   allows broad reuse; the default arXiv non-exclusive license is the conservative
   alternative. You can decide at the upload screen.
4. Upload `paper/arxiv_source.zip` on the Prepare Files page.
5. Click **Check Files**. Confirm:
   - Compiler: pdfLaTeX (or XeLaTeX; the draft was compiled with Tectonic/XeTeX, and
     the source uses only standard packages)
   - Top-level TeX file: `main.tex`
   - Preview the generated PDF and check pages, figures, and references.
   - If arXiv's compiler has any issue with the zip, upload `paper/main.pdf` directly
     as the fallback format.
6. Continue to Metadata and paste the fields below.
7. Complete the submission and wait for moderation/announcement (usually next business
   day). Once you have the arXiv ID/DOI, send it to me and I will add it to
   `CITATION.cff`, `README.md`, `CHANGELOG.md`, and the dataset card if appropriate.

## Metadata to copy-paste

**Title**

```text
Evaluating Linguistic Robustness in Burmese NLP: A Synthetic Benchmark for Code-Switching and Orthographic Variation
```

**Authors**

```text
Yan Myo Aung
```

Affiliation (if arXiv asks): `University of Bedfordshire`. Email: `ymyo44277@gmail.com`.

**Primary category:** `cs.CL`  
**Optional cross-list:** `cs.AI`

**Abstract** (plain text; formatted for arXiv metadata)

```text
Burmese (Myanmar) is a low-resource language with limited NLP resources, and existing benchmarks do not systematically evaluate how multilingual models handle natural linguistic variation in user intent classification. We present BurmeseNLP-Robust, a synthetic benchmark design for Burmese intent classification across four primary variations (Standard, Conversational, Burmese-English code-switched, and Informal) and six domains. The benchmark uses eight intent categories, links equivalent variants via semantic group IDs, enforces stratified group-based splits to prevent scenario leakage, and includes a reproducible generation, validation, and evaluation pipeline. The full dataset contains 2,400 synthetic records (600 scenarios; 300 records per intent, 600 per variation, 400 per domain) that passed structural/Unicode validation, normalized deduplication, independent machine review, and human verification by the author as a single reviewer. The independent 400-example human-authored test set was additionally second-reviewed on a blind 200-example subset by two additional reviewers, who matched all original intent and variation labels (Cohen's kappa = 1.000 each; pairwise = 1.000). On the grouped synthetic test split (n = 352), training with all four variations (E3; 1,696 records) achieved macro F1 of 0.931 for XLM-RoBERTa and 0.865 for mBERT (seed 42; two-seed means 0.950 and 0.854), versus 0.033 and 0.247 for standard-only training (E2; 424 records) in CPU runs. However, a controlled equal-budget experiment (E5; 424 balanced mixed records from 424 scenarios) did not outperform E2 (macro F1 0.039 vs. 0.033 for XLM-RoBERTa; 0.205 vs. 0.247 for mBERT), showing that the E2 to E3 gain is confounded by the 4x training budget. On the independent human-authored, human-verified test set (400 examples), E3 macro F1 drops to 0.557 (XLM-RoBERTa) and 0.453 (mBERT), with informal and conversational styles weakest. Multiple seeds, equal-step/budget controls, and instruction-tuned baselines remain future work.
```

**Comments**

```text
10 pages, 5 tables, 4 figures. Dataset: https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust (Zenodo DOI: 10.5281/zenodo.25653922); code: https://github.com/yanmyoaung2004/burmese-nlp-robust
```

- **Journal reference:** leave blank
- **DOI:** leave blank (the Zenodo DOI belongs to the dataset, not this paper)
- **ORCID:** optional / skip

## Notes

- arXiv is a preprint server, not peer review. Posting here does not prevent later
  submission to a workshop, LREC/COLING, or ARR; check the target venue's preprint policy.
- Current acknowledgments thank the two independent reviewers anonymously; declarations
  use safe default wording. If you confirm changes before uploading, rerun:
  `tectonic -X compile main.tex --outdir build` (or rebuild the zip steps documented in
  `paper/README.md`).
- After the arXiv announcement, the paper gets an arXiv identifier and generally an
  arXiv DOI (`10.48550/arXiv.<id>`). Add that to the citation records then, not now.
