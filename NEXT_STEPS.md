# Next Steps (To Do Later)

**Last updated:** 2026-12-26
**Current status:** Paper draft, compiled PDFs, arXiv source package, dataset, DOI, public repos, and second-review agreement are all complete. Remaining items are manual actions or optional confirmations.

---

## 1. Submit the paper to arXiv (manual — needs your account)

**Blocker:** arXiv registration returned `Error 410: Registration is blocked temporarily until Dec 28th`.
Wait until **on/after Dec 28 (US Eastern time)** — in Myanmar time that may be **Dec 29**. Do not keep retrying before then.

### When registration reopens

1. Create/log in at https://arxiv.org/user/register
   - Use your **university email** if you have one (helps with endorsement).
   - If the page still fails, try an incognito window / clear cookies.
2. Start a new submission.
   - **Primary category:** `cs.CL` (Computation and Language)
   - **Optional cross-list:** `cs.AI`
   - **Authors:** Yan Myo Aung
   - **Affiliation (if asked):** University of Bedfordshire
   - **Email:** ymyo44277@gmail.com
3. Upload **`paper/arxiv_source.zip`** (preferred).
   - Fallback: `paper/main.pdf`.
   - Keep `paper/main.tex` in non-anonymous mode (`\reviewsubmissionfalse`). Do **not** set `\reviewsubmissiontrue` for arXiv.
   - If arXiv prompts for **endorsement**, request it from a professor/supervisor/colleague who is an arXiv author in `cs.CL`.
4. Copy title, abstract, and comments from **`paper/arxiv_submission_guide.md`**.
   - Leave Journal reference and DOI blank (the Zenodo DOI is for the dataset, not the paper).
   - Choose a license (CC BY 4.0 matches the dataset; arXiv default is the conservative option).
5. Submit and wait for moderation/announcement.

Full guide: `paper/arxiv_submission_guide.md`

### After arXiv announces the paper

Send me the **arXiv ID / DOI** and I will add it to:
- `CITATION.cff`
- `README.md`
- `CHANGELOG.md`
- `dataset_card.md` (if appropriate)

---

## 2. Optional / later confirmations

- **Venue for peer review:** still undecided. Realistic options: an NLP workshop or LREC/COLING resource track; ARR/ACL/EMNLP after stronger experiments (multi-seed, equal-step controls, instruction-tuned baselines). Page limit: current draft is 10 pages total (main content ends early on page 9 before References); trim if an 8-page limit applies.
- **Reviewer names in Acknowledgments:** currently anonymous wording. You may add names only if the reviewers consent. Consent is optional; anonymous wording is fine.
- **Declarations:** current defaults in the paper are “no specific funding”, “no competing interests”, text-only/no personal data, and LLM-generated synthetic data + assistive machine review. You can keep them if nothing differs.
- **ORCID:** optional, not required; omitted.
- **Affiliation:** currently `University of Bedfordshire` (STI Myanmar College omitted). Optional: add `, United Kingdom` or the STI line later.
- **Anonymous submission:** before sending to any double-blind venue, set `\reviewsubmissiontrue` in `paper/main.tex` and recompile.

---

## 3. Reference files

| Item | Path |
|---|---|
| Paper source | `paper/main.tex` |
| References | `paper/references.bib` |
| arXiv upload package | `paper/arxiv_source.zip` |
| arXiv instructions + metadata | `paper/arxiv_submission_guide.md` |
| Overleaf package | `paper/acl_latex_overleaf.zip` |
| Compiled preprint PDF | `paper/main.pdf` |
| Compiled anonymous review PDF | `paper/main_anonymous.pdf` |
| Submission metadata/declarations template | `research/submission_metadata_template.md` |
| Dataset | https://huggingface.co/datasets/yanmyoaung/burmese-nlp-robust |
| Code | https://github.com/yanmyoaung2004/burmese-nlp-robust |
| Dataset DOI | https://doi.org/10.5281/zenodo.25653922 |
