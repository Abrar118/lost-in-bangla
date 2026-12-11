# Checkpoint 4b: the pilot (Phase 4b)

Date: 2026-12-01. Models: Gemma 4 12B (thinking off), Llama-3.1-8B-Instruct, Phi-4, gpt-oss-20b (medium). Bangla FULL on the 50 pilot problems, 3 runs each. Simulator: Qwen3.8-27B. Source for every number below is named in brackets. Anything the spec asks for that was not recorded is marked "not recorded".

## 1. What was done
- Pilot step 1 only: 4 models x 50 Bangla problems x FULL x 3 runs = 150 conversations per model, 600 in total (`results/pilot_report.md`; STATE.md decisions list, 2026-12-01).
- The run took about 1 h 56 min (plan 10:19 to 12:15, `results/plan_pilot.log`; STATE.md, 2026-12-01). The Phase 2 estimate was 2.1 hours with parallel, 3.4 one at a time (`docs/agent/reports/02-models.md`, section 5).
- Before the pilot, a short real Bangla check on the frozen pilot text (Llama smoke test: 12 of 12 finished, 0 errors, 0 flagged; token-limit check on 6 problems per model, 0 cut off). Source: STATE.md, 2026-12-01. These samples are too small to prove a cut-off rate below 1%.
- The pilot file was frozen first: `data/final/pilot.json`, SHA256 7f8ebc2b6bbf6f2748fe79f5c90117d80520a70f283fcb9b399699fa1504a290 (STATE.md, 2026-12-01).

## 2. What was found
Pilot table (`results/pilot_report.md`):

| Model | Conversations | Correct (ours) | Correct (upstream) | Replies cut off | Flagged twice (left out) | At least 30%? |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 150 | 83.3% | 20.7% | 0.00% | 0 | yes |
| llama3.1-8b | 150 | 39.3% | 36.0% | 0.00% | 0 | yes |
| phi4 | 150 | 79.3% | 74.7% | 0.00% | 0 | yes |
| gpt-oss-20b | 150 | 93.3% | 68.0% | 0.00% | 0 | yes |

- **All four models pass the 30% rule.** No replacement was needed (STATE.md, 2026-12-01).
- **Cut-off rate is 0.00% for every model**, below the 1% line, so the token limit (8,192) stayed (`results/pilot_report.md`).
- **Flagged runs:** 0 flagged twice per model. The pilot is Bangla only, so there is no English row. The number flagged once and redone is not recorded in the pilot report.
- **Our checker vs upstream's on Bangla.** Upstream's checker scores Bangla far lower (Gemma 20.7%, gpt-oss 68.0%) because it only reads digits 0-9 and the models often write Bangla digits. Ours converts them. For Bangla only our checker is reported (STATE.md, 2026-12-01).
- **Llama is close to the line (39.3%).** STATE.md records the risk of a floor effect in Bangla SHARDED and that the user was told.
- **Noise run: not done.** The user cancelled it on 2026-12-01 as too costly (up to 11 hours for Phi-4; `docs/agent/04b-pilot.md`, STATE.md). So these are not recorded: the chosen noise model, its CONCAT and SHARDED accuracy per language, and the expected half-width at 100 and at 200 problems. `results/pilot_report.md` says "No noise log found".

## 3. The 100-or-200 decision
- Rule fixed on 2026-12-01 before any main result: if the 95% range for Delta at 100 problems has a half-width wider than +-5 points, add the reserve 100 for every model, language and setting. The decision depends only on the width, never on the size or sign of Delta (`docs/agent/04b-pilot.md`, STATE.md). The +-5 value was not changed (no change recorded).
- The main runs started with the 100-problem set and all 4 models (STATE.md, 2026-12-01).
- Result, from the main runs (`results/main_report.md`, section 2-3): half-width at 100 problems is 6.4 (Gemma), 8.6 (Llama), 9.2 (Phi-4), 7.1 (gpt-oss), and 4.1 for the mean over the 4 models. In plain words: with 100 problems we know Bangla's extra loss for a single model only to within about +-6 to +-9 points; for the 4-model average, about +-4.
- **The rule triggered, but the reserve was NOT run.** The user decided this on 2026-12-06 and again on 2026-12-07 (reason given: time and compute; adding the Actions domain widens the study more than 100 more math problems would narrow the ranges). The math set stays at 100. The paper must say so (STATE.md, 2026-12-06 and 2026-12-07).
- Half-width at 200 problems: not recorded (never computed). New time estimate for 200: not recorded after the pilot. The Phase 2 estimate for 200 problems was about 100 to 174 hours with parallel (`docs/agent/reports/02-models.md`, section 5).

## 4. What failed or looks wrong
- The noise run and the half-width at 200 are missing, so the 100-or-200 choice was made from the real main-run widths, not from the planned pilot estimate.
- The reserve sheet was never native-reviewed, because the reserve was not run (STATE.md, 2026-12-01, 2026-12-07).

## 5. What is next
04c, the main runs (`docs/agent/reports/04c-main-runs.md`). First the main set was frozen (04a).
