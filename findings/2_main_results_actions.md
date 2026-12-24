# Actions/Function Calls runs report (04d tasks 1, 2, 3, 5)

Checker: ours (upstream AST check on the calls, written as a [..] list, name(args) inside text, JSON, or one call per line; section 8 counts answers not in upstream's list format; Appendix A scores with upstream's strict format).

## 1. Main table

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

## 2-3. Losses (CONCAT - SHARDED, points) and Delta = L_LANG - L_EN, with 95% ranges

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

## 5. Share of the score lost, (CONCAT - SHARDED) / CONCAT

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

## 6. Checker fallback (empty extractions, last reply read; same rule as math)

| Model | Empty extractions | Right when the last reply is read |
| --- | --- | --- |
| gemma4-12b | 49 | 0 |
| llama3.1-8b | 4 | 0 |
| phi4 | 7 | 0 |
| gpt-oss-20b | 519 | 0 |

## 7. Replies without an answer, per language (all counted as wrong answers; not parsing errors, checked on gpt-oss 2026-12-08)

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

## 8. Format slips per language (calls not written as upstream's plain [..] list; our checker still reads them)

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

## Appendix A. Strict-format sensitivity check: upstream's own rule (the whole answer must parse as one [..] list of calls)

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

### Delta under upstream's strict format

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

## 9. Cut-off replies per language (the reply hit the token limit, finish_reason "length")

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

## 10. How often the two checkers disagree, on the same text the main table scores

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

## 11. FULL - CONCAT gap per language, a check on the shard translations (points, 95% range)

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

## 12. RECAP: gain over SHARDED (points, 95% range)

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
