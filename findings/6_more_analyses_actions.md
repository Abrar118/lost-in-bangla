# Analyses 1-4: Actions/Function Calls (04d items 9-12)

Made by scripts/analysis_04d.py from the main logs (gemma4-12b, llama3.1-8b, phi4, gpt-oss-20b). Counting and scoring are the main table's: the script checked that its P matches actions_report.md in all 36 model x language x setting cells, and that its Delta matches too.
95% range: we reshuffled the problem list 10,000 times (problems resampled with replacement, seed 42, each problem's runs in every language kept together). These analyses show patterns that go together, not proof of cause. Unless stated, only SHARDED conversations are used. 'all models (pooled)' adds up the conversations of all models on the problems every model has.

## Analysis 1: how the model gets lost (SHARDED)

One row per measure and model. Shares are of conversations, except sticking (of wrong attempts that have a next attempt) and the two 'Final answer right' rows (of conversations with that kind of first attempt). Reply growth = total last-reply tokens / total first-reply tokens. Difference in points for shares. Count = conversations (English / other language) behind the row; for sticking, wrong attempts. These ranges are not corrected for the number of measures, so read single rows with care.

### English vs Bangla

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

### English vs Banglish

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

## Analysis 2: language drift (visible replies, thinking text excluded)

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

### Hand check of the labels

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

## Analysis 3: token cost

### Tokens per word, each model's own tokeniser (all shard texts of every problem)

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

### Replies and context, English vs Bangla (SHARDED)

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

### Replies and context, English vs Banglish (SHARDED)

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

### Does a problem's token ratio go with its own Delta?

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

### Model level (described, not tested)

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

## Analysis 4: one overall test (conditional logistic regression)

A test that compares each problem only with itself, so easy and hard problems don't blur the result. Data: CONCAT and SHARDED conversations in English and the other language, one row per conversation, right or wrong scored as in the main table. Terms: language, sharded, and language x sharded. The language x sharded term is the test. It is shown as an odds ratio (odds = right answers per wrong answer): below 1 means splitting cuts the odds of a right answer more in the other language than in English, the same direction as Delta above 0. Problems that are all right or all wrong in every row carry no information and drop out. 95% range: problems resampled 10,000 times (not the model's own error bars, since runs of the same problem are not independent). The estimate comes from statsmodels ConditionalLogit; the resampling refits the same model with a fast exact fit that the script checks against statsmodels on the real data. p (Holm) corrects for the per-model rows of one language.

### English vs Bangla

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Bangla (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 105 | 20 | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.01) | 2.01 | 0.33 to 32.09 (346 of 10000 resamples did not converge) | can't tell | 0.403 | 0.403 | 0.4 (-7.8 to 8.6) | can't tell | yes |
| llama3.1-8b | 105 | 3 | 0.20 (0.10 to 0.35) | 0.11 (0.07 to 0.19) | 0.57 | 0.31 to 1.11 | can't tell | 0.095 | 0.286 | 13.7 (4.0 to 23.8) | Bangla loses more | no: both shown, see note |
| phi4 | 105 | 0 | 0.23 (0.15 to 0.35) | 0.17 (0.11 to 0.25) | 0.76 | 0.50 to 1.15 | can't tell | 0.191 | 0.381 | 11.4 (4.4 to 18.5) | Bangla loses more | no: both shown, see note |
| gpt-oss-20b | 105 | 4 | 1.05 (0.72 to 1.53) | 0.32 (0.21 to 0.49) | 0.31 | 0.20 to 0.47 | splitting hurts more in Bangla | 0.000 | 0.000 | 18.7 (11.2 to 26.1) | Bangla loses more | yes |
| all models (pooled) | 420 | 27 | 0.21 (0.15 to 0.28) | 0.13 (0.09 to 0.17) | 0.61 | 0.47 to 0.79 | splitting hurts more in Bangla | 0.000 | (pooled, not adjusted) | 11.0 (7.0 to 15.0) | Bangla loses more | yes |

### English vs Banglish

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Banglish (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 105 | 15 | 0.00 (0.00 to 0.01) | 0.02 (0.01 to 0.05) | 8.65 | 2.42 to 113.52 (193 of 10000 resamples did not converge) | splitting hurts less in Banglish | 0.001 | 0.002 | -5.3 (-14.7 to 3.8) | can't tell | no: both shown, see note |
| llama3.1-8b | 105 | 2 | 0.20 (0.11 to 0.35) | 0.12 (0.06 to 0.21) | 0.61 | 0.28 to 1.34 | can't tell | 0.219 | 0.219 | -1.5 (-11.2 to 8.2) | can't tell | yes |
| phi4 | 105 | 0 | 0.20 (0.12 to 0.32) | 0.03 (0.01 to 0.04) | 0.13 | 0.06 to 0.26 | splitting hurts more in Banglish | 0.000 | 0.000 | 13.1 (3.4 to 22.7) | Banglish loses more | yes |
| gpt-oss-20b | 105 | 2 | 1.05 (0.71 to 1.55) | 0.18 (0.11 to 0.27) | 0.17 | 0.10 to 0.28 | splitting hurts more in Banglish | 0.000 | 0.000 | 34.1 (25.0 to 42.9) | Banglish loses more | yes |
| all models (pooled) | 420 | 19 | 0.20 (0.15 to 0.27) | 0.12 (0.09 to 0.16) | 0.61 | 0.44 to 0.82 | splitting hurts more in Banglish | 0.001 | (pooled, not adjusted) | 10.1 (5.1 to 15.2) | Banglish loses more | yes |

Groups = problems (pooled: problem x model). 'Splitting' columns: how much splitting changes the odds of a right answer in each language (below 1 = fewer right answers when split). Language x sharded = the second divided by the first. Agree? compares this test's reading with Delta's reading in the main report; where they differ, the two measure the loss on different scales (odds vs points) and both are reported.

