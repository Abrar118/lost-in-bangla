# Main runs report (04d tasks 1, 2, 3, 5)

Checker: ours, with the fallback for empty extractions (section 6). Includes the 5 fixed Bangla questions (FULL rerun).

## 1. Main table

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

## 2-3. Losses (CONCAT - SHARDED, points) and Delta = L_LANG - L_EN, with 95% ranges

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

## 5. Share of the score lost, (CONCAT - SHARDED) / CONCAT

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

## 6. Checker fallback (empty extractions read from the last reply)

| Model | Empty extractions | Fallback found an answer | Of those, right |
| --- | --- | --- | --- |
| gemma4-12b | 45 | 15 | 10 |
| llama3.1-8b | 260 | 9 | 1 |
| phi4 | 499 | 24 | 13 |
| gpt-oss-20b | 242 | 120 | 84 |

## 7. Replies without an answer, per language (all counted as wrong answers; not parsing errors, checked on gpt-oss 2026-12-08)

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

## 8. SNOWBALL: gain over SHARDED on the same 30 problems (points, 95% range)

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

## 9. Cut-off replies per language (the reply hit the token limit, finish_reason "length")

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

## 10. How often the two checkers disagree, on the same text the main table scores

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

## 11. FULL - CONCAT gap per language, a check on the shard translations (points, 95% range)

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

## 12. RECAP: gain over SHARDED (points, 95% range)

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
