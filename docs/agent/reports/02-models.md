# Checkpoint 2 report: models, speed, memory, time estimate

Written 2026-11-29 on the Mac (M5 Pro, 24 GB). **Not finished:** the desktop (simulator) timing is still to do. See section 6.

Raw numbers are in `results/phase2/` on the Mac (not in git): `speed_*.jsonl`, `parallel.json`, `toklimit_*.jsonl`, `estimate.json`. The test scripts are `scripts/bench_speed.py`, `scripts/bench_parallel.py`, `scripts/bench_tokenlimit.py`.

## 1. The model files

| Model | File | Quant | Licence | SHA256 matches Hugging Face |
| --- | --- | --- | --- | --- |
| Llama-3.1-8B-Instruct | `~/models/lost-in-bangla/llama3.1-8b/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf` (4.92 GB) from `bartowski/Meta-Llama-3.1-8B-Instruct-GGUF` | Q4_K_M | Llama 3.1 Community Licence (accepted by the user 2026-11-28) | yes |
| Phi-4 (14B) | `~/models/lost-in-bangla/phi4/phi-4-Q4_K_M.gguf` (9.05 GB) from `bartowski/phi-4-GGUF` | Q4_K_M | MIT | yes |
| Gemma 4 12B | `Thesis/models/gemma4/gemma-4-12B-it-Q4_K_M.gguf` (7.66 GB), already on disk | Q4_K_M | not checked yet | same hash on both machines |
| gpt-oss-20b | `~/models/lost-in-bangla/gpt-oss-20b/gpt-oss-20b-MXFP4.gguf` (12.11 GB) from `ggml-org/gpt-oss-20b-GGUF` | MXFP4 (native) | Apache-2.0 | yes |

Microsoft's own Phi-4 repo has no Q4_K_M file, so Phi-4 comes from a well-known converter (bartowski). Full hashes are in `STATE.md` and `configs/config.yaml`.

## 2. Speed and memory (Mac, one conversation at a time, context 16,384)

Test: a prompt of about 2,000 tokens and a reply capped at 300 tokens, 3 runs each, English and Bangla. The text is made from repeated paragraphs (English: upstream's README; Bangla: eight paragraphs I wrote), so it checks speed, not quality. The prompt cache is off, so every run reads the whole prompt.

| Model | Memory added (GB) | Prompt speed EN / BN (tokens/s) | Reply speed EN / BN (tokens/s) |
| --- | --- | --- | --- |
| Llama-3.1-8B | 7.0 (peak 7.2) | 1,000 / 952 | 49.8 / 42.3 |
| Phi-4 | 12.3 (peak 13.0) | 538 / 468 | 26.6 / 24.4 |
| Gemma 4 12B (thinking off) | 8.6 (peak 8.8) | 598 / 614 | 28.1 / 28.8 |
| gpt-oss-20b | 12.1 (peak 12.4) | 1,198 / 1,341 | 78.3 / 80.8 |

- "Memory added" is the rise in wired memory (`vm_stat`) once the server is loaded, measured from a settled baseline of about 3.5 GB. The server process itself also holds 0.6 to 3.3 GB (`footprint`), which I did not add in. Peak was sampled every 2 seconds, so it may miss a short spike.
- Actual prompt sizes were 2,030 to 2,153 tokens (the test adds whole paragraphs until it reaches 2,000).
- Bangla is slower for Llama and Phi-4 per reply token. The bigger Bangla cost is not here: Bangla replies are much longer (section 4).
- The earlier "13.3 GB for Gemma" in `STATE.md` was the whole wired total (system included). The new 8.6 GB is the part Gemma added. They agree (8.6 + 3.5 = 12.1).
- All four fit on the Mac one at a time. The server must be stopped before the next one starts.

## 3. How many conversations at once (Mac)

Test: N requests at the same time, each about 2,000 tokens in and 300 tokens out (English). The server is started with N slots and N times the context. "Speed-up" compares the wall time with N requests done one after another, worked out from the single-request speeds above.

| Model | At once | Time for all | Speed-up | Memory added (GB) |
| --- | --- | --- | --- | --- |
| Llama-3.1-8B | 2 | 12.2 s | 1.33x | 8.7 (peak 9.2) |
| Llama-3.1-8B | 4 | 18.4 s | 1.76x | 14.1 |
| Gemma 4 12B | 2 | 22.5 s | 1.25x | 9.5 (peak 10.3) |
| Gemma 4 12B | 4 | 30.6 s | 1.84x | 11.2 |
| gpt-oss-20b | 2 | 8.5 s | 1.32x | 12.1 (peak 12.4) |
| gpt-oss-20b | 4 | 15.1 s | 1.48x | 13.5 (peak 14.0) |
| Phi-4 | 2 | 23.0 s | 1.31x | 15.9 (peak 16.5) |
| Phi-4 | 4 | not tested | | would not fit at full context (guess from model size) |

- Running 4 at once gives roughly 1.5 to 1.8 times the speed, not 4 times. The runner already has `--workers`; it must match the server's slot count.
- Phi-4 at 2 at once already adds 16 GB. That is too heavy for a 24 GB Mac if anything else is open. Use 1 worker for Phi-4 unless the context per conversation is cut (not tested).
- **The simulator is the other limit.** It runs one request at a time (np = 1). I could not test more slots on it (section 6).

## 4. Token limit check (first at 4,096 tokens, then 8,192)

Test: 8 upstream math problems as FULL prompts, English and Bangla, 2 samples each (32 replies per model), with the real settings. **The Bangla problems are my own translations, made only for this check.** They are not MGSM-Rev2 and are not the dataset.

| Model | Replies cut off | Longest reply EN / BN (tokens) | Average reply EN / BN (tokens) |
| --- | --- | --- | --- |
| Llama-3.1-8B | 0 of 32 | 1,963 / 1,286 | 312 / 653 |
| Phi-4 | 0 of 32 | 427 / 1,487 | 267 / 994 |
| Gemma 4 12B (thinking off) | 0 of 32 | 526 / 507 | 299 / 322 |
| gpt-oss-20b, reasoning **high**, limit 4,096 (thinking text counted) | **3 of 32** (1 English, 2 Bangla) | 4,096 (cut) / 4,096 (cut) | 863 / 1,359 |
| gpt-oss-20b, reasoning **high**, limit **8,192** | 0 of 32 | 2,743 / 2,801 | 878 / 1,186 |
| (for comparison: gpt-oss, reasoning medium, limit 4,096) | 0 of 32 | 725 / 756 | 379 / 510 |

- **Llama, Phi-4 and Gemma: nothing was cut off at 4,096.** The longest reply was 1,963 tokens. It is not a proof for the full dataset; the pilot (04b) re-checks the cut-off rate on real problems.
- **Bangla replies are longer** for Llama (about 2.1x) and Phi-4 (about 3.7x), so Bangla costs more time and tokens. Gemma and gpt-oss stay about the same.
- A rough check (the right number appears at the end of the reply) found the answer in only **4 of 16** Bangla replies for Llama, and 14 of 16 for Phi-4, 16 of 16 for Gemma, 15 of 16 for gpt-oss. This is rough and my Bangla may be imperfect, so it says nothing about real accuracy. It is a hint that Llama may do badly in Bangla, which the pilot will measure properly.
- **gpt-oss at high reasoning writes 2 to 2.3 times as many tokens as at medium** (average 878 / 1,186 against 379 / 510, English / Bangla). At the old 4,096 limit 3 of 32 replies were cut off (9%), which is above the 1% rule in `04b-pilot.md`. So I **raised `tested_max_tokens` to 8,192** and repeated the check: 0 of 32 cut off, longest 2,801 tokens. gpt-oss thinking text counts toward this limit. The other three models never came near 4,096, so the higher limit does not change them.
- The switch works: on one easy problem gpt-oss wrote about 207 tokens at low, 455 at medium and 466 at high (3 samples each). gpt-oss is now set to **medium** in `configs/config.yaml` (see section 7).

## 5. Time estimate (5 SHARDED runs, gpt-oss at medium)

**How I worked it out** (all of it a guess built on measured parts; the real times may differ a lot):
- Time per conversation = (reply tokens ÷ reply speed) for the tested model + (number of simulator calls × time per call).
- Reply tokens: the average FULL reply per model and language from section 4. SHARDED turns are assumed to be as long (upper case). In the Llama smoke test SHARDED replies were about 55% as long, so I also give a lower case with 55% and 4.5 turns.
- SHARDED turns: 5.7 per conversation (the average number of shards in upstream's 103 math problems; the conversation stops early on a right answer, so this is an upper bound).
- Simulator: 2.2 calls per turn (from the smoke test) and 1.8 seconds per call. The 1.8 seconds is **not measured directly**; it is worked out from the smoke-test time minus Llama's reply time. For Bangla I multiplied the simulator time by 1.5 (a guess).
- "One at a time" adds the tested-model and simulator time. "With parallel" assumes the Mac runs 4 conversations at once (speed-ups from section 3: 1.31 for Phi-4, which was tested at 2) and the simulator keeps up, and takes the larger of the two. That is a best case.
- Counts: Phase 3 = Llama and Phi-4, English, 103 problems, FULL and CONCAT and SHARDED, 5 runs each. Pilot = 4 models × 50 Bangla FULL × 3 runs. Noise run = 600 conversations for one model. Main = **all 4 models**, English and Bangla, FULL, CONCAT and SHARDED, 5 runs, **100 problems**, plus SNOWBALL on 30 problems × 5 runs (counted like SHARDED). If the pilot drops a model, the main part gets shorter.

Hours of running, as "one at a time / with parallel". Upper case first, lower case in brackets.

| Part | Hours |
| --- | --- |
| Phase 3 (reproduce) | 26.5 / 13.1 (17.5 / 7.8) |
| Pilot (4 models, Bangla FULL) | 3.6 / 2.1 |
| Noise run (one model) | 5.9 to 17.0 / 2.5 to 11.0 (lower case: 3.9 to 9.6 / 2.0 to 5.8) |
| **Main, 100 problems, all 4 models** | **189 / 96 (118 / 54)** |
| Main, 200 problems (only if 04b says so) | 342 / 174 (217 / 100) |

**Your schedule:** one session of about 6 to 7 hours in the day and one of 7 to 8 hours at night, so about 14 hours a day.

| Plan (100 problems, all 4 models, 5 runs) | Hours with parallel | Days at 14 hours a day |
| --- | --- | --- |
| Main runs only | 54 to 96 | about 4 to 7 |
| Everything (Phase 3, pilot, noise run, main) | 66 to 122 | about 5 to 9 |

One at a time (no parallel) takes about 1.7 to 2 times as long. For 200 problems the main runs alone take about 100 to 174 hours with parallel (about 7 to 12.5 days).

- **Main runs dominate.** The Mac model is the bottleneck, not the simulator.
- **Phi-4 in Bangla is the slowest**, because of its long Bangla replies (average 994 tokens).
- Dropping a model at the pilot (04b keeps a model only if its accuracy is at least 30%) saves the most time.
- **A stopped session is safe.** The runner skips finished conversations. Conversations that were running at the moment of stopping are redone. Both machines must stay awake all night (sleep settings), which is outside the repo, so I will ask before touching them.

## 6. What is not done

1. **Simulator timing over the network.** The desktop was off after the smoke test. I need it on to time one full simulator turn (user reply + answer check) and to measure its speed on Bangla text. The 1.8 s per call above is only worked out from the smoke test.
2. **How many calls the simulator can take at once.** The simulator is started with one slot. Testing 2 slots needs the Windows side to restart it with `-np 2` and a larger context, and it has only about 3 GB of GPU memory to spare, so it may not fit. This is a job for the Windows session.
3. **Real Bangla problems.** The token check used my own Bangla text. It must be repeated on the MGSM-Rev2 Bangla text once 04a delivers it.
4. **gpt-oss reasoning level** is not set (section 7).

## 7. Decisions

1. **5 SHARDED runs** (decided by the user, 2026-11-29). If time allows later, `--runs 10` adds runs 6 to 10 and wastes nothing. About +29 to +66 hours with parallel, so the team should decide before looking at results.
2. **gpt-oss reasoning level: medium** (user's rule: stay at medium unless high clearly helps). A check on the first 60 upstream math problems (English, one run at high, two at medium; the answer is the last number in the reply, a rough check): medium got 50 and 47 right, high got 52. High used 2.6 times as many tokens (1,238 against 473 on average). The two medium runs differ from each other by 3 problems, which is as large as the gap to high (2 to 5), so the gap is within chance. 60 problems can only show a large difference, so "no clear gain" is the finding, not "no difference". Bangla was not compared. `configs/config.yaml` now says medium.
3. **Token limit 8,192** (changed from the 4,096 guess because of the high test; at medium nothing came near 4,096, and the higher limit does no harm).
4. **Whether about 5 to 9 days of evening and night sessions fits the deadline.** If not, fewer models or a smaller set would be design changes and need a decision.
