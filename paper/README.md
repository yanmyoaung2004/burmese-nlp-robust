# ACL/ARR-Style LaTeX Paper

This folder contains the ACL/ARR-style LaTeX version of the paper draft
(`research/report_draft.md`).

## Files

- `main.tex` — paper source (ACL style, two-column)
- `references.bib` — BibTeX entries for all 24 references
- `acl.sty`, `acl_natbib.bst` — official ACL style files
- `figures/` — four figures copied from `research/figures/`
- `acl_latex_overleaf.zip` — ready-to-upload Overleaf source bundle
- `arxiv_source.zip` — arXiv-ready LaTeX source bundle (includes compiled `main.bbl`)
- `arxiv_submission_guide.md` — step-by-step arXiv upload instructions and metadata
- `main.pdf` — compiled non-anonymous preprint version
- `main_anonymous.pdf` — compiled anonymous review version (line numbers, author/URLs hidden)

## Compile

### Overleaf (recommended)

1. Upload `acl_latex_overleaf.zip` (or this folder) to Overleaf.
2. Ensure the main document is `main.tex`.
3. Compiler: pdfLaTeX (or XeLaTeX; both should work).

### Local

```powershell
tectonic -X compile main.tex --outdir build
```

The draft was compiled with Tectonic 0.17.0 (10 pages total).

### Rebuilding arXiv source zip

After editing `main.tex`, recompile with `--keep-intermediates`, copy the resulting
`build/main.bbl` next to `main.tex`, then zip `main.tex`, `references.bib`, `main.bbl`,
`acl.sty`, `acl_natbib.bst`, and `figures/`. Upload `arxiv_source.zip` to arXiv.

## Review vs. preprint mode

At the top of `main.tex`:

```latex
\newif\ifreviewsubmission
\reviewsubmissionfalse
```

- `\reviewsubmissionfalse` — non-anonymous preprint (`[preprint]{acl}`), author block and URLs shown.
- `\reviewsubmissiontrue` — anonymous review (`[review]{acl}`), author block hidden, line numbers shown, repository/HF/DOI URLs withheld.

Before an anonymous submission, inspect the text for any remaining self-identifying details.

## Still to confirm before submission

- Affiliation wording in the author block: currently `University of Bedfordshire`
  (STI Myanmar College omitted; optional `, United Kingdom` or STI line can be added later).
- Target venue and its page limit. Current draft: 10 pages total including references; main content ends early on page 9 before References. ACL/ARR long papers usually have an 8-page content limit excluding references/appendices, so the draft may need light trimming once the venue is chosen.
- Reviewer names/qualifications/consent to name them in Acknowledgments (currently anonymous wording).
- Funding, competing interests, and ethics declarations (currently default "none"/text-only wording).
- Whether an explicit sentence that AI tools were not used to write the manuscript is accurate for the venue's policy.
- ORCID (optional; not currently listed).
