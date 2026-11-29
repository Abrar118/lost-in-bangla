# MGSM-Rev2 source

- Repository: https://github.com/google-research-datasets/MGSM-Rev2 (commit `5f091edeae66ebc605ac4f98dca07a6c345f0060`, "first commit", 2025-11-03)
- Downloaded: 2026-11-29 (`git clone --depth 1`), files copied from `MGSM-Rev2/`; upstream README kept as `README_upstream.md`
- Licence: CC BY-SA 4.0 (stated in the repository README)
- Paper: Peter et al., "Mind the Gap... or Not? How Translation Errors and Evaluation Details Skew Multilingual Results", arXiv:2511.05162
- What it is: the 250 MGSM problems (the first 250 GSM8K test problems) in English and 10 languages; errors corrected and all questions retranslated with Gemini, then checked to be answerable. Our language: Bengali (`mgsm_bn.tsv`). Format: TSV, column 1 question, column 2 answer. `replaced_questions.json` lists replaced questions (1-based).
- Files are unchanged from the download.
