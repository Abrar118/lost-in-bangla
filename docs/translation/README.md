# Translation pipeline (04a, step 5)

Plain-English overview. The translation of the shards is done by outside models through the user's subscriptions (no API keys; the exception is recorded in `docs/agent/00-context.md`, rule 1). Sharding stays local. Humans have the last word.

## The stages

0. **Shards first** — Codex Sol makes the English shards (`shard_instructions.md`), Claude and Gemini review them (`shard_review_instructions.md`, `scripts/shard_review.py`), Sol redoes flagged problems. Only then does the translation start.
1. **Translate** — Codex CLI (GPT, "6.2 Sol", medium; run non-interactively with `codex exec -m gpt-6.2-sol -c model_reasoning_effort="medium" -s workspace-write`). It follows `docs/translation/translator_instructions.md` and writes `data/translation/<set>/out/batch_NNN.json`.
2. **Review 1** — Claude (opus 5.5, medium). It follows `docs/translation/reviewer_instructions.md` and writes `data/translation/<set>/review_claude/batch_NNN.json`.
3. **Review 2** — Gemini 4 Neon (medium), run with `agy --model gemini-4-neon-medium --mode accept-edits -p "<prompt>"`. Same instructions; writes `review_gemini/`.
4. **Humans** — native speakers get `review_sheet.csv` (all three versions side by side) and decide.

Each reviewer sees only the translator's output, not the other reviewer's verdicts, so the two checks stay independent. A reviewer never changes the translator's file; it only writes its own verdicts and suggested fixes.

## Sets and order

Pilot (50 problems) first, then main (100), then reserve (100). One set at a time: nothing in a later set starts until the earlier set is through stage 4 or the user says otherwise.

## Files

| File | Who writes it |
| --- | --- |
| `data/translation/english_<set>.json` | 04a step 4 (English shards, upstream's item format) |
| `data/translation/<set>/in/batch_NNN.json` | `scripts/translation.py export` (about 100 items per file; one problem is never split across two files; the last item group holds the 2 fixed instruction strings) |
| `data/translation/<set>/out/batch_NNN.json` | the translator (stage 1) |
| `data/translation/<set>/review_<name>/batch_NNN.json` | a reviewer (stage 2 or 3) |
| `data/translation/<set>/review_sheet.csv` | `scripts/translation.py sheet` |
| `data/translation/<set>/final_bangla.json` | `scripts/translation.py merge`, after the humans filled in `ok` and `fixed_bangla` |

## Commands (run from the repo root)

```
python scripts/translation.py export pilot            # make the job files
python scripts/translation.py check pilot             # stage 1: is the translation complete and are the numbers intact?
python scripts/translation.py check pilot --stage claude   # stage 2 file is well formed
python scripts/translation.py check pilot --stage gemini   # stage 3 file is well formed
python scripts/translation.py sheet pilot            # build the sheet for the humans
python scripts/translation.py merge pilot            # after the humans finished
python scripts/test_translation.py                    # self-test of the script
```

`check` stops with an error if: ids or order differ from the input, a translation is empty, any number in the English is missing or changed in the Bangla (Bengali and Latin digits count the same), the `[[QUESTION]]` placeholder is lost, or the file names no model. It only warns if a shard has few Bangla letters.

## What the human sheet looks like

Columns: `problem_id, shard_id, english, bangla, answer`, then for each reviewer `<name>_verdict, <name>_fixed_bangla, <name>_reason`, then the human columns `ok (yes/no), fixed_bangla, notes`. The two instruction strings are rows with `problem_id` = `instruction` and `shard_id` = `system` or `qa_template`. The file opens correctly in Excel (UTF-8 with a byte-order mark).

## Records to keep (for the paper and the report)

Translator and reviewer model names exactly as the CLI shows them, dates, and the instruction files used. The checks refuse a stage file that names no model. The share of shards the reviewers and the humans changed, per set, is the translation-quality figure for the paper (04a checkpoint).

## Open choice for the team

The math prompt in upstream is `Q: <question>\nA:`. The translation jobs include it as `instruction#qa_template` so we can decide later whether the Bangla runs use the translated labels or keep "Q:" and "A:". Whatever we pick must be the same for every model.
