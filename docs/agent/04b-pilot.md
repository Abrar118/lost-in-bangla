# 04b. Pilot: pick the tested models and decide 100 or 200 problems

Read `00-context.md` and `STATE.md` first. Use the frozen pilot file `data/final/pilot.json` (check its hash). None of these runs count towards the main results.

## Changed by the user, 2026-12-01: no noise run

The noise run (tasks 4 to 6 below) is **not done**: it is too costly (up to 11 hours for Phi-4). Instead the main runs start with the **100-problem main set and all 4 models**. If the 95% range for Δ from those runs is wider than the limit, the **reserve set (100 more problems) is run for every model, language and setting and added**; runs only add, nothing is repeated. To keep this honest, the rule is fixed now, before any main result: the decision depends **only on the width of the 95% range (half-width wider than ±5 points, the starting value in task 6)**, never on the size or sign of Δ. The reserve sheet must be native-reviewed before it is needed. Tasks 1 to 3 (Bangla FULL pilot, 30% rule, cut-off check) stay. Task 5's resampling code is reused on the main-run logs.

## How to run it (nothing here is started until the user says so)

- **Step 1** (600 conversations, 4 models, Bangla FULL, 3 runs; Phase 2 estimate about 2.1 hours with parallel): `python scripts/run_plan.py --phase pilot --set pilot --languages bn --settings full --runs 3`
- **Noise run** (600 conversations, one model; Phase 2 estimate 2.3 hours for the fastest model up to 11 hours for the slowest): `python scripts/run_plan.py --phase noise --set pilot --models <key> --languages en bn --settings concat sharded --runs 3`
- **Numbers and the 100-or-200 rule:** `python scripts/pilot_report.py --noise-model <key>` writes `results/pilot_report.md`.
- `--dry-run` on `run_plan.py` only prints the plan. Status file: `results/progress.md` (refreshed every 10 minutes). Dashboard: `python scripts/dashboard.py --phase pilot --languages bn --problems 50 --settings FULL --runs 3`.
- Before the first run: the token-limit check on real Bangla and a short Bangla smoke test (both need the servers).

## Tasks

1. Run every tested model on the **50 pilot problems in Bangla** (the Bangla text of the problems; the same 50 problems also exist in English), FULL, 3 runs. Command: `python src/run_conversations.py --phase pilot --set pilot --language bn --model <key> --settings full --runs 3`. Our checker; both checkers are logged.

2. **A model needs at least 30% accuracy** on the Bangla pilot (below that there is too little score left to lose). **Rule changed by the user 2026-12-01: we always keep 4 tested models.** If a model is below 30%, it is not dropped: it is **replaced by another model** and the replacement goes through this same check. A model that fails is reported, never hidden. Do not pick or download a replacement alone: propose candidates (licence, size, whether it fits the Mac) and ask. A download over 20 GB or a licence to accept needs the user's approval.

3. **Cut-off check:** report the share of replies cut off by the token limit, per model. If it is above 1%, raise the limit and rerun before deciding.

3a. **Flagged runs:** the runner redoes a flagged conversation once; a second flag is logged and left out of the results (see `00-context.md`). Report the number flagged per model and language.

4. **Noise run.** Step 1 alone can't tell how noisy Δ is, because Δ needs CONCAT and SHARDED in both languages.
   - Pick **one** kept model: the one whose Bangla pilot accuracy is closest to 50%. Scores near 50% vary the most, so this errs on the safe side.
   - Run it on the 50 pilot problems × {English, Bangla} × {CONCAT, SHARDED} × 3 runs (600 conversations).
   - Before running, give a time estimate from the Phase 2 speeds.

5. **How wide would the 95% range for Δ be?** For the code:
   - For each pilot problem, compute its own Δ: (CONCAT − SHARDED) in Bangla minus the same in English, using the mean over its runs.
   - For N = 100 and N = 200: draw N problems with replacement from the 50, take the mean Δ, and repeat 10,000 times with a fixed seed.
   - The expected half-width is (97.5th − 2.5th percentile) / 2.
   - With 3 runs per problem here and 5 in the main runs, this overstates the noise slightly. That is fine; say so.

6. **Decide 100 or 200** (rule approved 2026-11-28):

   | Expected half-width at 100 problems | Decision |
   | --- | --- |
   | ±5 points or narrower | Keep **100** |
   | Wider than ±5 points | Grow to **200** (main + reserve) |

   - The ±5 is a starting value. The team may change it at this checkpoint, before seeing any main-run numbers.
   - If even 200 stays wider than ±5, still use 200 (it is the most we have) and say so plainly.
   - Growing to 200 doubles the main runs. Recompute the time estimate. If it no longer fits before the deadline, propose cuts (for example 3 runs for FULL and CONCAT, or one fewer model) and **ask**. Those cuts are a design change.
   - Record the decision, the half-widths and the threshold in `STATE.md`, then 04a does the main freeze.

## Checkpoint 4b report
- the pilot table: model, accuracy, cut-off rate, passes 30% or not (and the replacement, if one was needed)
- the number of flagged runs per model and language
- the noise run: which model, and its CONCAT and SHARDED accuracy per language
- the expected half-width at 100 and at 200 problems, and the decision, in plain words (for example: "with 100 problems we would likely know Bangla's extra loss only to within about ±7 points")
- the new time estimate if the set grows
