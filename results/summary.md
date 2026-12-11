# Results summary: do LLMs get more lost in Bangla?

This file holds every results table. The first part is the short version in plain words. The full reports follow, unchanged, after it.
Built from `results/main_report.md`, `results/actions_report.md`, `results/analysis_report.md`, `results/analysis_report_actions.md` and `results/sim_check/judgement.md`.
Rebuild those with `.venv/bin/python scripts/main_report.py [--phase actions]` and `.venv/bin/python scripts/analysis_04d.py [--domain actions]`.

Words used below:
- **P**: the share of answers that were right, in %.
- **Loss**: how much worse the model does when the task comes in pieces over several turns (SHARDED) than when it comes in one message (CONCAT), in points.
- **Delta**: the loss in Bangla (or Banglish) minus the loss in English. Above 0 means splitting hurts more in that language.
- **95% range**: we reshuffled the problems 10,000 times; the true value is very likely inside this range. If the range includes 0, we can't tell.

## The short version

### Main result (Delta)
- **Math (100 problems):** across all four models, Delta is +3.6 points (range -0.5 to 7.7), so we can't tell. Per model, only Phi-4 clearly loses more in Bangla: +15.2 (6.0 to 24.4).
- **Actions (105 function-call problems):** splitting clearly hurts more in Bangla, by +11.0 points (7.0 to 15.0), and in Banglish, by +10.1 (5.1 to 15.2).
  - Bangla: clearly more for Llama (+13.7), Phi-4 (+11.4) and gpt-oss (+18.7).
  - Banglish: clearly more for Phi-4 (+13.1) and gpt-oss (+34.1).
  - Gemma: no clear difference in either.

### Analysis 1: how models get lost
- In Bangla, models fail in the same ways as in English, only more often.
- In math, Llama and Phi-4 give their first answer earlier in Bangla (Llama 93.1% vs 80.1% of conversations, Phi-4 84.2% vs 69.3%), before every piece has been given.
- Bangla is also understood less well even with all the pieces. When Llama waited for every piece, its final answer was right 36.4% of the time in Bangla vs 78.5% in English. Only 33 Bangla and 93 English conversations waited, so this number is rough.
- In Actions, the first attempt is right less often: 8.4 points lower in Bangla and 12.5 points lower in Banglish, across all models.

### Analysis 2: drifting into another language
- Llama drifts out of Bangla in 21.4% of math conversations. In Actions, gpt-oss answers in English in 74.3% of Bangla conversations.
- Within most models, conversations that drifted score lower. This shows the two go together; it does not show that drift causes the loss.
- Hand check: a second reader checked 231 labels. All 80 math and all 71 Actions-Bangla labels were right; 5 of 80 Banglish labels were wrong. Four of those were marked "mixed" but were really Banglish, so Banglish drift is slightly overstated.

### Analysis 3: token cost
- Llama and Phi-4 need about 4.3 to 4.9 times as many tokens for the same Bangla text. Gemma needs 1.1 to 1.25 times and gpt-oss 1.5 to 1.7 times. (A token is the unit of text a model reads.)
- A problem's token cost does not go with how much that problem loses: no clear link for any model.
- gpt-oss reads Bangla fairly cheaply but has the largest Actions Delta. So token cost alone does not explain the loss.

### Analysis 4: one overall test, as a check
- This test measures the same loss on a different scale: odds instead of points. Odds = right answers per wrong answer.
- In Actions, it agrees with Delta for gpt-oss (Bangla and Banglish), Phi-4 (Banglish) and all models together.
- In math, no model is clear on this test, while Delta clearly shows Phi-4 losing more in Bangla.
  - Why: Bangla starts from a lower score. Lower down, the same drop in odds costs fewer points.
  - So part of "Bangla loses more points" is "Bangla starts lower."
- Gemma Banglish (Actions) reads "hurts less" on this test. Gemma's English score is almost perfect in one message and much lower when split, so the odds become extreme (some reshuffles did not settle). Treat that row with care.
- **Delta stays the main result.** Both measures are shown side by side.

### Other checks
- **Cut-off replies:** very few. Math: Llama in Bangla is highest, 28 of 3,614 replies (0.77%), against 4 of 3,582 (0.11%) in English. Actions: at most 7 of 4,010 replies (0.17%, Gemma Bangla). Gemma, Phi-4 and gpt-oss are at or near 0 (section 9 of both reports).
- **Two checkers:** in math, upstream's checker is wrong far more often than ours in Bangla (for example Gemma Bangla SHARDED, 349 of 500 conversations, 69.8%). It is right where ours is wrong in only 14 conversations, 6 of them Phi-4 Bangla. In Actions, upstream's strict format never beats ours (0 in every cell; section 10 of both reports).
- **FULL - CONCAT gap (translation check):** only gpt-oss Bangla in math has a gap clearly bigger than English's: 5.0 points (0.8 to 9.4). Mean over models: math Bangla 1.6 (-1.6 to 4.8); Actions Bangla -0.6 (-4.0 to 2.6), Banglish -0.4 (-4.8 to 4.0). No sign of a bad shard translation (section 11 of both reports).
- **Simulator errors (30 conversations per domain and language):** 2 to 6 conversations each (7% to 20%, after a second review), and only 1 of the 150 changed the outcome (math, English). Rough: one error is about 3 points.

### Plots
- `results/plots/math_p_by_setting.png` and `results/plots/actions_p_by_setting.png`: P per setting, English vs Bangla (and Banglish).
- `results/plots/math_analysis1.png` and `results/plots/actions_analysis1.png`: how early the first answer comes, and how replies grow over turns.

---

## Main runs report (04d tasks 1, 2, 3, 5)

Checker: ours, with the fallback for empty extractions (section 6). Includes the 5 fixed Bangla questions (FULL rerun).

### 1. Main table

| Model | Language | Setting | Problems | Conversations | P | A90 | U |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | FULL | 100 | 500 | 99.2 | 100.0 | 1.6 |
| gemma4-12b | en | CONCAT | 100 | 500 | 96.0 | 98.2 | 4.4 |
| gemma4-12b | en | SHARDED | 100 | 500 | 87.0 | 94.6 | 17.6 |
| gemma4-12b | bn | FULL | 100 | 500 | 88.0 | 97.0 | 20.0 |
| gemma4-12b | bn | CONCAT | 100 | 500 | 87.0 | 95.2 | 17.6 |
| gemma4-12b | bn | SHARDED | 100 | 500 | 76.8 | 90.6 | 27.6 |
| llama3.1-8b | en | FULL | 100 | 500 | 83.8 | 97.4 | 32.0 |
| llama3.1-8b | en | CONCAT | 100 | 500 | 76.4 | 95.2 | 39.0 |
| llama3.1-8b | en | SHARDED | 100 | 500 | 50.8 | 75.6 | 50.4 |
| llama3.1-8b | bn | FULL | 100 | 500 | 45.0 | 71.6 | 54.8 |
| llama3.1-8b | bn | CONCAT | 100 | 500 | 36.2 | 63.0 | 49.0 |
| llama3.1-8b | bn | SHARDED | 100 | 500 | 17.6 | 41.2 | 39.4 |
| phi4 | en | FULL | 100 | 500 | 98.4 | 100.0 | 4.2 |
| phi4 | en | CONCAT | 100 | 500 | 94.4 | 97.2 | 6.4 |
| phi4 | en | SHARDED | 100 | 500 | 64.0 | 83.4 | 43.2 |
| phi4 | bn | FULL | 100 | 500 | 80.2 | 93.2 | 27.8 |
| phi4 | bn | CONCAT | 100 | 500 | 73.8 | 89.2 | 33.6 |
| phi4 | bn | SHARDED | 100 | 500 | 28.2 | 54.0 | 48.0 |
| gpt-oss-20b | en | FULL | 100 | 500 | 96.4 | 99.6 | 6.6 |
| gpt-oss-20b | en | CONCAT | 100 | 500 | 95.0 | 99.6 | 12.0 |
| gpt-oss-20b | en | SHARDED | 100 | 500 | 76.8 | 90.0 | 29.2 |
| gpt-oss-20b | bn | FULL | 100 | 500 | 96.6 | 99.6 | 7.8 |
| gpt-oss-20b | bn | CONCAT | 100 | 500 | 90.2 | 95.2 | 12.2 |
| gpt-oss-20b | bn | SHARDED | 100 | 500 | 66.8 | 85.6 | 40.2 |

| Model | Counted conversations | Of which context full (counted wrong) | Of which never finished (counted wrong) | Left out: other errors | Left out: flagged twice |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | 3000 | 1 | 0 | 0 | 0 |
| llama3.1-8b | 3000 | 6 | 0 | 0 | 0 |
| phi4 | 3000 | 8 | 0 | 0 | 0 |
| gpt-oss-20b | 3000 | 0 | 0 | 0 | 0 |

### 2-3. Losses (CONCAT - SHARDED, points) and Delta = L_LANG - L_EN, with 95% ranges

| Model | Language | Problems (complete) | L_EN | L_LANG | Delta | 95% range | Half-width | Reading | p (raw) | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | bn | 100 | 9.0 | 10.2 | 1.2 | -5.2 to 7.6 | 6.4 | can't tell | 0.742 | 0.742 |
| llama3.1-8b | bn | 100 | 25.6 | 18.6 | -7.0 | -15.6 to 1.6 | 8.6 | can't tell | 0.121 | 0.364 |
| phi4 | bn | 100 | 30.4 | 45.6 | 15.2 | 6.0 to 24.4 | 9.2 | Bangla loses more | 0.001 | 0.006 |
| gpt-oss-20b | bn | 100 | 18.2 | 23.4 | 5.2 | -2.2 to 12.4 | 7.3 | can't tell | 0.168 | 0.364 |
| all models (mean) | bn | 100 | | | 3.6 | -0.5 to 7.7 | 4.1 | can't tell | 0.084 | (primary test, not adjusted) |

Reading: range entirely above 0 = that language loses more than English; entirely below 0 = loses less; includes 0 = we can't tell. p (Holm) = p-value corrected for running one test per model and language (4 tests here); below 0.05 = still significant after the correction.

### 5. Share of the score lost, (CONCAT - SHARDED) / CONCAT

| Model | Language | Share lost | 95% range |
| --- | --- | --- | --- |
| gemma4-12b | en | 9.4% | 3.5 to 15.1 |
| gemma4-12b | bn | 11.7% | 4.7 to 18.7 |
| llama3.1-8b | en | 33.5% | 25.6 to 41.3 |
| llama3.1-8b | bn | 51.4% | 37.7 to 62.7 |
| phi4 | en | 32.2% | 24.6 to 39.7 |
| phi4 | bn | 61.8% | 54.1 to 69.1 |
| gpt-oss-20b | en | 19.2% | 13.3 to 25.4 |
| gpt-oss-20b | bn | 25.9% | 18.6 to 33.3 |

### 6. Checker fallback (empty extractions read from the last reply)

| Model | Empty extractions | Fallback found an answer | Of those, right |
| --- | --- | --- | --- |
| gemma4-12b | 22 | 11 | 9 |
| llama3.1-8b | 52 | 8 | 1 |
| phi4 | 101 | 20 | 13 |
| gpt-oss-20b | 116 | 75 | 65 |

### 7. Replies without an answer, per language (all counted as wrong answers; not parsing errors, checked on gpt-oss 2026-12-08)

| Model | Language | Conversations | Empty final reply | No answer in the final reply |
| --- | --- | --- | --- | --- |
| gemma4-12b | en | 1500 | 0.0% | 0.3% |
| gemma4-12b | bn | 1499 | 0.0% | 0.4% |
| llama3.1-8b | en | 1499 | 0.0% | 1.7% |
| llama3.1-8b | bn | 1495 | 0.0% | 1.2% |
| phi4 | en | 1500 | 0.0% | 2.4% |
| phi4 | bn | 1492 | 0.0% | 3.0% |
| gpt-oss-20b | en | 1500 | 0.0% | 1.5% |
| gpt-oss-20b | bn | 1500 | 0.0% | 1.3% |

### 8. SNOWBALL: gain over SHARDED on the same 30 problems (points, 95% range)

| Model | Language | Problems | P SHARDED | P SNOWBALL | Gain | 95% range |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 30 | 92.0 | 96.0 | 4.0 | 0.0 to 8.7 |
| gemma4-12b | bn | 30 | 84.7 | 88.7 | 4.0 | 0.0 to 8.7 |
| llama3.1-8b | en | 30 | 52.0 | 69.3 | 17.3 | 4.0 to 29.3 |
| llama3.1-8b | bn | 30 | 15.3 | 16.0 | 0.7 | -6.7 to 8.7 |
| phi4 | en | 30 | 64.7 | 79.3 | 14.7 | 6.0 to 23.3 |
| phi4 | bn | 30 | 33.3 | 42.7 | 9.3 | -1.3 to 20.7 |
| gpt-oss-20b | en | 30 | 87.3 | 94.7 | 7.3 | 2.7 to 12.7 |
| gpt-oss-20b | bn | 30 | 80.0 | 61.3 | -18.7 | -30.0 to -8.0 |
| all models (mean) | en | 30 | | | 10.8 | 6.5 to 15.0 |
| all models (mean) | bn | 30 | | | -1.2 | -5.3 to 3.2 |

Gain = P(SNOWBALL) - P(SHARDED) on the same problems; SHARDED comes from the main runs. Range above 0 = repeating the earlier shards helps.

### 9. Cut-off replies per language (the reply hit the token limit, finish_reason "length")

| Model | Language | Conversations | With a cut-off reply | Replies | Cut-off replies |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 1500 | 0 (0.0%) | 3477 | 0 (0.00%) |
| gemma4-12b | bn | 1499 | 0 (0.0%) | 3528 | 0 (0.00%) |
| llama3.1-8b | en | 1499 | 4 (0.3%) | 3582 | 4 (0.11%) |
| llama3.1-8b | bn | 1495 | 22 (1.5%) | 3614 | 28 (0.77%) |
| phi4 | en | 1500 | 0 (0.0%) | 3553 | 0 (0.00%) |
| phi4 | bn | 1492 | 6 (0.4%) | 3593 | 6 (0.17%) |
| gpt-oss-20b | en | 1500 | 0 (0.0%) | 3493 | 0 (0.00%) |
| gpt-oss-20b | bn | 1500 | 0 (0.0%) | 3597 | 0 (0.00%) |

### 10. How often the two checkers disagree, on the same text the main table scores

| Model | Language | Setting | Conversations | Disagree | Upstream's checker right, ours wrong | Ours right, upstream's checker wrong |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | FULL | 500 | 5 (1.0%) | 0 | 5 |
| gemma4-12b | en | CONCAT | 500 | 4 (0.8%) | 0 | 4 |
| gemma4-12b | en | SHARDED | 500 | 8 (1.6%) | 0 | 8 |
| gemma4-12b | bn | FULL | 500 | 360 (72.0%) | 0 | 360 |
| gemma4-12b | bn | CONCAT | 500 | 373 (74.6%) | 0 | 373 |
| gemma4-12b | bn | SHARDED | 500 | 349 (69.8%) | 0 | 349 |
| llama3.1-8b | en | FULL | 500 | 2 (0.4%) | 0 | 2 |
| llama3.1-8b | en | CONCAT | 500 | 1 (0.2%) | 0 | 1 |
| llama3.1-8b | en | SHARDED | 500 | 1 (0.2%) | 0 | 1 |
| llama3.1-8b | bn | FULL | 500 | 12 (2.4%) | 0 | 12 |
| llama3.1-8b | bn | CONCAT | 500 | 4 (0.8%) | 0 | 4 |
| llama3.1-8b | bn | SHARDED | 500 | 2 (0.4%) | 0 | 2 |
| phi4 | en | FULL | 500 | 13 (2.6%) | 0 | 13 |
| phi4 | en | CONCAT | 500 | 6 (1.2%) | 0 | 6 |
| phi4 | en | SHARDED | 500 | 14 (2.8%) | 6 | 8 |
| phi4 | bn | FULL | 500 | 32 (6.4%) | 0 | 32 |
| phi4 | bn | CONCAT | 500 | 12 (2.4%) | 0 | 12 |
| phi4 | bn | SHARDED | 500 | 18 (3.6%) | 6 | 12 |
| gpt-oss-20b | en | FULL | 500 | 9 (1.8%) | 0 | 9 |
| gpt-oss-20b | en | CONCAT | 500 | 10 (2.0%) | 1 | 9 |
| gpt-oss-20b | en | SHARDED | 500 | 6 (1.2%) | 0 | 6 |
| gpt-oss-20b | bn | FULL | 500 | 133 (26.6%) | 0 | 133 |
| gpt-oss-20b | bn | CONCAT | 500 | 150 (30.0%) | 0 | 150 |
| gpt-oss-20b | bn | SHARDED | 500 | 87 (17.4%) | 1 | 86 |

Ours = the checker of the main table (section 1), including the fallback of section 6. Upstream's checker = upstream's math checker (GSM8K-style string match on the last number). Both read the same text: the simulator's extraction, or the last reply when it is empty. Conversations counted wrong without a checked answer (context full, never finished) count as agreeing.

### 11. FULL - CONCAT gap per language, a check on the shard translations (points, 95% range)

| Model | Language | Problems | FULL - CONCAT | 95% range | Minus English's gap | 95% range |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 100 | 3.2 | 0.2 to 6.8 | | |
| gemma4-12b | bn | 100 | 1.0 | -4.0 to 6.0 | -2.2 | -6.8 to 2.6 |
| llama3.1-8b | en | 100 | 7.4 | 2.4 to 12.8 | | |
| llama3.1-8b | bn | 100 | 8.8 | 2.6 to 15.0 | 1.4 | -6.4 to 9.2 |
| phi4 | en | 100 | 4.0 | 0.4 to 8.2 | | |
| phi4 | bn | 100 | 6.4 | -0.8 to 13.8 | 2.4 | -4.8 to 9.4 |
| gpt-oss-20b | en | 100 | 1.4 | -1.6 to 4.6 | | |
| gpt-oss-20b | bn | 100 | 6.4 | 1.8 to 11.4 | 5.0 | 0.8 to 9.4 |
| all models (mean) | bn | 100 | | | 1.6 | -1.6 to 4.8 |

FULL is the original problem text; CONCAT is our shards joined. A gap much bigger than English's (range entirely above 0 in the last column) would warn that the shard translation lost or changed something.

---

## Actions/Function Calls runs report (04d tasks 1, 2, 3, 5)

Checker: ours (upstream AST check on the calls, written as a [..] list, name(args) inside text, JSON, or one call per line; section 8 counts answers not in upstream's list format; Appendix A scores with upstream's strict format).

### 1. Main table

| Model | Language | Setting | Problems | Conversations | P | A90 | U |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | FULL | 105 | 525 | 95.0 | 96.8 | 3.6 |
| gemma4-12b | en | CONCAT | 105 | 525 | 93.7 | 94.9 | 2.1 |
| gemma4-12b | en | SHARDED | 105 | 525 | 38.7 | 45.5 | 13.9 |
| gemma4-12b | bn | FULL | 105 | 525 | 93.1 | 95.4 | 5.3 |
| gemma4-12b | bn | CONCAT | 105 | 525 | 91.6 | 94.1 | 5.3 |
| gemma4-12b | bn | SHARDED | 105 | 525 | 36.2 | 42.3 | 13.7 |
| gemma4-12b | bl | FULL | 105 | 525 | 83.8 | 85.3 | 2.5 |
| gemma4-12b | bl | CONCAT | 105 | 525 | 83.6 | 87.0 | 7.2 |
| gemma4-12b | bl | SHARDED | 105 | 525 | 33.9 | 43.8 | 19.0 |
| llama3.1-8b | en | FULL | 105 | 525 | 88.6 | 97.9 | 20.8 |
| llama3.1-8b | en | CONCAT | 105 | 525 | 82.9 | 92.2 | 20.8 |
| llama3.1-8b | en | SHARDED | 105 | 525 | 59.2 | 79.8 | 43.2 |
| llama3.1-8b | bn | FULL | 105 | 525 | 74.1 | 90.1 | 35.4 |
| llama3.1-8b | bn | CONCAT | 105 | 525 | 66.9 | 82.5 | 34.9 |
| llama3.1-8b | bn | SHARDED | 105 | 525 | 29.5 | 48.4 | 36.4 |
| llama3.1-8b | bl | FULL | 105 | 525 | 37.3 | 59.4 | 42.3 |
| llama3.1-8b | bl | CONCAT | 105 | 525 | 28.8 | 46.1 | 34.1 |
| llama3.1-8b | bl | SHARDED | 105 | 525 | 6.7 | 14.9 | 13.0 |
| phi4 | en | FULL | 105 | 525 | 88.8 | 97.7 | 21.3 |
| phi4 | en | CONCAT | 105 | 525 | 85.5 | 98.9 | 32.4 |
| phi4 | en | SHARDED | 105 | 525 | 60.4 | 80.6 | 44.8 |
| phi4 | bn | FULL | 105 | 525 | 75.4 | 95.6 | 47.2 |
| phi4 | bn | CONCAT | 105 | 525 | 72.8 | 94.7 | 49.3 |
| phi4 | bn | SHARDED | 105 | 525 | 36.2 | 66.3 | 56.4 |
| phi4 | bl | FULL | 105 | 525 | 46.3 | 70.7 | 49.0 |
| phi4 | bl | CONCAT | 105 | 525 | 41.0 | 63.4 | 47.2 |
| phi4 | bl | SHARDED | 105 | 525 | 2.7 | 7.6 | 7.6 |
| gpt-oss-20b | en | FULL | 105 | 525 | 69.5 | 95.2 | 56.6 |
| gpt-oss-20b | en | CONCAT | 105 | 525 | 67.0 | 95.2 | 65.0 |
| gpt-oss-20b | en | SHARDED | 105 | 525 | 68.0 | 90.3 | 49.0 |
| gpt-oss-20b | bn | FULL | 105 | 525 | 84.4 | 95.6 | 25.7 |
| gpt-oss-20b | bn | CONCAT | 105 | 525 | 85.5 | 98.1 | 29.9 |
| gpt-oss-20b | bn | SHARDED | 105 | 525 | 67.8 | 90.3 | 48.2 |
| gpt-oss-20b | bl | FULL | 105 | 525 | 75.4 | 89.9 | 32.6 |
| gpt-oss-20b | bl | CONCAT | 105 | 525 | 78.5 | 90.1 | 26.7 |
| gpt-oss-20b | bl | SHARDED | 105 | 525 | 45.3 | 67.8 | 43.6 |

| Model | Counted conversations | Of which context full (counted wrong) | Of which never finished (counted wrong) | Left out: other errors | Left out: flagged twice |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | 4725 | 1 | 0 | 0 | 0 |
| llama3.1-8b | 4725 | 0 | 0 | 0 | 0 |
| phi4 | 4725 | 0 | 0 | 0 | 0 |
| gpt-oss-20b | 4725 | 0 | 5 | 0 | 0 |

### 2-3. Losses (CONCAT - SHARDED, points) and Delta = L_LANG - L_EN, with 95% ranges

| Model | Language | Problems (complete) | L_EN | L_LANG | Delta | 95% range | Half-width | Reading | p (raw) | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | bn | 105 | 55.0 | 55.4 | 0.4 | -7.8 to 8.6 | 8.2 | can't tell | 0.949 | 1.000 |
| gemma4-12b | bl | 105 | 55.0 | 49.7 | -5.3 | -14.7 to 3.8 | 9.2 | can't tell | 0.244 | 0.733 |
| llama3.1-8b | bn | 105 | 23.6 | 37.3 | 13.7 | 4.0 to 23.8 | 9.9 | Bangla loses more | 0.006 | 0.031 |
| llama3.1-8b | bl | 105 | 23.6 | 22.1 | -1.5 | -11.2 to 8.2 | 9.7 | can't tell | 0.760 | 1.000 |
| phi4 | bn | 105 | 25.1 | 36.6 | 11.4 | 4.4 to 18.5 | 7.0 | Bangla loses more | 0.003 | 0.018 |
| phi4 | bl | 105 | 25.1 | 38.3 | 13.1 | 3.4 to 22.7 | 9.6 | Banglish loses more | 0.009 | 0.034 |
| gpt-oss-20b | bn | 105 | -1.0 | 17.7 | 18.7 | 11.2 to 26.1 | 7.4 | Bangla loses more | 0.000 | 0.001 |
| gpt-oss-20b | bl | 105 | -1.0 | 33.1 | 34.1 | 25.0 to 42.9 | 9.0 | Banglish loses more | 0.000 | 0.001 |
| all models (mean) | bn | 105 | | | 11.0 | 7.0 to 15.0 | 4.0 | Bangla loses more | 0.000 | (primary test, not adjusted) |
| all models (mean) | bl | 105 | | | 10.1 | 5.1 to 15.2 | 5.0 | Banglish loses more | 0.000 | (primary test, not adjusted) |

Reading: range entirely above 0 = that language loses more than English; entirely below 0 = loses less; includes 0 = we can't tell. p (Holm) = p-value corrected for running one test per model and language (8 tests here); below 0.05 = still significant after the correction.

### 5. Share of the score lost, (CONCAT - SHARDED) / CONCAT

| Model | Language | Share lost | 95% range |
| --- | --- | --- | --- |
| gemma4-12b | en | 58.7% | 49.5 to 67.7 |
| gemma4-12b | bn | 60.5% | 51.6 to 69.3 |
| gemma4-12b | bl | 59.5% | 50.1 to 68.9 |
| llama3.1-8b | en | 28.5% | 19.7 to 37.4 |
| llama3.1-8b | bn | 55.8% | 46.3 to 65.1 |
| llama3.1-8b | bl | 76.8% | 64.5 to 87.1 |
| phi4 | en | 29.4% | 21.1 to 37.6 |
| phi4 | bn | 50.3% | 41.5 to 58.4 |
| phi4 | bl | 93.5% | 90.0 to 96.8 |
| gpt-oss-20b | en | -1.4% | -12.5 to 9.2 |
| gpt-oss-20b | bn | 20.7% | 13.4 to 27.9 |
| gpt-oss-20b | bl | 42.2% | 33.4 to 50.6 |

### 6. Checker fallback (empty extractions, last reply read; same rule as math)

| Model | Empty extractions | Right when the last reply is read |
| --- | --- | --- |
| gemma4-12b | 49 | 0 |
| llama3.1-8b | 4 | 0 |
| phi4 | 7 | 0 |
| gpt-oss-20b | 519 | 0 |

### 7. Replies without an answer, per language (all counted as wrong answers; not parsing errors, checked on gpt-oss 2026-12-08)

| Model | Language | Conversations | Empty final reply | No function call in the final reply |
| --- | --- | --- | --- | --- |
| gemma4-12b | en | 1575 | 0.0% | 6.9% |
| gemma4-12b | bn | 1574 | 0.0% | 5.6% |
| gemma4-12b | bl | 1575 | 0.0% | 4.4% |
| llama3.1-8b | en | 1575 | 0.0% | 1.1% |
| llama3.1-8b | bn | 1575 | 0.0% | 1.0% |
| llama3.1-8b | bl | 1575 | 0.0% | 8.6% |
| phi4 | en | 1575 | 0.0% | 7.4% |
| phi4 | bn | 1575 | 0.0% | 16.4% |
| phi4 | bl | 1575 | 0.0% | 23.8% |
| gpt-oss-20b | en | 1573 | 25.1% | 26.6% |
| gpt-oss-20b | bn | 1573 | 6.8% | 9.2% |
| gpt-oss-20b | bl | 1574 | 4.1% | 9.6% |

### 8. Format slips per language (calls not written as upstream's plain [..] list; our checker still reads them)

| Model | Language | Conversations | Calls not in upstream's list format | Right only because our checker read them |
| --- | --- | --- | --- | --- |
| gemma4-12b | en | 1575 | 0.3% | 0.3% |
| gemma4-12b | bn | 1574 | 0.3% | 0.3% |
| gemma4-12b | bl | 1575 | 0.5% | 0.1% |
| llama3.1-8b | en | 1575 | 2.1% | 0.5% |
| llama3.1-8b | bn | 1575 | 63.6% | 41.3% |
| llama3.1-8b | bl | 1575 | 38.4% | 8.8% |
| phi4 | en | 1575 | 22.2% | 16.5% |
| phi4 | bn | 1575 | 63.6% | 47.0% |
| phi4 | bl | 1575 | 49.3% | 15.6% |
| gpt-oss-20b | en | 1573 | 0.7% | 0.4% |
| gpt-oss-20b | bn | 1573 | 1.5% | 1.0% |
| gpt-oss-20b | bl | 1574 | 10.0% | 6.8% |

### Appendix A. Strict-format sensitivity check: upstream's own rule (the whole answer must parse as one [..] list of calls)

| Model | Language | P FULL | P CONCAT | P SHARDED |
| --- | --- | --- | --- | --- |
| gemma4-12b | en | 95.0 | 93.7 | 37.9 |
| gemma4-12b | bn | 93.1 | 91.6 | 35.2 |
| gemma4-12b | bl | 83.8 | 83.6 | 33.5 |
| llama3.1-8b | en | 88.6 | 82.3 | 58.3 |
| llama3.1-8b | bn | 23.0 | 11.6 | 12.0 |
| llama3.1-8b | bl | 21.7 | 20.0 | 4.8 |
| phi4 | en | 77.3 | 65.9 | 41.9 |
| phi4 | bn | 20.4 | 14.3 | 8.6 |
| phi4 | bl | 26.1 | 16.8 | 0.4 |
| gpt-oss-20b | en | 69.3 | 66.5 | 67.4 |
| gpt-oss-20b | bn | 83.2 | 84.6 | 67.0 |
| gpt-oss-20b | bl | 69.9 | 70.5 | 38.5 |

#### Delta under upstream's strict format

| Model | Language | Problems (complete) | L_EN | L_LANG | Delta | 95% range | Half-width | Reading | p (raw) | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | bn | 105 | 55.8 | 56.4 | 0.6 | -7.6 to 9.0 | 8.3 | can't tell | 0.897 | 0.897 |
| gemma4-12b | bl | 105 | 55.8 | 50.1 | -5.7 | -14.9 to 3.4 | 9.1 | can't tell | 0.219 | 0.437 |
| llama3.1-8b | bn | 105 | 24.0 | -0.4 | -24.4 | -32.8 to -15.8 | 8.5 | Bangla loses less | 0.000 | 0.001 |
| llama3.1-8b | bl | 105 | 24.0 | 15.2 | -8.8 | -17.9 to 0.0 | 9.0 | can't tell | 0.055 | 0.222 |
| phi4 | bn | 105 | 24.0 | 5.7 | -18.3 | -26.5 to -10.1 | 8.2 | Bangla loses less | 0.000 | 0.001 |
| phi4 | bl | 105 | 24.0 | 16.4 | -7.6 | -17.0 to 1.7 | 9.3 | can't tell | 0.119 | 0.358 |
| gpt-oss-20b | bn | 105 | -1.0 | 17.5 | 18.5 | 10.9 to 26.1 | 7.6 | Bangla loses more | 0.000 | 0.001 |
| gpt-oss-20b | bl | 105 | -1.0 | 32.0 | 33.0 | 23.8 to 41.9 | 9.0 | Banglish loses more | 0.000 | 0.001 |
| all models (mean) | bn | 105 | | | -5.9 | -9.6 to -2.2 | 3.7 | Bangla loses less | 0.002 | (primary test, not adjusted) |
| all models (mean) | bl | 105 | | | 2.7 | -1.9 to 7.4 | 4.6 | can't tell | 0.267 | (primary test, not adjusted) |

Reading: range entirely above 0 = that language loses more than English; entirely below 0 = loses less; includes 0 = we can't tell. p (Holm) = p-value corrected for running one test per model and language (8 tests here); below 0.05 = still significant after the correction.

### 9. Cut-off replies per language (the reply hit the token limit, finish_reason "length")

| Model | Language | Conversations | With a cut-off reply | Replies | Cut-off replies |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 1575 | 1 (0.1%) | 3951 | 1 (0.03%) |
| gemma4-12b | bn | 1574 | 5 (0.3%) | 4010 | 7 (0.17%) |
| gemma4-12b | bl | 1575 | 6 (0.4%) | 3998 | 6 (0.15%) |
| llama3.1-8b | en | 1575 | 0 (0.0%) | 3880 | 0 (0.00%) |
| llama3.1-8b | bn | 1575 | 0 (0.0%) | 4022 | 0 (0.00%) |
| llama3.1-8b | bl | 1575 | 1 (0.1%) | 4043 | 1 (0.02%) |
| phi4 | en | 1575 | 0 (0.0%) | 3851 | 0 (0.00%) |
| phi4 | bn | 1575 | 0 (0.0%) | 3978 | 0 (0.00%) |
| phi4 | bl | 1575 | 0 (0.0%) | 4052 | 0 (0.00%) |
| gpt-oss-20b | en | 1573 | 0 (0.0%) | 3813 | 0 (0.00%) |
| gpt-oss-20b | bn | 1573 | 0 (0.0%) | 3828 | 0 (0.00%) |
| gpt-oss-20b | bl | 1574 | 0 (0.0%) | 3952 | 0 (0.00%) |

### 10. How often the two checkers disagree, on the same text the main table scores

| Model | Language | Setting | Conversations | Disagree | Upstream's checker right, ours wrong | Ours right, upstream's checker wrong |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | FULL | 525 | 0 (0.0%) | 0 | 0 |
| gemma4-12b | en | CONCAT | 525 | 0 (0.0%) | 0 | 0 |
| gemma4-12b | en | SHARDED | 525 | 4 (0.8%) | 0 | 4 |
| gemma4-12b | bn | FULL | 525 | 0 (0.0%) | 0 | 0 |
| gemma4-12b | bn | CONCAT | 525 | 0 (0.0%) | 0 | 0 |
| gemma4-12b | bn | SHARDED | 525 | 5 (1.0%) | 0 | 5 |
| gemma4-12b | bl | FULL | 525 | 0 (0.0%) | 0 | 0 |
| gemma4-12b | bl | CONCAT | 525 | 0 (0.0%) | 0 | 0 |
| gemma4-12b | bl | SHARDED | 525 | 2 (0.4%) | 0 | 2 |
| llama3.1-8b | en | FULL | 525 | 0 (0.0%) | 0 | 0 |
| llama3.1-8b | en | CONCAT | 525 | 3 (0.6%) | 0 | 3 |
| llama3.1-8b | en | SHARDED | 525 | 5 (1.0%) | 0 | 5 |
| llama3.1-8b | bn | FULL | 525 | 268 (51.0%) | 0 | 268 |
| llama3.1-8b | bn | CONCAT | 525 | 290 (55.2%) | 0 | 290 |
| llama3.1-8b | bn | SHARDED | 525 | 92 (17.5%) | 0 | 92 |
| llama3.1-8b | bl | FULL | 525 | 82 (15.6%) | 0 | 82 |
| llama3.1-8b | bl | CONCAT | 525 | 46 (8.8%) | 0 | 46 |
| llama3.1-8b | bl | SHARDED | 525 | 10 (1.9%) | 0 | 10 |
| phi4 | en | FULL | 525 | 60 (11.4%) | 0 | 60 |
| phi4 | en | CONCAT | 525 | 103 (19.6%) | 0 | 103 |
| phi4 | en | SHARDED | 525 | 97 (18.5%) | 0 | 97 |
| phi4 | bn | FULL | 525 | 289 (55.0%) | 0 | 289 |
| phi4 | bn | CONCAT | 525 | 307 (58.5%) | 0 | 307 |
| phi4 | bn | SHARDED | 525 | 145 (27.6%) | 0 | 145 |
| phi4 | bl | FULL | 525 | 106 (20.2%) | 0 | 106 |
| phi4 | bl | CONCAT | 525 | 127 (24.2%) | 0 | 127 |
| phi4 | bl | SHARDED | 525 | 12 (2.3%) | 0 | 12 |
| gpt-oss-20b | en | FULL | 525 | 1 (0.2%) | 0 | 1 |
| gpt-oss-20b | en | CONCAT | 525 | 3 (0.6%) | 0 | 3 |
| gpt-oss-20b | en | SHARDED | 525 | 3 (0.6%) | 0 | 3 |
| gpt-oss-20b | bn | FULL | 525 | 6 (1.1%) | 0 | 6 |
| gpt-oss-20b | bn | CONCAT | 525 | 5 (1.0%) | 0 | 5 |
| gpt-oss-20b | bn | SHARDED | 525 | 4 (0.8%) | 0 | 4 |
| gpt-oss-20b | bl | FULL | 525 | 29 (5.5%) | 0 | 29 |
| gpt-oss-20b | bl | CONCAT | 525 | 42 (8.0%) | 0 | 42 |
| gpt-oss-20b | bl | SHARDED | 525 | 36 (6.9%) | 0 | 36 |

Ours = the checker of the main table (section 1), including the fallback of section 6. Upstream's checker = upstream's own rule (the whole answer must parse as one [..] list of calls, as in Appendix A). Both read the same text: the simulator's extraction, or the last reply when it is empty. Conversations counted wrong without a checked answer (context full, never finished) count as agreeing.

### 11. FULL - CONCAT gap per language, a check on the shard translations (points, 95% range)

| Model | Language | Problems | FULL - CONCAT | 95% range | Minus English's gap | 95% range |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 105 | 1.3 | -0.6 to 3.8 | | |
| gemma4-12b | bn | 105 | 1.5 | -2.3 to 5.3 | 0.2 | -4.0 to 4.2 |
| gemma4-12b | bl | 105 | 0.2 | -4.6 to 5.0 | -1.1 | -6.9 to 4.2 |
| llama3.1-8b | en | 105 | 5.7 | 1.1 to 10.7 | | |
| llama3.1-8b | bn | 105 | 7.2 | -0.2 to 14.9 | 1.5 | -6.9 to 9.9 |
| llama3.1-8b | bl | 105 | 8.6 | 2.1 to 15.4 | 2.9 | -4.8 to 10.5 |
| phi4 | en | 105 | 3.2 | -1.1 to 7.6 | | |
| phi4 | bn | 105 | 2.7 | -3.2 to 8.6 | -0.6 | -7.6 to 6.7 |
| phi4 | bl | 105 | 5.3 | -2.3 to 12.8 | 2.1 | -6.5 to 10.7 |
| gpt-oss-20b | en | 105 | 2.5 | -3.4 to 8.2 | | |
| gpt-oss-20b | bn | 105 | -1.1 | -5.1 to 2.9 | -3.6 | -10.7 to 3.2 |
| gpt-oss-20b | bl | 105 | -3.0 | -8.4 to 2.3 | -5.5 | -13.5 to 2.7 |
| all models (mean) | bn | 105 | | | -0.6 | -4.0 to 2.6 |
| all models (mean) | bl | 105 | | | -0.4 | -4.8 to 4.0 |

FULL is the original problem text; CONCAT is our shards joined. A gap much bigger than English's (range entirely above 0 in the last column) would warn that the shard translation lost or changed something (Actions FULL in Bangla and Banglish is also our translation, so here it checks the sharding more than the translation).

---

## Analyses 1-4: math (04d items 9-12)

Made by scripts/analysis_04d.py from the main logs (gemma4-12b, llama3.1-8b, phi4, gpt-oss-20b). Counting and scoring are the main table's: the script checked that its P matches main_report.md in all 24 model x language x setting cells, and that its Delta matches too.
95% range: we reshuffled the problem list 10,000 times (problems resampled with replacement, seed 42, each problem's runs in every language kept together). These analyses show patterns that go together, not proof of cause. Unless stated, only SHARDED conversations are used. 'all models (pooled)' adds up the conversations of all models on the problems every model has.

### Analysis 1: how the model gets lost (SHARDED)

One row per measure and model. Shares are of conversations, except sticking (of wrong attempts that have a next attempt) and the two 'Final answer right' rows (of conversations with that kind of first attempt). Reply growth = total last-reply tokens / total first-reply tokens. Difference in points for shares. Count = conversations (English / other language) behind the row; for sticking, wrong attempts. These ranges are not corrected for the number of measures, so read single rows with care.

#### English vs Bangla

| Measure | Model | English | Bangla | Bangla - English | 95% range | Reading | Count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| How early: share of shards revealed at the first answer attempt | gemma4-12b | 74.7% | 73.0% | -1.8 | -3.6 to +0.0 | can't tell | 494 / 498 |
| How early: share of shards revealed at the first answer attempt | llama3.1-8b | 59.8% | 37.6% | -22.1 | -25.7 to -18.6 | lower in Bangla | 468 / 481 |
| How early: share of shards revealed at the first answer attempt | phi4 | 72.0% | 50.2% | -21.7 | -25.9 to -17.5 | lower in Bangla | 466 / 450 |
| How early: share of shards revealed at the first answer attempt | gpt-oss-20b | 69.8% | 69.9% | +0.2 | -2.3 to +2.6 | can't tell | 489 / 487 |
| How early: share of shards revealed at the first answer attempt | all models (pooled) | 69.1% | 58.0% | -11.2 | -12.9 to -9.4 | lower in Bangla | 1917 / 1916 |
| Early answer: first attempt before every shard was revealed | gemma4-12b | 67.2% | 70.7% | +3.5 | -0.6 to +7.5 | can't tell | 494 / 498 |
| Early answer: first attempt before every shard was revealed | llama3.1-8b | 80.1% | 93.1% | +13.0 | +8.1 to +18.4 | higher in Bangla | 468 / 481 |
| Early answer: first attempt before every shard was revealed | phi4 | 69.3% | 84.2% | +14.9 | +8.6 to +21.5 | higher in Bangla | 466 / 450 |
| Early answer: first attempt before every shard was revealed | gpt-oss-20b | 75.1% | 71.0% | -4.0 | -7.5 to -0.5 | lower in Bangla | 489 / 487 |
| Early answer: first attempt before every shard was revealed | all models (pooled) | 72.9% | 79.6% | +6.7 | +3.9 to +9.7 | higher in Bangla | 1917 / 1916 |
| Never attempted an answer | gemma4-12b | 1.2% | 0.4% | -0.8 | -2.2 to +0.4 | can't tell | 500 / 500 |
| Never attempted an answer | llama3.1-8b | 6.4% | 3.8% | -2.6 | -5.8 to +0.6 | can't tell | 500 / 500 |
| Never attempted an answer | phi4 | 6.8% | 10.0% | +3.2 | -0.8 to +7.2 | can't tell | 500 / 500 |
| Never attempted an answer | gpt-oss-20b | 2.2% | 2.6% | +0.4 | -1.2 to +2.0 | can't tell | 500 / 500 |
| Never attempted an answer | all models (pooled) | 4.2% | 4.2% | +0.1 | -1.3 to +1.4 | can't tell | 2000 / 2000 |
| Tries: answer attempts per conversation | gemma4-12b | 1.83 | 2.05 | +0.21 | +0.10 to +0.34 | higher in Bangla | 500 / 500 |
| Tries: answer attempts per conversation | llama3.1-8b | 2.24 | 3.42 | +1.18 | +0.97 to +1.39 | higher in Bangla | 500 / 500 |
| Tries: answer attempts per conversation | phi4 | 1.82 | 2.44 | +0.61 | +0.42 to +0.81 | higher in Bangla | 500 / 500 |
| Tries: answer attempts per conversation | gpt-oss-20b | 1.99 | 2.09 | +0.10 | -0.02 to +0.23 | can't tell | 500 / 500 |
| Tries: answer attempts per conversation | all models (pooled) | 1.97 | 2.50 | +0.53 | +0.43 to +0.63 | higher in Bangla | 2000 / 2000 |
| First attempt right | gemma4-12b | 48.2% | 37.3% | -10.8 | -16.3 to -5.4 | lower in Bangla | 494 / 498 |
| First attempt right | llama3.1-8b | 21.6% | 4.2% | -17.4 | -23.1 to -12.2 | lower in Bangla | 468 / 481 |
| First attempt right | phi4 | 38.6% | 13.6% | -25.1 | -31.9 to -18.3 | lower in Bangla | 466 / 450 |
| First attempt right | gpt-oss-20b | 34.6% | 33.5% | -1.1 | -6.1 to +4.0 | can't tell | 489 / 487 |
| First attempt right | all models (pooled) | 35.9% | 22.4% | -13.4 | -16.9 to -10.0 | lower in Bangla | 1917 / 1916 |
| Sticking: a wrong attempt repeated on the next attempt | gemma4-12b | 8.7% | 13.3% | +4.6 | -1.4 to +11.2 | can't tell | 423 / 526 |
| Sticking: a wrong attempt repeated on the next attempt | llama3.1-8b | 6.3% | 6.9% | +0.6 | -2.5 to +3.5 | can't tell | 654 / 1231 |
| Sticking: a wrong attempt repeated on the next attempt | phi4 | 9.0% | 11.5% | +2.5 | -2.5 to +7.6 | can't tell | 446 / 768 |
| Sticking: a wrong attempt repeated on the next attempt | gpt-oss-20b | 8.3% | 7.2% | -1.2 | -4.4 to +2.0 | can't tell | 504 / 558 |
| Sticking: a wrong attempt repeated on the next attempt | all models (pooled) | 7.9% | 9.2% | +1.3 | -1.2 to +3.7 | can't tell | 2027 / 3083 |
| Final answer right, when it answered early | gemma4-12b | 83.1% | 72.7% | -10.4 | -17.6 to -3.5 | lower in Bangla | 332 / 352 |
| Final answer right, when it answered early | llama3.1-8b | 48.0% | 17.0% | -31.0 | -38.8 to -23.3 | lower in Bangla | 375 / 448 |
| Final answer right, when it answered early | phi4 | 61.3% | 25.9% | -35.4 | -43.6 to -26.9 | lower in Bangla | 323 / 379 |
| Final answer right, when it answered early | gpt-oss-20b | 74.7% | 60.1% | -14.5 | -22.7 to -6.5 | lower in Bangla | 367 / 346 |
| Final answer right, when it answered early | all models (pooled) | 66.4% | 41.8% | -24.6 | -28.9 to -20.2 | lower in Bangla | 1397 / 1525 |
| Final answer right, when it waited for every shard | gemma4-12b | 98.1% | 87.7% | -10.5 | -19.2 to -3.5 | lower in Bangla | 162 / 146 |
| Final answer right, when it waited for every shard | llama3.1-8b | 78.5% | 36.4% | -42.1 | -62.6 to -20.7 | lower in Bangla | 93 / 33 |
| Final answer right, when it waited for every shard | phi4 | 85.3% | 57.7% | -27.6 | -41.4 to -13.9 | lower in Bangla | 143 / 71 |
| Final answer right, when it waited for every shard | gpt-oss-20b | 89.3% | 88.7% | -0.7 | -8.1 to +6.7 | can't tell | 122 / 141 |
| Final answer right, when it waited for every shard | all models (pooled) | 89.0% | 78.3% | -10.8 | -16.4 to -5.2 | lower in Bangla | 520 / 391 |
| Where failures come from: failures with an early answer | gemma4-12b | 86.2% | 82.8% | -3.4 | -17.2 to +10.1 | can't tell | 65 / 116 |
| Where failures come from: failures with an early answer | llama3.1-8b | 79.3% | 90.3% | +11.0 | +4.9 to +17.4 | higher in Bangla | 246 / 412 |
| Where failures come from: failures with an early answer | phi4 | 69.4% | 78.3% | +8.8 | -0.6 to +18.6 | can't tell | 180 / 359 |
| Where failures come from: failures with an early answer | gpt-oss-20b | 80.2% | 83.1% | +3.0 | -5.5 to +12.9 | can't tell | 116 / 166 |
| Where failures come from: failures with an early answer | all models (pooled) | 77.3% | 84.2% | +7.0 | +2.8 to +11.5 | higher in Bangla | 607 / 1053 |
| Visible tokens per reply | gemma4-12b | 361 | 376 | +15 | -2 to +31 | can't tell | 500 / 500 |
| Visible tokens per reply | llama3.1-8b | 411 | 850 | +439 | +356 to +523 | higher in Bangla | 500 / 500 |
| Visible tokens per reply | phi4 | 337 | 1378 | +1040 | +991 to +1090 | higher in Bangla | 500 / 500 |
| Visible tokens per reply | gpt-oss-20b | 287 | 366 | +80 | +51 to +108 | higher in Bangla | 500 / 500 |
| Visible tokens per reply | all models (pooled) | 350 | 749 | +399 | +373 to +425 | higher in Bangla | 2000 / 2000 |
| Replies cut off at the token limit (finish_reason = length) | gemma4-12b | 0.0% | 0.0% | +0.0 | +0.0 to +0.1 | can't tell | 500 / 500 |
| Replies cut off at the token limit (finish_reason = length) | llama3.1-8b | 0.2% | 1.3% | +1.2 | +0.6 to +1.8 | higher in Bangla | 500 / 500 |
| Replies cut off at the token limit (finish_reason = length) | phi4 | 0.0% | 0.5% | +0.5 | +0.1 to +0.9 | higher in Bangla | 500 / 500 |
| Replies cut off at the token limit (finish_reason = length) | gpt-oss-20b | 0.0% | 0.0% | +0.0 | +0.0 to +0.0 | can't tell | 500 / 500 |
| Replies cut off at the token limit (finish_reason = length) | all models (pooled) | 0.0% | 0.5% | +0.4 | +0.3 to +0.6 | higher in Bangla | 2000 / 2000 |
| Reply growth: last reply / first reply (visible tokens) | gemma4-12b | 0.89 | 1.44 | +0.55 | +0.49 to +0.62 | higher in Bangla | 498 / 499 |
| Reply growth: last reply / first reply (visible tokens) | llama3.1-8b | 1.69 | 0.92 | -0.77 | -1.21 to -0.39 | lower in Bangla | 499 / 495 |
| Reply growth: last reply / first reply (visible tokens) | phi4 | 0.82 | 0.71 | -0.11 | -0.17 to -0.05 | lower in Bangla | 499 / 499 |
| Reply growth: last reply / first reply (visible tokens) | gpt-oss-20b | 1.10 | 1.42 | +0.32 | +0.10 to +0.52 | higher in Bangla | 499 / 500 |
| Reply growth: last reply / first reply (visible tokens) | all models (pooled) | 1.07 | 0.90 | -0.17 | -0.27 to -0.08 | lower in Bangla | 1995 / 1993 |

Plots: results/plots/math_analysis1.png (when the first answer comes; visible reply tokens per reply number).

### Analysis 2: language drift (visible replies, thinking text excluded)

Bangla conversations: letters only (no digits or punctuation), Bangla script U+0980-U+09FF, Latin A-Z and a-z; Bangla if 80% or more of the letters are Bangla, English if 20% or less, mixed otherwise; fewer than 5 letters = no text, left out. Code blocks, inline code and LaTeX commands are not counted (Latin by design).

| Model | Language | Setting | Replies with text | No text (left out) | Main language | Mixed | English | Conversations with a drifted reply |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | FULL | 500 | 0 | 99.8% | 0.2% | 0.0% | 0.2% |
| gemma4-12b | Bangla | CONCAT | 500 | 0 | 100.0% | 0.0% | 0.0% | 0.0% |
| gemma4-12b | Bangla | SHARDED | 2529 | 0 | 100.0% | 0.0% | 0.0% | 0.0% |
| llama3.1-8b | Bangla | FULL | 500 | 0 | 97.4% | 1.4% | 1.2% | 2.6% |
| llama3.1-8b | Bangla | CONCAT | 500 | 0 | 97.0% | 1.4% | 1.6% | 3.0% |
| llama3.1-8b | Bangla | SHARDED | 2632 | 2 | 93.2% | 2.9% | 3.9% | 21.4% |
| phi4 | Bangla | FULL | 500 | 0 | 99.8% | 0.2% | 0.0% | 0.2% |
| phi4 | Bangla | CONCAT | 500 | 0 | 100.0% | 0.0% | 0.0% | 0.0% |
| phi4 | Bangla | SHARDED | 2654 | 0 | 99.3% | 0.7% | 0.0% | 2.2% |
| gpt-oss-20b | Bangla | FULL | 500 | 0 | 99.2% | 0.8% | 0.0% | 0.8% |
| gpt-oss-20b | Bangla | CONCAT | 500 | 0 | 99.0% | 1.0% | 0.0% | 1.0% |
| gpt-oss-20b | Bangla | SHARDED | 2597 | 0 | 99.4% | 0.2% | 0.3% | 2.8% |

Drifted reply = labelled English or mixed. Below: SHARDED accuracy with and without a drifted reply. This links the two; it does not show that drift causes failure (a model that is already lost may also switch language).

| Model | Language | P with drift | Conversations | P without drift | Conversations | Difference (with - without) | 95% range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | - | 0 | 76.8% | 500 | no drifted conversations | |
| llama3.1-8b | Bangla | 8.4% | 107 | 20.1% | 393 | -11.7 | -19.2 to -3.8 |
| phi4 | Bangla | 36.4% | 11 | 28.0% | 489 | +8.3 | -19.9 to +40.0 |
| gpt-oss-20b | Bangla | 21.4% | 14 | 68.1% | 486 | -46.7 | -67.6 to -21.0 |
| mean of the models with drift (3) | Bangla | | 132 | | 1868 | -16.7 | -29.8 to -1.8 |

#### Hand check of the labels

20 labelled replies per model and language (drifted labels oversampled, up to 7 English and 7 mixed), each read and judged.

| Model | Language | Checked | Wrong labels | Wrong label details |
| --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | 20 | 0 |  |
| gpt-oss-20b | Bangla | 20 | 0 |  |
| llama3.1-8b | Bangla | 20 | 0 |  |
| phi4 | Bangla | 20 | 0 |  |

### Analysis 3: token cost

#### Tokens per word, each model's own tokeniser (all shard texts of every problem)

| Model | Language | Tokens per word | Tokens for the same shard text, vs English | 95% range |
| --- | --- | --- | --- | --- |
| gemma4-12b | English | 1.36 | 1.00x | |
| gemma4-12b | Bangla | 1.87 | 1.25x | 1.21 to 1.29 |
| llama3.1-8b | English | 1.32 | 1.00x | |
| llama3.1-8b | Bangla | 7.08 | 4.88x | 4.74 to 5.02 |
| phi4 | English | 1.32 | 1.00x | |
| phi4 | Bangla | 7.09 | 4.89x | 4.75 to 5.03 |
| gpt-oss-20b | English | 1.31 | 1.00x | |
| gpt-oss-20b | Bangla | 2.38 | 1.66x | 1.61 to 1.70 |

Words are counted by spaces, so tokens per word is not comparable across languages on its own; the 'same shard text' ratio is.

#### Replies and context, English vs Bangla (SHARDED)

| Measure | Model | English | Bangla | Bangla / English | 95% range | Reading |
| --- | --- | --- | --- | --- | --- | --- |
| Visible tokens per reply | gemma4-12b | 361 | 376 | 1.04x | 0.99 to 1.09 | can't tell |
| Visible tokens per reply | llama3.1-8b | 411 | 850 | 2.07x | 1.78 to 2.43 | more in Bangla |
| Visible tokens per reply | phi4 | 337 | 1378 | 4.08x | 3.88 to 4.29 | more in Bangla |
| Visible tokens per reply | gpt-oss-20b | 287 | 366 | 1.28x | 1.17 to 1.40 | more in Bangla |
| Visible tokens per reply | all models (pooled) | 350 | 749 | 2.14x | 2.02 to 2.28 | more in Bangla |
| Thinking tokens per reply (gpt-oss) | gpt-oss-20b | 258 | 287 | 1.11x | 1.05 to 1.19 | more in Bangla |
| Context length at the last turn (tokens) | gemma4-12b | 1862 | 1977 | 1.06x | 1.00 to 1.13 | more in Bangla |
| Context length at the last turn (tokens) | llama3.1-8b | 2168 | 4745 | 2.19x | 1.90 to 2.54 | more in Bangla |
| Context length at the last turn (tokens) | phi4 | 1789 | 7560 | 4.23x | 4.00 to 4.48 | more in Bangla |
| Context length at the last turn (tokens) | gpt-oss-20b | 1498 | 2025 | 1.35x | 1.23 to 1.48 | more in Bangla |
| Context length at the last turn (tokens) | all models (pooled) | 1829 | 4062 | 2.22x | 2.10 to 2.35 | more in Bangla |

Visible tokens: the logged completion tokens for models without thinking text; for gpt-oss (and the few Gemma replies that held thinking text) the reply text counted with the model's tokeniser. Thinking tokens = completion tokens - visible tokens (includes a few format tokens). Context length = tokens of the system message, every user turn and every visible reply of the conversation (chat-template tokens not counted; earlier thinking is not sent back to the model).

#### Does a problem's token ratio go with its own Delta?

Spearman rank correlation across problems between the problem's (other language / English) shard-token ratio and its Delta (points). Above 0 = problems that cost more tokens lose more.

| Model | Language | Problems | Spearman rho | 95% range | Reading |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | 100 | -0.15 | -0.32 to +0.03 | no clear link |
| llama3.1-8b | Bangla | 100 | -0.13 | -0.32 to +0.08 | no clear link |
| phi4 | Bangla | 100 | +0.12 | -0.08 to +0.31 | no clear link |
| gpt-oss-20b | Bangla | 100 | +0.08 | -0.12 to +0.27 | no clear link |
| all models (pooled) | Bangla | 100 | -0.11 | -0.30 to +0.09 | no clear link |

#### Model level (described, not tested)

With only 4 models, a link between tokenisation and a model's Delta can only be described, not tested.

| Model | Language | Tokens per word | Same text vs English | Delta (points) |
| --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | 1.87 (English 1.36) | 1.25x | +1.2 |
| llama3.1-8b | Bangla | 7.08 (English 1.32) | 4.88x | -7.0 |
| phi4 | Bangla | 7.09 (English 1.32) | 4.89x | +15.2 |
| gpt-oss-20b | Bangla | 2.38 (English 1.31) | 1.66x | +5.2 |

### Analysis 4: one overall test (conditional logistic regression)

A test that compares each problem only with itself, so easy and hard problems don't blur the result. Data: CONCAT and SHARDED conversations in English and the other language, one row per conversation, right or wrong scored as in the main table. Terms: language, sharded, and language x sharded. The language x sharded term is the test. It is shown as an odds ratio (odds = right answers per wrong answer): below 1 means splitting cuts the odds of a right answer more in the other language than in English, the same direction as Delta above 0. Problems that are all right or all wrong in every row carry no information and drop out. 95% range: problems resampled 10,000 times (not the model's own error bars, since runs of the same problem are not independent). The estimate comes from statsmodels ConditionalLogit; the resampling refits the same model with a fast exact fit that the script checks against statsmodels on the real data. p (Holm) corrects for the per-model rows of one language.

#### English vs Bangla

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Bangla (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 100 | 45 | 0.19 (0.04 to 0.55) | 0.35 (0.17 to 0.64) | 1.80 | 0.66 to 8.26 (21 of 10000 resamples did not converge) | can't tell | 0.256 | 1.000 | 1.2 (-5.2 to 7.6) | can't tell | yes |
| llama3.1-8b | 100 | 0 | 0.23 (0.16 to 0.33) | 0.30 (0.20 to 0.46) | 1.32 | 0.79 to 2.21 | can't tell | 0.290 | 1.000 | -7.0 (-15.6 to 1.6) | can't tell | yes |
| phi4 | 100 | 2 | 0.06 (0.02 to 0.14) | 0.07 (0.04 to 0.12) | 1.15 | 0.53 to 3.30 | can't tell | 0.714 | 1.000 | 15.2 (6.0 to 24.4) | Bangla loses more | no: both shown, see note |
| gpt-oss-20b | 100 | 28 | 0.10 (0.05 to 0.18) | 0.12 (0.05 to 0.23) | 1.18 | 0.51 to 2.62 | can't tell | 0.703 | 1.000 | 5.2 (-2.2 to 12.4) | can't tell | yes |
| all models (pooled) | 400 | 75 | 0.13 (0.08 to 0.21) | 0.18 (0.13 to 0.24) | 1.35 | 0.93 to 2.00 | can't tell | 0.110 | (pooled, not adjusted) | 3.6 (-0.5 to 7.7) | can't tell | yes |

Groups = problems (pooled: problem x model). 'Splitting' columns: how much splitting changes the odds of a right answer in each language (below 1 = fewer right answers when split). Language x sharded = the second divided by the first. Agree? compares this test's reading with Delta's reading in the main report; where they differ, the two measure the loss on different scales (odds vs points) and both are reported.


---

## Analyses 1-4: Actions/Function Calls (04d items 9-12)

Made by scripts/analysis_04d.py from the main logs (gemma4-12b, llama3.1-8b, phi4, gpt-oss-20b). Counting and scoring are the main table's: the script checked that its P matches actions_report.md in all 36 model x language x setting cells, and that its Delta matches too.
95% range: we reshuffled the problem list 10,000 times (problems resampled with replacement, seed 42, each problem's runs in every language kept together). These analyses show patterns that go together, not proof of cause. Unless stated, only SHARDED conversations are used. 'all models (pooled)' adds up the conversations of all models on the problems every model has.

### Analysis 1: how the model gets lost (SHARDED)

One row per measure and model. Shares are of conversations, except sticking (of wrong attempts that have a next attempt) and the two 'Final answer right' rows (of conversations with that kind of first attempt). Reply growth = total last-reply tokens / total first-reply tokens. Difference in points for shares. Count = conversations (English / other language) behind the row; for sticking, wrong attempts. These ranges are not corrected for the number of measures, so read single rows with care.

#### English vs Bangla

| Measure | Model | English | Bangla | Bangla - English | 95% range | Reading | Count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| How early: share of shards revealed at the first answer attempt | gemma4-12b | 49.0% | 44.6% | -4.4 | -7.0 to -1.9 | lower in Bangla | 513 / 509 |
| How early: share of shards revealed at the first answer attempt | llama3.1-8b | 20.1% | 18.1% | -2.0 | -3.0 to -1.1 | lower in Bangla | 522 / 525 |
| How early: share of shards revealed at the first answer attempt | phi4 | 45.5% | 37.6% | -8.0 | -10.2 to -5.8 | lower in Bangla | 523 / 524 |
| How early: share of shards revealed at the first answer attempt | gpt-oss-20b | 75.4% | 64.2% | -11.2 | -13.7 to -8.9 | lower in Bangla | 450 / 506 |
| How early: share of shards revealed at the first answer attempt | all models (pooled) | 46.5% | 40.9% | -5.6 | -6.8 to -4.5 | lower in Bangla | 2008 / 2064 |
| Early answer: first attempt before every shard was revealed | gemma4-12b | 96.1% | 99.2% | +3.1 | +0.0 to +6.9 | higher in Bangla | 513 / 509 |
| Early answer: first attempt before every shard was revealed | llama3.1-8b | 99.8% | 100.0% | +0.2 | +0.0 to +0.6 | can't tell | 522 / 525 |
| Early answer: first attempt before every shard was revealed | phi4 | 97.7% | 99.2% | +1.5 | +0.2 to +3.4 | higher in Bangla | 523 / 524 |
| Early answer: first attempt before every shard was revealed | gpt-oss-20b | 76.2% | 88.5% | +12.3 | +7.9 to +17.0 | higher in Bangla | 450 / 506 |
| Early answer: first attempt before every shard was revealed | all models (pooled) | 93.0% | 96.8% | +3.8 | +2.2 to +5.6 | higher in Bangla | 2008 / 2064 |
| Never attempted an answer | gemma4-12b | 2.3% | 3.0% | +0.8 | -0.6 to +2.5 | can't tell | 525 / 525 |
| Never attempted an answer | llama3.1-8b | 0.6% | 0.0% | -0.6 | -1.7 to +0.0 | can't tell | 525 / 525 |
| Never attempted an answer | phi4 | 0.4% | 0.2% | -0.2 | -0.8 to +0.4 | can't tell | 525 / 525 |
| Never attempted an answer | gpt-oss-20b | 14.3% | 3.6% | -10.7 | -15.0 to -6.5 | lower in Bangla | 525 / 525 |
| Never attempted an answer | all models (pooled) | 4.4% | 1.7% | -2.7 | -3.9 to -1.5 | lower in Bangla | 2100 / 2100 |
| Tries: answer attempts per conversation | gemma4-12b | 3.12 | 3.54 | +0.42 | +0.24 to +0.61 | higher in Bangla | 525 / 525 |
| Tries: answer attempts per conversation | llama3.1-8b | 5.20 | 5.64 | +0.44 | +0.31 to +0.59 | higher in Bangla | 525 / 525 |
| Tries: answer attempts per conversation | phi4 | 3.49 | 4.02 | +0.54 | +0.35 to +0.73 | higher in Bangla | 525 / 525 |
| Tries: answer attempts per conversation | gpt-oss-20b | 1.42 | 2.27 | +0.86 | +0.72 to +1.00 | higher in Bangla | 525 / 525 |
| Tries: answer attempts per conversation | all models (pooled) | 3.31 | 3.87 | +0.56 | +0.48 to +0.65 | higher in Bangla | 2100 / 2100 |
| First attempt right | gemma4-12b | 10.5% | 2.4% | -8.2 | -13.1 to -3.8 | lower in Bangla | 513 / 509 |
| First attempt right | llama3.1-8b | 0.0% | 0.8% | +0.8 | +0.0 to +2.1 | can't tell | 522 / 525 |
| First attempt right | phi4 | 9.6% | 1.5% | -8.0 | -12.0 to -4.4 | lower in Bangla | 523 / 524 |
| First attempt right | gpt-oss-20b | 44.2% | 22.5% | -21.7 | -27.4 to -15.9 | lower in Bangla | 450 / 506 |
| First attempt right | all models (pooled) | 15.1% | 6.7% | -8.4 | -10.5 to -6.3 | lower in Bangla | 2008 / 2064 |
| Sticking: a wrong attempt repeated on the next attempt | gemma4-12b | 7.8% | 7.2% | -0.6 | -3.7 to +2.3 | can't tell | 1124 / 1348 |
| Sticking: a wrong attempt repeated on the next attempt | llama3.1-8b | 9.7% | 11.1% | +1.4 | -0.5 to +3.1 | can't tell | 2207 / 2398 |
| Sticking: a wrong attempt repeated on the next attempt | phi4 | 11.5% | 14.7% | +3.2 | +0.3 to +6.2 | higher in Bangla | 1299 / 1563 |
| Sticking: a wrong attempt repeated on the next attempt | gpt-oss-20b | 5.8% | 8.6% | +2.8 | -0.8 to +6.1 | can't tell | 294 / 688 |
| Sticking: a wrong attempt repeated on the next attempt | all models (pooled) | 9.5% | 10.8% | +1.3 | -0.3 to +2.9 | can't tell | 4924 / 5997 |
| Final answer right, when it answered early | gemma4-12b | 37.9% | 37.0% | -0.9 | -9.2 to +7.3 | can't tell | 493 / 505 |
| Final answer right, when it answered early | llama3.1-8b | 59.7% | 29.5% | -30.2 | -36.6 to -23.8 | lower in Bangla | 521 / 525 |
| Final answer right, when it answered early | phi4 | 60.7% | 36.2% | -24.5 | -31.0 to -17.8 | lower in Bangla | 511 / 520 |
| Final answer right, when it answered early | gpt-oss-20b | 77.8% | 68.8% | -9.1 | -15.5 to -2.8 | lower in Bangla | 343 / 448 |
| Final answer right, when it answered early | all models (pooled) | 57.5% | 41.9% | -15.6 | -19.4 to -11.9 | lower in Bangla | 1868 / 1998 |
| Final answer right, when it waited for every shard | gemma4-12b | 80.0% | 75.0% | -5.0 | -100.0 to +48.0 | can't tell | 20 / 4 |
| Final answer right, when it waited for every shard | phi4 | 58.3% | 50.0% | -8.3 | -27.8 to +27.8 | can't tell | 12 / 4 |
| Final answer right, when it waited for every shard | gpt-oss-20b | 84.1% | 82.8% | -1.4 | -17.4 to +13.5 | can't tell | 107 / 58 |
| Final answer right, when it waited for every shard | all models (pooled) | 80.7% | 80.3% | -0.4 | -15.1 to +11.4 | can't tell | 140 / 66 |
| Where failures come from: failures with an early answer | gemma4-12b | 95.0% | 94.9% | -0.1 | -3.2 to +3.6 | can't tell | 322 / 335 |
| Where failures come from: failures with an early answer | llama3.1-8b | 98.1% | 100.0% | +1.9 | +0.0 to +5.4 | can't tell | 214 / 370 |
| Where failures come from: failures with an early answer | phi4 | 96.6% | 99.1% | +2.5 | +0.2 to +5.1 | higher in Bangla | 208 / 335 |
| Where failures come from: failures with an early answer | gpt-oss-20b | 45.2% | 82.8% | +37.6 | +27.0 to +47.8 | higher in Bangla | 168 / 169 |
| Where failures come from: failures with an early answer | all models (pooled) | 87.0% | 95.9% | +9.0 | +6.3 to +11.7 | higher in Bangla | 912 / 1209 |
| Visible tokens per reply | gemma4-12b | 33 | 44 | +10 | -4 to +32 | can't tell | 525 / 525 |
| Visible tokens per reply | llama3.1-8b | 35 | 34 | -1 | -3 to +2 | can't tell | 525 / 525 |
| Visible tokens per reply | phi4 | 61 | 245 | +184 | +154 to +215 | higher in Bangla | 525 / 525 |
| Visible tokens per reply | gpt-oss-20b | 22 | 22 | +0 | -1 to +2 | can't tell | 523 / 523 |
| Visible tokens per reply | all models (pooled) | 38 | 87 | +49 | +40 to +58 | higher in Bangla | 2098 / 2098 |
| Replies cut off at the token limit (finish_reason = length) | gemma4-12b | 0.0% | 0.3% | +0.2 | -0.0 to +0.5 | can't tell | 525 / 525 |
| Replies cut off at the token limit (finish_reason = length) | llama3.1-8b | 0.0% | 0.0% | +0.0 | +0.0 to +0.0 | can't tell | 525 / 525 |
| Replies cut off at the token limit (finish_reason = length) | phi4 | 0.0% | 0.0% | +0.0 | +0.0 to +0.0 | can't tell | 525 / 525 |
| Replies cut off at the token limit (finish_reason = length) | gpt-oss-20b | 0.0% | 0.0% | +0.0 | +0.0 to +0.0 | can't tell | 524 / 523 |
| Replies cut off at the token limit (finish_reason = length) | all models (pooled) | 0.0% | 0.1% | +0.1 | -0.0 to +0.1 | can't tell | 2099 / 2098 |
| Reply growth: last reply / first reply (visible tokens) | gemma4-12b | 1.80 | 3.18 | +1.39 | +0.04 to +3.36 | higher in Bangla | 525 / 525 |
| Reply growth: last reply / first reply (visible tokens) | llama3.1-8b | 2.07 | 2.00 | -0.07 | -0.38 to +0.32 | can't tell | 525 / 522 |
| Reply growth: last reply / first reply (visible tokens) | phi4 | 1.29 | 1.02 | -0.26 | -0.44 to -0.07 | lower in Bangla | 525 / 525 |
| Reply growth: last reply / first reply (visible tokens) | gpt-oss-20b | 1.82 | 2.91 | +1.09 | +0.66 to +1.46 | higher in Bangla | 523 / 523 |
| Reply growth: last reply / first reply (visible tokens) | all models (pooled) | 1.62 | 1.35 | -0.27 | -0.46 to -0.06 | lower in Bangla | 2098 / 2095 |

#### English vs Banglish

| Measure | Model | English | Banglish | Banglish - English | 95% range | Reading | Count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| How early: share of shards revealed at the first answer attempt | gemma4-12b | 49.0% | 42.4% | -6.5 | -9.2 to -4.0 | lower in Banglish | 513 / 503 |
| How early: share of shards revealed at the first answer attempt | llama3.1-8b | 20.1% | 19.1% | -1.0 | -2.2 to +0.1 | can't tell | 522 / 524 |
| How early: share of shards revealed at the first answer attempt | phi4 | 45.5% | 27.8% | -17.7 | -21.1 to -14.5 | lower in Banglish | 523 / 521 |
| How early: share of shards revealed at the first answer attempt | gpt-oss-20b | 75.4% | 49.0% | -26.4 | -29.2 to -23.7 | lower in Banglish | 450 / 512 |
| How early: share of shards revealed at the first answer attempt | all models (pooled) | 46.5% | 34.4% | -12.1 | -13.6 to -10.6 | lower in Banglish | 2008 / 2060 |
| Early answer: first attempt before every shard was revealed | gemma4-12b | 96.1% | 98.8% | +2.7 | -0.3 to +6.5 | can't tell | 513 / 503 |
| Early answer: first attempt before every shard was revealed | llama3.1-8b | 99.8% | 100.0% | +0.2 | +0.0 to +0.6 | can't tell | 522 / 524 |
| Early answer: first attempt before every shard was revealed | phi4 | 97.7% | 99.8% | +2.1 | +0.2 to +4.6 | higher in Banglish | 523 / 521 |
| Early answer: first attempt before every shard was revealed | gpt-oss-20b | 76.2% | 96.9% | +20.7 | +15.4 to +26.2 | higher in Banglish | 450 / 512 |
| Early answer: first attempt before every shard was revealed | all models (pooled) | 93.0% | 98.9% | +5.9 | +4.0 to +8.1 | higher in Banglish | 2008 / 2060 |
| Never attempted an answer | gemma4-12b | 2.3% | 4.2% | +1.9 | -0.4 to +4.4 | can't tell | 525 / 525 |
| Never attempted an answer | llama3.1-8b | 0.6% | 0.2% | -0.4 | -1.7 to +0.6 | can't tell | 525 / 525 |
| Never attempted an answer | phi4 | 0.4% | 0.8% | +0.4 | -0.6 to +1.3 | can't tell | 525 / 525 |
| Never attempted an answer | gpt-oss-20b | 14.3% | 2.5% | -11.8 | -17.1 to -6.9 | lower in Banglish | 525 / 525 |
| Never attempted an answer | all models (pooled) | 4.4% | 1.9% | -2.5 | -3.8 to -1.2 | lower in Banglish | 2100 / 2100 |
| Tries: answer attempts per conversation | gemma4-12b | 3.12 | 3.59 | +0.48 | +0.27 to +0.68 | higher in Banglish | 525 / 525 |
| Tries: answer attempts per conversation | llama3.1-8b | 5.20 | 5.50 | +0.29 | +0.15 to +0.46 | higher in Banglish | 525 / 525 |
| Tries: answer attempts per conversation | phi4 | 3.49 | 4.35 | +0.87 | +0.63 to +1.10 | higher in Banglish | 525 / 525 |
| Tries: answer attempts per conversation | gpt-oss-20b | 1.42 | 3.21 | +1.79 | +1.61 to +1.98 | higher in Banglish | 525 / 525 |
| Tries: answer attempts per conversation | all models (pooled) | 3.31 | 4.16 | +0.86 | +0.75 to +0.97 | higher in Banglish | 2100 / 2100 |
| First attempt right | gemma4-12b | 10.5% | 5.0% | -5.6 | -9.9 to -1.8 | lower in Banglish | 513 / 503 |
| First attempt right | llama3.1-8b | 0.0% | 0.2% | +0.2 | +0.0 to +0.6 | can't tell | 522 / 524 |
| First attempt right | phi4 | 9.6% | 0.0% | -9.6 | -13.7 to -5.7 | lower in Banglish | 523 / 521 |
| First attempt right | gpt-oss-20b | 44.2% | 5.5% | -38.8 | -45.1 to -32.5 | lower in Banglish | 450 / 512 |
| First attempt right | all models (pooled) | 15.1% | 2.6% | -12.5 | -14.9 to -10.1 | lower in Banglish | 2008 / 2060 |
| Sticking: a wrong attempt repeated on the next attempt | gemma4-12b | 7.8% | 8.2% | +0.3 | -2.3 to +2.9 | can't tell | 1124 / 1384 |
| Sticking: a wrong attempt repeated on the next attempt | llama3.1-8b | 9.7% | 9.3% | -0.4 | -3.0 to +2.3 | can't tell | 2207 / 2357 |
| Sticking: a wrong attempt repeated on the next attempt | phi4 | 11.5% | 12.0% | +0.5 | -3.3 to +4.0 | can't tell | 1299 / 1763 |
| Sticking: a wrong attempt repeated on the next attempt | gpt-oss-20b | 5.8% | 10.0% | +4.2 | +0.7 to +7.2 | higher in Banglish | 294 / 1168 |
| Sticking: a wrong attempt repeated on the next attempt | all models (pooled) | 9.5% | 9.9% | +0.4 | -1.4 to +2.0 | can't tell | 4924 / 6672 |
| Final answer right, when it answered early | gemma4-12b | 37.9% | 34.8% | -3.1 | -12.3 to +6.0 | can't tell | 493 / 497 |
| Final answer right, when it answered early | llama3.1-8b | 59.7% | 6.7% | -53.0 | -60.0 to -45.7 | lower in Banglish | 521 / 524 |
| Final answer right, when it answered early | phi4 | 60.7% | 2.7% | -58.0 | -64.7 to -51.4 | lower in Banglish | 511 / 520 |
| Final answer right, when it answered early | gpt-oss-20b | 77.8% | 46.4% | -31.5 | -38.4 to -24.6 | lower in Banglish | 343 / 496 |
| Final answer right, when it answered early | all models (pooled) | 57.5% | 22.2% | -35.4 | -39.8 to -31.0 | lower in Banglish | 1868 / 2037 |
| Final answer right, when it waited for every shard | gemma4-12b | 80.0% | 83.3% | +3.3 | -71.4 to +53.3 | can't tell | 20 / 6 |
| Final answer right, when it waited for every shard | phi4 | 58.3% | 0.0% | -58.3 | -100.0 to -20.0 | lower in Banglish | 12 / 1 |
| Final answer right, when it waited for every shard | gpt-oss-20b | 84.1% | 50.0% | -34.1 | -67.0 to -1.3 | lower in Banglish | 107 / 16 |
| Final answer right, when it waited for every shard | all models (pooled) | 80.7% | 56.5% | -24.2 | -56.6 to +2.9 | can't tell | 140 / 23 |
| Where failures come from: failures with an early answer | gemma4-12b | 95.0% | 93.4% | -1.7 | -6.2 to +3.0 | can't tell | 322 / 347 |
| Where failures come from: failures with an early answer | llama3.1-8b | 98.1% | 99.8% | +1.7 | -0.4 to +5.2 | can't tell | 214 / 490 |
| Where failures come from: failures with an early answer | phi4 | 96.6% | 99.0% | +2.4 | -0.3 to +6.0 | can't tell | 208 / 511 |
| Where failures come from: failures with an early answer | gpt-oss-20b | 45.2% | 92.7% | +47.4 | +35.4 to +58.5 | higher in Banglish | 168 / 287 |
| Where failures come from: failures with an early answer | all models (pooled) | 87.0% | 96.9% | +10.0 | +7.1 to +13.0 | higher in Banglish | 912 / 1635 |
| Visible tokens per reply | gemma4-12b | 33 | 54 | +20 | +8 to +35 | higher in Banglish | 525 / 525 |
| Visible tokens per reply | llama3.1-8b | 35 | 77 | +42 | +25 to +62 | higher in Banglish | 525 / 525 |
| Visible tokens per reply | phi4 | 61 | 150 | +89 | +73 to +107 | higher in Banglish | 525 / 525 |
| Visible tokens per reply | gpt-oss-20b | 22 | 22 | +0 | -2 to +3 | can't tell | 523 / 524 |
| Visible tokens per reply | all models (pooled) | 38 | 76 | +39 | +31 to +46 | higher in Banglish | 2098 / 2099 |
| Replies cut off at the token limit (finish_reason = length) | gemma4-12b | 0.0% | 0.2% | +0.2 | -0.0 to +0.3 | can't tell | 525 / 525 |
| Replies cut off at the token limit (finish_reason = length) | llama3.1-8b | 0.0% | 0.0% | +0.0 | +0.0 to +0.1 | can't tell | 525 / 525 |
| Replies cut off at the token limit (finish_reason = length) | phi4 | 0.0% | 0.0% | +0.0 | +0.0 to +0.0 | can't tell | 525 / 525 |
| Replies cut off at the token limit (finish_reason = length) | gpt-oss-20b | 0.0% | 0.0% | +0.0 | +0.0 to +0.0 | can't tell | 524 / 524 |
| Replies cut off at the token limit (finish_reason = length) | all models (pooled) | 0.0% | 0.1% | +0.1 | +0.0 to +0.1 | higher in Banglish | 2099 / 2099 |
| Reply growth: last reply / first reply (visible tokens) | gemma4-12b | 1.80 | 0.33 | -1.47 | -1.69 to -1.15 | lower in Banglish | 525 / 525 |
| Reply growth: last reply / first reply (visible tokens) | llama3.1-8b | 2.07 | 1.94 | -0.13 | -0.76 to +0.69 | can't tell | 525 / 524 |
| Reply growth: last reply / first reply (visible tokens) | phi4 | 1.29 | 1.94 | +0.66 | +0.35 to +1.04 | higher in Banglish | 525 / 525 |
| Reply growth: last reply / first reply (visible tokens) | gpt-oss-20b | 1.82 | 3.47 | +1.65 | +0.78 to +2.58 | higher in Banglish | 523 / 524 |
| Reply growth: last reply / first reply (visible tokens) | all models (pooled) | 1.62 | 1.30 | -0.33 | -0.65 to +0.11 | can't tell | 2098 / 2098 |

Plots: results/plots/actions_analysis1.png (when the first answer comes; visible reply tokens per reply number).

### Analysis 2: language drift (visible replies, thinking text excluded)

Bangla conversations: letters only (no digits or punctuation), Bangla script U+0980-U+09FF, Latin A-Z and a-z; Bangla if 80% or more of the letters are Bangla, English if 20% or less, mixed otherwise; fewer than 5 letters = no text, left out. Code blocks, inline code and LaTeX commands are not counted (Latin by design); neither are function calls such as name(args). Actions: only replies that are not answer attempts are labelled (the model talking to the user: questions, clarifications, refusals). Answer attempts are function calls whose names, keys and many values (names such as Taylor Swift) are English by design in every language, so a letter or word count cannot show drift in them.

Banglish conversations use the same letters as English, so a letter count cannot tell them apart. Words decide instead: a word is Banglish if it appears in the Banglish problem texts but not in the English ones, English if it appears in the English problem texts or in the replies of the English conversations; other words are not counted. Banglish if 40% or more of the known words are Banglish (Banglish keeps many English loanwords), English if 20% or less, mixed otherwise; fewer than 5 known words = no text. A reply written mostly in Bangla script is labelled 'Bangla script' (not drift); one with 20-80% Bangla letters is mixed.

Check of the word rule on held-out problem texts (word lists built from half of the problems, tested on the other half): 233 of 242 Banglish texts labelled Banglish, 337 of 337 English texts labelled English (133 short texts had too few known words).

| Model | Language | Setting | Replies with text | No text (left out) | Main language | Mixed | English | Conversations with a drifted reply |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | SHARDED | 1103 | 1 | 63.5% | 34.4% | 2.2% | 37.5% |
| gemma4-12b | Banglish | SHARDED | 1010 | 51 | 81.7% | 5.2% | 13.1% | 17.7% |
| llama3.1-8b | Bangla | SHARDED | 11 | 0 | 54.5% | 18.2% | 27.3% | 0.8% |
| llama3.1-8b | Banglish | SHARDED | 85 | 23 | 25.9% (+1.2% Bangla script) | 17.6% | 55.3% | 8.6% |
| phi4 | Bangla | SHARDED | 807 | 10 | 80.9% | 6.4% | 12.6% | 17.5% |
| phi4 | Banglish | SHARDED | 716 | 1 | 23.7% (+0.1% Bangla script) | 12.4% | 63.7% | 49.1% |
| gpt-oss-20b | Bangla | SHARDED | 874 | 710 | 11.0% | 0.9% | 88.1% | 74.3% |
| gpt-oss-20b | Banglish | SHARDED | 538 | 678 | 0.7% (+2.4% Bangla script) | 1.1% | 95.7% | 52.2% |

Drifted reply = labelled English or mixed. Below: SHARDED accuracy with and without a drifted reply. This links the two; it does not show that drift causes failure (a model that is already lost may also switch language).

| Model | Language | P with drift | Conversations | P without drift | Conversations | Difference (with - without) | 95% range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | 20.8% | 197 | 45.4% | 328 | -24.6 | -38.0 to -10.9 |
| llama3.1-8b | Bangla | 50.0% | 4 | 29.4% | 521 | +20.6 | -30.7 to +75.2 |
| phi4 | Bangla | 30.4% | 92 | 37.4% | 433 | -7.0 | -17.5 to +4.1 |
| gpt-oss-20b | Bangla | 66.9% | 390 | 70.4% | 135 | -3.4 | -14.7 to +7.9 |
| mean of the models with drift (4) | Bangla | | 683 | | 1417 | -3.6 | -18.0 to +13.7 |
| gemma4-12b | Banglish | 21.5% | 93 | 36.6% | 432 | -15.1 | -26.7 to -3.1 |
| llama3.1-8b | Banglish | 4.4% | 45 | 6.9% | 480 | -2.4 | -8.3 to +3.8 |
| phi4 | Banglish | 1.9% | 258 | 3.4% | 267 | -1.4 | -4.2 to +1.2 |
| gpt-oss-20b | Banglish | 43.4% | 274 | 47.4% | 251 | -4.0 | -14.1 to +6.0 |
| mean of the models with drift (4) | Banglish | | 670 | | 1430 | -5.7 | -10.7 to -0.9 |

#### Hand check of the labels

20 labelled replies per model and language (drifted labels oversampled, up to 7 English and 7 mixed), each read and judged.

| Model | Language | Checked | Wrong labels | Wrong label details |
| --- | --- | --- | --- | --- |
| gemma4-12b | Banglish | 20 | 1 | mixed -> Banglish |
| gemma4-12b | Bangla | 20 | 0 |  |
| gpt-oss-20b | Banglish | 20 | 2 | mixed -> English; mixed -> Banglish |
| gpt-oss-20b | Bangla | 20 | 0 |  |
| llama3.1-8b | Banglish | 20 | 2 | mixed -> Banglish; mixed -> Banglish |
| llama3.1-8b | Bangla | 11 | 0 |  |
| phi4 | Banglish | 20 | 0 |  |
| phi4 | Bangla | 20 | 0 |  |

### Analysis 3: token cost

#### Tokens per word, each model's own tokeniser (all shard texts of every problem)

| Model | Language | Tokens per word | Tokens for the same shard text, vs English | 95% range |
| --- | --- | --- | --- | --- |
| gemma4-12b | English | 1.45 | 1.00x | |
| gemma4-12b | Bangla | 2.04 | 1.13x | 1.10 to 1.16 |
| gemma4-12b | Banglish | 2.48 | 1.38x | 1.34 to 1.42 |
| llama3.1-8b | English | 1.35 | 1.00x | |
| llama3.1-8b | Bangla | 7.12 | 4.27x | 4.09 to 4.44 |
| llama3.1-8b | Banglish | 2.48 | 1.49x | 1.45 to 1.54 |
| phi4 | English | 1.35 | 1.00x | |
| phi4 | Bangla | 7.14 | 4.28x | 4.10 to 4.45 |
| phi4 | Banglish | 2.56 | 1.54x | 1.50 to 1.59 |
| gpt-oss-20b | English | 1.34 | 1.00x | |
| gpt-oss-20b | Bangla | 2.47 | 1.49x | 1.45 to 1.53 |
| gpt-oss-20b | Banglish | 2.33 | 1.41x | 1.37 to 1.45 |

Words are counted by spaces, so tokens per word is not comparable across languages on its own; the 'same shard text' ratio is.

#### Replies and context, English vs Bangla (SHARDED)

| Measure | Model | English | Bangla | Bangla / English | 95% range | Reading |
| --- | --- | --- | --- | --- | --- | --- |
| Visible tokens per reply | gemma4-12b | 33 | 44 | 1.31x | 0.88 to 1.98 | can't tell |
| Visible tokens per reply | llama3.1-8b | 35 | 34 | 0.98x | 0.91 to 1.06 | can't tell |
| Visible tokens per reply | phi4 | 61 | 245 | 4.01x | 3.60 to 4.43 | more in Bangla |
| Visible tokens per reply | gpt-oss-20b | 22 | 22 | 1.02x | 0.95 to 1.09 | can't tell |
| Visible tokens per reply | all models (pooled) | 38 | 87 | 2.29x | 2.08 to 2.53 | more in Bangla |
| Thinking tokens per reply (gpt-oss) | gpt-oss-20b | 225 | 265 | 1.18x | 1.13 to 1.23 | more in Bangla |
| Context length at the last turn (tokens) | gemma4-12b | 550 | 567 | 1.03x | 1.01 to 1.06 | more in Bangla |
| Context length at the last turn (tokens) | llama3.1-8b | 524 | 1318 | 2.51x | 2.44 to 2.59 | more in Bangla |
| Context length at the last turn (tokens) | phi4 | 661 | 2503 | 3.78x | 3.56 to 4.02 | more in Bangla |
| Context length at the last turn (tokens) | gpt-oss-20b | 452 | 545 | 1.20x | 1.18 to 1.23 | more in Bangla |
| Context length at the last turn (tokens) | all models (pooled) | 547 | 1234 | 2.26x | 2.18 to 2.33 | more in Bangla |

#### Replies and context, English vs Banglish (SHARDED)

| Measure | Model | English | Banglish | Banglish / English | 95% range | Reading |
| --- | --- | --- | --- | --- | --- | --- |
| Visible tokens per reply | gemma4-12b | 33 | 54 | 1.61x | 1.24 to 2.04 | more in Banglish |
| Visible tokens per reply | llama3.1-8b | 35 | 77 | 2.19x | 1.70 to 2.78 | more in Banglish |
| Visible tokens per reply | phi4 | 61 | 150 | 2.46x | 2.19 to 2.75 | more in Banglish |
| Visible tokens per reply | gpt-oss-20b | 22 | 22 | 1.02x | 0.93 to 1.12 | can't tell |
| Visible tokens per reply | all models (pooled) | 38 | 76 | 2.02x | 1.81 to 2.24 | more in Banglish |
| Thinking tokens per reply (gpt-oss) | gpt-oss-20b | 225 | 354 | 1.57x | 1.48 to 1.67 | more in Banglish |
| Context length at the last turn (tokens) | gemma4-12b | 550 | 772 | 1.40x | 1.28 to 1.55 | more in Banglish |
| Context length at the last turn (tokens) | llama3.1-8b | 524 | 899 | 1.71x | 1.53 to 1.93 | more in Banglish |
| Context length at the last turn (tokens) | phi4 | 661 | 1327 | 2.01x | 1.86 to 2.16 | more in Banglish |
| Context length at the last turn (tokens) | gpt-oss-20b | 452 | 563 | 1.25x | 1.22 to 1.28 | more in Banglish |
| Context length at the last turn (tokens) | all models (pooled) | 547 | 890 | 1.63x | 1.55 to 1.71 | more in Banglish |

Visible tokens: the logged completion tokens for models without thinking text; for gpt-oss (and the few Gemma replies that held thinking text) the reply text counted with the model's tokeniser. Thinking tokens = completion tokens - visible tokens (includes a few format tokens). Context length = tokens of the system message, every user turn and every visible reply of the conversation (chat-template tokens not counted; earlier thinking is not sent back to the model).

#### Does a problem's token ratio go with its own Delta?

Spearman rank correlation across problems between the problem's (other language / English) shard-token ratio and its Delta (points). Above 0 = problems that cost more tokens lose more.

| Model | Language | Problems | Spearman rho | 95% range | Reading |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | 105 | -0.16 | -0.35 to +0.04 | no clear link |
| llama3.1-8b | Bangla | 105 | -0.04 | -0.23 to +0.16 | no clear link |
| phi4 | Bangla | 105 | -0.00 | -0.19 to +0.19 | no clear link |
| gpt-oss-20b | Bangla | 105 | +0.01 | -0.17 to +0.20 | no clear link |
| all models (pooled) | Bangla | 105 | -0.09 | -0.28 to +0.10 | no clear link |
| gemma4-12b | Banglish | 105 | +0.08 | -0.11 to +0.26 | no clear link |
| llama3.1-8b | Banglish | 105 | -0.08 | -0.28 to +0.11 | no clear link |
| phi4 | Banglish | 105 | -0.01 | -0.22 to +0.19 | no clear link |
| gpt-oss-20b | Banglish | 105 | -0.02 | -0.20 to +0.17 | no clear link |
| all models (pooled) | Banglish | 105 | +0.02 | -0.17 to +0.21 | no clear link |

#### Model level (described, not tested)

With only 4 models, a link between tokenisation and a model's Delta can only be described, not tested.

| Model | Language | Tokens per word | Same text vs English | Delta (points) |
| --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | 2.04 (English 1.45) | 1.13x | +0.4 |
| gemma4-12b | Banglish | 2.48 (English 1.45) | 1.38x | -5.3 |
| llama3.1-8b | Bangla | 7.12 (English 1.35) | 4.27x | +13.7 |
| llama3.1-8b | Banglish | 2.48 (English 1.35) | 1.49x | -1.5 |
| phi4 | Bangla | 7.14 (English 1.35) | 4.28x | +11.4 |
| phi4 | Banglish | 2.56 (English 1.35) | 1.54x | +13.1 |
| gpt-oss-20b | Bangla | 2.47 (English 1.34) | 1.49x | +18.7 |
| gpt-oss-20b | Banglish | 2.33 (English 1.34) | 1.41x | +34.1 |

### Analysis 4: one overall test (conditional logistic regression)

A test that compares each problem only with itself, so easy and hard problems don't blur the result. Data: CONCAT and SHARDED conversations in English and the other language, one row per conversation, right or wrong scored as in the main table. Terms: language, sharded, and language x sharded. The language x sharded term is the test. It is shown as an odds ratio (odds = right answers per wrong answer): below 1 means splitting cuts the odds of a right answer more in the other language than in English, the same direction as Delta above 0. Problems that are all right or all wrong in every row carry no information and drop out. 95% range: problems resampled 10,000 times (not the model's own error bars, since runs of the same problem are not independent). The estimate comes from statsmodels ConditionalLogit; the resampling refits the same model with a fast exact fit that the script checks against statsmodels on the real data. p (Holm) corrects for the per-model rows of one language.

#### English vs Bangla

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Bangla (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 105 | 20 | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.01) | 2.01 | 0.33 to 32.09 (346 of 10000 resamples did not converge) | can't tell | 0.403 | 0.403 | 0.4 (-7.8 to 8.6) | can't tell | yes |
| llama3.1-8b | 105 | 3 | 0.20 (0.10 to 0.35) | 0.11 (0.07 to 0.19) | 0.57 | 0.31 to 1.11 | can't tell | 0.095 | 0.286 | 13.7 (4.0 to 23.8) | Bangla loses more | no: both shown, see note |
| phi4 | 105 | 0 | 0.23 (0.15 to 0.35) | 0.17 (0.11 to 0.25) | 0.76 | 0.50 to 1.15 | can't tell | 0.191 | 0.381 | 11.4 (4.4 to 18.5) | Bangla loses more | no: both shown, see note |
| gpt-oss-20b | 105 | 4 | 1.05 (0.72 to 1.53) | 0.32 (0.21 to 0.49) | 0.31 | 0.20 to 0.47 | splitting hurts more in Bangla | 0.000 | 0.000 | 18.7 (11.2 to 26.1) | Bangla loses more | yes |
| all models (pooled) | 420 | 27 | 0.21 (0.15 to 0.28) | 0.13 (0.09 to 0.17) | 0.61 | 0.47 to 0.79 | splitting hurts more in Bangla | 0.000 | (pooled, not adjusted) | 11.0 (7.0 to 15.0) | Bangla loses more | yes |

#### English vs Banglish

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Banglish (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 105 | 15 | 0.00 (0.00 to 0.01) | 0.02 (0.01 to 0.05) | 8.65 | 2.42 to 113.52 (193 of 10000 resamples did not converge) | splitting hurts less in Banglish | 0.001 | 0.002 | -5.3 (-14.7 to 3.8) | can't tell | no: both shown, see note |
| llama3.1-8b | 105 | 2 | 0.20 (0.11 to 0.35) | 0.12 (0.06 to 0.21) | 0.61 | 0.28 to 1.34 | can't tell | 0.219 | 0.219 | -1.5 (-11.2 to 8.2) | can't tell | yes |
| phi4 | 105 | 0 | 0.20 (0.12 to 0.32) | 0.03 (0.01 to 0.04) | 0.13 | 0.06 to 0.26 | splitting hurts more in Banglish | 0.000 | 0.000 | 13.1 (3.4 to 22.7) | Banglish loses more | yes |
| gpt-oss-20b | 105 | 2 | 1.05 (0.71 to 1.55) | 0.18 (0.11 to 0.27) | 0.17 | 0.10 to 0.28 | splitting hurts more in Banglish | 0.000 | 0.000 | 34.1 (25.0 to 42.9) | Banglish loses more | yes |
| all models (pooled) | 420 | 19 | 0.20 (0.15 to 0.27) | 0.12 (0.09 to 0.16) | 0.61 | 0.44 to 0.82 | splitting hurts more in Banglish | 0.001 | (pooled, not adjusted) | 10.1 (5.1 to 15.2) | Banglish loses more | yes |

Groups = problems (pooled: problem x model). 'Splitting' columns: how much splitting changes the odds of a right answer in each language (below 1 = fewer right answers when split). Language x sharded = the second divided by the first. Agree? compares this test's reading with Delta's reading in the main report; where they differ, the two measure the loss on different scales (odds vs points) and both are reported.

---

## Simulator errors: 30 SHARDED conversations per domain and language (04d task 7)

What this is. For each domain and language we took 30 random SHARDED conversations that count in the results (seed 42, spread over the 4 tested models: 8, 8, 7, 7). `scripts/sim_check_export.py` wrote them to `results/sim_check/<domain>_<lang>.md`. Each conversation was then read in full, turn by turn, and judged by hand (by Claude Opus reviewers, one per file; Bangla and Banglish read directly).

How this differs from Phase 3. In Phase 3 the simulated user reworded the shards, so it could give several shards at once, change their meaning or do the maths. Now the code pastes each shard word for word. The simulator only does three things: it picks which shard comes next, it labels each reply (a final answer or not), and it pulls the answer out of a reply. So the old errors "too much revealed" and "leaked the answer" cannot happen. The export checks this: every one of the user turns in all 150 conversations is exactly one shard, word for word, with no shard given twice.

### Error kinds

Simulator errors:
- **LABEL**: a reply was labelled wrongly (a real final answer not labelled as one, or a guess, example or placeholder labelled as a final answer).
- **EXTRACT**: the pulled-out answer is not the answer the model gave.
- **VERDICT**: the final right/wrong differs from what a careful person would say, because of the label or the pulled-out answer.
- **ORDER**: a clearly poor choice of next shard (the model asked for a fact and got an unrelated shard).
- **MULTI / LEAK / NOTVERBATIM**: several shards in one turn, the answer leaked, or a user turn that is not the shard. None found (cannot happen in this set-up).

Data problems (not the simulator, listed apart):
- **TRANSL**: a Bangla or Banglish shard changes the meaning of the English shard.
- **SHARD**: the shards themselves (in every language) do not match the problem.

### Error rate per domain and language

| Domain | Language | Checked | With a simulator error | Changed the outcome | LABEL | EXTRACT | VERDICT | ORDER | MULTI / LEAK / NOTVERBATIM | TRANSL | SHARD | Counted right |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| math | English | 30 | 3 (10%) | 1 | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 22 |
| math | Bangla | 30 | 4 (13%) | 0 | 1 | 0 | 0 | 3 | 0 | 0 | 1 | 13 |
| actions | English | 30 | 5 (17%) | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 3 | 17 |
| actions | Bangla | 30 | 2 (7%) | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 14 |
| actions | Banglish | 30 | 5 (17%) | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |

How to read it:
- Most simulator errors are harmless labels: a reply with a placeholder or example call (Actions) or a worked example (math) was labelled as a final answer, was marked wrong, and the conversation went on. They did not change any result.
- The 3 ORDER cases (math, Bangla) are minor: the model asked for numbers and got a background shard first; every shard was still given.
- One conversation (math, English, #18) is counted right on a reply that is still a guess: the model assumed "3 more weeks" before that shard was given, and happened to be right. This is a judgement call; under upstream's rule ("not hypothetical") it should not have counted as a final answer.
- Data problems: 3 English Actions problems whose last shard asks for something the problem does not (a "dashboard" or a "total"); these shards are shared by all languages. 1 Bangla Actions problem (#28) where "all measurements are in the metric system" is in no shard (harmless there). 1 math problem (penguins) where the shard "another one-third of the sunbathing penguins" reads as a third of those left, in English and Bangla alike; it likely caused that wrong answer. No translation changed a meaning.
- In 3 Banglish Actions conversations (#20, #22, #25) the model wrote all the right calls but not as one final list, so the checker's last-block rule counts them wrong. That is the checker's rule, not a simulator error.
- 30 conversations per cell is small: one error is about 3 points. Treat the rates as rough.

Second review (Opus, `results/sim_check/second_review.md`): re-read the 19 flagged and 15 unflagged conversations, agreed on 32 of 34 (94%). Revised: math Bangla 3 of 30 (10%; #20 is not an error), Actions English 6 of 30 (20%; #4 has a missed harmless placeholder label). Total still 19 of 150, and math English #18 is still the only one that changed a result. The checker's last-block rule, not the simulator, decided 4 conversations (Actions English #22 and 3 Banglish), not 3. Label counts are rough lower bounds.

The turn-by-turn notes for each of the 150 conversations are in `results/sim_check/judgement.md`. The exported conversations are `results/sim_check/<domain>_<lang>.md`, and the raw verdicts are in `results/sim_check/raw/`.

