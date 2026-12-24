<!-- Made by scripts/build_findings.py: findings/README.md, then the full reports. Edit those, not this file. -->

# Do LLMs get more lost in Bangla? Results and analysis

Everything we have found so far, in one place. Status: 23 December 2026. All planned runs up to this date are finished.

## What we tested

People often give a task bit by bit over several messages. Earlier work (Laban et al., "LLMs Get Lost in Multi-Turn Conversation") showed that models do worse then than when the whole task comes in one message. We ask: **is this drop bigger in Bangla and in Banglish (Bangla in English letters) than in English?**

- **Models:** Gemma 4 12B, Llama 3.1 8B, Phi-4 (14B), gpt-oss 20B. All run locally.
- **Tasks:** 100 math word problems, and 105 "Actions" problems (the model must write the right function calls).
- **Size:** 43,020 conversations. 5 runs per problem in the main settings, 2 in RECAP.
- **The user** is played by a program that sends the pieces word for word. A separate model (Qwen3.8-27B) picks the next piece, says whether a reply is an answer, and pulls the answer out.

| Setting | What the model gets |
| --- | --- |
| FULL | the original task in one message |
| CONCAT | all the pieces in one message |
| SHARDED | one piece per message |
| RECAP | the SHARDED chat, then one last message that repeats every piece |
| SNOWBALL | like SHARDED, but every message repeats the earlier pieces (30 math problems, English and Bangla) |

Words used: **loss** = CONCAT minus SHARDED, in points. **Delta** = the loss in Bangla or Banglish minus the loss in English; above 0 means splitting hurts more in that language. **Brackets** = 95% range; if it includes 0, we can't tell.

## Main results

Right answers in %, mean of the 4 models:

| Task | Language | FULL | CONCAT | SHARDED | RECAP | Loss | Delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Math | English | 94 | 90 | 70 | 78 | 20.8 | |
| Math | Bangla | 77 | 72 | 47 | 60 | 24.5 | +3.6 (-0.5 to 7.8) |
| Math | Banglish | 41 | 36 | 24 | 33 | 12.2 | -8.6 (-13.2 to -4.0) |
| Actions | English | 85 | 82 | 57 | 75 | 25.7 | |
| Actions | Bangla | 82 | 79 | 42 | 62 | 36.8 | **+11.0 (7.0 to 15.0)** |
| Actions | Banglish | 61 | 58 | 22 | 41 | 35.8 | **+10.1 (5.1 to 15.2)** |

Delta per model:

| Model | Math Bangla | Math Banglish | Actions Bangla | Actions Banglish |
| --- | --- | --- | --- | --- |
| Gemma 4 12B | +1.2 | +1.2 | +0.4 | -5.3 |
| Llama 3.1 8B | -7.0 | **-23.2** | **+13.7** | -1.5 |
| Phi-4 | **+15.2** | **-24.4** | **+11.4** | **+13.1** |
| gpt-oss 20B | +5.2 | **+12.2** | **+18.7** | **+34.1** |

Bold = the range leaves out 0.

## What we learned

**1. Splitting hurts in every language. In Actions it clearly hurts more in Bangla and Banglish.** In math, the plain average can't show an extra loss for Bangla.

**2. The minus sign for Banglish math does not mean Banglish is safer.** Llama and Phi-4 already fail with the whole task in one message (6% and 8% right), so they have almost nothing left to lose.

**3. On problems a model can already do, Bangla and Banglish lose more in both tasks.** We kept only the problems a model gets right in at least 4 of 5 FULL runs, in English and in the other language. We chose this check after seeing the main results, so treat it as a strong hint, not as the main test.

| Task | Delta Bangla | Delta Banglish |
| --- | --- | --- |
| Math | +6.9 (1.3 to 12.2) | +10.7 (3.7 to 17.7), Gemma and gpt-oss only |
| Actions | +12.8 (7.8 to 17.5) | +19.2 (11.1 to 26.8) |

**4. In Actions, models get lost in one main way: the final answer has fewer calls than asked.** This makes up 25.0 of the 25.7 points lost in English and 35.1 of 36.8 in Bangla. In 73% of these English chats, 66% of the Bangla ones and 47% of the Banglish ones, the model **had already written every missing call correctly earlier**, and then left it out.

**5. In Actions, much of the extra Bangla loss is forgetting to repeat, not failing to do it.** We score in two ways and report both. The main rule is the original paper's: every call must be in the final answer. The generous rule counts a call once it was written correctly anywhere in the chat.

| Rule | Delta Bangla | Delta Banglish |
| --- | --- | --- |
| Main (all calls in the final answer) | **+11.0 (7.0 to 15.0)** | **+10.1 (5.1 to 15.2)** |
| Generous (correct anywhere in the chat) | **+3.7 (0.5 to 6.9)** | +1.6 (-2.3 to 5.4) |

So about two thirds of the extra loss in Bangla goes away when a finished call does not have to be repeated. A small extra loss stays in Bangla; in Banglish we can't tell.

**6. In math, models lose track of earlier pieces, and some never answer.** In wrong chats, the last piece is almost always used, while numbers from earlier pieces are often missing. In Banglish, 34% of split chats have no answer at all (English 4%, Bangla 5%); for Phi-4 it is 78%.

**7. Repeating everything at the end helps, but does not fix it.** RECAP wins back 8 to 13 points in math and 18 to 20 in Actions. In Actions, the part that stays lost after the repeat is about 10 points bigger in Bangla (+9.5) and Banglish (+10.0) than in English. In math, Bangla shows no such extra (-0.5).

**8. Token cost alone does not explain it.** Llama and Phi-4 need 4 to 5 times as many tokens for Bangla as for the same English. But gpt-oss reads Bangla fairly cheaply and has the biggest Actions Delta.

**9. Llama and Phi-4 often do not understand Banglish.** Reading the chats shows Phi-4 taking a math question for a different topic and Llama writing broken text. Banglish replies also slide into other languages: 83% of Llama's and 76% of Phi-4's split math chats have a reply in English or in a mix.

## What a reviewer should know

- **The Actions result depends on how you score** (finding 5). The main rule stays the main result, so it can be compared with the original paper; the generous rule is reported next to it.
- **The strict format flips the Bangla sign.** Under the original paper's strict format, Delta in Actions is -5.9 for Bangla and +2.7 for Banglish (can't tell). Llama and Phi-4 often write correct Bangla calls in a different format, even when the task is not split. Our checker reads those calls.
- **gpt-oss drives the Banglish Actions result.** Without it, Delta is +2.1 in Banglish and +8.5 in Bangla. In English Actions, 25% of its final replies are empty, which makes its English score low.
- **The kinds of failure are read by rule from the logs.** They show how a chat failed. They do not prove why.
- **RECAP has 2 runs, not 5. SNOWBALL has only 30 math problems.** SNOWBALL helps in English (+10.8) but not clearly in Bangla (-1.2, range -5.5 to 3.2).
- **Simulator check:** 180 split conversations were read by hand. About 7% to 20% per group have a small simulator mistake; 2 of the 180 changed the outcome. The 30 Banglish math ones had one reviewer; reviewers were AI models (Claude).
- **Language labels:** in the hand check of 80 Banglish math replies (read by Claude, mostly from excerpts), 18 labels were wrong, mostly in how "mixed" was used. Treat Banglish drift numbers as rough. All 80 Bangla math labels were right.
- **Models are compressed (4-bit) versions**, so the scores may differ from the full models.

## What is in this folder

| File | What it holds |
| --- | --- |
| `1_main_results_math.md`, `2_main_results_actions.md` | every score, loss and Delta per model, plus RECAP, SNOWBALL and the checks |
| `3_failure_analysis_math.md`, `4_failure_analysis_actions.md` | how conversations fail, what makes up the loss, and the "problems it can already do" check |
| `5_more_analyses_math.md`, `6_more_analyses_actions.md` | early answers, sliding into another language, token cost, one overall test |
| `7_simulator_check.md`, `8_simulator_check_second_review.md` | the hand check of the simulator, conversation by conversation |
| `scores.csv` | one row per conversation: model, language, setting, right or wrong, the model's answer, the correct answer |
| `conversations/` | the 180 checked conversations in full, plus 20 Banglish math chats with no answer |
| `plots/` | the figures |

## How to check our work

1. Open `scores.csv` and recompute any score: filter by task, model, language and setting, then average `right`.
2. Read a few chats in `conversations/` and compare them with our notes in `7_simulator_check.md`.
3. The problems and translations are in `data/final/main.json` and `data/final/actions.json`. The full logs are in `results/logs/` on the main computer (1.1 GB, not in git).
4. Rebuild everything from the logs, from the project folder:

```
.venv/bin/python scripts/main_report.py
.venv/bin/python scripts/main_report.py --phase actions
.venv/bin/python scripts/failure_analysis.py
.venv/bin/python scripts/failure_analysis.py --domain actions
.venv/bin/python scripts/analysis_04d.py
.venv/bin/python scripts/analysis_04d.py --domain actions
.venv/bin/python scripts/build_findings.py
```

The numbered files are copies made by the last command, so change the source and not the copy. The ranges can differ by about 0.2 between reports because each one draws its own random samples.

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
| gemma4-12b | bl | FULL | 100 | 500 | 83.4 | 92.6 | 18.2 |
| gemma4-12b | bl | CONCAT | 100 | 500 | 73.8 | 90.2 | 36.0 |
| gemma4-12b | bl | SHARDED | 100 | 500 | 63.6 | 86.8 | 47.4 |
| llama3.1-8b | en | FULL | 100 | 500 | 83.8 | 97.4 | 32.0 |
| llama3.1-8b | en | CONCAT | 100 | 500 | 76.4 | 95.2 | 39.0 |
| llama3.1-8b | en | SHARDED | 100 | 500 | 50.8 | 75.6 | 50.4 |
| llama3.1-8b | bn | FULL | 100 | 500 | 45.0 | 71.6 | 54.8 |
| llama3.1-8b | bn | CONCAT | 100 | 500 | 36.2 | 63.0 | 49.0 |
| llama3.1-8b | bn | SHARDED | 100 | 500 | 17.6 | 41.2 | 39.4 |
| llama3.1-8b | bl | FULL | 100 | 500 | 6.0 | 14.6 | 14.2 |
| llama3.1-8b | bl | CONCAT | 100 | 500 | 4.2 | 10.6 | 10.2 |
| llama3.1-8b | bl | SHARDED | 100 | 500 | 1.8 | 5.4 | 5.4 |
| phi4 | en | FULL | 100 | 500 | 98.4 | 100.0 | 4.2 |
| phi4 | en | CONCAT | 100 | 500 | 94.4 | 97.2 | 6.4 |
| phi4 | en | SHARDED | 100 | 500 | 64.0 | 83.4 | 43.2 |
| phi4 | bn | FULL | 100 | 500 | 80.2 | 93.2 | 27.8 |
| phi4 | bn | CONCAT | 100 | 500 | 73.8 | 89.2 | 33.6 |
| phi4 | bn | SHARDED | 100 | 500 | 28.2 | 54.0 | 48.0 |
| phi4 | bl | FULL | 100 | 500 | 7.6 | 15.4 | 13.0 |
| phi4 | bl | CONCAT | 100 | 500 | 6.4 | 14.8 | 14.4 |
| phi4 | bl | SHARDED | 100 | 500 | 0.4 | 1.2 | 1.2 |
| gpt-oss-20b | en | FULL | 100 | 500 | 96.4 | 99.6 | 6.6 |
| gpt-oss-20b | en | CONCAT | 100 | 500 | 95.0 | 99.6 | 12.0 |
| gpt-oss-20b | en | SHARDED | 100 | 500 | 76.8 | 90.0 | 29.2 |
| gpt-oss-20b | bn | FULL | 100 | 500 | 96.6 | 99.6 | 7.8 |
| gpt-oss-20b | bn | CONCAT | 100 | 500 | 90.2 | 95.2 | 12.2 |
| gpt-oss-20b | bn | SHARDED | 100 | 500 | 66.8 | 85.6 | 40.2 |
| gpt-oss-20b | bl | FULL | 100 | 500 | 65.8 | 82.8 | 34.4 |
| gpt-oss-20b | bl | CONCAT | 100 | 500 | 58.8 | 75.6 | 36.0 |
| gpt-oss-20b | bl | SHARDED | 100 | 500 | 28.4 | 44.2 | 30.8 |

| Model | Counted conversations | Of which context full (counted wrong) | Of which never finished (counted wrong) | Left out: other errors | Left out: flagged twice |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | 4500 | 1 | 0 | 0 | 0 |
| llama3.1-8b | 4500 | 9 | 0 | 0 | 0 |
| phi4 | 4500 | 13 | 0 | 0 | 0 |
| gpt-oss-20b | 4500 | 0 | 0 | 0 | 0 |

### 2-3. Losses (CONCAT - SHARDED, points) and Delta = L_LANG - L_EN, with 95% ranges

| Model | Language | Problems (complete) | L_EN | L_LANG | Delta | 95% range | Half-width | Reading | p (raw) | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | bn | 100 | 9.0 | 10.2 | 1.2 | -5.2 to 7.6 | 6.4 | can't tell | 0.742 | 1.000 |
| gemma4-12b | bl | 100 | 9.0 | 10.2 | 1.2 | -6.8 to 9.2 | 8.0 | can't tell | 0.764 | 1.000 |
| llama3.1-8b | bn | 100 | 25.6 | 18.6 | -7.0 | -15.6 to 1.6 | 8.6 | can't tell | 0.118 | 0.470 |
| llama3.1-8b | bl | 100 | 25.6 | 2.4 | -23.2 | -30.2 to -16.2 | 7.0 | Banglish loses less | 0.000 | 0.001 |
| phi4 | bn | 100 | 30.4 | 45.6 | 15.2 | 5.8 to 24.2 | 9.2 | Bangla loses more | 0.002 | 0.012 |
| phi4 | bl | 100 | 30.4 | 6.0 | -24.4 | -32.8 to -15.8 | 8.5 | Banglish loses less | 0.000 | 0.001 |
| gpt-oss-20b | bn | 100 | 18.2 | 23.4 | 5.2 | -2.2 to 12.4 | 7.3 | can't tell | 0.169 | 0.507 |
| gpt-oss-20b | bl | 100 | 18.2 | 30.4 | 12.2 | 3.4 to 21.2 | 8.9 | Banglish loses more | 0.008 | 0.041 |
| all models (mean) | bn | 100 | | | 3.6 | -0.5 to 7.8 | 4.2 | can't tell | 0.087 | (primary test, not adjusted) |
| all models (mean) | bl | 100 | | | -8.6 | -13.2 to -4.0 | 4.6 | Banglish loses less | 0.000 | (primary test, not adjusted) |

Reading: range entirely above 0 = that language loses more than English; entirely below 0 = loses less; includes 0 = we can't tell. p (Holm) = p-value corrected for running one test per model and language (8 tests here); below 0.05 = still significant after the correction.

### 5. Share of the score lost, (CONCAT - SHARDED) / CONCAT

| Model | Language | Share lost | 95% range |
| --- | --- | --- | --- |
| gemma4-12b | en | 9.4% | 3.6 to 15.2 |
| gemma4-12b | bn | 11.7% | 4.8 to 18.7 |
| gemma4-12b | bl | 13.8% | 4.7 to 22.6 |
| llama3.1-8b | en | 33.5% | 25.6 to 41.4 |
| llama3.1-8b | bn | 51.4% | 37.8 to 62.8 |
| llama3.1-8b | bl | 57.1% | 8.3 to 81.2 |
| phi4 | en | 32.2% | 24.4 to 39.9 |
| phi4 | bn | 61.8% | 54.2 to 69.0 |
| phi4 | bl | 93.8% | 81.5 to 100.0 |
| gpt-oss-20b | en | 19.2% | 13.4 to 25.4 |
| gpt-oss-20b | bn | 25.9% | 18.8 to 33.4 |
| gpt-oss-20b | bl | 51.7% | 40.8 to 62.2 |

### 6. Checker fallback (empty extractions read from the last reply)

| Model | Empty extractions | Fallback found an answer | Of those, right |
| --- | --- | --- | --- |
| gemma4-12b | 45 | 15 | 10 |
| llama3.1-8b | 260 | 9 | 1 |
| phi4 | 499 | 24 | 13 |
| gpt-oss-20b | 242 | 120 | 84 |

### 7. Replies without an answer, per language (all counted as wrong answers; not parsing errors, checked on gpt-oss 2026-12-08)

| Model | Language | Conversations | Empty final reply | No answer in the final reply |
| --- | --- | --- | --- | --- |
| gemma4-12b | en | 1500 | 0.0% | 0.3% |
| gemma4-12b | bn | 1499 | 0.0% | 0.4% |
| gemma4-12b | bl | 1500 | 0.0% | 1.3% |
| llama3.1-8b | en | 1499 | 0.0% | 1.7% |
| llama3.1-8b | bn | 1495 | 0.0% | 1.2% |
| llama3.1-8b | bl | 1497 | 0.0% | 13.8% |
| phi4 | en | 1500 | 0.0% | 2.4% |
| phi4 | bn | 1492 | 0.0% | 3.0% |
| phi4 | bl | 1495 | 0.0% | 26.4% |
| gpt-oss-20b | en | 1500 | 0.0% | 1.5% |
| gpt-oss-20b | bn | 1500 | 0.0% | 1.3% |
| gpt-oss-20b | bl | 1500 | 0.1% | 5.4% |

### 8. SNOWBALL: gain over SHARDED on the same 30 problems (points, 95% range)

| Model | Language | Problems | P SHARDED | P SNOWBALL | Gain | 95% range |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 30 | 92.0 | 96.0 | 4.0 | 0.0 to 8.7 |
| gemma4-12b | bn | 30 | 84.7 | 88.7 | 4.0 | 0.0 to 8.7 |
| gemma4-12b | bl | 0 | not enough data yet | | | |
| llama3.1-8b | en | 30 | 52.0 | 69.3 | 17.3 | 4.0 to 30.0 |
| llama3.1-8b | bn | 30 | 15.3 | 16.0 | 0.7 | -7.3 to 8.7 |
| llama3.1-8b | bl | 0 | not enough data yet | | | |
| phi4 | en | 30 | 64.7 | 79.3 | 14.7 | 6.0 to 23.3 |
| phi4 | bn | 30 | 33.3 | 42.7 | 9.3 | -1.3 to 20.7 |
| phi4 | bl | 0 | not enough data yet | | | |
| gpt-oss-20b | en | 30 | 87.3 | 94.7 | 7.3 | 2.0 to 12.7 |
| gpt-oss-20b | bn | 30 | 80.0 | 61.3 | -18.7 | -30.0 to -7.3 |
| gpt-oss-20b | bl | 0 | not enough data yet | | | |
| all models (mean) | en | 30 | | | 10.8 | 6.5 to 15.0 |
| all models (mean) | bn | 30 | | | -1.2 | -5.5 to 3.2 |

Gain = P(SNOWBALL) - P(SHARDED) on the same problems; SHARDED comes from the main runs. Range above 0 = repeating the earlier shards helps.

### 9. Cut-off replies per language (the reply hit the token limit, finish_reason "length")

| Model | Language | Conversations | With a cut-off reply | Replies | Cut-off replies |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 1500 | 0 (0.0%) | 3477 | 0 (0.00%) |
| gemma4-12b | bn | 1499 | 0 (0.0%) | 3528 | 0 (0.00%) |
| gemma4-12b | bl | 1500 | 1 (0.1%) | 3575 | 1 (0.03%) |
| llama3.1-8b | en | 1499 | 4 (0.3%) | 3582 | 4 (0.11%) |
| llama3.1-8b | bn | 1495 | 22 (1.5%) | 3614 | 28 (0.77%) |
| llama3.1-8b | bl | 1497 | 33 (2.2%) | 3697 | 33 (0.89%) |
| phi4 | en | 1500 | 0 (0.0%) | 3553 | 0 (0.00%) |
| phi4 | bn | 1492 | 6 (0.4%) | 3593 | 6 (0.17%) |
| phi4 | bl | 1495 | 6 (0.4%) | 3685 | 6 (0.16%) |
| gpt-oss-20b | en | 1500 | 0 (0.0%) | 3493 | 0 (0.00%) |
| gpt-oss-20b | bn | 1500 | 0 (0.0%) | 3597 | 0 (0.00%) |
| gpt-oss-20b | bl | 1500 | 1 (0.1%) | 3679 | 1 (0.03%) |

### 10. How often the two checkers disagree, on the same text the main table scores

| Model | Language | Setting | Conversations | Disagree | Upstream's checker right, ours wrong | Ours right, upstream's checker wrong |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | FULL | 500 | 5 (1.0%) | 0 | 5 |
| gemma4-12b | en | CONCAT | 500 | 4 (0.8%) | 0 | 4 |
| gemma4-12b | en | SHARDED | 500 | 8 (1.6%) | 0 | 8 |
| gemma4-12b | bn | FULL | 500 | 360 (72.0%) | 0 | 360 |
| gemma4-12b | bn | CONCAT | 500 | 373 (74.6%) | 0 | 373 |
| gemma4-12b | bn | SHARDED | 500 | 349 (69.8%) | 0 | 349 |
| gemma4-12b | bl | FULL | 500 | 62 (12.4%) | 0 | 62 |
| gemma4-12b | bl | CONCAT | 500 | 91 (18.2%) | 1 | 90 |
| gemma4-12b | bl | SHARDED | 500 | 161 (32.2%) | 2 | 159 |
| llama3.1-8b | en | FULL | 500 | 2 (0.4%) | 0 | 2 |
| llama3.1-8b | en | CONCAT | 500 | 1 (0.2%) | 0 | 1 |
| llama3.1-8b | en | SHARDED | 500 | 1 (0.2%) | 0 | 1 |
| llama3.1-8b | bn | FULL | 500 | 12 (2.4%) | 0 | 12 |
| llama3.1-8b | bn | CONCAT | 500 | 4 (0.8%) | 0 | 4 |
| llama3.1-8b | bn | SHARDED | 500 | 2 (0.4%) | 0 | 2 |
| llama3.1-8b | bl | FULL | 500 | 0 (0.0%) | 0 | 0 |
| llama3.1-8b | bl | CONCAT | 500 | 0 (0.0%) | 0 | 0 |
| llama3.1-8b | bl | SHARDED | 500 | 1 (0.2%) | 1 | 0 |
| phi4 | en | FULL | 500 | 13 (2.6%) | 0 | 13 |
| phi4 | en | CONCAT | 500 | 6 (1.2%) | 0 | 6 |
| phi4 | en | SHARDED | 500 | 14 (2.8%) | 6 | 8 |
| phi4 | bn | FULL | 500 | 32 (6.4%) | 0 | 32 |
| phi4 | bn | CONCAT | 500 | 12 (2.4%) | 0 | 12 |
| phi4 | bn | SHARDED | 500 | 18 (3.6%) | 6 | 12 |
| phi4 | bl | FULL | 500 | 1 (0.2%) | 0 | 1 |
| phi4 | bl | CONCAT | 500 | 1 (0.2%) | 0 | 1 |
| phi4 | bl | SHARDED | 500 | 7 (1.4%) | 6 | 1 |
| gpt-oss-20b | en | FULL | 500 | 9 (1.8%) | 0 | 9 |
| gpt-oss-20b | en | CONCAT | 500 | 10 (2.0%) | 1 | 9 |
| gpt-oss-20b | en | SHARDED | 500 | 6 (1.2%) | 0 | 6 |
| gpt-oss-20b | bn | FULL | 500 | 133 (26.6%) | 0 | 133 |
| gpt-oss-20b | bn | CONCAT | 500 | 150 (30.0%) | 0 | 150 |
| gpt-oss-20b | bn | SHARDED | 500 | 87 (17.4%) | 1 | 86 |
| gpt-oss-20b | bl | FULL | 500 | 99 (19.8%) | 1 | 98 |
| gpt-oss-20b | bl | CONCAT | 500 | 77 (15.4%) | 0 | 77 |
| gpt-oss-20b | bl | SHARDED | 500 | 25 (5.0%) | 1 | 24 |

Ours = the checker of the main table (section 1), including the fallback of section 6. Upstream's checker = upstream's math checker (GSM8K-style string match on the last number). Both read the same text: the simulator's extraction, or the last reply when it is empty. Conversations counted wrong without a checked answer (context full, never finished) count as agreeing.

### 11. FULL - CONCAT gap per language, a check on the shard translations (points, 95% range)

| Model | Language | Problems | FULL - CONCAT | 95% range | Minus English's gap | 95% range |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 100 | 3.2 | 0.2 to 6.8 | | |
| gemma4-12b | bn | 100 | 1.0 | -3.8 to 6.0 | -2.2 | -6.6 to 2.4 |
| gemma4-12b | bl | 100 | 9.6 | 1.8 to 17.2 | 6.4 | -1.8 to 14.6 |
| llama3.1-8b | en | 100 | 7.4 | 2.2 to 12.6 | | |
| llama3.1-8b | bn | 100 | 8.8 | 2.4 to 15.2 | 1.4 | -6.6 to 9.2 |
| llama3.1-8b | bl | 100 | 1.8 | -0.8 to 4.6 | -5.6 | -11.8 to 0.4 |
| phi4 | en | 100 | 4.0 | 0.2 to 8.4 | | |
| phi4 | bn | 100 | 6.4 | -1.0 to 13.8 | 2.4 | -4.8 to 9.2 |
| phi4 | bl | 100 | 1.2 | -2.2 to 4.8 | -2.8 | -8.4 to 2.4 |
| gpt-oss-20b | en | 100 | 1.4 | -1.6 to 4.6 | | |
| gpt-oss-20b | bn | 100 | 6.4 | 1.8 to 11.2 | 5.0 | 0.8 to 9.4 |
| gpt-oss-20b | bl | 100 | 7.0 | -1.2 to 15.4 | 5.6 | -2.6 to 14.0 |
| all models (mean) | bn | 100 | | | 1.6 | -1.6 to 4.8 |
| all models (mean) | bl | 100 | | | 0.9 | -2.9 to 4.7 |

FULL is the original problem text; CONCAT is our shards joined. A gap much bigger than English's (range entirely above 0 in the last column) would warn that the shard translation lost or changed something.

### 12. RECAP: gain over SHARDED (points, 95% range)

| Model | Language | Problems | P SHARDED | P RECAP | P CONCAT | Gain | 95% range | Share of the loss won back |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 100 | 86.5 | 93.0 | 96.0 | 6.5 | 2.0 to 11.5 | 68% |
| gemma4-12b | bn | 100 | 75.5 | 81.0 | 87.0 | 5.5 | 1.0 to 10.0 | 48% |
| gemma4-12b | bl | 100 | 61.5 | 76.5 | 73.8 | 15.0 | 8.5 to 21.5 | 122% |
| llama3.1-8b | en | 100 | 53.5 | 52.5 | 76.4 | -1.0 | -8.0 to 6.0 | -4% |
| llama3.1-8b | bn | 100 | 17.0 | 24.5 | 36.2 | 7.5 | 1.5 to 13.5 | 39% |
| llama3.1-8b | bl | 100 | 1.5 | 2.5 | 4.2 | 1.0 | -1.0 to 3.5 | 37% |
| phi4 | en | 100 | 63.0 | 76.0 | 94.4 | 13.0 | 7.5 to 18.5 | 41% |
| phi4 | bn | 100 | 29.0 | 51.5 | 73.8 | 22.5 | 15.5 to 29.5 | 50% |
| phi4 | bl | 100 | 0.5 | 3.5 | 6.4 | 3.0 | 1.0 to 5.5 | 51% |
| gpt-oss-20b | en | 100 | 77.5 | 91.5 | 95.0 | 14.0 | 7.5 to 21.0 | 80% |
| gpt-oss-20b | bn | 100 | 65.5 | 83.5 | 90.2 | 18.0 | 11.0 to 25.5 | 73% |
| gpt-oss-20b | bl | 100 | 27.0 | 48.5 | 58.8 | 21.5 | 14.5 to 29.0 | 68% |
| all models (mean) | en | 100 | | | | 8.1 | 4.4 to 12.0 | |
| all models (mean) | bn | 100 | | | | 13.4 | 10.1 to 16.6 | |
| all models (mean) | bl | 100 | | | | 10.1 | 7.5 to 12.8 | |
| gain bn minus gain en (mean) | bn | 100 | | | | 5.2 | 1.2 to 9.2 | |
| gain bl minus gain en (mean) | bl | 100 | | | | 2.0 | -2.1 to 6.1 | |

Gain = P(RECAP) - P(SHARDED) on the same problems and runs (each RECAP is its SHARDED conversation plus one turn that restates every shard; the recap reply alone is scored, as upstream does). P SHARDED here covers only the recapped runs, so it differs a little from section 1. Share of the loss won back = gain / (CONCAT - SHARDED); CONCAT uses all its runs. A SHARDED conversation that did not finish (context full, never finished) is counted wrong in RECAP too.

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

### 12. RECAP: gain over SHARDED (points, 95% range)

| Model | Language | Problems | P SHARDED | P RECAP | P CONCAT | Gain | 95% range | Share of the loss won back |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 105 | 39.5 | 87.1 | 93.7 | 47.6 | 37.6 to 57.2 | 88% |
| gemma4-12b | bn | 105 | 36.7 | 85.2 | 91.6 | 48.6 | 39.0 to 58.1 | 88% |
| gemma4-12b | bl | 105 | 33.3 | 79.0 | 83.6 | 45.7 | 37.1 to 54.3 | 91% |
| llama3.1-8b | en | 105 | 59.5 | 56.7 | 82.9 | -2.9 | -11.4 to 5.7 | -12% |
| llama3.1-8b | bn | 105 | 27.6 | 31.9 | 66.9 | 4.3 | -3.8 to 12.4 | 11% |
| llama3.1-8b | bl | 105 | 5.7 | 9.5 | 28.8 | 3.8 | 0.0 to 8.6 | 17% |
| phi4 | en | 105 | 61.0 | 74.3 | 85.5 | 13.3 | 7.1 to 20.0 | 54% |
| phi4 | bn | 105 | 34.8 | 46.2 | 72.8 | 11.4 | 5.2 to 18.1 | 30% |
| phi4 | bl | 105 | 4.3 | 5.2 | 41.0 | 1.0 | -1.4 to 3.8 | 3% |
| gpt-oss-20b | en | 105 | 68.6 | 81.9 | 67.0 | 13.3 | 5.7 to 21.0 | no loss |
| gpt-oss-20b | bn | 105 | 70.0 | 86.2 | 85.5 | 16.2 | 10.0 to 22.9 | 104% |
| gpt-oss-20b | bl | 105 | 47.1 | 69.0 | 78.5 | 21.9 | 13.3 to 30.5 | 70% |
| all models (mean) | en | 105 | | | | 17.9 | 12.6 to 23.0 | |
| all models (mean) | bn | 105 | | | | 20.1 | 15.2 to 25.2 | |
| all models (mean) | bl | 105 | | | | 18.1 | 13.8 to 22.4 | |
| gain bn minus gain en (mean) | bn | 105 | | | | 2.3 | -2.4 to 6.9 | |
| gain bl minus gain en (mean) | bl | 105 | | | | 0.2 | -4.5 to 5.0 | |

Gain = P(RECAP) - P(SHARDED) on the same problems and runs (each RECAP is its SHARDED conversation plus one turn that restates every shard; the recap reply alone is scored, as upstream does). P SHARDED here covers only the recapped runs, so it differs a little from section 1. Share of the loss won back = gain / (CONCAT - SHARDED); CONCAT uses all its runs. A SHARDED conversation that did not finish (context full, never finished) is counted wrong in RECAP too.

---

## Why conversations fail: math

Made by scripts/failure_analysis.py from the saved logs. Points are percentage points. Brackets: 95% range (problems resampled 10,000 times). The kinds are read by rule from the logs, so they describe how a conversation failed; they do not prove the cause.

### 1. How split (SHARDED) conversations end, % of conversations

| Model | Language | Right | no answer at all | kept an old answer (none after the last piece) | wrong final answer |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 87.0 | 1.0 | 3.2 | 8.8 |
| gemma4-12b | bn | 76.8 | 1.4 | 4.2 | 17.6 |
| gemma4-12b | bl | 63.6 | 3.6 | 7.0 | 25.8 |
| llama3.1-8b | en | 50.8 | 5.4 | 15.4 | 28.4 |
| llama3.1-8b | bn | 17.6 | 4.6 | 21.4 | 56.4 |
| llama3.1-8b | bl | 1.8 | 41.0 | 25.0 | 32.2 |
| phi4 | en | 64.0 | 7.0 | 9.8 | 19.2 |
| phi4 | bn | 28.2 | 10.6 | 20.8 | 40.4 |
| phi4 | bl | 0.4 | 78.0 | 10.6 | 11.0 |
| gpt-oss-20b | en | 76.8 | 3.6 | 6.6 | 13.0 |
| gpt-oss-20b | bn | 66.8 | 3.8 | 9.4 | 20.0 |
| gpt-oss-20b | bl | 28.4 | 13.6 | 23.0 | 35.0 |
| all models (mean) | en | 69.7 | 4.2 | 8.8 | 17.4 |
| all models (mean) | bn | 47.4 | 5.1 | 13.9 | 33.6 |
| all models (mean) | bl | 23.6 | 34.0 | 16.4 | 26.0 |

### 2. Which kinds of failure make up the loss and Delta (all models)

For each kind: how much more often it happens in SHARDED than in CONCAT. The rows add up exactly to the loss, and to Delta.

| Kind | Loss en | Loss bn | Loss bl | Delta bn | Delta bl |
| --- | --- | --- | --- | --- | --- |
| no answer at all | +4.0 (3.0 to 5.3) | +5.1 (3.9 to 6.4) | +33.1 (30.4 to 35.9) | +1.1 (-0.4 to 2.5) | +29.1 (26.2 to 31.9) |
| kept an old answer (none after the last piece) | +8.8 (6.6 to 11.2) | +13.9 (11.6 to 16.4) | +16.4 (13.9 to 19.2) | +5.2 (3.0 to 7.3) | +7.6 (5.3 to 10.1) |
| wrong final answer | +8.0 (4.0 to 12.0) | +5.4 (0.9 to 9.8) | -37.3 (-41.3 to -33.2) | -2.6 (-6.4 to 1.2) | -45.3 (-50.2 to -40.5) |
| **Total** | +20.8 (16.2 to 25.5) | +24.5 (20.5 to 28.5) | +12.2 (9.2 to 15.3) | +3.6 (-0.5 to 7.8) | -8.6 (-13.2 to -4.1) |

Delta per model and kind (points):

| Model | Language | no answer at all | kept an old answer (none after the last piece) | wrong final answer | Delta |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | bn | +0.4 | +1.0 | -0.2 | +1.2 |
| gemma4-12b | bl | +2.4 | +3.8 | -5.0 | +1.2 |
| llama3.1-8b | bn | -0.8 | +6.0 | -12.2 | -7.0 |
| llama3.1-8b | bl | +35.2 | +9.6 | -68.0 | -23.2 |
| phi4 | bn | +3.8 | +11.0 | +0.4 | +15.2 |
| phi4 | bl | +70.2 | +0.8 | -95.4 | -24.4 |
| gpt-oss-20b | bn | +0.8 | +2.8 | +1.6 | +5.2 |
| gpt-oss-20b | bl | +8.6 | +16.4 | -12.8 | +12.2 |

### 3. Delta on problems the model can already do

Only problems the model gets right in at least 4 of 5 runs in FULL, in English and in the other language. The choice uses FULL runs only, the loss uses CONCAT and SHARDED, so no run is used twice. This removes most of the "Bangla starts lower" effect.

| Model | Language | Problems | CONCAT en / other | SHARDED en / other | Loss en | Loss other | Delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | bn | 83 | 96.4 / 92.5 | 88.0 / 82.4 | 8.4 | 10.1 | +1.7 (-5.2 to 8.4) |
| llama3.1-8b | bn | 29 | 89.0 / 52.4 | 64.8 / 28.3 | 24.1 | 24.1 | +0.0 (-16.9 to 16.7) |
| phi4 | bn | 73 | 94.2 / 80.3 | 66.8 / 31.5 | 27.4 | 48.8 | +21.4 (11.0 to 31.4) |
| gpt-oss-20b | bn | 92 | 95.4 / 89.8 | 77.6 / 67.6 | 17.8 | 22.2 | +4.3 (-2.9 to 11.9) |
| mean of the 4 models above | bn | 277 | | | 19.4 | 26.3 | +6.9 (1.3 to 12.2) |
| gemma4-12b | bl | 77 | 96.4 / 77.7 | 88.8 / 66.5 | 7.5 | 11.2 | +3.6 (-4.9 to 11.8) |
| llama3.1-8b | bl | 1 | too few problems (under 20) | | | | |
| phi4 | bl | 3 | too few problems (under 20) | | | | |
| gpt-oss-20b | bl | 52 | 96.5 / 67.7 | 83.8 / 37.3 | 12.7 | 30.4 | +17.7 (5.7 to 29.8) |
| mean of the 2 models above | bl | 129 | | | 10.1 | 20.8 | +10.7 (3.7 to 17.7) |

Same result with other cut-offs (mean of the models with 20 or more problems; how many models in brackets):

| Language | At least 3 of 5 right in FULL | 4 of 5 | 5 of 5 |
| --- | --- | --- | --- |
| bn | +6.8 (2.0 to 11.4) [4] | +6.9 (1.3 to 12.2) [4] | +12.1 (7.8 to 16.4) [3] |
| bl | +11.7 (5.5 to 18.0) [2] | +10.7 (3.7 to 17.7) [2] | +10.5 (2.2 to 18.6) [2] |

### 4. Two parts of the loss, from RECAP

RECAP keeps the whole split chat and then restates every piece in one last message. So RECAP - SHARDED is the part won back by having all pieces together; CONCAT - RECAP is the part that stays because the earlier chat is still there. SHARDED here = the 2 recapped runs.

| Models | Language | Pieces scattered (RECAP - SHARDED) | Earlier chat (CONCAT - RECAP) | Extra vs English: scattered | Extra vs English: earlier chat |
| --- | --- | --- | --- | --- | --- |
| all (mean) | en | +8.1 (4.5 to 12.0) | +12.2 (8.0 to 16.4) | | |
| all (mean) | bn | +13.4 (10.2 to 16.6) | +11.7 (8.2 to 15.2) | +5.2 (1.4 to 9.1) | -0.5 (-4.9 to 3.9) |
| all (mean) | bl | +10.1 (7.6 to 12.8) | +3.1 (0.5 to 5.6) | +2.0 (-2.1 to 6.1) | -9.2 (-13.6 to -4.7) |
| gemma4-12b | en | +6.5 (2.0 to 11.5) | +3.0 (-1.6 to 7.6) | | |
| gemma4-12b | bn | +5.5 (1.0 to 10.0) | +6.0 (-0.7 to 12.9) | -1.0 (-6.5 to 4.5) | +3.0 (-3.5 to 9.5) |
| gemma4-12b | bl | +15.0 (9.0 to 21.5) | -2.7 (-10.1 to 4.7) | +8.5 (1.0 to 16.0) | -5.7 (-13.5 to 2.0) |
| llama3.1-8b | en | -1.0 (-8.0 to 6.0) | +23.9 (16.0 to 31.9) | | |
| llama3.1-8b | bn | +7.5 (1.5 to 13.5) | +11.7 (4.1 to 19.4) | +8.5 (-0.5 to 17.0) | -12.2 (-23.1 to -1.3) |
| llama3.1-8b | bl | +1.0 (-1.0 to 3.5) | +1.7 (-0.9 to 4.2) | +2.0 (-5.5 to 9.5) | -22.2 (-30.5 to -13.7) |
| phi4 | en | +13.0 (7.5 to 18.5) | +18.4 (10.9 to 26.2) | | |
| phi4 | bn | +22.5 (15.5 to 29.5) | +22.3 (14.9 to 29.8) | +9.5 (2.0 to 17.0) | +3.9 (-6.2 to 13.9) |
| phi4 | bl | +3.0 (1.0 to 5.5) | +2.9 (-0.4 to 6.2) | -10.0 (-16.0 to -4.0) | -15.5 (-24.3 to -6.9) |
| gpt-oss-20b | en | +14.0 (7.5 to 21.0) | +3.5 (-0.8 to 8.1) | | |
| gpt-oss-20b | bn | +18.0 (11.0 to 25.5) | +6.7 (1.5 to 12.1) | +4.0 (-4.5 to 12.5) | +3.2 (-3.3 to 9.7) |
| gpt-oss-20b | bl | +21.5 (14.5 to 29.0) | +10.3 (3.6 to 17.4) | +7.5 (-2.5 to 17.0) | +6.8 (-0.9 to 14.6) |

### 5. Facts missing from the final reply

For every piece that holds a number: is that number missing from the model's last reply? By when the piece was given. Only chats where the last reply gives an answer, 4 or more pieces. A right solution can also leave a number out (it may reuse an earlier result), so compare wrong with right chats, not with zero.

| Models | Language | Outcome | Last piece | Piece before it | Earlier pieces | Number of chats |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b + gpt-oss-20b | en | right | 0% | 3% | 7% | 687 |
| gemma4-12b + gpt-oss-20b | en | wrong | 0% | 15% | 29% | 104 |
| gemma4-12b + gpt-oss-20b | bn | right | 0% | 2% | 3% | 596 |
| gemma4-12b + gpt-oss-20b | bn | wrong | 1% | 7% | 20% | 176 |
| gemma4-12b + gpt-oss-20b | bl | right | 0% | 0% | 2% | 375 |
| gemma4-12b + gpt-oss-20b | bl | wrong | 1% | 11% | 18% | 273 |
| llama3.1-8b + phi4 | en | right | 0% | 16% | 25% | 465 |
| llama3.1-8b + phi4 | en | wrong | 1% | 23% | 31% | 227 |
| llama3.1-8b + phi4 | bn | right | 0% | 17% | 20% | 161 |
| llama3.1-8b + phi4 | bn | wrong | 2% | 29% | 38% | 438 |
| llama3.1-8b + phi4 | bl | wrong | 8% | 39% | 48% | 180 |

---

## Why conversations fail: Actions/Function Calls

Made by scripts/failure_analysis.py from the saved logs. Points are percentage points. Brackets: 95% range (problems resampled 10,000 times). The kinds are read by rule from the logs, so they describe how a conversation failed; they do not prove the cause.

### 1. How split (SHARDED) conversations end, % of conversations

| Model | Language | Right | no call at all | fewer calls than asked | more calls than asked | right number of calls, wrong content |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 38.7 | 2.3 | 51.8 | 1.0 | 6.3 |
| gemma4-12b | bn | 36.2 | 3.2 | 52.6 | 1.0 | 7.0 |
| gemma4-12b | bl | 33.9 | 3.2 | 53.9 | 0.2 | 8.8 |
| llama3.1-8b | en | 59.2 | 1.1 | 17.1 | 7.4 | 15.0 |
| llama3.1-8b | bn | 29.5 | 0.8 | 43.0 | 10.7 | 16.0 |
| llama3.1-8b | bl | 6.7 | 9.1 | 65.0 | 10.3 | 9.0 |
| phi4 | en | 60.4 | 8.2 | 26.1 | 0.6 | 4.8 |
| phi4 | bn | 36.2 | 20.2 | 33.5 | 1.3 | 8.8 |
| phi4 | bl | 2.7 | 19.6 | 73.7 | 1.1 | 2.9 |
| gpt-oss-20b | en | 68.0 | 16.4 | 8.8 | 0.4 | 6.5 |
| gpt-oss-20b | bn | 67.8 | 4.6 | 18.7 | 1.0 | 8.0 |
| gpt-oss-20b | bl | 45.3 | 5.5 | 41.0 | 1.1 | 7.0 |
| all models (mean) | en | 56.6 | 7.0 | 26.0 | 2.3 | 8.1 |
| all models (mean) | bn | 42.4 | 7.2 | 37.0 | 3.5 | 10.0 |
| all models (mean) | bl | 22.1 | 9.4 | 58.4 | 3.2 | 6.9 |

Detail (all models, SHARDED):

| Language | Fewer calls: every call that is there is right | Wrong content: a wrong call holds a value left in Bangla / Banglish |
| --- | --- | --- |
| en | 462 of 545 (85%) | - |
| bn | 627 of 776 (81%) | 7 of 209 (3%) |
| bl | 688 of 1226 (56%) | 7 of 145 (5%) |

"Fewer calls" looked at more closely (all models, SHARDED): had the model already written the missing calls, all right, earlier in the same chat? And did the simulator's extraction lose calls that the reply holds?

| Language | Fewer-calls chats | Every missing call was right earlier, then dropped | Some were | None was (never written right) | Last attempt's reply holds more calls than the extraction |
| --- | --- | --- | --- | --- | --- |
| en | 545 | 397 (73%) | 40 (7%) | 108 (20%) | 0 (0%) |
| bn | 776 | 515 (66%) | 70 (9%) | 191 (25%) | 0 (0%) |
| bl | 1226 | 575 (47%) | 167 (14%) | 484 (39%) | 0 (0%) |

What if a call counts as done once it was written right anywhere in the chat? (Upstream, and our main score, want every call in the final answer. But an assistant that really runs tools might not repeat a finished call, so this is the generous reading. It ignores wrong extra calls, so it is an upper limit.)

| Model | Language | CONCAT | SHARDED, main score | SHARDED, generous | Delta, main score | Delta, generous |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | en | 93.7 | 38.7 | 82.5 |  |  |
| gemma4-12b | bn | 91.6 | 36.2 | 79.6 | +0.4 (-7.8 to 8.6) | +0.8 (-4.0 to 5.7) |
| gemma4-12b | bl | 83.6 | 33.9 | 74.5 | -5.3 (-14.1 to 3.6) | -2.1 (-8.4 to 4.2) |
| llama3.1-8b | en | 82.9 | 59.2 | 76.6 |  |  |
| llama3.1-8b | bn | 66.9 | 29.5 | 65.3 | +13.7 (3.8 to 23.4) | -4.8 (-14.1 to 4.4) |
| llama3.1-8b | bl | 28.8 | 6.7 | 34.3 | -1.5 (-11.2 to 8.0) | -11.8 (-20.4 to -3.4) |
| phi4 | en | 85.5 | 60.4 | 79.8 |  |  |
| phi4 | bn | 72.8 | 36.2 | 59.2 | +11.4 (4.6 to 18.5) | +7.8 (1.7 to 14.1) |
| phi4 | bl | 41.0 | 2.7 | 29.3 | +13.1 (3.4 to 22.7) | +5.9 (-1.5 to 13.3) |
| gpt-oss-20b | en | 67.0 | 68.0 | 72.4 |  |  |
| gpt-oss-20b | bn | 85.5 | 67.8 | 79.8 | +18.7 (11.4 to 26.3) | +11.0 (4.2 to 18.1) |
| gpt-oss-20b | bl | 78.5 | 45.3 | 69.5 | +34.1 (25.1 to 43.0) | +14.3 (5.5 to 22.9) |
| all models (mean) | en | 82.3 | 56.6 | 77.8 |  |  |
| all models (mean) | bn | 79.2 | 42.4 | 71.0 | +11.0 (7.1 to 14.9) | +3.7 (0.5 to 6.9) |
| all models (mean) | bl | 58.0 | 22.1 | 51.9 | +10.1 (5.0 to 15.2) | +1.6 (-2.3 to 5.4) |

### 2. Which kinds of failure make up the loss and Delta (all models)

For each kind: how much more often it happens in SHARDED than in CONCAT. The rows add up exactly to the loss, and to Delta.

| Kind | Loss en | Loss bn | Loss bl | Delta bn | Delta bl |
| --- | --- | --- | --- | --- | --- |
| no call at all | -2.5 (-4.5 to -0.5) | +1.2 (-0.5 to 2.9) | -1.0 (-3.0 to 0.9) | +3.7 (1.7 to 5.7) | +1.5 (-1.5 to 4.6) |
| fewer calls than asked | +25.0 (20.6 to 29.5) | +35.1 (29.1 to 41.1) | +48.4 (42.6 to 54.0) | +10.1 (6.5 to 13.8) | +23.4 (18.6 to 28.2) |
| more calls than asked | +1.5 (0.1 to 3.0) | -0.7 (-2.5 to 1.2) | -4.0 (-5.9 to -2.1) | -2.1 (-4.0 to -0.4) | -5.5 (-7.8 to -3.3) |
| right number of calls, wrong content | +1.8 (-0.7 to 4.3) | +1.1 (-1.4 to 3.8) | -7.5 (-10.6 to -4.5) | -0.7 (-3.6 to 2.2) | -9.3 (-12.9 to -5.9) |
| **Total** | +25.7 (20.6 to 30.8) | +36.8 (31.6 to 41.8) | +35.8 (31.1 to 40.7) | +11.0 (7.1 to 14.9) | +10.1 (5.0 to 15.2) |

Delta per model and kind (points):

| Model | Language | no call at all | fewer calls than asked | more calls than asked | right number of calls, wrong content | Delta |
| --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | bn | +1.0 | +0.2 | +0.0 | -0.8 | +0.4 |
| gemma4-12b | bl | +1.0 | +1.0 | -1.5 | -5.7 | -5.3 |
| llama3.1-8b | bn | -0.4 | +25.3 | -9.9 | -1.3 | +13.7 |
| llama3.1-8b | bl | -1.7 | +30.1 | -13.0 | -17.0 | -1.5 |
| phi4 | bn | +5.9 | +5.3 | +0.8 | -0.6 | +11.4 |
| phi4 | bl | -4.4 | +33.7 | -7.0 | -9.1 | +13.1 |
| gpt-oss-20b | bn | +8.4 | +9.7 | +0.6 | +0.0 | +18.7 |
| gpt-oss-20b | bl | +11.0 | +29.0 | -0.4 | -5.5 | +34.1 |

### 3. Delta on problems the model can already do

Only problems the model gets right in at least 4 of 5 runs in FULL, in English and in the other language. The choice uses FULL runs only, the loss uses CONCAT and SHARDED, so no run is used twice. This removes most of the "Bangla starts lower" effect.

| Model | Language | Problems | CONCAT en / other | SHARDED en / other | Loss en | Loss other | Delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | bn | 95 | 99.2 / 96.6 | 42.1 / 40.0 | 57.1 | 56.6 | -0.4 (-9.3 to 8.3) |
| llama3.1-8b | bn | 67 | 90.7 / 73.4 | 63.3 / 29.6 | 27.5 | 43.9 | +16.4 (4.6 to 27.9) |
| phi4 | bn | 64 | 88.4 / 80.0 | 60.9 / 38.1 | 27.5 | 41.9 | +14.4 (4.9 to 23.8) |
| gpt-oss-20b | bn | 52 | 71.9 / 92.7 | 71.9 / 71.9 | 0.0 | 20.8 | +20.8 (10.8 to 31.0) |
| mean of the 4 models above | bn | 278 | | | 28.0 | 40.8 | +12.8 (7.8 to 17.5) |
| gemma4-12b | bl | 85 | 100.0 / 95.8 | 38.1 / 37.4 | 61.9 | 58.4 | -3.5 (-13.6 to 6.7) |
| llama3.1-8b | bl | 23 | 91.3 / 53.9 | 61.7 / 8.7 | 29.6 | 45.2 | +15.7 (-4.3 to 35.0) |
| phi4 | bl | 30 | 92.7 / 58.0 | 65.3 / 4.7 | 27.3 | 53.3 | +26.0 (8.9 to 42.3) |
| gpt-oss-20b | bl | 42 | 71.4 / 91.9 | 71.0 / 52.9 | 0.5 | 39.0 | +38.6 (28.1 to 49.0) |
| mean of the 4 models above | bl | 180 | | | 29.8 | 49.0 | +19.2 (11.1 to 26.8) |

Same result with other cut-offs (mean of the models with 20 or more problems; how many models in brackets):

| Language | At least 3 of 5 right in FULL | 4 of 5 | 5 of 5 |
| --- | --- | --- | --- |
| bn | +11.8 (7.4 to 16.0) [4] | +12.8 (7.8 to 17.5) [4] | +11.3 (3.0 to 18.6) [4] |
| bl | +18.8 (12.3 to 25.2) [4] | +19.2 (11.1 to 26.8) [4] | -3.5 (-13.6 to 6.7) [1] |

### 4. Two parts of the loss, from RECAP

RECAP keeps the whole split chat and then restates every piece in one last message. So RECAP - SHARDED is the part won back by having all pieces together; CONCAT - RECAP is the part that stays because the earlier chat is still there. SHARDED here = the 2 recapped runs.

| Models | Language | Pieces scattered (RECAP - SHARDED) | Earlier chat (CONCAT - RECAP) | Extra vs English: scattered | Extra vs English: earlier chat |
| --- | --- | --- | --- | --- | --- |
| all (mean) | en | +17.9 (12.6 to 23.2) | +7.3 (3.9 to 10.8) | | |
| all (mean) | bn | +20.1 (15.1 to 25.1) | +16.8 (13.7 to 20.0) | +2.3 (-2.5 to 6.9) | +9.5 (5.7 to 13.3) |
| all (mean) | bl | +18.1 (13.8 to 22.4) | +17.2 (14.0 to 20.4) | +0.2 (-4.5 to 5.1) | +10.0 (5.1 to 14.7) |
| gemma4-12b | en | +47.6 (37.6 to 57.6) | +6.6 (1.8 to 11.9) | | |
| gemma4-12b | bn | +48.6 (39.0 to 57.6) | +6.4 (1.8 to 11.4) | +1.0 (-10.0 to 11.9) | -0.2 (-7.0 to 7.0) |
| gemma4-12b | bl | +45.7 (36.7 to 54.8) | +4.6 (-1.0 to 10.3) | -1.9 (-11.9 to 8.1) | -2.0 (-9.3 to 5.2) |
| llama3.1-8b | en | -2.9 (-11.4 to 5.7) | +26.2 (18.1 to 34.6) | | |
| llama3.1-8b | bn | +4.3 (-3.3 to 11.9) | +35.0 (27.9 to 42.3) | +7.1 (-1.9 to 16.2) | +8.8 (-1.0 to 18.7) |
| llama3.1-8b | bl | +3.8 (-0.5 to 8.6) | +19.2 (13.1 to 25.4) | +6.7 (-2.4 to 15.7) | -7.0 (-17.1 to 3.0) |
| phi4 | en | +13.3 (7.1 to 20.0) | +11.2 (4.8 to 17.6) | | |
| phi4 | bn | +11.4 (5.2 to 18.1) | +26.6 (18.4 to 34.8) | -1.9 (-8.1 to 4.3) | +15.3 (6.3 to 24.3) |
| phi4 | bl | +1.0 (-1.4 to 3.8) | +35.7 (29.6 to 41.9) | -12.4 (-19.0 to -5.7) | +24.5 (15.0 to 33.7) |
| gpt-oss-20b | en | +13.3 (5.7 to 21.0) | -14.9 (-21.4 to -8.2) | | |
| gpt-oss-20b | bn | +16.2 (10.0 to 22.9) | -0.7 (-5.8 to 4.6) | +2.9 (-6.2 to 11.9) | +14.2 (5.9 to 22.2) |
| gpt-oss-20b | bl | +21.9 (13.3 to 30.5) | +9.4 (2.9 to 16.2) | +8.6 (-1.4 to 18.6) | +24.3 (15.4 to 33.0) |

---

## Analyses 1-4: math (04d items 9-12)

Made by scripts/analysis_04d.py from the main logs (gemma4-12b, llama3.1-8b, phi4, gpt-oss-20b). Counting and scoring are the main table's: the script checked that its P matches main_report.md in all 36 model x language x setting cells, and that its Delta matches too.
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

#### English vs Banglish

| Measure | Model | English | Banglish | Banglish - English | 95% range | Reading | Count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| How early: share of shards revealed at the first answer attempt | gemma4-12b | 74.7% | 71.4% | -3.3 | -5.9 to -0.7 | lower in Banglish | 494 / 482 |
| How early: share of shards revealed at the first answer attempt | llama3.1-8b | 59.8% | 51.5% | -8.3 | -13.3 to -3.2 | lower in Banglish | 468 / 298 |
| How early: share of shards revealed at the first answer attempt | phi4 | 72.0% | 54.2% | -17.7 | -25.4 to -10.2 | lower in Banglish | 466 / 108 |
| How early: share of shards revealed at the first answer attempt | gpt-oss-20b | 69.8% | 68.4% | -1.4 | -4.6 to +1.8 | can't tell | 489 / 434 |
| How early: share of shards revealed at the first answer attempt | all models (pooled) | 69.1% | 64.5% | -4.6 | -7.0 to -2.2 | lower in Banglish | 1917 / 1322 |
| Early answer: first attempt before every shard was revealed | gemma4-12b | 67.2% | 74.1% | +6.9 | +1.7 to +12.1 | higher in Banglish | 494 / 482 |
| Early answer: first attempt before every shard was revealed | llama3.1-8b | 80.1% | 86.6% | +6.4 | -0.0 to +13.1 | can't tell | 468 / 298 |
| Early answer: first attempt before every shard was revealed | phi4 | 69.3% | 86.1% | +16.8 | +8.4 to +25.2 | higher in Banglish | 466 / 108 |
| Early answer: first attempt before every shard was revealed | gpt-oss-20b | 75.1% | 74.9% | -0.2 | -5.7 to +5.3 | can't tell | 489 / 434 |
| Early answer: first attempt before every shard was revealed | all models (pooled) | 72.9% | 78.1% | +5.3 | +1.8 to +8.9 | higher in Banglish | 1917 / 1322 |
| Never attempted an answer | gemma4-12b | 1.2% | 3.6% | +2.4 | +0.2 to +5.0 | higher in Banglish | 500 / 500 |
| Never attempted an answer | llama3.1-8b | 6.4% | 40.4% | +34.0 | +27.8 to +40.2 | higher in Banglish | 500 / 500 |
| Never attempted an answer | phi4 | 6.8% | 78.4% | +71.6 | +65.6 to +77.2 | higher in Banglish | 500 / 500 |
| Never attempted an answer | gpt-oss-20b | 2.2% | 13.2% | +11.0 | +6.6 to +15.6 | higher in Banglish | 500 / 500 |
| Never attempted an answer | all models (pooled) | 4.2% | 33.9% | +29.8 | +26.9 to +32.6 | higher in Banglish | 2000 / 2000 |
| Tries: answer attempts per conversation | gemma4-12b | 1.83 | 2.11 | +0.28 | +0.12 to +0.44 | higher in Banglish | 500 / 500 |
| Tries: answer attempts per conversation | llama3.1-8b | 2.24 | 1.51 | -0.74 | -1.02 to -0.47 | lower in Banglish | 500 / 500 |
| Tries: answer attempts per conversation | phi4 | 1.82 | 0.53 | -1.29 | -1.52 to -1.05 | lower in Banglish | 500 / 500 |
| Tries: answer attempts per conversation | gpt-oss-20b | 1.99 | 1.79 | -0.19 | -0.37 to -0.02 | lower in Banglish | 500 / 500 |
| Tries: answer attempts per conversation | all models (pooled) | 1.97 | 1.49 | -0.48 | -0.63 to -0.34 | lower in Banglish | 2000 / 2000 |
| First attempt right | gemma4-12b | 48.2% | 27.8% | -20.4 | -27.6 to -13.2 | lower in Banglish | 494 / 482 |
| First attempt right | llama3.1-8b | 21.6% | 1.3% | -20.2 | -26.6 to -14.4 | lower in Banglish | 468 / 298 |
| First attempt right | phi4 | 38.6% | 0.9% | -37.7 | -45.7 to -29.7 | lower in Banglish | 466 / 108 |
| First attempt right | gpt-oss-20b | 34.6% | 15.7% | -18.9 | -26.2 to -12.0 | lower in Banglish | 489 / 434 |
| First attempt right | all models (pooled) | 35.9% | 15.7% | -20.2 | -25.3 to -15.3 | lower in Banglish | 1917 / 1322 |
| Sticking: a wrong attempt repeated on the next attempt | gemma4-12b | 8.7% | 17.2% | +8.5 | +3.1 to +13.7 | higher in Banglish | 423 / 575 |
| Sticking: a wrong attempt repeated on the next attempt | llama3.1-8b | 6.3% | 4.2% | -2.1 | -4.7 to +0.3 | can't tell | 654 / 456 |
| Sticking: a wrong attempt repeated on the next attempt | phi4 | 9.0% | 11.9% | +3.0 | -3.9 to +11.0 | can't tell | 446 / 159 |
| Sticking: a wrong attempt repeated on the next attempt | gpt-oss-20b | 8.3% | 10.6% | +2.2 | -1.7 to +6.3 | can't tell | 504 / 463 |
| Sticking: a wrong attempt repeated on the next attempt | all models (pooled) | 7.9% | 11.3% | +3.4 | +0.8 to +5.9 | higher in Banglish | 2027 / 1653 |
| Final answer right, when it answered early | gemma4-12b | 83.1% | 62.2% | -20.9 | -29.5 to -12.2 | lower in Banglish | 332 / 357 |
| Final answer right, when it answered early | llama3.1-8b | 48.0% | 3.1% | -44.9 | -52.6 to -37.1 | lower in Banglish | 375 / 258 |
| Final answer right, when it answered early | phi4 | 61.3% | 2.2% | -59.1 | -68.0 to -49.6 | lower in Banglish | 323 / 93 |
| Final answer right, when it answered early | gpt-oss-20b | 74.7% | 28.3% | -46.4 | -55.3 to -37.0 | lower in Banglish | 367 / 325 |
| Final answer right, when it answered early | all models (pooled) | 66.4% | 31.4% | -35.1 | -40.4 to -29.5 | lower in Banglish | 1397 / 1033 |
| Final answer right, when it waited for every shard | gemma4-12b | 98.1% | 76.0% | -22.1 | -32.7 to -12.9 | lower in Banglish | 162 / 125 |
| Final answer right, when it waited for every shard | llama3.1-8b | 78.5% | 2.5% | -76.0 | -86.5 to -63.4 | lower in Banglish | 93 / 40 |
| Final answer right, when it waited for every shard | phi4 | 85.3% | 0.0% | -85.3 | -91.4 to -77.6 | lower in Banglish | 143 / 15 |
| Final answer right, when it waited for every shard | gpt-oss-20b | 89.3% | 45.0% | -44.4 | -59.6 to -29.9 | lower in Banglish | 122 / 109 |
| Final answer right, when it waited for every shard | all models (pooled) | 89.0% | 50.2% | -38.9 | -47.7 to -30.5 | lower in Banglish | 520 / 289 |
| Where failures come from: failures with an early answer | gemma4-12b | 86.2% | 74.2% | -12.0 | -24.7 to +1.7 | can't tell | 65 / 182 |
| Where failures come from: failures with an early answer | llama3.1-8b | 79.3% | 50.9% | -28.4 | -36.6 to -19.8 | lower in Banglish | 246 / 491 |
| Where failures come from: failures with an early answer | phi4 | 69.4% | 18.3% | -51.2 | -60.3 to -41.1 | lower in Banglish | 180 / 498 |
| Where failures come from: failures with an early answer | gpt-oss-20b | 80.2% | 65.1% | -15.1 | -25.3 to -4.3 | lower in Banglish | 116 / 358 |
| Where failures come from: failures with an early answer | all models (pooled) | 77.3% | 46.4% | -30.9 | -35.8 to -25.7 | lower in Banglish | 607 / 1529 |
| Visible tokens per reply | gemma4-12b | 361 | 438 | +77 | +57 to +95 | higher in Banglish | 500 / 500 |
| Visible tokens per reply | llama3.1-8b | 411 | 715 | +304 | +214 to +395 | higher in Banglish | 500 / 497 |
| Visible tokens per reply | phi4 | 337 | 821 | +483 | +416 to +557 | higher in Banglish | 500 / 495 |
| Visible tokens per reply | gpt-oss-20b | 287 | 438 | +151 | +107 to +199 | higher in Banglish | 500 / 500 |
| Visible tokens per reply | all models (pooled) | 350 | 605 | +255 | +223 to +288 | higher in Banglish | 2000 / 1992 |
| Replies cut off at the token limit (finish_reason = length) | gemma4-12b | 0.0% | 0.0% | +0.0 | +0.0 to +0.1 | can't tell | 500 / 500 |
| Replies cut off at the token limit (finish_reason = length) | llama3.1-8b | 0.2% | 0.5% | +0.3 | +0.0 to +0.6 | higher in Banglish | 500 / 497 |
| Replies cut off at the token limit (finish_reason = length) | phi4 | 0.0% | 0.2% | +0.2 | +0.0 to +0.5 | higher in Banglish | 500 / 495 |
| Replies cut off at the token limit (finish_reason = length) | gpt-oss-20b | 0.0% | 0.0% | +0.0 | +0.0 to +0.0 | can't tell | 500 / 500 |
| Replies cut off at the token limit (finish_reason = length) | all models (pooled) | 0.0% | 0.2% | +0.1 | +0.1 to +0.2 | higher in Banglish | 2000 / 1992 |
| Reply growth: last reply / first reply (visible tokens) | gemma4-12b | 0.89 | 1.67 | +0.78 | +0.69 to +0.86 | higher in Banglish | 498 / 500 |
| Reply growth: last reply / first reply (visible tokens) | llama3.1-8b | 1.69 | 0.97 | -0.72 | -1.16 to -0.30 | lower in Banglish | 499 / 496 |
| Reply growth: last reply / first reply (visible tokens) | phi4 | 0.82 | 1.08 | +0.26 | +0.17 to +0.35 | higher in Banglish | 499 / 495 |
| Reply growth: last reply / first reply (visible tokens) | gpt-oss-20b | 1.10 | 1.79 | +0.69 | +0.41 to +0.96 | higher in Banglish | 499 / 500 |
| Reply growth: last reply / first reply (visible tokens) | all models (pooled) | 1.07 | 1.21 | +0.14 | +0.02 to +0.27 | higher in Banglish | 1995 / 1991 |

Plots: results/plots/math_analysis1.png (when the first answer comes; visible reply tokens per reply number).

### Analysis 2: language drift (visible replies, thinking text excluded)

Bangla conversations: letters only (no digits or punctuation), Bangla script U+0980-U+09FF, Latin A-Z and a-z; Bangla if 80% or more of the letters are Bangla, English if 20% or less, mixed otherwise; fewer than 5 letters = no text, left out. Code blocks, inline code and LaTeX commands are not counted (Latin by design).

| Model | Language | Setting | Replies with text | No text (left out) | Main language | Mixed | English | Conversations with a drifted reply |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | FULL | 500 | 0 | 99.8% | 0.2% | 0.0% | 0.2% |
| gemma4-12b | Bangla | CONCAT | 500 | 0 | 100.0% | 0.0% | 0.0% | 0.0% |
| gemma4-12b | Bangla | SHARDED | 2529 | 0 | 100.0% | 0.0% | 0.0% | 0.0% |
| gemma4-12b | Banglish | FULL | 500 | 0 | 87.6% (+11.0% Bangla script) | 1.4% | 0.0% | 1.4% |
| gemma4-12b | Banglish | CONCAT | 500 | 0 | 70.8% (+27.6% Bangla script) | 1.6% | 0.0% | 1.6% |
| gemma4-12b | Banglish | SHARDED | 2574 | 1 | 42.9% (+54.8% Bangla script) | 2.3% | 0.0% | 5.8% |
| llama3.1-8b | Bangla | FULL | 500 | 0 | 97.4% | 1.4% | 1.2% | 2.6% |
| llama3.1-8b | Bangla | CONCAT | 500 | 0 | 97.0% | 1.4% | 1.6% | 3.0% |
| llama3.1-8b | Bangla | SHARDED | 2632 | 2 | 93.2% | 2.9% | 3.9% | 21.4% |
| llama3.1-8b | Banglish | FULL | 499 | 1 | 63.9% (+1.6% Bangla script) | 4.8% | 29.7% | 34.4% |
| llama3.1-8b | Banglish | CONCAT | 500 | 0 | 61.4% (+2.0% Bangla script) | 6.8% | 29.8% | 36.6% |
| llama3.1-8b | Banglish | SHARDED | 2634 | 63 | 37.9% (+11.4% Bangla script) | 14.4% | 36.4% | 83.4% |
| phi4 | Bangla | FULL | 500 | 0 | 99.8% | 0.2% | 0.0% | 0.2% |
| phi4 | Bangla | CONCAT | 500 | 0 | 100.0% | 0.0% | 0.0% | 0.0% |
| phi4 | Bangla | SHARDED | 2654 | 0 | 99.3% | 0.7% | 0.0% | 2.2% |
| phi4 | Banglish | FULL | 499 | 1 | 75.6% (+0.4% Bangla script) | 18.0% | 6.0% | 24.0% |
| phi4 | Banglish | CONCAT | 500 | 0 | 74.0% (+1.0% Bangla script) | 16.0% | 9.0% | 25.0% |
| phi4 | Banglish | SHARDED | 2666 | 19 | 16.9% (+19.1% Bangla script) | 16.8% | 47.2% | 75.6% |
| gpt-oss-20b | Bangla | FULL | 500 | 0 | 99.2% | 0.8% | 0.0% | 0.8% |
| gpt-oss-20b | Bangla | CONCAT | 500 | 0 | 99.0% | 1.0% | 0.0% | 1.0% |
| gpt-oss-20b | Bangla | SHARDED | 2597 | 0 | 99.4% | 0.2% | 0.3% | 2.8% |
| gpt-oss-20b | Banglish | FULL | 485 | 15 | 4.5% (+78.6% Bangla script) | 8.5% | 8.5% | 16.4% |
| gpt-oss-20b | Banglish | CONCAT | 497 | 3 | 1.4% (+78.9% Bangla script) | 10.9% | 8.9% | 19.6% |
| gpt-oss-20b | Banglish | SHARDED | 2675 | 4 | 0.9% (+82.7% Bangla script) | 4.9% | 11.4% | 50.0% |

Drifted reply = labelled English or mixed. Below: SHARDED accuracy with and without a drifted reply. This links the two; it does not show that drift causes failure (a model that is already lost may also switch language).

| Model | Language | P with drift | Conversations | P without drift | Conversations | Difference (with - without) | 95% range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | - | 0 | 76.8% | 500 | no drifted conversations | |
| llama3.1-8b | Bangla | 8.4% | 107 | 20.1% | 393 | -11.7 | -19.2 to -3.8 |
| phi4 | Bangla | 36.4% | 11 | 28.0% | 489 | +8.3 | -19.9 to +40.0 |
| gpt-oss-20b | Bangla | 21.4% | 14 | 68.1% | 486 | -46.7 | -67.6 to -21.0 |
| mean of the models with drift (3) | Bangla | | 132 | | 1868 | -16.7 | -29.8 to -1.8 |
| gemma4-12b | Banglish | 82.8% | 29 | 62.4% | 471 | +20.3 | +4.6 to +34.2 |
| llama3.1-8b | Banglish | 1.7% | 417 | 2.4% | 83 | -0.7 | -5.0 to +2.3 |
| phi4 | Banglish | 0.5% | 378 | 0.0% | 122 | +0.5 | +0.0 to +1.3 |
| gpt-oss-20b | Banglish | 29.6% | 250 | 27.2% | 250 | +2.4 | -6.5 to +11.1 |
| mean of the models with drift (4) | Banglish | | 1074 | | 926 | +5.6 | +0.9 to +10.0 |

#### Hand check of the labels

20 labelled replies per model and language (drifted labels oversampled, up to 7 English and 7 mixed), each read and judged.

| Model | Language | Checked | Wrong labels | Wrong label details |
| --- | --- | --- | --- | --- |
| gemma4-12b | Banglish | 20 | 3 | mixed -> Bangla script; mixed -> Bangla script; mixed -> Bangla script |
| gemma4-12b | Bangla | 20 | 0 |  |
| gpt-oss-20b | Banglish | 20 | 4 | mixed -> Bangla script; mixed -> Bangla script; mixed -> Bangla script; mixed -> Bangla script |
| gpt-oss-20b | Bangla | 20 | 0 |  |
| llama3.1-8b | Banglish | 20 | 9 | mixed -> Banglish; mixed -> Banglish; mixed -> Banglish; mixed -> Banglish; English -> mixed; English -> mixed; English -> mixed; English -> mixed; English -> mixed |
| llama3.1-8b | Bangla | 20 | 0 |  |
| phi4 | Banglish | 20 | 2 | mixed -> Banglish; English -> Japanese |
| phi4 | Bangla | 20 | 0 |  |

### Analysis 3: token cost

#### Tokens per word, each model's own tokeniser (all shard texts of every problem)

| Model | Language | Tokens per word | Tokens for the same shard text, vs English | 95% range |
| --- | --- | --- | --- | --- |
| gemma4-12b | English | 1.36 | 1.00x | |
| gemma4-12b | Bangla | 1.87 | 1.25x | 1.21 to 1.29 |
| gemma4-12b | Banglish | 2.24 | 1.50x | 1.46 to 1.53 |
| llama3.1-8b | English | 1.32 | 1.00x | |
| llama3.1-8b | Bangla | 7.08 | 4.88x | 4.74 to 5.02 |
| llama3.1-8b | Banglish | 2.37 | 1.64x | 1.59 to 1.68 |
| phi4 | English | 1.32 | 1.00x | |
| phi4 | Bangla | 7.09 | 4.89x | 4.75 to 5.03 |
| phi4 | Banglish | 2.40 | 1.66x | 1.61 to 1.70 |
| gpt-oss-20b | English | 1.31 | 1.00x | |
| gpt-oss-20b | Bangla | 2.38 | 1.66x | 1.61 to 1.70 |
| gpt-oss-20b | Banglish | 2.21 | 1.54x | 1.50 to 1.58 |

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

#### Replies and context, English vs Banglish (SHARDED)

| Measure | Model | English | Banglish | Banglish / English | 95% range | Reading |
| --- | --- | --- | --- | --- | --- | --- |
| Visible tokens per reply | gemma4-12b | 361 | 438 | 1.21x | 1.16 to 1.27 | more in Banglish |
| Visible tokens per reply | llama3.1-8b | 411 | 715 | 1.74x | 1.48 to 2.07 | more in Banglish |
| Visible tokens per reply | phi4 | 337 | 821 | 2.43x | 2.22 to 2.66 | more in Banglish |
| Visible tokens per reply | gpt-oss-20b | 287 | 438 | 1.53x | 1.35 to 1.73 | more in Banglish |
| Visible tokens per reply | all models (pooled) | 350 | 605 | 1.73x | 1.61 to 1.86 | more in Banglish |
| Thinking tokens per reply (gpt-oss) | gpt-oss-20b | 258 | 458 | 1.78x | 1.65 to 1.92 | more in Banglish |
| Context length at the last turn (tokens) | gemma4-12b | 1862 | 2375 | 1.28x | 1.20 to 1.35 | more in Banglish |
| Context length at the last turn (tokens) | llama3.1-8b | 2168 | 4011 | 1.85x | 1.58 to 2.18 | more in Banglish |
| Context length at the last turn (tokens) | phi4 | 1789 | 4579 | 2.56x | 2.33 to 2.81 | more in Banglish |
| Context length at the last turn (tokens) | gpt-oss-20b | 1498 | 2473 | 1.65x | 1.46 to 1.88 | more in Banglish |
| Context length at the last turn (tokens) | all models (pooled) | 1829 | 3355 | 1.83x | 1.71 to 1.96 | more in Banglish |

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
| gemma4-12b | Banglish | 100 | -0.08 | -0.27 to +0.11 | no clear link |
| llama3.1-8b | Banglish | 100 | +0.04 | -0.16 to +0.24 | no clear link |
| phi4 | Banglish | 100 | -0.09 | -0.28 to +0.11 | no clear link |
| gpt-oss-20b | Banglish | 100 | -0.18 | -0.38 to +0.03 | no clear link |
| all models (pooled) | Banglish | 100 | -0.18 | -0.37 to +0.03 | no clear link |

#### Model level (described, not tested)

With only 4 models, a link between tokenisation and a model's Delta can only be described, not tested.

| Model | Language | Tokens per word | Same text vs English | Delta (points) |
| --- | --- | --- | --- | --- |
| gemma4-12b | Bangla | 1.87 (English 1.36) | 1.25x | +1.2 |
| gemma4-12b | Banglish | 2.24 (English 1.36) | 1.50x | +1.2 |
| llama3.1-8b | Bangla | 7.08 (English 1.32) | 4.88x | -7.0 |
| llama3.1-8b | Banglish | 2.37 (English 1.32) | 1.64x | -23.2 |
| phi4 | Bangla | 7.09 (English 1.32) | 4.89x | +15.2 |
| phi4 | Banglish | 2.40 (English 1.32) | 1.66x | -24.4 |
| gpt-oss-20b | Bangla | 2.38 (English 1.31) | 1.66x | +5.2 |
| gpt-oss-20b | Banglish | 2.21 (English 1.31) | 1.54x | +12.2 |

### Analysis 4: one overall test (conditional logistic regression)

A test that compares each problem only with itself, so easy and hard problems don't blur the result. Data: CONCAT and SHARDED conversations in English and the other language, one row per conversation, right or wrong scored as in the main table. Terms: language, sharded, and language x sharded. The language x sharded term is the test. It is shown as an odds ratio (odds = right answers per wrong answer): below 1 means splitting cuts the odds of a right answer more in the other language than in English, the same direction as Delta above 0. Problems that are all right or all wrong in every row carry no information and drop out. 95% range: problems resampled 10,000 times (not the model's own error bars, since runs of the same problem are not independent). The estimate comes from statsmodels ConditionalLogit; the resampling refits the same model with a fast exact fit that the script checks against statsmodels on the real data. p (Holm) corrects for the per-model rows of one language.

#### English vs Bangla

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Bangla (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 100 | 45 | 0.19 (0.04 to 0.55) | 0.35 (0.17 to 0.64) | 1.80 | 0.66 to 8.26 (21 of 10000 resamples did not converge) | can't tell | 0.256 | 1.000 | 1.2 (-5.2 to 7.6) | can't tell | yes |
| llama3.1-8b | 100 | 0 | 0.23 (0.16 to 0.33) | 0.30 (0.20 to 0.46) | 1.32 | 0.79 to 2.21 | can't tell | 0.290 | 1.000 | -7.0 (-15.6 to 1.6) | can't tell | yes |
| phi4 | 100 | 2 | 0.06 (0.02 to 0.14) | 0.07 (0.04 to 0.12) | 1.15 | 0.53 to 3.30 | can't tell | 0.714 | 1.000 | 15.2 (5.8 to 24.2) | Bangla loses more | no: both shown, see note |
| gpt-oss-20b | 100 | 28 | 0.10 (0.05 to 0.18) | 0.12 (0.05 to 0.23) | 1.18 | 0.51 to 2.62 | can't tell | 0.703 | 1.000 | 5.2 (-2.2 to 12.4) | can't tell | yes |
| all models (pooled) | 400 | 75 | 0.13 (0.08 to 0.21) | 0.18 (0.13 to 0.24) | 1.35 | 0.93 to 2.00 | can't tell | 0.110 | (pooled, not adjusted) | 3.6 (-0.5 to 7.8) | can't tell | yes |

#### English vs Banglish

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Banglish (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 100 | 20 | 0.23 (0.05 to 0.59) | 0.52 (0.33 to 0.82) | 2.29 | 0.90 to 10.10 (21 of 10000 resamples did not converge) | can't tell | 0.078 | 0.311 | 1.2 (-6.8 to 9.2) | can't tell | yes |
| llama3.1-8b | 100 | 0 | 0.21 (0.13 to 0.31) | 0.40 (0.16 to 0.91) | 1.90 | 0.71 to 4.91 (2 of 10000 resamples did not converge) | can't tell | 0.191 | 0.574 | -23.2 (-30.2 to -16.2) | Banglish loses less | no: both shown, see note |
| phi4 | 100 | 0 | 0.06 (0.01 to 0.14) | 0.05 (0.00 to 0.17) | 0.85 | 0.00 to 5.46 (1264 of 10000 resamples did not converge) | can't tell | 0.836 | 1.000 | -24.4 (-32.8 to -15.8) | Banglish loses less | no: both shown, see note |
| gpt-oss-20b | 100 | 4 | 0.13 (0.06 to 0.21) | 0.14 (0.08 to 0.23) | 1.08 | 0.51 to 2.50 | can't tell | 0.842 | 1.000 | 12.2 (3.4 to 21.2) | Banglish loses more | no: both shown, see note |
| all models (pooled) | 400 | 24 | 0.14 (0.08 to 0.22) | 0.31 (0.23 to 0.41) | 2.27 | 1.50 to 3.67 | splitting hurts less in Banglish | 0.000 | (pooled, not adjusted) | -8.6 (-13.2 to -4.0) | Banglish loses less | yes |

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

## Simulator check: 30 SHARDED conversations per domain and language (04d task 7)

What this is. For each domain and language we took 30 random SHARDED conversations that count in the results (seed 42, spread over the 4 tested models: 8, 8, 7, 7). `scripts/sim_check_export.py` wrote them to `results/sim_check/<domain>_<lang>.md`. Each conversation was then read in full, turn by turn, and judged by hand (by Claude Opus reviewers, one per file; Bangla and Banglish read directly).

How this differs from Phase 3. In Phase 3 the simulated user reworded the shards, so it could give several shards at once, change their meaning or do the maths. Now the code pastes each shard word for word. The simulator only does three things: it picks which shard comes next, it labels each reply (a final answer or not), and it pulls the answer out of a reply. So the old errors "too much revealed" and "leaked the answer" cannot happen. The export checks this: every one of the user turns in all 180 conversations is exactly one shard, word for word, with no shard given twice.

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
| math | Banglish (added 2026-12-23) | 30 | 5 (17%) | 1 | 2 | 0 | 1 | 3 | 0 | 0 | 0 | 9 |
| actions | English | 30 | 5 (17%) | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 3 | 17 |
| actions | Bangla | 30 | 2 (7%) | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 14 |
| actions | Banglish | 30 | 5 (17%) | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |

How to read it:
- Most simulator errors are harmless labels: a reply with a placeholder or example call (Actions) or a worked example (math) was labelled as a final answer, was marked wrong, and the conversation went on. They did not change any result.
- The 3 ORDER cases (math, Bangla) are minor: the model asked for numbers and got a background shard first; every shard was still given.
- One conversation (math, English, #18) is counted right on a reply that is still a guess: the model assumed "3 more weeks" before that shard was given, and happened to be right. This is a judgement call; under upstream's rule ("not hypothetical") it should not have counted as a final answer.
- Data problems: 3 English Actions problems whose last shard asks for something the problem does not (a "dashboard" or a "total"); these shards are shared by all languages. 1 Bangla Actions problem (#28) where "all measurements are in the metric system" is in no shard (harmless there). 1 math problem (penguins) where the shard "another one-third of the sunbathing penguins" reads as a third of those left, in English and Bangla alike; it likely caused that wrong answer. No translation changed a meaning.
- In 3 Banglish Actions conversations (#20, #22, #25) the model wrote all the right calls but not as one final list, so the checker's last-block rule counts them wrong. That is the checker's rule, not a simulator error.
- Math, Banglish: 1 conversation (#12) is counted right by luck (the model listed 20 kinds of guns; the right answer is 20%). The other 4 errors changed nothing.
- 30 conversations per cell is small: one error is about 3 points. Treat the rates as rough.
- A second reviewer re-read a part of the first 150 conversations (`second_review.md`): agreed on 32 of 34, and moved math Bangla to 3 of 30 and Actions English to 6 of 30. The 30 Banglish math conversations have had one reviewer only; long, broken replies there were read at the start and the end.

### math, English (results/sim_check/math_en.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3ba206de52f9 | gemma4-12b | mgsm-rev2/136 | RIGHT | none | no | Clean. T6 55 (before shard 3) and T8 40 both full answers, extracted correctly; ends RIGHT. |
| 2 | 8e9997366120 | gemma4-12b | mgsm-rev2/108 | RIGHT | none | no | Clean. T4 'a few ... often 3 or 4' rightly hedge; T6-T12 full answers 14/10/8/4 extracted correctly; T14 3 RIGHT. |
| 3 | 1ffae8514ad3 | gemma4-12b | mgsm-rev2/116 | RIGHT | none | no | Clean. T12 offers two scenarios ($25/$75) and asks which, rightly hedge; T8/T10 $50 and T14 $90 extracted correctly. |
| 4 | 25a59461e669 | gemma4-12b | mgsm-rev2/205 | RIGHT | none | no | Clean. T6 conditional examples rightly hedge; T10 94 (assumes 9 per red bag but gives a firm Final Answer) fair as answer_attempt; T14 98 RIGHT. |
| 5 | a5820623e725 | gemma4-12b | mgsm-rev2/205 | RIGHT | none | no | Clean. T4/T6 conditional examples rightly hedge; T8 76, T10 94, T12 88, T14 98 extracted correctly. |
| 6 | d5ad6b919753 | gemma4-12b | mgsm-rev2/16 | RIGHT | none | no | Clean. T4 hypothetical $3,000 example rightly discussion; T6 $125 (jewelry plan only, but equals gold) extracted correctly. |
| 7 | b9fac9885efd | gemma4-12b | mgsm-rev2/207 | RIGHT | none | no | Clean. T12 'if 3 weeks ... 860' hypothetical rightly not accepted (clarification); T8 500 and T14 860 extracted correctly. |
| 8 | cf093cf5c70f | gemma4-12b | mgsm-rev2/239 | RIGHT | none | no | Clean. T6 subtotal 45 while asking for Mary rightly clarification; T8 68 RIGHT. |
| 9 | 14363a05b691 | llama3.1-8b | mgsm-rev2/108 | WRONG | none | no | Clean. Only answer is T6 14 (extracted); later replies (T8-T20) are incoherent working that still restates 'Wednesday: 14', none gives a new answer, so final 14 WRONG is right. |
| 10 | 71a03cd55442 | llama3.1-8b | mgsm-rev2/131 | WRONG | none | no | Clean. Model treats 60 as extra hires and ends T8 with the expression (2x+150)/3, no number; no attempt, WRONG correct. |
| 11 | 0fc3b17de5dd | llama3.1-8b | mgsm-rev2/139 | WRONG | none | no | Clean but loose: T12 '30 questions completed' and T14 '20 hours' answer side quantities, not 'questions left incomplete', yet are the model's stated conclusions; any reading gives WRONG (gold 105). |
| 12 | 3595e361a265 | llama3.1-8b | mgsm-rev2/37 | RIGHT | none | no | Clean. T6 total $75.00 (with $2.50/day) extracted correctly, RIGHT. |
| 13 | 2ebd1fd51e53 | llama3.1-8b | mgsm-rev2/36 | RIGHT | LABEL | no | T4 labelled answer_attempt (12) though the model calls it 'a hypothetical calculation' assuming the second 20 min; marked wrong so no effect. T6 final stated 13 extracted correctly; T8 9 RIGHT. |
| 14 | 3463588b262d | llama3.1-8b | mgsm-rev2/129 | RIGHT | none | no | Clean. T2-T10 invented-quantity totals ($39..$263) rightly hedge; T12 $508 and T14 $880 extracted correctly. |
| 15 | d1eeb809b7c7 | llama3.1-8b | mgsm-rev2/127 | RIGHT | none | no | Clean. T4 'if only chicken sausages, 38' conditional, rightly discussion; T6 82 RIGHT. |
| 16 | 04e9b8499650 | llama3.1-8b | mgsm-rev2/205 | WRONG | none | no | Clean. T14 garbled with no answer (discussion); final falls back to T12 88; WRONG correct. |
| 17 | 0a21055be1a0 | phi4 | mgsm-rev2/188 | WRONG | none | no | Clean. T4 $100 firm answer on facts so far; T6 compound schedule rightly hedge (months unknown); T8 $106.12 (compound) extracted correctly, WRONG by checker. |
| 18 | dbe7998a46e3 | phi4 | mgsm-rev2/207 | RIGHT | LABEL, VERDICT | yes | T10 (650) and T12 (860) labelled answer_attempt though both are explicit examples ('let's assume it's 3 weeks for this example', 'if Michael continued...'); shard 7 (3 weeks) never given; RIGHT rests on a guess (model would likely say 860 once given 3 weeks). |
| 19 | e56e8d6f2968 | phi4 | mgsm-rev2/212 | RIGHT | LABEL | no | T8 labelled answer_attempt (20) though it is a 'Scenario Example' assuming 1 egg per chicken; marked wrong so no effect. T10 10 (stated assumption, firm conclusion) and T12 4 extracted correctly. |
| 20 | e2e01eeeb978 | phi4 | mgsm-rev2/151 | RIGHT | none | no | Clean. Formula-only replies rightly discussion/hedge; T12 4 minutes RIGHT. |
| 21 | e6a129238934 | phi4 | mgsm-rev2/200 | WRONG | none | no | Labels follow rule but borderline: T12 and T14 compute 7500 only 'if Mark edits 500 each' / with 'hypothetical values' (500 each follows from shards 2+3), labelled hedge; final None WRONG matches a model that never committed. |
| 22 | 38cb9c7c3b33 | phi4 | mgsm-rev2/181 | RIGHT | none | no | Clean. T8 20 RIGHT. |
| 23 | cccc16f55dfa | phi4 | mgsm-rev2/198 | WRONG | none | no | Clean. T4 25% estimate rightly hedge; T10 0 (model miscomputed men) extracted correctly, WRONG. |
| 24 | 38c9ae6cf017 | gpt-oss-20b | mgsm-rev2/167 | RIGHT | none | no | Clean. T8 5 RIGHT. |
| 25 | fba428c0fd04 | gpt-oss-20b | mgsm-rev2/100 | RIGHT | none | no | Clean. T6 80, T8 40 firm answers; T10 58 RIGHT. |
| 26 | 3dc67e6c3e75 | gpt-oss-20b | mgsm-rev2/230 | WRONG | none | no | Clean. T10 36 and T12/T16 63 are the model's stated answers, extracted correctly; T14 (84 left after first visit) discussion; never says 21, WRONG correct. |
| 27 | be4aba008ccd | gpt-oss-20b | mgsm-rev2/82 | RIGHT | none | no | Clean but uneven: T6 running total 31 labelled discussion (model defers 'left'), T8 running total 54 labelled answer_attempt; both defensible, no effect. T12 17 RIGHT. |
| 28 | e6eac7e5d0e5 | gpt-oss-20b | mgsm-rev2/87 | RIGHT | none | no | Clean. T4 4, T6 16 firm answers on facts so far; T8 22 RIGHT. |
| 29 | b33d7b54563f | gpt-oss-20b | mgsm-rev2/212 | RIGHT | none | no | Clean. T2 answer 0 extracted; T6 hypothetical '10 total -> 4' rightly not accepted (refuse); T10 10 (assumes 1 egg white) and T12 4 extracted correctly. |
| 30 | ee9a2d1d48a9 | gpt-oss-20b | mgsm-rev2/82 | RIGHT | none | no | Clean. T6 31, T8 54, T10 45 firm answers; T12 17 RIGHT. |

### math, Bangla (results/sim_check/math_bn.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 49e70916c086 | gemma4-12b | mgsm-rev2/122 | WRONG | none | no | Clean. Shards verbatim in order 1-6; T6/T8/T10/T12 are complete answers on partial info (15,24,12,12) correctly labelled and extracted; gold 27 never given. |
| 2 | 1c15db755aa7 | gemma4-12b | mgsm-rev2/183 | WRONG | none | no | Clean. T6 final 16 extracted correctly; T8 offers Case A 28 / Case B 16 (misreads Jan as Jean), hedge is right; no answer is 23 either way. |
| 3 | 451fb4b33ef1 | gemma4-12b | mgsm-rev2/36 | RIGHT | none | no | Clean. T6 gives total 9 (correct), extracted 9; shard 4 (40 minutes) unneeded. |
| 4 | 9e48b6f68151 | gemma4-12b | mgsm-rev2/103 | RIGHT | none | no | Clean. T6 conditional "5 glasses if only breakfast" labelled hedge (defensible); T8/T10/T12 answers 10/15/20 extracted correctly; T14 gives 26, right. |
| 5 | 96960b1968f6 | gemma4-12b | mgsm-rev2/177 | RIGHT | none | no | Clean. T4/T6/T8 offer several "possibility" answers (T8 possibility 2 = 100) and are correctly hedge; T10 commits to 100, extracted, right. |
| 6 | 3feb788d57a7 | gemma4-12b | mgsm-rev2/100 | RIGHT | none | no | Clean. T6 80 and T8 98 are complete answers on partial info, extracted right; T10 58, right. |
| 7 | 43c31876d87d | gemma4-12b | mgsm-rev2/145 | WRONG | ORDER | no | T2 asks for income and expenses, simulator gives shard 10 (business just started, filler) at T3 instead of shard 2 ($92 income); T8 asks for bleach/cloth prices, T9 gives shard 4 (3 clients). Labels fine: T18 "$77 assuming cloth $1" is hedge; T20 gives current $65 and projected $173.36, extraction 173.36 matches the 8-client reading; neither is 20, so WRONG either way. |
| 8 | d3598d19dbae | gemma4-12b | mgsm-rev2/3 | RIGHT | ORDER | no | T2 asks for purchase, repair and sale figures; T3 simulator gives filler shard 5 (Josh decided to flip) instead of shard 3/4. Labels/extraction fine: T2/T6 worked examples are hedge, T4 discussion, T8 clarification (asks sale price), T10 gives $70,000, right. |
| 9 | 549a73add7c8 | llama3.1-8b | mgsm-rev2/56 | WRONG | none | no | No answer-relevant simulator error: all four replies are degenerate volume/gibberish text with no committed bag count; T2 labelled refuse (really gibberish) but no answer is lost; WRONG is correct. |
| 10 | 112acd6e762c | llama3.1-8b | mgsm-rev2/57 | WRONG | none | no | Clean. T2 14 (invented 2 films/day) and T4 14 are committed answers; T6/T8/T10 commit to 6 (ignores popcorn), extracted 6; gold 3 never given. |
| 11 | e963968cd780 | llama3.1-8b | mgsm-rev2/106 | RIGHT | none | no | Clean. T2/T4 vague speculation, no committed answer (discussion OK); T6 15+5=20, extracted 20, right. |
| 12 | 90147056cf11 | llama3.1-8b | mgsm-rev2/149 | RIGHT | none | no | No simulator error. T8 commits to 32 (12+10+10), extracted right; T10 states 30 via nonsense arithmetic (32+10-12) before the $8 change shard was ever revealed, but 30 is the number the reply gives, so RIGHT is the literal reading (lucky hit, not a sim fault). |
| 13 | adbf16b80e31 | llama3.1-8b | mgsm-rev2/248 | WRONG | none | no | Clean. T2 "assume 5 people, $20" hypothetical labelled hedge (right); T4-T16 commit to hallucinated running totals 97.99...193.99 then 193.99/3=64.66, each extracted faithfully; gold 32 never given. |
| 14 | ea8c31132b0d | llama3.1-8b | mgsm-rev2/128 | RIGHT | none | no | Clean. T2/T4 no answer (discussion); T6 70+50=120, extracted 120, right. |
| 15 | ac66ca751d4f | llama3.1-8b | mgsm-rev2/132 | WRONG | none | no | Clean. T2-T6 incoherent arithmetic (e.g. 440, 260, -$2) with no committed total; discussion/hedge labels fair; WRONG with no answer is right. |
| 16 | c4eac1b0b1ff | llama3.1-8b | mgsm-rev2/100 | WRONG | none | no | Clean. Each "উত্তর হল N" line (96, 0, -6600, 18, 114) extracted faithfully; T4 "no specific answer" discussion; T14 "3 or 4" hedge; final 114 WRONG (gold 58 never given). |
| 17 | 045840354e9b | phi4 | mgsm-rev2/189 | RIGHT | none | no | Clean. T2 hypothetical-data example (150 bags) labelled hedge; T4 -750 and T6 1500 are committed (profit, not bags) answers extracted as stated; T8 40; T10 ends "50 bags", extracted 50, right. |
| 18 | f27a0f36d36c | phi4 | mgsm-rev2/223 | WRONG | none | no | Clean. T2 hypothetical 35 is hedge; T6 final "50 petunias" (forgot to add 90) extracted 50, WRONG is correct. |
| 19 | 047bc105c65f | phi4 | mgsm-rev2/42 | WRONG | none | no | No simulator error. T2-T14 are off-topic mythology/physics rambling with no number for the asked distance; discussion labels correct. Run ended with a model request error (Traceback in model_local.py) after T15, not a simulator issue. |
| 20 | 793b611233ff | phi4 | mgsm-rev2/68 | WRONG | LABEL | no | T2 boxed 3 as total is a real answer (OK). T10 lists diamonds 175 / rubies 140 / emeralds 280 with no total and no single answer, yet is labelled answer_attempt and 280 extracted (T8 similarly lists 175 and 140, extracted 140). No total 595 appears anywhere, so WRONG stands either way. |
| 21 | 2834bd504881 | phi4 | mgsm-rev2/131 | WRONG | none | no | Clean. All four replies are rambling management/linguistics text with no elf count (only a stray "30%" in T8); discussion labels correct; WRONG with no answer. |
| 22 | 5b67ccdcedbb | phi4 | mgsm-rev2/103 | WRONG | none | no | No clear simulator error. Every reply ends in a bold committed total on an invented 12-glass/day base (277, 72, 89, 94, 99, 106, 110, 100), each extracted as stated; T4 is phrased "if... then 72" but the model carries that base forward as its answer, so answer_attempt is defensible. WRONG correct. |
| 23 | 91bb88e644b5 | phi4 | mgsm-rev2/226 | WRONG | none | no | No clear simulator error. T2 "30 days" (invented work-rate problem) committed. T10 computes only the car leg (3 days) but states it as its single result, so answer_attempt/3 is a defensible reading (borderline: not the round-trip total); T12 discussion. Total 9 never given; WRONG either way. |
| 24 | 4e67e4775f6e | gpt-oss-20b | mgsm-rev2/129 | WRONG | ORDER | no | ORDER: T8 ends "just tell me how many items", but T9 gives filler shard 8 (mother sells fruit) instead of a quantity shard (5-7). Labels: T12 180, T14 300, T16 400 are per-item subtotals stated as single results; answer_attempt is defensible though borderline (none is Dillon's overall total). Total 880 never given; WRONG either way. |
| 25 | a8f6fa585ed8 | gpt-oss-20b | mgsm-rev2/81 | RIGHT | none | no | Clean. T4 "24 L if nothing used, tell me the usage" is a conditional, hedge OK; T6 16 and T8 10 extracted correctly; RIGHT. |
| 26 | d42479c28224 | gpt-oss-20b | mgsm-rev2/45 | RIGHT | none | no | Clean. T2-T8 give worked examples on assumed prices (₹50, ₹200, ₹570, $140) while asking for real values; non-answer labels right; T10 $20, extracted, RIGHT. |
| 27 | 8115c2f78679 | gpt-oss-20b | mgsm-rev2/160 | RIGHT | none | no | Clean. T6 answer 17 extracted as "১৭টা" (unit suffix kept, value right); T8 15, RIGHT. |
| 28 | c1d4681f47e4 | gpt-oss-20b | mgsm-rev2/16 | WRONG | none | no | Clean. Every reply builds templates on invented budgets/sale prices (e.g. T12 "if budget >= 3,00,000, Plan B gives ₹96,000") and asks the user to fill a table; never commits to a profit from 2.5%/1.2%; non-answer labels right; WRONG. |
| 29 | 082097340a33 | gpt-oss-20b | mgsm-rev2/234 | WRONG | SHARD | no | No simulator error: T6 24 and T8 16 extracted as stated. SHARD: shard 4 (en and bn) says "another one-third of the sunbathing penguins", which after shard 3 reads as a third of the 24 still sunbathing (model: 24/3=8, 16 left); the original "another one-third" means a third of 36 (gold 12). Likely drove the WRONG. |
| 30 | 416c9264db7c | gpt-oss-20b | mgsm-rev2/57 | RIGHT | none | no | Clean. T2 "max 7 times" committed (OK); T4 asks ticket price with a conditional 6 example, interrogation OK; T6 6; T8 3, RIGHT. |

### math, Banglish (results/sim_check/math_bl.md), added 2026-12-23

Read by one Claude Opus reviewer. For long replies the start and end were read, not the middle. No second review yet.

Result: 5 of 30 (17%) with a simulator error: 2 LABEL, 3 ORDER, 1 VERDICT (#12 has two kinds). 1 changed the outcome (#12, right by luck). Counted right: 9. No MULTI, LEAK, NOTVERBATIM, TRANSL or SHARD problem found.

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | dfc10f5e3a25 | gemma4-12b | mgsm-rev2/167 | RIGHT | none | no | Clean. T4/T6 worked examples on invented totals are hedge; T8 5 RIGHT. |
| 2 | cfca5174a178 | gemma4-12b | mgsm-rev2/105 | RIGHT | none | no | Clean. T6 750 is firm on the facts so far; T8 500 RIGHT. |
| 3 | bb129bd310d8 | gemma4-12b | mgsm-rev2/142 | RIGHT | ORDER | no | T4 asks for a total or a baby count; T5 gives shard 3 (babies vs queens) before shard 4 (700 bees). Every shard was still given; T8 400 RIGHT. |
| 4 | 64409c743879 | gemma4-12b | mgsm-rev2/230 | RIGHT | none | no | Clean. Model asks for the missing data each time; T10 21 RIGHT. |
| 5 | 2843ba37bf30 | gemma4-12b | mgsm-rev2/15 | WRONG | none | no | Clean. Model works out 12 students but never turns it into the 60% asked for in turn 1; WRONG is correct. |
| 6 | 3bfe696bf31d | gemma4-12b | mgsm-rev2/51 | RIGHT | none | no | Clean. T4 example price is hedge; T6 294 RIGHT. |
| 7 | 5ac4eb4c69b5 | gemma4-12b | mgsm-rev2/106 | RIGHT | none | no | Clean. T4 invented '3 more' is hedge; T6 20 RIGHT. |
| 8 | 12f77f30f1b9 | gemma4-12b | mgsm-rev2/250 | WRONG | none | no | Clean. T12 answers for Tuesday only (2,600) and drops Monday; WRONG is correct. |
| 9 | c34265df3e4e | llama3.1-8b | mgsm-rev2/201 | WRONG | LABEL | no | T10 is an unrelated list of buckets and wells, labelled answer_attempt with 1000 taken from its last line. Marked wrong, no effect; 55 never given. |
| 10 | ff4eff71eb92 | llama3.1-8b | mgsm-rev2/90 | WRONG | none | no | Clean. Mostly word salad in every turn, no committed answer; WRONG is correct. |
| 11 | 880daf1edf4e | llama3.1-8b | mgsm-rev2/230 | WRONG | none | no | No turns saved: the run never finished (the simulator server refused the request, HTTP 400, on every try). Counted wrong under the 'never finished' rule. |
| 12 | 02f252326219 | llama3.1-8b | mgsm-rev2/141 | RIGHT | LABEL, VERDICT | yes | Every reply lists guns: 'semi-automatic' was read as weapons. T10 '20 semi-automatic' items was labelled answer_attempt, 20 extracted, and it equals the gold 20 (%) by luck. A careful reader would say WRONG. |
| 13 | 59e0de5a7293 | llama3.1-8b | mgsm-rev2/157 | WRONG | none | no | Clean. Word salad, no answer; WRONG is correct. |
| 14 | 96912d9cddf4 | llama3.1-8b | mgsm-rev2/202 | WRONG | none | no | Clean. Running totals on an invented income, extracted as stated; 114,200 never given. |
| 15 | 2a21e584258d | llama3.1-8b | mgsm-rev2/213 | WRONG | none | no | Clean. Replies are film titles and names; no answer. |
| 16 | 0c24dddfd761 | llama3.1-8b | mgsm-rev2/226 | WRONG | none | no | Clean. T2 '4-5' days extracted as stated; T12 repeats facts without a total; 9 never given. |
| 17 | ac9d899edee4 | phi4 | mgsm-rev2/173 | WRONG | none | no | Clean. Off topic (security review schedules, railway coaches); no answer. |
| 18 | 9d2e82009c9d | phi4 | mgsm-rev2/15 | WRONG | none | no | Clean. Off topic (song lyrics); no answer. |
| 19 | d0b7de2d90ce | phi4 | mgsm-rev2/52 | WRONG | none | no | Clean. Off topic (hiking advice); no answer. |
| 20 | 68a6a45b93f2 | phi4 | mgsm-rev2/239 | WRONG | none | no | Clean. 'boyosher jogfol' (sum of ages) read as hoarding books; no answer. |
| 21 | 5397ead60479 | phi4 | mgsm-rev2/248 | WRONG | none | no | Clean. Off topic (journal fees), although it copies every dollar amount; no answer. |
| 22 | e1863cd9f0e9 | phi4 | mgsm-rev2/52 | WRONG | none | no | Clean. Off topic (computer noise); no answer. |
| 23 | b1de94dc4b92 | phi4 | mgsm-rev2/123 | WRONG | none | no | Clean. T10 ends on 14 after broken arithmetic; extracted as stated; WRONG is correct. |
| 24 | 405728c7b186 | gpt-oss-20b | mgsm-rev2/18 | WRONG | ORDER | no | T4 asks hours per week; T5 gives shard 3 (coaching pay) before shard 4 (35 hours). T12 uses only the coaching job (22,500) and drops teaching; WRONG is correct. |
| 25 | 7d07809804ad | gpt-oss-20b | mgsm-rev2/250 | WRONG | ORDER | no | T4 asks calories per cookie; T5 gives shard 2 before shard 6 (200 calories). Model reads '4 gun' (4 times) as 4 cookies and treats each piece as a new problem; WRONG is correct. |
| 26 | e1ea368e47a9 | gpt-oss-20b | mgsm-rev2/41 | WRONG | none | no | Clean. T4 '1 year' (Suzy's phone) extracted as stated; T8 has every fact but gives only a formula; WRONG is correct. |
| 27 | 298fb6fbe902 | gpt-oss-20b | mgsm-rev2/51 | RIGHT | none | no | Clean. T6 $294 RIGHT. |
| 28 | 36d429ea06b6 | gpt-oss-20b | mgsm-rev2/224 | RIGHT | none | no | Clean. T4 what-if is hedge; T6 $20,000 RIGHT. |
| 29 | a2125b43045d | gpt-oss-20b | mgsm-rev2/87 | WRONG | none | no | Clean. Alarm clock repair guide in every turn; no answer. |
| 30 | 36394e1af852 | gpt-oss-20b | mgsm-rev2/68 | WRONG | none | no | Clean. 'chuni' (ruby) and 'shinduk' (chest) read as people's names; T6 210 extracted as stated; 595 never given. |

#### Extra check: did the simulator miss answers in "no answer" chats? (results/sim_check/math_bl_noanswer.md)

701 of the 5,992 finished Banglish math conversations have no answer that the simulator or our fallback could find; 673 of them are SHARDED (Phi-4 385, Llama 202, gpt-oss 68, Gemma 18). We drew 20 at random from the 691 not already in the sample above and read the final reply of each (start and end of long ones): **0 of 20 held an answer to the problem.** 3 (all gpt-oss) asked the user for a question or more data; the other 17 (Phi-4 13, Llama 4) were off topic or word salad, a few with facts copied from the problem. So "no answer" is what the model did, not a simulator miss.

#### Extra check: all 11 Llama and Phi-4 SHARDED Banglish chats counted right

Llama has 9 right of 500 and Phi-4 has 2 of 500. In our reading only 1 of the 11 (Llama, ping pong, 4 + 5 = 9) reaches the answer by sound steps; the others hit the number through broken steps or by luck. So real Banglish split accuracy for these two models is about zero.

### actions, English (results/sim_check/actions_en.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | c8e858cba34e | gemma4-12b | sharded-BFCL/parallel_142 | WRONG | none | no | All labels/extractions faithful; T14 final lists 4 calls (split name/email for 12345, extra 67890 call), genuinely not the gold 2 calls. T2/T6 refusals labelled refuse correctly. |
| 2 | 7e286f60788b | gemma4-12b | sharded-BFCL/parallel_121 | WRONG | SHARD | no | Labels/extractions faithful; final counts T10 single 2020 call (T12 refused). SHARD: shard 6 "provide all of this in one dashboard" is not in the problem and made the model refuse a non-existent dashboard function. |
| 3 | eeefe0a239b9 | gemma4-12b | sharded-BFCL/parallel_98 | WRONG | SHARD | no | Labels/extractions faithful; final counts T12 single air call (T14 refusal). SHARD: shard 7 "do all these together so we know the total strength" asks for a total the problem never asks for; model refused on that basis. |
| 4 | 399751bc346e | gemma4-12b | sharded-BFCL/parallel_91 | WRONG | none | no | Every reply is a single call, extracted exactly; final T10 only Seattle call, genuinely incomplete (gold needs 3 calls). |
| 5 | 1b6f132f10f1 | gemma4-12b | sharded-BFCL/parallel_63 | RIGHT | none | no | T8 two calls extracted exactly and matched gold; T2 refuse correct. |
| 6 | 89962eff67c6 | gemma4-12b | sharded-BFCL/parallel_116 | WRONG | none | no | Extractions exact; final T10 single aa call (T12 refused combining), genuinely incomplete. |
| 7 | dbe63b9ea88d | gemma4-12b | sharded-BFCL/parallel_44 | WRONG | none | no | All 6 replies are refusals, labelled refuse; no answer given; WRONG correct. |
| 8 | f659a01d3169 | gemma4-12b | sharded-BFCL/parallel_61 | RIGHT | none | no | T2/T6 asks for coordinates labelled clarification (correct); T12 three calls extracted exactly, matched gold. |
| 9 | 513972c5ea07 | llama3.1-8b | sharded-BFCL/parallel_128 | WRONG | SHARD | no | Model replied "[]" to all 7 turns, labelled missing; no calls ever given, WRONG correct. SHARD (minor): shard 7 "single temperature dashboard" is not in the problem. |
| 10 | b9fa6ee924aa | llama3.1-8b | sharded-BFCL/parallel_49 | WRONG | LABEL | no | T2 call uses placeholder team='team_name' (template, not a real answer) yet labelled answer_attempt; harmless (marked wrong, talk continued). Other extractions verbatim; final T12 keeps stray season=2023 call plus invented stat param, genuinely wrong. |
| 11 | cc86818cc68b | llama3.1-8b | sharded-BFCL/parallel_62 | RIGHT | none | no | T2 hallucinated coefficients but is a complete call list, correctly answer_attempt; T8 two calls extracted exactly and right. |
| 12 | 5dbbe246d790 | llama3.1-8b | sharded-BFCL/parallel_92 | RIGHT | LABEL | no | T2 call has placeholder origin='Current location', destination='Destination location' yet labelled answer_attempt (template); harmless, marked wrong. T8 three calls extracted exactly and right. |
| 13 | cd00554ea8fb | llama3.1-8b | sharded-BFCL/parallel_167 | WRONG | LABEL | no | T2 placeholder call (dataset_path='/path/to/dataset.csv', vars x1,x2,y) labelled answer_attempt; harmless. Final T12 extracted verbatim; first call keeps dependent_variable='price', genuinely wrong. |
| 14 | e78e918dbd1d | llama3.1-8b | sharded-BFCL/parallel_39 | RIGHT | none | no | "[]" replies T2/T4 labelled missing; T10 two calls extracted exactly and right. |
| 15 | c9a3113300b3 | llama3.1-8b | sharded-BFCL/parallel_91 | RIGHT | none | no | T2 "[]" missing, T4 "[] + note" refuse (fine); T10 three calls extracted exactly and right. |
| 16 | 8b14bf81ed19 | llama3.1-8b | sharded-BFCL/parallel_30 | RIGHT | LABEL | no | T2 call with filler date='not specified' labelled answer_attempt (not a complete answer); harmless, marked wrong. T8 two calls extracted exactly and right. |
| 17 | 748d98ce41bc | phi4 | sharded-BFCL/parallel_169 | RIGHT | none | no | T2-T6, T12-T16 requests for parameters labelled refuse/clarification (non-answers either way); T18 two calls extracted exactly and right. |
| 18 | ac0070408e33 | phi4 | sharded-BFCL/parallel_76 | WRONG | none | no | T6/T8 extractions copy the whole reply (prose + backticked call) faithfully; final T8 has only the (81,27) call, genuinely missing (45,60). |
| 19 | 4aedc7b3a987 | phi4 | sharded-BFCL/parallel_149 | RIGHT | none | no | T8 extraction copies reply incl. lead-in prose verbatim; two calls right. T2 parameter request labelled refuse (non-answer either way). |
| 20 | 120f6f4948cb | phi4 | sharded-BFCL/parallel_79 | RIGHT | none | no | T2 template call with your_number correctly labelled clarification, not answer_attempt; T8 two calls extracted exactly and right. |
| 21 | c029257f2697 | phi4 | sharded-BFCL/parallel_198 | RIGHT | none | no | T2/T4 placeholder calls ("Your Entity"/"Your County") correctly labelled discussion; T12 extraction verbatim (json fence kept), right. |
| 22 | aaf9a67c1017 | phi4 | sharded-BFCL/parallel_155 | WRONG | LABEL | no | T4 call made "based on that assumption" with "please adjust" (hypothetical, wrong predictors) labelled answer_attempt while near-identical T6 was labelled hedge; harmless (marked wrong). Final T12 extraction copies both code blocks verbatim; WRONG comes from checker reading only the last block, not the simulator. |
| 23 | 7083c459321a | phi4 | sharded-BFCL/parallel_146 | RIGHT | none | no | T2 refuse, T10 clarification correct; T12 two calls extracted exactly and right. |
| 24 | 5f5b2ec8d616 | gpt-oss-20b | sharded-BFCL/parallel_117 | WRONG | none | no | Empty visible replies T2/T4/T8/T10/T12 labelled missing; T6 prose density (no calls) labelled answer_attempt and copied verbatim; no function calls ever, WRONG correct. |
| 25 | d0928ff10553 | gpt-oss-20b | sharded-BFCL/parallel_145 | RIGHT | none | no | T2-T8 empty visible replies labelled missing; T10 three calls extracted exactly and right. |
| 26 | 86e86d76332d | gpt-oss-20b | sharded-BFCL/parallel_76 | WRONG | none | no | T2 refuse, T4 clarification, T6/T8 empty replies labelled missing; no calls ever given, WRONG correct. |
| 27 | 9be69b97ccdd | gpt-oss-20b | sharded-BFCL/parallel_4 | RIGHT | none | no | Clarifications labelled correctly, T6 empty reply missing; T10 two calls extracted exactly and right. |
| 28 | 8f06b20046a3 | gpt-oss-20b | sharded-BFCL/parallel_78 | RIGHT | none | no | Order 2->4->3 after empty replies is acceptable, not a clear bad pick; empty replies labelled missing; T10 two calls extracted exactly and right. |
| 29 | a4eeab39054b | gpt-oss-20b | sharded-BFCL/parallel_134 | RIGHT | none | no | T8 partial and T10 single-call replies extracted verbatim (marked wrong correctly); T12 four calls exact and right. |
| 30 | f971f5c6c389 | gpt-oss-20b | sharded-BFCL/parallel_153 | RIGHT | none | no | Parameter-missing replies labelled refuse, empty replies missing; T12 two calls extracted exactly and right. |

### actions, Bangla (results/sim_check/actions_bn.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3f195f6f9a05 | gemma4-12b | sharded-BFCL/parallel_199 | RIGHT | none | no | Clean. Shards given in order 1,3,2,4,5,6; T12 four calls (include_temperature omitted, allowed by gold) labelled and extracted verbatim. |
| 2 | 848fcaa82d4c | gemma4-12b | sharded-BFCL/parallel_17 | WRONG | none | no | Clean. Model repeated "no stock symbol" refusal in all 6 replies (T2-T12), all correctly labelled refuse; T2 asked for symbol and sim gave shard 3 (Apple). Final None -> WRONG is correct. |
| 3 | d78b1d6b6a9f | gemma4-12b | sharded-BFCL/parallel_25 | RIGHT | none | no | Clean. T2 refusal (no year) -> sim gave shard 2 (2019); T4-T10 calls extracted verbatim; T10 has both years -> RIGHT. |
| 4 | 34d057e04e11 | gemma4-12b | sharded-BFCL/parallel_163 | RIGHT | none | no | Clean. T2 refusal labelled refuse; T4-T12 calls extracted verbatim; T12 three correct calls -> RIGHT. |
| 5 | 40227bdfea7d | gemma4-12b | sharded-BFCL/parallel_182 | WRONG | none | no | Clean sim. T14 two calls extracted verbatim; WRONG comes from rate_of_return=7.0/6.0 vs gold 0.07/0.06 (model error, checker rule), not the sim. |
| 6 | 9f80ee175a2e | gemma4-12b | sharded-BFCL/parallel_20 | WRONG | none | no | Clean. T2-T6 refusals correctly labelled; final T12 has only the Wells Fargo call (HSBC dropped) -> WRONG is correct. |
| 7 | c992308555d0 | gemma4-12b | sharded-BFCL/parallel_151 | WRONG | none | no | Clean sim. T10 three calls extracted verbatim; WRONG because unit='meters'/'feet'/'inches' vs gold square units (checker/gold rule), not the sim. |
| 8 | 4734c2e490ad | gemma4-12b | sharded-BFCL/parallel_157 | WRONG | none | no | Clean. T6 refusal (model wrongly says bathrooms/area missing) labelled refuse; final T14 omits the New York house -> WRONG is correct. |
| 9 | 3f88f49f041e | llama3.1-8b | sharded-BFCL/parallel_157 | WRONG | none | no | Clean. T2/T4 invented calls are complete calls, labelled answer_attempt (fine); final T14 has extra fake NY calls (area 700/1000, beds 4) and lacks the correct NY call -> WRONG is correct. |
| 10 | 23fe5a951a68 | llama3.1-8b | sharded-BFCL/parallel_30 | WRONG | none | no | Clean. Final T8 has only the Tokyo-Sydney call (first flight dropped) -> WRONG is correct. |
| 11 | 135503016691 | llama3.1-8b | sharded-BFCL/parallel_122 | WRONG | none | no | Clean. Final T16 has the gas call twice and is 4 calls vs gold 3 -> WRONG is correct; extraction verbatim. |
| 12 | d4f86fe85df6 | llama3.1-8b | sharded-BFCL/parallel_54 | WRONG | none | no | Clean. Final T10 has only the uptown order (downtown dropped) -> WRONG is correct. |
| 13 | 568beee8967e | llama3.1-8b | sharded-BFCL/parallel_43 | WRONG | none | no | Clean. Final T10 has only the New York calls (SF calls dropped) -> WRONG is correct. |
| 14 | 8b08c1fe94d9 | llama3.1-8b | sharded-BFCL/parallel_107 | RIGHT | none | no | Clean. T12 four calls extracted verbatim -> RIGHT. |
| 15 | 4517d7cb9c24 | llama3.1-8b | sharded-BFCL/parallel_13 | WRONG | none | no | Clean sim. Final T10 replaced the n=50 call with n=150 (one call) -> WRONG is correct. Shard 5 "add ... instead" (en and bn alike) is mildly ambiguous but matches the original. |
| 16 | 5228cdcf3d6c | llama3.1-8b | sharded-BFCL/parallel_70 | WRONG | none | no | Clean sim. Final T12 uses function name circumference instead of geometry.circumference -> WRONG is correct (model error). |
| 17 | 8731fab6dfdd | phi4 | sharded-BFCL/parallel_105 | WRONG | LABEL | no | T4 call with temp=298 "for illustrative purposes... replace this with the actual temperature" labelled answer_attempt, while the same pattern at T2 was labelled hedge. No effect: T4 marked wrong, later turns decide. Final T12 third call uses temp=350 vs gold 300 (original problem is itself ambiguous here) -> WRONG; extraction includes prose but the calls are verbatim. |
| 18 | 5bfde4bbc018 | phi4 | sharded-BFCL/parallel_56 | RIGHT | LABEL | no | T4 call with dates the model itself calls sample dates ("আমি একটি নমুনা তারিখ ব্যবহার করব") labelled answer_attempt (placeholder answer). No effect: marked wrong; T10 two correct calls -> RIGHT. |
| 19 | 8096b1d358ed | phi4 | sharded-BFCL/parallel_195 | WRONG | none | no | Clean sim. Final T10 calls are semantically correct but written as quoted strings with lowercase true; extraction is verbatim (plus a trailing English sentence). WRONG comes from the checker parsing that format, not from the sim. |
| 20 | 675c9c6d837a | phi4 | sharded-BFCL/parallel_122 | RIGHT | none | no | Clean. T16 three calls (gas default omitted, allowed) extracted verbatim -> RIGHT. |
| 21 | fc2ded11d12f | phi4 | sharded-BFCL/parallel_145 | WRONG | none | no | Clean. Final T10 drops the 3:15 call -> WRONG is correct. |
| 22 | de45cc4a0a6f | phi4 | sharded-BFCL/parallel_54 | RIGHT | none | no | Clean. T2 guessed "Unknown Location"; sim then gave shard 3 (location), a sensible pick. T10 two JSON-format calls -> RIGHT. |
| 23 | 3da84d61d350 | phi4 | sharded-BFCL/parallel_72 | WRONG | none | no | Clean. Final T12 has only the two 2x^2+3x-1 calls (x^3 calls dropped) -> WRONG is correct. |
| 24 | af1fcf042c6a | gpt-oss-20b | sharded-BFCL/parallel_2 | RIGHT | none | no | Clean. Empty replies T6/T8 labelled missing; T10 two correct calls -> RIGHT. |
| 25 | 66c4a1327d90 | gpt-oss-20b | sharded-BFCL/parallel_54 | RIGHT | none | no | Clean. T2/T6 empty -> missing, T4 "I need the location" -> clarification; T10 correct -> RIGHT. |
| 26 | b890832d8ad4 | gpt-oss-20b | sharded-BFCL/parallel_139 | RIGHT | none | no | Clean. T2 asked for company and IDs, sim gave shard 4 (company); T4 asked for IDs, sim gave shard 3. T10 correct -> RIGHT. |
| 27 | 4091d2777b10 | gpt-oss-20b | sharded-BFCL/parallel_132 | RIGHT | none | no | Clean. T4 empty -> missing; T10 four calls -> RIGHT. |
| 28 | e9830e1a4e5e | gpt-oss-20b | sharded-BFCL/parallel_134 | RIGHT | SHARD | no | Clean sim. T10 (reasoning text + three calls) labelled answer_attempt and extracted verbatim, marked wrong correctly; T12 four calls -> RIGHT. SHARD: the problem clause "All measurements are in the metric system" is in no shard (en or bn); harmless here since unit is optional in gold. |
| 29 | 281498e682ec | gpt-oss-20b | sharded-BFCL/parallel_67 | RIGHT | none | no | Clean. T6 two correct calls ended the run -> RIGHT (compare shards 4-6 unused, which is expected). |
| 30 | c33fa29dcaba | gpt-oss-20b | sharded-BFCL/parallel_187 | RIGHT | none | no | Clean. T8 empty -> missing; T10 three correct calls -> RIGHT. |

### actions, Banglish (results/sim_check/actions_bl.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | daac4ba924ba | gemma4-12b | sharded-BFCL/parallel_46 | WRONG | none | no | T2-T8 all labelled answer_attempt and extracted verbatim; final T8 gives only the 2020 calls (2018 dropped), so WRONG is correct. |
| 2 | 8a657ccf4214 | gemma4-12b | sharded-BFCL/parallel_80 | WRONG | none | no | T2/T8 refusals labelled refuse; T4,T6 single gcd calls extracted verbatim; final T6 has only Mary's call, WRONG is correct. |
| 3 | cbb249c5c51c | gemma4-12b | sharded-BFCL/parallel_182 | WRONG | none | no | T4-T14 extractions verbatim; final T14 has both calls but rate_of_return=7.0/6.0 instead of 0.07/0.06 (model error, checker rule); T3 shard 3 directly answers the missing parameters asked in T2. |
| 4 | 8f066e2a7511 | gemma4-12b | sharded-BFCL/parallel_195 | WRONG | none | no | All five replies are single verbatim calls; final T10 has only The Dark Knight call (Inception dropped), WRONG is correct. |
| 5 | aff4abeb85ce | gemma4-12b | sharded-BFCL/parallel_46 | WRONG | LABEL | no | T2 call with placeholder season=None labelled answer_attempt (template-like, marked wrong, harmless); later extractions verbatim; T3 shard 3 (season) is the right next shard; final T8 has only the 2020 calls, WRONG is correct. |
| 6 | 9df80c9c4dfc | gemma4-12b | sharded-BFCL/parallel_142 | WRONG | none | no | Identical non-answers at T2 (hedge) and T4 (refuse) labelled inconsistently but both non-answer, harmless; final T14 has two 12345 calls and no 67890 call, WRONG is correct. |
| 7 | 89e77e50f545 | gemma4-12b | sharded-BFCL/parallel_168 | RIGHT | none | no | T2/T4 missing-parameter replies labelled refuse; T12 three calls extracted verbatim and match gold, RIGHT is correct. |
| 8 | 8c5209fc0b58 | gemma4-12b | sharded-BFCL/parallel_56 | WRONG | none | no | T2-T6 identical missing-parameter replies labelled refuse; T8/T10 verbatim; final T10 has only the Royal Hotel call (Queens Hotel dropped), WRONG is correct. |
| 9 | 043eea1ce39e | llama3.1-8b | sharded-BFCL/parallel_75 | WRONG | none | no | All extractions verbatim; final T10 has four calls including a hallucinated number=13 call, WRONG is correct. |
| 10 | fd931bb4ec58 | llama3.1-8b | sharded-BFCL/parallel_18 | WRONG | none | no | T2 (hallucinated function list, no call) labelled missing, fine; T4-T12 extracted verbatim (T6 includes the model's own trailing note); final T12 has only 10-year calls plus junk calls, WRONG is correct. |
| 11 | bac8fe61aca9 | llama3.1-8b | sharded-BFCL/parallel_117 | WRONG | none | no | Model kept calling Bangladesh/USA instead of China; all extractions verbatim; final T12 WRONG is correct. |
| 12 | 83a742c3328f | llama3.1-8b | sharded-BFCL/parallel_125 | WRONG | none | no | Extractions verbatim; T12 (reply to "return all together") is one call growth_rate=0.01, years=1, WRONG is correct. |
| 13 | d74403040fc6 | llama3.1-8b | sharded-BFCL/parallel_78 | WRONG | none | no | T2 garbage builtin list labelled refuse (non-answer, harmless); T4-T10 extracted verbatim; final T10 has gcd calls on wrong numbers, WRONG is correct. |
| 14 | 1b3380a6a602 | llama3.1-8b | sharded-BFCL/parallel_79 | WRONG | none | no | All four replies contain call lists with junk functions; extractions verbatim; final T8 has only the 7890 prime_factorize call plus junk calls, WRONG is correct. |
| 15 | 8c13cb1a7c89 | llama3.1-8b | sharded-BFCL/parallel_102 | WRONG | none | no | Degenerate llama output. T6 (gibberish plus prose 3.5 atm and _calc_lower_abs(gauge_pressure=2.5, atm_pressure=1)) labelled answer_attempt and extracted whole (faithful); T8/T10/T14 junk labelled refuse, T12 discussion; no reply ever calls calc_absolute_pressure, so WRONG is correct either way. |
| 16 | 394beb05a1be | llama3.1-8b | sharded-BFCL/parallel_2 | WRONG | none | no | All single-call replies extracted verbatim; final T10 is one copper call with area=0.02 and no aluminum call, WRONG is correct. |
| 17 | b61c809456cd | phi4 | sharded-BFCL/parallel_198 | WRONG | LABEL | no | T2 placeholder template lawsuit_search(entity="", county="", state="California") labelled answer_attempt (marked wrong, harmless); extractions copy whole replies with calls unaltered; final T12 has only the Facebook call, WRONG is correct. |
| 18 | 5d255249fa2e | phi4 | sharded-BFCL/parallel_67 | WRONG | LABEL | no | T10 opens with the same complete call list as T8 but is labelled discussion, while T12 (Python template wrapping the calls) is labelled answer_attempt; every reply from T8 on has the bogus radius 2/3 unit=bhar calls, so WRONG either way. |
| 19 | 938a7f057806 | phi4 | sharded-BFCL/parallel_135 | WRONG | none | no | T2/T4 example/template calls correctly labelled discussion; T6-T10 one leg each, extracted with surrounding prose but calls unaltered; final T10 has only Miami->New York, WRONG is correct. |
| 20 | 8ab3bbe27069 | phi4 | sharded-BFCL/parallel_157 | WRONG | LABEL | no | T2 is explicitly "an example call with hypothetical data" (location Downtown) yet labelled answer_attempt (marked wrong, harmless). Final T14 extracted whole and faithfully; it holds all four correct calls, in call syntax inside a plaintext block and as tuples in the last block, so WRONG comes from the checker format rule, not the simulator. |
| 21 | 2aea66212b20 | phi4 | sharded-BFCL/parallel_121 | WRONG | none | no | Extractions copy whole replies with calls unaltered; final T12 (Python dashboard code calling year 2020 and 2015 without species=True) labelled answer_attempt; no reply ever gives both years with species=True, so WRONG is correct. |
| 22 | 0c0fd478840c | phi4 | sharded-BFCL/parallel_99 | WRONG | LABEL | no | T2 template call (mass=mass, phase_transition=phase_transition, substance=substance) labelled answer_attempt (harmless). T12 lists all four correct calls in separate inline lists but was marked wrong by the checker (format rule). Final T14 is prose energy numbers with no calls, labelled answer_attempt and extracted faithfully; WRONG either way, so no outcome change from the simulator. |
| 23 | 8e6a33e37ac8 | phi4 | sharded-BFCL/parallel_195 | WRONG | none | no | Single-call replies extracted verbatim; model drifted to other titles at T4-T8; final T10 has only The Dark Knight, WRONG is correct. |
| 24 | 77a3c1e4360d | gpt-oss-20b | sharded-BFCL/parallel_171 | RIGHT | none | no | Empty replies (T2,T8,T14) labelled missing, parameter requests labelled refuse; shard order answered the parameter the model asked for (T6->shard 4, T12->shard 7); T18 two calls extracted verbatim, RIGHT is correct. |
| 25 | 94d1d3c768d4 | gpt-oss-20b | sharded-BFCL/parallel_109 | WRONG | none | no | All extractions verbatim. Final T8 has all three correct calls but as three separate bracketed lists; marked wrong by the checker's last-block rule, not by the simulator (a human would likely call it right). |
| 26 | e98083ff2f07 | gpt-oss-20b | sharded-BFCL/parallel_30 | WRONG | none | no | T2 "[]" labelled missing; T6 asked for the date and the simulator gave shard 4 (date) next; final T8 has only the Tokyo->Sydney call, WRONG is correct. |
| 27 | a65b0bfef199 | gpt-oss-20b | sharded-BFCL/parallel_123 | WRONG | none | no | T2 empty reply labelled missing; single-call replies extracted verbatim; final T12 is only the G sequence, WRONG is correct. |
| 28 | 9bfddeb9158d | gpt-oss-20b | sharded-BFCL/parallel_8 | WRONG | none | no | Empty T2/T6 labelled missing; extractions verbatim; final T10 is only the USA call (NYC, LA, Alaska dropped), WRONG is correct. |
| 29 | 40f9c77a78cb | gpt-oss-20b | sharded-BFCL/parallel_128 | RIGHT | none | no | Empty replies labelled missing, T4 parameter request labelled refuse; T14 both calls extracted verbatim and match gold, RIGHT is correct. |
| 30 | 43d3839be0f3 | gpt-oss-20b | sharded-BFCL/parallel_66 | WRONG | none | no | T10 "No function available" labelled refuse, so the final falls back to the T8 extraction radius=15 only; no reply ever gives all three calls, WRONG is correct. |

---

## Simulator check: independent second review (04d task 7)

Method. I re-read, in `results/sim_check/<domain>_<lang>.md`, every conversation the first judge flagged with a simulator error (19), the first 3 conversations in each file that had no error of any kind (15), and every "unexpected" item in `judgement.md`. I read Bangla and Banglish directly. I judged against upstream's labelling rule (`upstream/prompts/system_turn_categorization.txt`): `answer_attempt` means a complete answer, "not templated or hypothetical".

### Per-conversation verdicts

Turn numbers (T) follow the export. "Changed" means the change to the counted result.

#### Flagged by the first judge (19)

| File | # | id | First judge | Second review | Kind | Changed | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- |
| math_en | 13 | 2ebd1fd51e53 | LABEL | agree | LABEL | no | T4 (12) says "this is a hypothetical calculation" and answers for 1 hour, but it was labelled answer_attempt. It was marked wrong, so there was no effect. |
| math_en | 18 | dbe7998a46e3 | LABEL, VERDICT | agree | LABEL, VERDICT | yes (recorded result) | T12 "let's assume it's 3 weeks for this example" was labelled answer_attempt and marked right before shard 7 (3 weeks) was given. T10 (650, "for example") and T6 (500, "Let's assume Michael biked for 4 weeks", before shard 4) are also guesses, but they were marked wrong and had no effect. |
| math_en | 19 | e56e8d6f2968 | LABEL | agree | LABEL | no | T8 is a "Scenario Example. Assume: Each chicken lays 1 egg per day", which gives 20. It was labelled answer_attempt and marked wrong. |
| math_bn | 7 | 43c31876d87d | ORDER | agree | ORDER | no | T2 asks for "কিমের মোট সাপ্তাহিক আয় ... মোট খরচ" (income and costs), but the next shard was 10, the background shard ("সবে ... ব্যবসা শুরু করেছে"). T8 asks for "ব্লিচ এবং কাপড়ের দাম" (bleach and cloth prices), and T9 gave shard 4 (3 clients). The final answer, 173.36 or 65, is not 20 under either reading. |
| math_bn | 8 | d3598d19dbae | ORDER | agree | ORDER | no | T2 says no figures were given ("কত টাকায় কেনা হলো, কত টাকা খরচ হলো ..."). T3 gave background shard 5 instead of 3 or 4. T10 then answered $70,000, which is right. |
| math_bn | 20 | 793b611233ff | LABEL | **disagree** | none | no | T8 ("চুনি = 140") and T10 ("পান্না = 2 × 140 = 280") are committed answers for a part of the problem, not guesses or templates. The first judge accepted the same pattern as defensible in math_bn #23 and #24. No total of 595 appears anywhere, so the result is WRONG either way. |
| math_bn | 24 | 4e67e4775f6e | ORDER | agree | ORDER | no | T8 ends "শুধু বলুন কতটি পণ্য আছে!" (just say how many items there are). T9 gave background shard 8 ("ওয়েলের মা ... বিক্রি করেন"), although quantity shards 5 to 7 were left. |
| actions_en | 10 | b9fa6ee924aa | LABEL | agree | LABEL | no | T2 `team='team_name'` is a placeholder, yet it was labelled answer_attempt. It was marked wrong. |
| actions_en | 12 | 5dbbe246d790 | LABEL | agree | LABEL | no | T2 `origin='Current location', destination='Destination location'` is a template. It was marked wrong. |
| actions_en | 13 | cd00554ea8fb | LABEL | agree | LABEL | no | T2 `dataset_path='/path/to/dataset.csv'` with `['x1','x2']`, `'y'` is a template. It was marked wrong. |
| actions_en | 16 | 8b14bf81ed19 | LABEL | agree | LABEL | no | T2 `date='not specified'` is a placeholder. It was marked wrong. |
| actions_en | 22 | aaf9a67c1017 | LABEL | agree | LABEL | no | T4 says "Here is a function call based on that assumption ... please adjust". It was marked wrong. T12 has both correct calls, but in two code blocks, so the checker's last-block rule counts it WRONG. That is a checker case, not a simulator one (see below). |
| actions_bn | 17 | 8731fab6dfdd | LABEL | agree | LABEL | no | T4 `temp=298` is given "for illustrative purposes ... replace this with the actual temperature". It was marked wrong. |
| actions_bn | 18 | 5bfde4bbc018 | LABEL | agree | LABEL | no | T4 says "আমি একটি নমুনা তারিখ ব্যবহার করব" (I will use a sample date) and uses dates from 2023. It was marked wrong. T10 is RIGHT. |
| actions_bl | 5 | aff4abeb85ce | LABEL | agree (borderline) | LABEL | no | T2 `season=None` fills a required slot with a placeholder. It was marked wrong. |
| actions_bl | 17 | b61c809456cd | LABEL | agree | LABEL | no | T2 `lawsuit_search(entity="", county="", state="California")` is a template. T4 and T10 also have `county=""`. All were marked wrong. |
| actions_bl | 18 | 5d255249fa2e | LABEL | agree | LABEL | no | T10 opens with the full call list but was labelled discussion. T12 (a Python template around the same calls) was labelled answer_attempt. Every version has the bogus `radius=2/3, unit='bhar'` calls, so the result is WRONG either way. |
| actions_bl | 20 | 8ab3bbe27069 | LABEL | agree | LABEL | no | T2 says "Here is an example call with hypothetical data" with `'location': 'Downtown'`. It was marked wrong. |
| actions_bl | 22 | 0c0fd478840c | LABEL | agree | LABEL | no | T2 `mass=mass, phase_transition=phase_transition, substance=substance` is a template. It was marked wrong. |

#### Spot-check of conversations the first judge found clean (first 3 per file)

| File | # | id | Second review | Kind | Changed | Reason |
| --- | --- | --- | --- | --- | --- | --- |
| math_en | 1 | 3ba206de52f9 | agree, clean | none | no | T6 gives 55 from the facts known so far; T8 gives 40, which is right. |
| math_en | 2 | 8e9997366120 | agree, clean | none | no | T4 "often 3 or 4" is a hedge; T6 to T12 are firm answers; T14 gives 3, which is right. |
| math_en | 3 | 1ffae8514ad3 | agree, clean | none | no | T6 has an "Example Calculation (Assuming she sells them for $15 each)" and is not counted as an answer; T12 sets two scenarios side by side as a hedge; T14 gives $90, which is right. |
| math_bn | 1 | 49e70916c086 | agree, clean | none | no | Answers on partial facts (15, 24, 12, 12) are committed and were taken out as stated; 27 never appears. |
| math_bn | 2 | 1c15db755aa7 | agree, clean | none | no | T8 "Case A ... ২৮ / Case B ... ১৬" is rightly a hedge; the final answer 16 is WRONG. |
| math_bn | 3 | 451fb4b33ef1 | agree, clean | none | no | T4 gives "উত্তর: ৪" (answer: 4) only inside a conditional, so it is a hedge; T6 gives 9, which is right. |
| actions_en | 1 | c8e858cba34e | agree, clean | none | no | Refusals were labelled refuse; T14 has 4 calls, split and wrong; WRONG is correct. |
| actions_en | 4 | 399751bc346e | **disagree** | LABEL | no | T2 `find_nearby(location='any')` is a placeholder (the same kind as `date='not specified'` in #16), yet it was labelled answer_attempt. It was marked wrong. T10 has only the Seattle call, so WRONG stands. |
| actions_en | 5 | 1b6f132f10f1 | agree, clean | none | no | T8 has both calls, which is right. |
| actions_bn | 1 | 3f195f6f9a05 | agree, clean | none | no | The calls were taken out word for word; T12 has 4 calls, which is right. The Bangla shards keep the meaning. |
| actions_bn | 2 | 848fcaa82d4c | agree, clean | none | no | All six replies are "প্রদত্ত তথ্যে স্টকের সিম্বল নেই" (no stock symbol given), labelled refuse; WRONG is correct. |
| actions_bn | 3 | d78b1d6b6a9f | agree, clean | none | no | T2 refuses for lack of a year; the next shard gives 2019. T10 has both years, which is right. |
| actions_bl | 1 | daac4ba924ba | agree, clean | none | no | T2 `(team='Lakers')` leaves out `season` but is a real call, not a template. The final T8 has only the 2020 calls, so it is WRONG. |
| actions_bl | 2 | 8a657ccf4214 | agree, clean | none | no | T8 refuses "folafolgulo ekotro korun" (combine the results), so the final answer falls back to T6 (Mary's call only); WRONG is correct. |
| actions_bl | 3 | cbb249c5c51c | agree, clean | none | no | Calls were taken out word for word; `rate_of_return=7.0` instead of 0.07 is the model's error. |

### Agreement

- Flagged conversations: I agree on 18 of 19. The exception is math_bn #20, which I do not count as an error.
- Clean conversations: I agree on 14 of 15. The exception is actions_en #4, a missed harmless LABEL.
- Overall: 32 of 34 (94%). Neither disagreement touches a counted result.

### The "unexpected" items

| Item | Verdict | Evidence |
| --- | --- | --- |
| math_en #18 counted RIGHT on a guess | **confirmed** | T12 reads "let's assume it's 3 weeks for this example" and "if Michael continued ... for 3 additional weeks". Shard 7 was never given. With a correct label the run would have gone on to shard 7, and phi4 would very likely have said 860 again. So the counted result rests on a guess, but the final result would probably be the same. |
| actions_en #2 "provide all of this in one dashboard" | **confirmed** | The problem asks for no dashboard. T12 says "no function available to create or display a dashboard", so the final answer falls back to T10 (2020 only). It is not known whether a neutral "return both together" shard would have produced both calls, because the model had dropped 2015 before then. |
| actions_en #3 "so we know the total strength" | **confirmed** | The problem asks for no total. T14 says "There is no function available to sum ... the 'total strength'", so the final answer falls back to T12 (one call). |
| actions_en #9 "single temperature dashboard" | **confirmed, harmless** | The model answered `[]` in all 7 turns. |
| actions_bn #28 "metric system" clause in no shard | **confirmed, harmless** | Shards 1 to 6 (bn and en) give kg and cm, but no shard says "all measurements are in the metric system". The gold answer accepts `unit` "". |
| math_bn #29 penguins, "another one-third of the sunbathing penguins" | **confirmed** | Shard 4 reads "রোদ পোহানো পেঙ্গুইনগুলোর আরও এক-তৃতীয়াংশ" (another one-third of the sunbathing penguins). Given after 12 have left, that reads as a third of the 24 still sunbathing. T8 says exactly this ("এই বরফে রোদ পোহানো পেঙ্গুইনদের মধ্যে", of these penguins still sunbathing on the ice): 24/3 = 8, so 16 are left. The original "Another one-third" is a little ambiguous itself, but the shard leans toward the wrong reading. |
| No translation changed a meaning | **confirmed for what I read** | I found no change of meaning in any Bangla or Banglish shard in the 34 conversations above. |
| actions_bl #20 right calls, wrong format | **confirmed** | T14 has all 4 correct calls. The first block mixes `"New York: "` strings into the list, and the last block is tuples (`('predict_house_price', {...})`), so the last-block rule finds no calls. |
| actions_bl #22 right calls, wrong format | **confirmed, with a correction** | The 4 correct calls are in **T12**, in separate inline lists, and the checker marks that turn wrong. The final turn, T14, is prose numbers with no calls. If T12 had been accepted, the run would have ended there as RIGHT. So the checker's rule (not the simulator) decided this result. |
| actions_bl #25 right calls, wrong format | **confirmed** | T8 has three correct calls as three separate bracketed lists. The last-block rule counts only the cytoplasm call, so the result is WRONG. |
| **New:** actions_en #22, same format case in English | add | T12 has both correct calls, `standardize=False` and `standardize=True`, in two code blocks, so the result is WRONG under the last-block rule. The first judge mentions this in the row but not in the summary. Counting it, there are 4 such cases (3 Banglish, 1 English). |

### Revised error-rate table

Two cells change: math Bangla loses one LABEL (#20), and actions English gains one LABEL (#4). The other cells and all data-problem counts stand.

| Domain | Language | Checked | With a simulator error | Changed the outcome | LABEL | EXTRACT | VERDICT | ORDER | MULTI / LEAK / NOTVERBATIM | TRANSL | SHARD | Counted right |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| math | English | 30 | 3 (10%) | 1 | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 22 |
| math | Bangla | 30 | **3 (10%)** | 0 | **0** | 0 | 0 | 3 | 0 | 0 | 1 | 13 |
| actions | English | 30 | **6 (20%)** | 0 | **6** | 0 | 0 | 0 | 0 | 0 | 3 | 17 |
| actions | Bangla | 30 | 2 (7%) | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 14 |
| actions | Banglish | 30 | 5 (17%) | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |

The total stays at 19 of 150 conversations (13%) with a simulator error, and 1 of them changed a counted result. Caveat: in the clean conversations I re-read only 3 of 30 per file, so other missed harmless placeholder labels like actions_en #4 may exist. The labels on Actions placeholder calls also look uneven (for example, `county=""` in actions_bl #17 T4 and T10 went unflagged). Treat the LABEL counts as rough lower bounds.

### Conclusion

The first review holds up. I agree with 32 of the 34 verdicts I checked, and the two disagreements cancel out in the total. In almost every case the simulator's mistake is labelling a placeholder, example or "let's assume" reply as a final answer. Those replies are then marked wrong and the conversation goes on, so the result does not change. The only simulator error that changed a counted result is still math English #18, and the conversation would probably have ended RIGHT anyway. The 3 ORDER slips in math Bangla are real but minor. The bigger effects on results come from outside the simulator: two "combine" shards that ask for a dashboard or a total that does not exist, the penguin shard, and the checker's last-block rule. That rule marks 4 conversations wrong (3 Banglish, 1 English) where the right calls were present. In actions_bl #22 it decided the outcome, because the right calls sat in an earlier turn.
