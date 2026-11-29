# 04a. Build the English–Bangla dataset

Read `00-context.md` and `STATE.md` first. This phase only needs the simulator server, so it can run beside Phases 2 and 3.

## Tasks

1. **Find MGSM-Rev2.** **Done 2026-11-29** (user asked for the download): files, source URL, commit, licence (CC BY-SA 4.0) and date are in `data/raw/mgsm_rev2/SOURCE.md`. Note: its Bangla text was produced by retranslating with Gemini and then checked for solvability (upstream README); a person should still know this when reading the paper.

2. **Measure the overlap first:** how many of the upstream math items are also MGSM-Rev2 problems? Match on question text and answer. Record the count in `STATE.md`. (A hint, not a result: 19 upstream math items have `sharded-GSM8K/N` with N below 250, and MGSM uses the first 250 GSM8K test problems. Confirm by text.)

3. **Three sets, no shared problems, using all 250 MGSM-Rev2 problems.** Split once with a fixed seed and save the lists to `data/final/splits.json`:
   - **Pilot set:** 50 problems, none from the overlap.
   - **Main set:** 100 problems. Include every overlapping problem.
   - **Reserve set:** the other 100. Used only if `04b-pilot.md` grows the main set to 200 (main + reserve).

   Shard and translate all three sets now (steps 4–5); the machine steps are cheap. The human review (step 6) goes in this order, so the pilot is never kept waiting:
   1. pilot set (04b needs it first)
   2. main set
   3. reserve set (can run while the pilot runs; stop if 04b keeps 100)

4. **English shards:**
   - **Overlapping problems:** reuse upstream's shards, then check that their facts and answer match the MGSM-Rev2 English text.
   - **Other problems:** make shards with upstream's math sharding prompts (`prompts/math/`) and its verification prompt (`prompts/lazification_verification.txt`), run on the simulator.
   - **Who shards (user decision 2026-11-29):** Codex GPT-6.2-Sol (medium), following upstream's three prompts (`docs/translation/shard_instructions.md`), not the local simulator. Claude and Gemini Neon review (`docs/translation/shard_review_instructions.md`, `scripts/shard_review.py`); flagged problems are redone by Sol and reviewed again. Overlap problems keep upstream's shards.
   - **Automatic checks:** shard 1 states the goal; all shards together hold every fact; the answer is unchanged.
   - Flag anything that fails, for a person to review.

5. **Bangla:**
   - Translate each English shard, keeping the same shard boundaries. **The translator is a stronger outside model, not the local simulator** (user decision 2026-11-29: a small local model translates Bangla too poorly). Use the user's subscription only, no API key. Record the translator's name, the date and the exact prompt in the report. Native speakers review every translation (step 6).
   - Translate upstream's math instruction (system) message too.
   - **How:** the pipeline is set up (not run yet): `docs/translation/README.md`. Stages: Codex CLI (GPT) translates, Claude reviews, Gemini reviews, then humans (step 6). The helper is `scripts/translation.py`; its self-test is `scripts/test_translation.py`.
   - Bangla FULL uses the MGSM-Rev2 Bangla text as it is.

6. **Review sheet:** a CSV with columns `problem_id, shard_id, english, bangla, answer, ok (yes/no), fixed_bangla, notes`.
   - Include the translated instruction message as one extra row.
   - Write a one-page plain-language guide for the native-speaker reviewers.
   - After review, merge their fixes back with a script.

7. **Freeze in two steps:**
   - **Pilot freeze:** once the pilot set is reviewed, write `data/final/pilot.json` and record its SHA256 in `STATE.md`. 04b can start.
   - **Main freeze:** after 04b decides 100 or 200, write `data/final/dataset.json` with the main set (plus the reserve if 200), record its SHA256 in `STATE.md`, and add `data/final/LICENSE` (CC BY-SA 4.0, crediting MGSM-Rev2, GSM8K and upstream).
   - **Never edit either file after the runs that use it start.**

## Checkpoint 4a report
- counts: pilot, main, reserve, overlap, reused vs. new shard sets, flagged items
- how many Bangla shards reviewers fixed, per set (this goes in the paper as the translation-quality figure)
- a 5-problem sample in both languages
- the review CSV path and the reviewer guide path
- the frozen file path and hash, once frozen
