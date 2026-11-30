# 04c. Main runs

Read `00-context.md` and `STATE.md` first. Check the dataset hash before starting.

## Before the first run

- **Add `turn_checks` to the log** (format in `00-context.md`). Fill it from upstream's per-turn trace entries (`system-verification` gives the reply type; `answer-evaluation` gives the extracted answer and whether it's correct), plus our checker on each extracted answer. Analysis 1 in `04d-analysis.md` can't be done without it.
- Test it on 2 SHARDED conversations per language and print them with `scripts/show_conversation.py`.

## Tasks

1. Each kept model × {English, Bangla} × {FULL, CONCAT, SHARDED} × the chosen number of runs, on the main set (100 or 200 problems, as decided in 04b and recorded in `STATE.md`).

2. **SNOWBALL** on a fixed random 30 main-set problems:
   - pick them once with a fixed seed and save the list to `data/final/snowball_30.json`
   - use the same 30 for every model, in both languages, 5 runs

3. **Shard order:** upstream's rule (shard 1 first, then the simulator picks). Pasted word for word (see 00-context). Log the order.

4. **Checking:** our checker decides; also log upstream's checker result.

5. **Resumable:** a crash must not lose finished conversations. Check this by killing a run halfway and restarting it.

6. **Progress:** `scripts/run_plan.py` writes `results/progress.md` (done / total per model, language and setting) every 10 minutes. Main runs: `python scripts/run_plan.py --phase main --set main --languages en bn --settings full concat sharded --runs 5` (add `--set reserve` runs if the set grows); SNOWBALL: `python scripts/run_plan.py --phase snowball --set main --ids data/final/snowball_30.json --languages en bn --settings snowball --runs 5`.

## Checkpoint 4c report
- the counts of finished conversations per model × language × setting, with any missing or failed ones
- the time taken, compared with the estimate
