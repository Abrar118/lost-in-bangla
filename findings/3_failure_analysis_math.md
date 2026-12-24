# Why conversations fail: math

Made by scripts/failure_analysis.py from the saved logs. Points are percentage points. Brackets: 95% range (problems resampled 10,000 times). The kinds are read by rule from the logs, so they describe how a conversation failed; they do not prove the cause.

## 1. How split (SHARDED) conversations end, % of conversations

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

## 2. Which kinds of failure make up the loss and Delta (all models)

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

## 3. Delta on problems the model can already do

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

## 4. Two parts of the loss, from RECAP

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

## 5. Facts missing from the final reply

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
