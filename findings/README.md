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
