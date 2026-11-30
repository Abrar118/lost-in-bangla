# Checkpoint 3: reproducing the paper (Phase 3)

Date: 2026-11-30. Models: Llama-3.1-8B-Instruct and Phi-4 (Q4_K_M). Math task, the paper's 103 problems, the paper's shards and its answer checker. The simulated user, the turn check and the answer extraction ran on our local Qwen3.8-27B (the paper used GPT-4o-mini). 5 runs per problem and setting (the paper used 10).

## 1. What was done
- Both models ran all 103 problems in FULL, CONCAT and SHARDED, 5 runs each: **1,545 conversations per model**, 3,090 in total.
- Logs: `results/logs/repro_llama3.1-8b.jsonl` and `results/logs/repro_phi4.jsonl` (kept on the Mac only; `results/` is not in git).
- Report script: `python scripts/phase3_report.py` (writes `results/phase3_table.md`).

## 2. What was found
| Model | Setting | Problems | Conversations | P (ours) | P (paper) | A90 | U |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Llama-3.1-8B-Instruct | FULL | 103 | 515 | 71.5 | 63.9 | 87.8 | 35.7 |
| Llama-3.1-8B-Instruct | CONCAT | 103 | 515 | 68.2 | 62.6 | 85.6 | 37.7 |
| Llama-3.1-8B-Instruct | SHARDED | 103 | 515 | 44.5 | 37.4 | 72.2 | 54.6 |
| Phi-4 | FULL | 103 | 515 | 94.8 | 89.2 | 98.1 | 8.0 |
| Phi-4 | CONCAT | 103 | 515 | 95.0 | 90.4 | 98.1 | 7.4 |
| Phi-4 | SHARDED | 103 | 515 | 61.4 | 52.5 | 91.1 | 63.7 |

Gate (SHARDED at least 10 points below FULL, for both models):
- Llama-3.1-8B-Instruct: FULL - SHARDED = 27.0 points -> pass
- Phi-4: FULL - SHARDED = 33.4 points -> pass

Conversations that ended in an error: none (0 of 3,090).

- **The gate passes.** SHARDED is far below FULL for both models (27.0 and 33.4 points; the gate needs 10). CONCAT stays close to FULL. The same pattern as the paper, and the runs vary much more in SHARDED (U 54.6 and 63.7) than in FULL (35.7 and 8.0).
- **Our scores are 5 to 9 points higher than the paper's in every row.** The cause is not tested. Possible reasons (guesses): our simulator (Qwen3.8-27B) is probably a better simulated user than GPT-4o-mini; our sampling and the quantised models differ; our run count is 5, not 10. The gap is similar in all three settings, so it does not change the finding.
- **Our checker vs upstream's.** Upstream compares answers as text, ours as numbers. They disagree on 8 Llama and 19 Phi-4 conversations, always in our favour (for example "3,360.00" against 3360). The tables above use upstream's checker, as the paper did.
- **Cut-off replies** (token limit 8,192): 6 for Llama, 0 for Phi-4.
- **Hand-check of 20 SHARDED conversations** (10 per model): done by the user, then a second review by Claude Opus (medium effort): `docs/agent/reports/03-handcheck-opus.md`. Both checkers' marks were right in 20 of 20. The simulator was not perfect: it gave several shards in one turn in 5 of 20, broke a rule (dropped a number, invented one, or said something false) in 5 of 20, and never leaked the answer. About 6% of Llama SHARDED conversations contain random-word output with reserved tokens (32 of 515; Phi-4: none). Likely cause, a guess: our open sampling (temperature 1, no cut-offs), which matches the paper.
- **Time:** Llama 5.8 hours, Phi-4 10.8 hours (Llama on 4 slots, Phi-4 on 2). Total 16.6 hours; the Phase 2 estimate for both models in parallel was 13.1 hours. About 27% longer than estimated.

## 3. What failed or looks wrong
- Our scores are higher than the paper's (see above). The reason is not known.
- The simulator breaks the rules in a quarter of the checked conversations (Phase 3 only; it rewords shards there). Phase 4 pastes shards word for word, which removes most of this.
- The log records one shard per turn even when the simulator gave several, so the shard order in Phase 3 logs undercounts what was revealed in those turns.
- Stale answers: when the model's last reply has no number, the logged answer comes from an earlier reply (6 of 20 hand-checked). No marks changed. It only matters for turn-by-turn analyses.

## 4. Decisions by the user after this checkpoint (2026-11-30)
1. Phase 4 adds an automatic check for runs where the model sees several shards at once or anything beyond the shards. A flagged run is redone once; if it is flagged again it is logged with the reason, kept out of the results and only reported.
2. Sampling stays as in Phase 3 in all later phases (temperature 1, no cut-offs). No change midway.
3. Stale answers: no change.

## 5. What is next
04b, the pilot (`docs/agent/04b-pilot.md`). First the pilot sheet must be frozen.
