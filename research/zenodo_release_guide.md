# Zenodo DOI Release Guide (completed for v1.0.0)

**Status:** Completed. GitHub release `v1.0.0` was archived by Zenodo.

- **Version DOI (v1.0.0):** https://doi.org/10.5281/zenodo.25653922
- **Concept DOI (all versions):** https://doi.org/10.5281/zenodo.25653921
- **Zenodo record:** https://zenodo.org/records/25653922
- Archived file: `yanmyoaung2004/burmese-nlp-robust-v1.0.0.zip`

The DOI has been added to `CITATION.cff`, `dataset_card.md`, `README.md`, and
`research/report_draft.md`. For future versions, create a new GitHub release and Zenodo
will mint a new version DOI under the same concept DOI.

The original instructions are retained below for future releases.

## Steps

1. Sign in at https://zenodo.org with your GitHub account (`yanmyoaung2004`).
2. Go to **GitHub** settings in Zenodo and enable the repository
   `yanmyoaung2004/burmese-nlp-robust`.
3. Create a GitHub release with tag `v1.0.0` (or let Zenodo see the pushed tag):
   ```powershell
   git tag -a v1.0.0 -m "BurmeseNLP-Robust v1.0.0"
   git push origin v1.0.0
   gh release create v1.0.0 --title "v1.0.0" --notes "Initial dataset, pipeline, independent test set, and baseline results release."
   ```
4. Zenodo will archive the release and mint a DOI. Copy the DOI badge/URL.
5. Update `dataset_card.md`, `README.md`, `CITATION.cff`, and this repository's citation
   with the DOI; re-upload `dataset_card.md` to Hugging Face.
6. Record the DOI in the paper draft's Data Availability section.

The GitHub release can be created locally/remotely; the actual Zenodo DOI issuance
requires your login.
