# Checkpoint 4c: main runs (Phase 4c)

Dates: 2026-12-02 to 2026-12-10. Models: Gemma 4 12B (thinking off), Llama-3.1-8B-Instruct, Phi-4, gpt-oss-20b (medium). Main set: 100 problems (`data/final/main.json`). Simulator and answer extraction: Qwen3.8-27B (IQ3_S). Source for every number is named in brackets. Anything the spec asks for that was not recorded is marked "not recorded".

## 1. What was done
- **Main runs:** 4 models x {English, Bangla} x {FULL, CONCAT, SHARDED} x 100 problems x 5 runs = 12,000 conversations. Planned in `results/plan_main.log`.
- **Main set:** frozen 2026-12-01, SHA256 d5e17489612dfe1edad4efb035f8fca5df3b261f92d637ae354a8da2087cb677. On 2026-12-06, 5 approved Bangla question fixes (45, 87, 108, 139, 184) gave main.json v2, SHA256 f84de5bc9a8e2dd7d8c25a8c140d046d62c4fe98f17a2ec6ccaf7055fa6f22d8 (v1 kept as `data/final/main_v1.json`). Bangla FULL was redone for those 5 problems on all 4 models (25 conversations per model, 100 in total) and replaced the old ones. CONCAT, SHARDED and SNOWBALL do not use the question text (STATE.md, 2026-12-04 and 2026-12-06).
- **SNOWBALL:** 30 main-set problems picked once with seed 42 (`data/final/snowball_30.json`), the same 30 for every model, English and Bangla, 5 runs = 1,200 conversations (`results/plan_snowball.log`; STATE.md, 2026-12-09).
- **Shards:** pasted word for word, upstream's order rule (shard 1 first, then the simulator picks). The order is logged (STATE.md, 2026-12-01 and 2026-12-09).
- **Checking:** our checker decides, upstream's result is also logged. After the runs, the user decided to add a fallback for empty extractions (read the last reply) and re-score from the stored logs, same rule for all models and languages (STATE.md, 2026-12-04 and 2026-12-06).
- **Context full = wrong:** a conversation the tested server refuses because it no longer fits the 16,384-token slot counts as wrong, same rule for all models (STATE.md, 2026-12-06).

## 2. What was found
Finished conversations per model x language x setting, from `results/main_report.md` (section 1): **500 in each of the 24 cells** (100 problems x 5 runs), 3,000 counted per model, 12,000 in total. Missing: none. Left out for other errors: 0. Left out for flagged twice: 0 (same file).

| Model | Counted | Context full (counted wrong) | Never finished (counted wrong) |
| --- | --- | --- | --- |
| gemma4-12b | 3000 | 1 | 0 |
| llama3.1-8b | 3000 | 6 | 0 |
| phi4 | 3000 | 8 | 0 |
| gpt-oss-20b | 3000 | 0 | 0 |

- Section 7 of the same report lists fewer conversations for four cells (Gemma bn 1499, Llama en 1499, Llama bn 1495, Phi-4 bn 1492 of 1,500). The gaps add up to 15, the same as the context-full total (1 + 6 + 8).
- SNOWBALL: 1,200 of 1,200 finished (150 per model and language, `results/progress.md`), 0 flagged, 0 watchdog recoveries. 13 error records (Llama 3, Phi-4 7, from server restarts) were redone (STATE.md, 2026-12-10).
- Flags in the main runs: "Left out: flagged twice" is 0 for every model (`results/main_report.md`). The number flagged once and redone in the main runs is not recorded.
- **Resume worked in practice.** The plan was stopped and restarted several times (for example 2026-12-03 01:51 and 2026-12-06 06:01), and each restart picked up only the conversations left (`results/plan_main.log`). The 12-06 4:38 stop was a Phi-4 Bangla conversation still unfinished after 3 restarts. A deliberate "kill a run halfway" test as the spec asks is not recorded as a separate check. The watchdog smoke test (llama-server killed at 71 s, restarted, 4 of 4 finished) is recorded (STATE.md, 2026-12-09).
- **gpt-oss crash on 2026-12-06:** 1,478 fast HTTP 500 errors from 09:31 to 10:26 were the Mac GPU running out of memory before any reply (0 turns). They were redone and are not model results (STATE.md, 2026-12-06).
- **turn_checks:** added to the log and the runner on 2026-11-29 (STATE.md). The spec's test (2 SHARDED conversations per language printed with `scripts/show_conversation.py`) is not recorded.
- Main results (see `results/main_report.md`): Delta (Bangla loss minus English loss, points, 95% range) is Gemma 1.2 (-5.2 to 7.6), Llama -7.0 (-15.6 to 1.6), Phi-4 15.2 (6.0 to 24.4), gpt-oss 5.2 (-2.2 to 12.4); mean 3.6 (-0.5 to 7.7). Only Phi-4 is clearly above 0.

## 3. Time compared with the estimate
- **Main runs:** first plan started 2026-12-02 01:35 and the last main conversations finished 2026-12-06 20:05, then the 5-problem Bangla FULL redo ran 2026-12-06 23:29 to 23:56 (`results/plan_main.log`). That is about 114.5 hours on the clock for the main plan (4 days 18.5 hours), with pauses between restarts included. Time spent actually running: not recorded.
- Estimate: 54 to 96 hours with parallel (about 175 hours one at a time) for the main runs (`docs/agent/reports/02-models.md`, section 5). The clock time is about 19% above the 96-hour upper figure (114.5 / 96). The 114.5 hours include pauses, so the comparison is rough.
- **SNOWBALL:** 2026-12-09 00:26 to 2026-12-10 06:55 = about 30.5 hours on the clock (`results/plan_snowball.log`). The guess recorded before the run was about 23 hours, "likely more" (STATE.md, 2026-12-09).
- Cause of the long pauses found on 2026-12-09: the tested llama-server crashed when the Mac GPU ran out of memory and the plan kept restarting the runner on a dead server. A watchdog in `scripts/run_plan.py` now restarts the server (STATE.md, 2026-12-09).

## 4. What failed or looks wrong
- Context-full conversations (15 in total) are counted wrong by rule, not left out.
- Math checker needed the fallback: empty extractions were Gemma 22, Llama 52, Phi-4 101, gpt-oss 116; the fallback found an answer in 11, 8, 20 and 75 of them, right in 9, 1, 13 and 65 (`results/main_report.md`, section 6).
- SNOWBALL gpt-oss Bangla is -18.7 points (-30.0 to -8.0): it copies the "Just to reiterate" list back instead of solving. The user decided to report SNOWBALL as run, per model (STATE.md, 2026-12-10).
- Math SHARDED runs are on the IQ3_S simulator. The user decided on 2026-12-10 not to rerun on a 4-bit one (STATE.md).

## 5. What is next
04d analyses (`docs/agent/04d-analysis.md`) and the Actions domain run (`results/actions_report.md`).
