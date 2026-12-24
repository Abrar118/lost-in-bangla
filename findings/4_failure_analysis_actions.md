# Why conversations fail: Actions/Function Calls

Made by scripts/failure_analysis.py from the saved logs. Points are percentage points. Brackets: 95% range (problems resampled 10,000 times). The kinds are read by rule from the logs, so they describe how a conversation failed; they do not prove the cause.

## 1. How split (SHARDED) conversations end, % of conversations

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

## 2. Which kinds of failure make up the loss and Delta (all models)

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

## 3. Delta on problems the model can already do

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

## 4. Two parts of the loss, from RECAP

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
