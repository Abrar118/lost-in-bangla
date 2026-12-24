# Analyses 1-4: math (04d items 9-12)

Made by scripts/analysis_04d.py from the main logs (gemma4-12b, llama3.1-8b, phi4, gpt-oss-20b). Counting and scoring are the main table's: the script checked that its P matches main_report.md in all 36 model x language x setting cells, and that its Delta matches too.
95% range: we reshuffled the problem list 10,000 times (problems resampled with replacement, seed 42, each problem's runs in every language kept together). These analyses show patterns that go together, not proof of cause. Unless stated, only SHARDED conversations are used. 'all models (pooled)' adds up the conversations of all models on the problems every model has.

## Analysis 1: how the model gets lost (SHARDED)

One row per measure and model. Shares are of conversations, except sticking (of wrong attempts that have a next attempt) and the two 'Final answer right' rows (of conversations with that kind of first attempt). Reply growth = total last-reply tokens / total first-reply tokens. Difference in points for shares. Count = conversations (English / other language) behind the row; for sticking, wrong attempts. These ranges are not corrected for the number of measures, so read single rows with care.

### English vs Bangla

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

### English vs Banglish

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

## Analysis 2: language drift (visible replies, thinking text excluded)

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

### Hand check of the labels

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

## Analysis 3: token cost

### Tokens per word, each model's own tokeniser (all shard texts of every problem)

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

### Replies and context, English vs Bangla (SHARDED)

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

### Replies and context, English vs Banglish (SHARDED)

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

### Does a problem's token ratio go with its own Delta?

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

### Model level (described, not tested)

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

## Analysis 4: one overall test (conditional logistic regression)

A test that compares each problem only with itself, so easy and hard problems don't blur the result. Data: CONCAT and SHARDED conversations in English and the other language, one row per conversation, right or wrong scored as in the main table. Terms: language, sharded, and language x sharded. The language x sharded term is the test. It is shown as an odds ratio (odds = right answers per wrong answer): below 1 means splitting cuts the odds of a right answer more in the other language than in English, the same direction as Delta above 0. Problems that are all right or all wrong in every row carry no information and drop out. 95% range: problems resampled 10,000 times (not the model's own error bars, since runs of the same problem are not independent). The estimate comes from statsmodels ConditionalLogit; the resampling refits the same model with a fast exact fit that the script checks against statsmodels on the real data. p (Holm) corrects for the per-model rows of one language.

### English vs Bangla

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Bangla (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 100 | 45 | 0.19 (0.04 to 0.55) | 0.35 (0.17 to 0.64) | 1.80 | 0.66 to 8.26 (21 of 10000 resamples did not converge) | can't tell | 0.256 | 1.000 | 1.2 (-5.2 to 7.6) | can't tell | yes |
| llama3.1-8b | 100 | 0 | 0.23 (0.16 to 0.33) | 0.30 (0.20 to 0.46) | 1.32 | 0.79 to 2.21 | can't tell | 0.290 | 1.000 | -7.0 (-15.6 to 1.6) | can't tell | yes |
| phi4 | 100 | 2 | 0.06 (0.02 to 0.14) | 0.07 (0.04 to 0.12) | 1.15 | 0.53 to 3.30 | can't tell | 0.714 | 1.000 | 15.2 (5.8 to 24.2) | Bangla loses more | no: both shown, see note |
| gpt-oss-20b | 100 | 28 | 0.10 (0.05 to 0.18) | 0.12 (0.05 to 0.23) | 1.18 | 0.51 to 2.62 | can't tell | 0.703 | 1.000 | 5.2 (-2.2 to 12.4) | can't tell | yes |
| all models (pooled) | 400 | 75 | 0.13 (0.08 to 0.21) | 0.18 (0.13 to 0.24) | 1.35 | 0.93 to 2.00 | can't tell | 0.110 | (pooled, not adjusted) | 3.6 (-0.5 to 7.8) | can't tell | yes |

### English vs Banglish

| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, Banglish (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemma4-12b | 100 | 20 | 0.23 (0.05 to 0.59) | 0.52 (0.33 to 0.82) | 2.29 | 0.90 to 10.10 (21 of 10000 resamples did not converge) | can't tell | 0.078 | 0.311 | 1.2 (-6.8 to 9.2) | can't tell | yes |
| llama3.1-8b | 100 | 0 | 0.21 (0.13 to 0.31) | 0.40 (0.16 to 0.91) | 1.90 | 0.71 to 4.91 (2 of 10000 resamples did not converge) | can't tell | 0.191 | 0.574 | -23.2 (-30.2 to -16.2) | Banglish loses less | no: both shown, see note |
| phi4 | 100 | 0 | 0.06 (0.01 to 0.14) | 0.05 (0.00 to 0.17) | 0.85 | 0.00 to 5.46 (1264 of 10000 resamples did not converge) | can't tell | 0.836 | 1.000 | -24.4 (-32.8 to -15.8) | Banglish loses less | no: both shown, see note |
| gpt-oss-20b | 100 | 4 | 0.13 (0.06 to 0.21) | 0.14 (0.08 to 0.23) | 1.08 | 0.51 to 2.50 | can't tell | 0.842 | 1.000 | 12.2 (3.4 to 21.2) | Banglish loses more | no: both shown, see note |
| all models (pooled) | 400 | 24 | 0.14 (0.08 to 0.22) | 0.31 (0.23 to 0.41) | 2.27 | 1.50 to 3.67 | splitting hurts less in Banglish | 0.000 | (pooled, not adjusted) | -8.6 (-13.2 to -4.0) | Banglish loses less | yes |

Groups = problems (pooled: problem x model). 'Splitting' columns: how much splitting changes the odds of a right answer in each language (below 1 = fewer right answers when split). Language x sharded = the second divided by the first. Agree? compares this test's reading with Delta's reading in the main report; where they differ, the two measure the loss on different scales (odds vs points) and both are reported.

