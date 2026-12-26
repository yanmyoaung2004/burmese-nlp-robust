# Zenodo DOI Release Guide (requires GitHub/Zenodo account action)

The repository includes `.zenodo.json` with dataset metadata. Minting a DOI requires
your Zenodo account and GitHub authorization; this cannot be done by the agent alone.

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
