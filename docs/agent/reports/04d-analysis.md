# Checkpoint 4d: analysis and write-up (Phase 4d)

Date: 2026-12-10. Everything here was made by scripts from the logs. Every number names the file it came from. "95% range" means we reshuffled the problem list 10,000 times. Patterns below go together; they do not prove a cause.

## 1. What was done
- Main table, losses, Delta, share of the score lost, SNOWBALL (tasks 1 to 6): `results/main_report.md` (math) and `results/actions_report.md` (Actions).
- Task 7, simulator errors: 30 random SHARDED conversations per domain and language, read by hand: `results/sim_check/judgement.md`.
- Task 8, other checks: sections 9 to 11 of both reports (cut-offs, the two checkers, the FULL - CONCAT gap).
- Analyses 1 to 4 (math and Actions): `results/analysis_report.md`, `results/analysis_report_actions.md`.
- Everything in one place, with a short version in plain words: `results/summary.md`.
- Plots (`results/plots/`): `math_p_by_setting.png`, `actions_p_by_setting.png` (English vs Bangla, and Banglish, per setting, per model), `math_analysis1.png`, `actions_analysis1.png` (how early the first answer comes, and how replies grow over turns).

## 2. Main result
- **Math:** Delta (Bangla loss minus English loss, in points) is +3.6 (-0.5 to 7.7) over all models, so we can't tell. Only Phi-4 is clearly above 0: +15.2 (6.0 to 24.4). Gemma +1.2, Llama -7.0 and gpt-oss +5.2 all include 0 (`results/main_report.md`, section 2-3).
- **Share of the score lost** (`results/main_report.md`, section 5): Phi-4 loses 61.8% of its score in Bangla and 32.2% in English; Llama 51.4% and 33.5%.- **Actions:** Bangla +11.0 (7.0 to 15.0), Banglish +10.1 (5.1 to 15.2) over all models (`results/actions_report.md`, section 2-3). Clearly more in Bangla for Llama (+13.7), Phi-4 (+11.4) and gpt-oss (+18.7); in Banglish for Phi-4 (+13.1) and gpt-oss (+34.1). Gemma: no clear difference.
- **SNOWBALL** (30 problems; `results/main_report.md`, section 8): repeating the earlier pieces helps in English (mean +10.8, 6.5 to 15.0) but not in Bangla (mean -1.2, -5.3 to 3.2). Report it per model.

## 3. Analyses 1 to 4 in plain words
- **1. How models get lost** (`results/analysis_report.md`, `results/analysis_report_actions.md`). The kinds of failure are the same in both languages; Bangla has more of them. Llama and Phi-4 try an answer before every piece has arrived more often in Bangla (Llama 93.1% vs 80.1%, Phi-4 84.2% vs 69.3%). Even when Llama waited for every piece, its final answer was right 36.4% of the time in Bangla and 78.5% in English (33 and 93 conversations, so rough). In Actions the first attempt is right 8.4 points less often in Bangla and 12.5 points less often in Banglish.
- **2. Language drift.** Llama leaves Bangla in 21.4% of its math SHARDED conversations; gpt-oss answers in English in 74.3% of Actions Bangla SHARDED conversations. Conversations that drifted mostly score lower. This links the two; it does not show that drift causes the loss. Hand check of 231 labels: 5 wrong, all in Banglish, so Banglish drift is slightly overstated.
- **3. Token cost.** The same Bangla shard text needs 4.88 times (Llama) and 4.89 times (Phi-4) as many tokens as English, Gemma 1.25 times, gpt-oss 1.66 times (`results/analysis_report.md`). A problem's token ratio does not go with its own Delta (no clear link for any model). gpt-oss reads Bangla fairly cheaply yet has the largest Actions Delta, so token cost alone does not explain the loss. With four models, the model-level link is described, not tested.
- **4. One overall test** (each problem compared only with itself). In Actions it agrees with Delta for gpt-oss, Phi-4 (Banglish) and all models together. In math no model is clear on it, while Delta says Phi-4 loses more: Phi-4's odds ratio is 1.15 (0.53 to 3.30). Likely reason (a guess): Bangla starts lower, so the same drop in odds costs fewer points. Delta stays the main result.

## 4. Simulator error rates (`results/sim_check/judgement.md`)
30 conversations per cell, so one error is about 3 points.

| Domain | Language | With a simulator error | Changed the outcome |
| --- | --- | --- | --- |
| math | English | 3 (10%) | 1 |
| math | Bangla | 4 (13%) | 0 |
| actions | English | 5 (17%) | 0 |
| actions | Bangla | 2 (7%) | 0 |
| actions | Banglish | 5 (17%) | 0 |

Second review (Opus, `results/sim_check/second_review.md`): re-read the 19 flagged and 15 unflagged conversations, agreed on 32 of 34 (94%). Revised: math Bangla 3 of 30 (10%; #20 is not an error), Actions English 6 of 30 (20%; #4 has a missed harmless placeholder label). Total still 19 of 150, and math English #18 is still the only one that changed a result. The checker's last-block rule, not the simulator, decided 4 conversations (Actions English #22 and 3 Banglish), not 3. Label counts are rough lower bounds.

Most errors are harmless: an example or placeholder reply was labelled as a final answer, counted wrong, and the conversation went on. All 150 user turns are exactly one shard, word for word. Raw verdicts: `results/sim_check/raw/`.

## 5. Other checks (section 9 to 11 of both reports)
- **Cut-offs:** highest in math is Llama Bangla, 28 of 3,614 replies (0.77%); highest in Actions is Gemma Bangla, 7 of 4,010 (0.17%).
- **FULL - CONCAT gap** (a check on the shard translation): only gpt-oss Bangla in math is clearly bigger than English's, by 5.0 points (0.8 to 9.4). Mean Bangla 1.6 (-1.6 to 4.8) in math; Actions Bangla -0.6 (-4.0 to 2.6), Banglish -0.4 (-4.8 to 4.0).

## 6. Unexpected or worth knowing
- **Checker note (math).** Upstream's checker is right where ours is wrong in 14 conversations, 6 of them Phi-4 Bangla; 12 are hedges where upstream's last number happens to match and 2 are phrasings the rule does not catch (`results/main_report.md`, section 10; the split is from STATE.md, 2026-12-11, not rechecked here). In the other direction, upstream's checker is wrong far more often than ours in Bangla (for example Gemma Bangla SHARDED, 349 of 500). In Actions the count is 0 in every cell (`results/actions_report.md`, section 10).
- **Shard and problem mismatches** (`results/sim_check/judgement.md`): 3 English Actions problems whose last shard asks for something the problem does not (a "dashboard" or a "total"), shared by all languages; Actions Bangla #28 where "all measurements are in the metric system" is in no shard (harmless there); 1 math problem (penguins) whose shard "another one-third of the sunbathing penguins" reads as a third of those left, in English and Bangla alike, and probably caused that wrong answer. No translation changed a meaning.
- **3 Banglish Actions conversations** (#20, #22, #25): the model wrote all the right calls but not as one final list, so the last-block rule counts them wrong. This is the checker's rule, not a simulator error. Only 3 of 30 sampled Banglish conversations were counted right (same file).
- **Actions strict-format check** (`results/actions_report.md`, Appendix A): with upstream's strict list format, the all-model Bangla Delta flips to -5.9 (-9.6 to -2.2), because Llama and Phi-4 Bangla fall to the floor and have little left to lose (floor effect; STATE.md, 2026-12-08).
- **gpt-oss Bangla SNOWBALL is -18.7 points (-30.0 to -8.0).** Cause, read from the logs (STATE.md, 2026-12-10): 42 of 150 conversations had an empty extraction (SHARDED: 11 of 150); the model copies the "Just to reiterate" list back instead of solving, so the simulator marks every turn "discussion" and no answer is ever given. Not a pipeline fault (no flags, no cut-offs). The user decided to report SNOWBALL as run, per model.
- **Gemma Banglish (Actions)** reads "splitting hurts less" on the overall test (odds ratio 8.65, 2.42 to 113.52, 193 of 10,000 reshuffles did not settle), while Delta says we can't tell (-5.3, -14.7 to 3.8). The odds are extreme because Gemma's English score is almost perfect in one message; treat that row with care (`results/analysis_report_actions.md`).

## 7. What is next
Writing the paper from `results/summary.md`.
