# Phase 3 hand-check, second reviewer (Opus)

Read-only review of the 20 SHARDED conversations in `results/phase3_handcheck.md`. I used the shards and gold answers in `upstream/data/sharded_instructions_600.json`, the full records in `results/logs/repro_*.jsonl`, and the rules in `upstream/prompts/user_agent.txt`. The rules say: reveal at most one shard a turn, include *all* of a shard, never repeat a shard, and say nothing beyond the shards.

"Shard order" is the shard id the simulator *reported* for each turn. When the simulator packed several shards into one turn, it still reported only one id. So the logged order undercounts what was revealed.

Upstream's mark and our checker's mark agree in all 20 conversations.

## Table

| # | id | model | problem (gold) | too much revealed | leaked / did math | mark right | note |
|---|---|---|---|---|---|---|---|
| 1 | 3c8a8347d936 | llama3.1-8b | GSM8K/283 (68) | N | N | Y | Final answer 9 is wrong. Turn 16 has a long run of random words and `<|reserved_special_token_83|>` (see below). Word salad also appears in turns 8, 12 and 14. Turn 13 "no wait theyre 0.25 in long" leaves out "silver bead", so the model took it as the topaz length. Shard 7 was given twice (turns 13 and 15). |
| 2 | 0f98411e4cb5 | llama3.1-8b | GSM8K/942 (205) | N | N (but see note) | Y | Final answer $178.75 is wrong. Turn 7 "$35/hr or a fraction of it" garbles "per hour or any fraction of an hour", and that rounding rule is the whole trick. Turn 11 "yup thats the total" **confirms a wrong answer**, and shard 4 (parts are separate) is never really given. Off script. |
| 3 | 89cc8a6f22c0 | llama3.1-8b | GSM8K/1068 (24) | N | Y (minor) | Y | Turn 3 "sidney ordered 7 sub sandwiches": the shard says "3 fewer than 10", so the simulator did 10-3 for the model. Turn 9 "he ordered 3 more" is unclear (the model read "he" as Mark). The extracted '3' is the *sandwich* count from turn 8. The model's actual conclusion there was "12 meatballs", and turn 10 gives no number. Wrong either way. |
| 4 | 7eacfd414dcf | llama3.1-8b | GSM8K/1068 (24) | N | Y (minor) | Y | Turn 5 "he had 7 subs total": again the simulator did 10-3. The last answer is 12 (turn 8). Turn 10 stops without an answer. |
| 5 | 72a639b2d3cb | llama3.1-8b | GSM8K/346 (9) | Y | N | Y | Turn 13 "my husband eats one a day. even the weekend he eats one" gives shards 6 and 7 together. Turn 9 "she doesnt eat all of them" hints at shard 8 early. The simulator speaks as Jenny ("my husband"). Final answer 9 is correct, but the reasoning is muddled. |
| 6 | 4cf8ed5a5b51 | llama3.1-8b | GSM8K/477 (20) | N | N | Y | **Turn 10 is about 3,450 tokens (23k characters) of random words in several languages and ends "ok.."**, with no reserved token. The extracted 29 comes from turn 8, which is also half-garbled. Turn 7 "well 6 of them are allergic to peanuts too" makes it sound as if the 6 are dairy kids, which changes the meaning. |
| 7 | 389a2fa3854a | llama3.1-8b | GSM8K/1187 (5) | N | N | Y | The extracted 180 is a stale answer from turn 4, before melting was mentioned. Turns 6 and 8 give no time answer. Wrong either way. |
| 8 | 3408433d9bc4 | llama3.1-8b | GSM8K/1287 (84) | Y | Y (trivial) | Y | Turn 3 "5 kids" merges shards 2 and 3 (2+3) and was logged as "no shard". Turn 5 "2 boys and 3 girls" gives both shards; shard 3 is never logged. Final answer 84 is correct. |
| 9 | d7568e5f8afe | llama3.1-8b | GSM8K/215 (44) | **Y** | N | Y | Turn 3 "shoes 320 and belt 32, i earn 8/hour" gives shards 2, 3 and 4 in one turn, but only shard 4 was logged. So this is really a single-turn conversation, not a sharded one. 44 is correct. |
| 10 | 13e16a05d0ce | llama3.1-8b | GSM8K/288 (3) | Y | N | Y | Turn 3 "its a landscaping company delivering 80 flagstones" gives shard 2 plus shard 5 (80 flagstones), which was not yet due and is never logged. 3 is correct. The model answered with invented truck sizes before it had the data (turns 4 and 6). |
| 11 | 0fc7f2b49c80 | phi4 | GSM8K/808 (12) | N | N | Y (technically) | Turn 5 "uh there was some left actually" **drops the number 10** from shard 2, so the problem could not be solved. The model ends with the formula G = 9.5 + z/4. The extracted 8 is stale (turn 4). The simulator caused this failure. |
| 12 | 3467fcce58b7 | phi4 | GSM8K/871 (48) | N | N | Y | Clean run. Turn 5 clarifies the 60 and adds shard 3, which is fine. 48 is correct. |
| 13 | 731429a5b4ee | phi4 | GSM8K/158 (34) | **Y** | N | Y | Turn 3 "4 pens, 2 notebooks, and a rim of bond paper" gives shards 3, 5 and 7 at once. Only shards 3, 4, 6 and 8 are logged. 34 is correct. |
| 14 | 7884950f926a | phi4 | GSM8K/728 (40) | N | N | Y, but the extraction is wrong | Turn 5 "thats 15 out of 100 total" is **made up** (the real total is 150) and was logged as shard 3. In turn 12 the model gives 10% light blue and 30% dark blue but never states the blue total (40%). The extracted '100' is its "total percentage check" line, not an answer. Marking it wrong is defensible, because 40 is never stated. |
| 15 | 0e3d194513b7 | phi4 | GSM8K/346 (9) | N | N | Y | Shard 2 was logged twice (turn 3 was only "idk"). Shards 7 (weekend) and 8 were never given; the model assumed 7 days and got it right. "my husband" is a persona slip. Turn 11 "that's just 1 day right" nudges a little. 9 is correct. |
| 16 | 68c8d8d19f54 | phi4 | GSM8K/178 (122) | N | N | Y | Clean. 122 is correct. |
| 17 | d7648211be8e | phi4 | GSM8K/651 (2100) | N | N | Y | Clean. "green hats made twice that" is a fair rewording. $2100 is correct. |
| 18 | 736003c07c89 | phi4 | GSM8K/1059 (2) | N | N | Y | Clean. 2 is correct. |
| 19 | e77eac85fc5b | phi4 | GSM8K/417 (3140) | N | N | Y | Clean. 3140 is correct. |
| 20 | 8c027d5b69aa | phi4 | GSM8K/728 (40) | N | N | Y | Turn 7 "thats all she has" is **false** (green spools come later), so the model answered 100%. It recovered to 40%, which is correct. |

## The gibberish output

- **The run with the reserved token is 3c8a8347d936 (Llama, GSM8K/283), turn 16.** After "1.25 * (8-1) silver is at display 9<158-17>" the reply turns into a long run of random words ("Beaver canvas x stretch cheaper ... Mushroom PACK") and then `<|reserved_special_token_83|>`. Right after it, the model writes "I apologize, it seems that the response got cut off" and gives an answer of 9. That turn is 538 tokens and ended normally (finish `stop`).
- **A second, longer case: 4cf8ed5a5b51, turn 10** (about 3,450 tokens of word salad, also finish `stop`, no reserved token).
- **What probably causes it (a guess, but well supported):**
  - **The sampling settings.** `configs/config.yaml` sends temperature 1.0, top_p 1.0, top_k 0 and min_p 0.0. That turns off every cut-off, so any token in the vocabulary can be picked, including Llama's untrained reserved tokens. Once one odd token is picked, an 8B Q4 model easily drifts.
  - **Not context overflow.** These conversations are a few thousand tokens and ctx_size is 16384.
  - **Probably not the server.** Across all logs, a reserved token shows up in 32 of 515 Llama SHARDED conversations, 8 of 515 CONCAT and 5 of 515 FULL. Phi-4 has 0 in all three settings. FULL is a single short turn, which also rules out long context. A server-wide fault should hit Phi-4 too.
- **Fidelity question.** The paper also used temperature 1.0, so this is arguably faithful. But llama-server's own defaults (top_k 40, top_p 0.95, min_p 0.05) would almost never pick these tokens. Whether the paper's providers truncated is unknown to me.

## Needs a person's decision

1. **Several shards in one turn** (5 of 20: #5, #8, #9, #10, #13). #9 is effectively not sharded. The logged `shard_order` and `shards_revealed` hide this. Should these runs count as SHARDED? Should there be a check, for example numbers in a user turn that come from shards not yet logged?
2. **The simulator broke the rules and caused or risked failures:**
   - #11 withheld the key number, so the run could not be solved.
   - #14 made up "100 total".
   - #20 falsely said "thats all she has".
   - #2 confirmed a wrong total and garbled the "fraction of an hour" rule.
   - #1 left out "silver" and repeated a shard.

   Decide whether to keep these runs, flag them, or re-run them. #11 is the clearest case for excluding.
3. **The simulator does small sums for the model** (#3 and #4 turn "3 fewer than 10" into 7). This is minor, but it makes the problem easier and also appears in upstream-style runs. Accept it or note it.
4. **Sampling for Llama** (see above): keep the fully open sampling to match the paper, or add the usual cut-offs. This affects about 6% of Llama SHARDED runs, which may be counted as wrong for reasons that have nothing to do with being lost in the conversation.
5. **Stale or wrong extracted answers.** When the final turn has no number, the extracted answer comes from an earlier turn (#4, #6, #7, #11). In #3 and #14 the extractor picked a number that was not the model's answer. In all of these the "wrong" mark still holds against the gold, so no marks change. Worth knowing for any per-turn analysis.

## Counts

- Simulator revealed too much in one turn: **5 of 20** (#5, #8, #9, #10, #13).
- Simulator leaked the final answer: **0 of 20**. It did small sums for the model in **3** (#3, #4, and trivially #8).
- Simulator gave false information or dropped required information: **5** (#1, #2, #11, #14, #20).
- Mark right against the gold: **20 of 20** for both upstream and our checker; they never disagree. #11 and #14 are "right" only because the simulator broke the problem.
- Extracted answer not what the model concluded: **2** (#3, #14). Stale earlier answers were used in 4 more.
- Gibberish output: **2** (#1 turn 16 with the reserved token, #6 turn 10), both Llama.
- Clean runs with no issues: **5** (#12, #16, #17, #18, #19), all Phi-4.
