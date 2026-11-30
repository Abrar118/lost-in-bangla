# Shared state

Each agent reads this first and updates it before stopping. Only facts and file paths go here, no opinions. Every number names the file it came from.

## Upstream
- Commit: `c865793fe34a929d316119b0451d01bd9183bcfd` (`upstream/UPSTREAM_COMMIT`; matches `git ls-remote` on 2026-11-24)
- Our edits: see `upstream/OUR_CHANGES.md`

## Endpoints
- Simulator (Windows desktop): `http://192.168.0.229:8081/v1` (`configs/config.yaml`; address given by the user 2026-11-29). Start with `python scripts/serve.py simulator` (on the desktop). The firewall rule for 8081 (Mac only, Private profile) exists since 2026-11-29 (see "Measured on Windows"). Used and timed from the Mac on 2026-11-29.
- Tested models (Mac): `http://127.0.0.1:8080/v1`. The runner is on the Mac and calls both servers, so the Mac opens no port. Start with `python scripts/serve.py <model-key>`.
- Smoke test uses `llama3.1-8b` (user approved 2026-11-29; no thinking text, so it does not depend on the Gemma thinking decision).

## Model files
| Model | File | SHA256 | Quant | Licence | Machine |
| --- | --- | --- | --- | --- | --- |
| gemma4-12b | `/Users/orion-abrar/Code/masters/Thesis/models/gemma4/gemma-4-12B-it-Q4_K_M.gguf` (read in place; Windows copy at `G:/Code/MSc/abrar-thesis/models/gemma4/`) | `3962624dcd25b947d889dc9ae1bf275b61db6cd4dbe694057f34fffef1671509` (Mac copy; `shasum -a 256`, 2026-11-24). The Windows copy has the same hash (`certutil`, 2026-11-25) | Q4_K_M | not checked yet | Mac |
| qwen3.8-27b-iq3_s (simulator) | `G:/Agents/models/Qwen3.8-27B-GSQ-RCO-IQ3_S.gguf` | `64b53b64c7aa39f20a7e54bd80582fe595b1d745624ee8a72e92508c0326d810` (`certutil`, 2026-11-25) | IQ3_S | not checked yet | Windows |
| llama3.1-8b | `/Users/orion-abrar/models/lost-in-bangla/llama3.1-8b/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf` | `7b064f5842bf9532c91456deda288a1b672397a54fa729aa665952863033557c` | Q4_K_M | Llama 3.1 Community (accepted 2026-11-28); from bartowski/Meta-Llama-3.1-8B-Instruct-GGUF | Mac |
| phi4 | `/Users/orion-abrar/models/lost-in-bangla/phi4/phi-4-Q4_K_M.gguf` | `009aba717c09d4a35890c7d35eb59d54e1dba884c7c526e7197d9c13ab5911d9` | Q4_K_M | MIT; from bartowski/phi-4-GGUF | Mac |
| gpt-oss-20b | `/Users/orion-abrar/models/lost-in-bangla/gpt-oss-20b/gpt-oss-20b-MXFP4.gguf` | `27cd6c432c7672cb812a92f611cf3ba7bbc35928262bb1e1253ff4ee6ae35901` | MXFP4 (native) | Apache-2.0; from ggml-org/gpt-oss-20b-GGUF | Mac |

## Counts
- Upstream math items: 103 (`upstream/data/sharded_instructions_600.json`, items with `task == "math"`)
- Overlap between upstream math and MGSM-Rev2: _(not checked yet)_. Hint only: 19 upstream math items have `task_id` `sharded-GSM8K/N` with N < 250 (same file; counted 2026-11-28). Not confirmed by text.
- Main set size: _(100 or 200, decided in 04b)_

## Measured on the Mac (Phase 1)
- Gemma 4 12B Q4_K_M, context 16,384, all layers on GPU: about 13.3 GB total in use with `--cache-ram 0` (11.7 GB wired GPU memory from `vm_stat`, 1.56 GB process from `footprint`). Without `--cache-ram 0`, llama-server's RAM prompt cache (default 8 GiB) grows on top, reaching ~20 GB+. An earlier figure of 8.2 GB (`ps` RSS) was wrong: it misses GPU memory.
- Gemma generation speed about 30 tokens/s (`results/serve_gemma.log`, not in git).
- Gemma 4 12B writes thinking text by default (returned as `reasoning_content`).

## Measured on Windows (Phase 1)
- llama.cpp on Windows: `G:\Agents\llama-cpp\llama-server.exe` is version 0.4.1-dev, build 11039 (commit 542348a35). The Mac build is 12359. Every flag in `serve.py` was accepted.
- Simulator Qwen3.8-27B IQ3_S, context 16,384, all layers on the GPU, `--cache-ram 0`: GPU memory in use 13,319 MiB of 16,311 MiB (`nvidia-smi`; 939 MiB was in use before loading). Fits.
- Thinking off works on Qwen3.8-27B: with `chat_template_kwargs: {enable_thinking: false}` the reply had no `reasoning_content`; without it the reply had thinking text. One short test, not the full smoke test.
- Speed: about 20 to 30 tokens/s on short replies (llama-server `timings`).
- **Firewall rule (created 2026-11-29 by the person, in an admin PowerShell, after approval):** name `lost-in-bangla simulator 8081`; inbound, allow, TCP 8081, remote address `192.168.0.197` (the Mac) only, Private profile only. Checked afterwards with `Get-NetFirewallRule`. It is still in place. To remove it: `Remove-NetFirewallRule -DisplayName "lost-in-bangla simulator 8081"` (admin). The desktop's address is `192.168.0.229` and the Wi-Fi (Beta_5G 2) is Private (`Get-NetConnectionProfile`). Both addresses come from DHCP, so check them if the Mac cannot connect.
- Smoke test serving (2026-11-29): the simulator ran from `serve.py simulator` on `0.0.0.0:8081`. GPU memory in use was 13,130 MiB and 13,388 MiB at the two times I looked (`nvidia-smi`); I did not watch it continuously, so this is not a measured peak. Server log (`serve.py` output, not saved in the repo): 29 finished requests, none with `truncated = 1`, no error lines, longest request 2,071 tokens including the prompt. Stopped after the Mac said the test was done; the GPU went back to 812 MiB.

## Measured on the Mac (machine check, 2026-11-29)
- Apple M5 Pro, 24 GB unified memory (`sysctl hw.memsize` = 25,769,803,776 bytes), macOS 27.2.1, Python 3.12.10, llama.cpp build 12359 (`b1b770d90`) at `/opt/homebrew/bin/llama-server`. Wi-Fi/LAN address `192.168.0.197` (`ipconfig getifaddr en0`; may change, check again before using). macOS firewall is on.

## Measured on the Mac (Phase 2, 2026-11-29)
- Details and method: `docs/agent/reports/02-models.md`; raw files in `results/phase2/` (not in git).
- Memory added by the server (wired, `vm_stat`, context 16,384): Llama 7.0 GB, Phi-4 12.3 GB, Gemma 8.6 GB, gpt-oss 12.1 GB.
- Reply speed (tokens/s, English / Bangla): Llama 49.8 / 42.3; Phi-4 26.6 / 24.4; Gemma 28.1 / 28.8; gpt-oss 78.3 / 80.8.
- At once (4 slots): speed-up about 1.5 to 1.8x (Llama 1.76, Gemma 1.84, gpt-oss 1.48). Phi-4 at 2 slots adds 16 GB; 4 not tested.
- 4,096-token limit: 0 of 32 replies cut off per model on a small check (8 problems × 2 languages × 2 samples; Bangla text was my own translation, not MGSM-Rev2).
- Simulator timing (2026-11-29, desktop over the LAN, one slot; `scripts/bench_simulator.py`, raw `results/phase2/sim_timing.jsonl`, not in git): 28 smoke-test calls replayed one at a time. Mean per call 1.54 s English, 1.77 s Bangla stand-in (replies swapped for Bangla text; not real MGSM-Rev2). Per SHARDED turn 3.2 s / 3.8 s; per FULL or CONCAT conversation 1.5 s / 1.4 s. Network round trip median 12 ms. 56 of 56 calls not cut off, no thinking text. Updated estimate: main (100 problems, 4 models, 5 runs) 175 h one at a time, 96 h with parallel (`results/phase2/estimate_measured_sim.json`). Simulator slots (`-np 2`) not tested; not needed by the estimate (simulator busy about a third of the time).

## Data and sources (2026-11-29)
- MGSM-Rev2: `data/raw/mgsm_rev2/` (250 problems, 11 languages; we use `mgsm_en.tsv`, `mgsm_bn.tsv`). Source, commit `5f091ed`, licence CC BY-SA 4.0: `data/raw/mgsm_rev2/SOURCE.md`. Overlap with upstream math not measured yet (04a step 2).
- Paper: PDF and extracted tables in `data/raw/paper/`; the ICLR copy is `docs/original-paper/`. Paper numbers for Phase 3: `data/paper_numbers.csv` and `data/paper_numbers_notes.md` (Claude extracted, Opus 5.5 reviewed).
- Translation pipeline (set up, not run): `docs/translation/`, `scripts/translation.py`, `scripts/test_translation.py`. Self-test `python scripts/test_translation.py` passed on 2026-11-29 (export, check, sheet, merge; it also catches a changed number and a lost `[[QUESTION]]`).

## Findings from the shard and translation reviews (2026-11-29, for the team)
- Qwen (3-bit) pilot shards: 15 of 50 needed redoing (reviewers or automatic checks), supporting the switch to Sol. Sol shards: 9 of 181 flagged in the first review, all redone and passed (one needed a second redo).
- Translation reviews (items flagged "fix" by either reviewer; both flagged in brackets): pilot 8 of 235 (4), main 16 of 549 (3), reserve 19 of 558 (6). The fixes are in the review sheets for the native speakers to accept or reject.
- Overlap problems: 7 of the 19 were flagged by Claude and/or Gemini (mgsm-rev2/3, 41, 108, 118, 145, 202, 235). Sol re-sharded them (user decision 2026-11-29); both reviewers passed the new shards, they were re-translated and re-reviewed, and merged into the main set. The other 12 overlap problems keep upstream's shards.
- mgsm-rev2/210 checked 2026-11-29: the stated answer 145 is correct (20 dozen = 240 cups; half a dozen plates at $6,000 = $36,000; $36,000 - $1,200 = $34,800; $34,800 / 240 = $145). Claude's note had treated half a dozen as 3 plates and was wrong.
- mgsm-rev2/209 (reserve): the name Rose was "রোজ" in our shards; changed to "রোস" (7 shards) to match MGSM-Rev2's own Bangla, per the user's rule that MGSM-Rev2 is the single source of truth for spellings (user, 2026-11-29). "রোজি" (Rosie, problem 124) already matches Rev2. Other names have not been compared with MGSM-Rev2 yet; a name-consistency check across all 250 problems is a possible next step.
- Name check (2026-11-29, user): 40 of our name spellings differ from MGSM-Rev2 (docs/agent/reports/04a-name-check.md). The user, a native Bangla speaker, ruled that MGSM-Rev2's Bangla is inconsistent and many of its vowels are wrong, so we keep our spellings where ours is correct and do NOT follow Rev2 automatically (this replaces the Rose rule above for other names). Exceptions: Eliza is "এলিজা" (changed in reserve, problem 10). Marcy (63) and Jerome (101) stay as they are; Rev2 renames them (Rini, Rahim) and we do not. Vowel changes made by the user's decision: Rory রোরি (138), Lori লোরি (216), Sadie সেইডি (123); Miguel (121) stays মিগেল. Native speakers still check the rest in the sheets.
- Decided by the user 2026-11-29: Bangla runs use the translated labels "প্রশ্ন:" and "উত্তর:" (`instruction#qa_template`), not "Q:" and "A:".
- Fixed on the way: a literal backslash-n in the main set's Q/A template (found by Claude; check added to `scripts/translation.py`).

## Dataset freeze
- File: _(path)_
- SHA256: _(hash)_
- Frozen on: _(date)_

## Decisions made after 2026-11-24
_(date, decision, who approved)_
- 2026-11-24: `correct_ours` stays `null` until Phase 4 (user reviewed this assumption: right).
- 2026-11-24: Gemma file used in place from the Thesis folder, not copied (user reviewed: right).
- 2026-11-24: placeholder limits: tested reply 4,096 tokens, simulator reply 1,024 tokens (user reviewed: right). Phase 2 should check the cut-off rate.
- 2026-11-24: JSON calls always go to the simulator; plain chat calls must name a tested-model key (user reviewed: right).
- 2026-11-28: analyses 1–4 added to the plan (`04d-analysis.md`): how the model gets lost, language drift, token cost, one overall test (conditional logistic regression grouped by problem). Approved by the user; the regression choice and the drift rule (80% / 20% Bangla letters) were reviewed by the user: right.
- 2026-11-28: main set is 100 problems, growing to 200 if the 04b noise check puts the expected 95% range for Δ at 100 problems wider than ±5 points (the team may change ±5 at Checkpoint 4b). All 250 MGSM-Rev2 problems are split up front into pilot 50 / main 100 / reserve 100. Approved by the user; the ±5 threshold, the 50/100/100 split and the noise run (one kept model, closest to 50% Bangla pilot accuracy, CONCAT + SHARDED both languages, 3 runs) were reviewed by the user: right. Any cuts needed to fit 200 still need approval.
- 2026-11-28: placement: simulator on the Windows desktop (port 8081), tested models on the Mac (port 8080), each port allowed only from the other machine's address on the private network (relayed by the user from another session; the firewall rules themselves still need approval).
- 2026-11-29: Gemma 4 12B runs with thinking OFF (`request_extra: chat_template_kwargs.enable_thinking=false` in `config.yaml`). Reason given: thinking costs many more tokens and helped little in the user's own thesis work on short technical tasks. Not measured on this project's problems; the 50-problem comparison was not run. Decided by the user; team sign-off still to be recorded. Llama and Phi-4 write no thinking text; gpt-oss-20b always reasons (its level is still to be set in Phase 2).
- 2026-11-29 (later, supersedes the line below): gpt-oss-20b is back at **medium**. On the first 60 upstream math problems, medium got 50 and 47 right, high got 52, at 2.6 times the tokens (1,238 vs 473); the gap is within the medium-to-medium difference. User rule: stay at medium unless high clearly helps. 5 SHARDED runs decided (user). `tested_max_tokens` stays 8,192.
- 2026-11-29 (earlier): gpt-oss-20b reasoning level set to **high** (`request_extra: chat_template_kwargs.reasoning_effort=high`). Decided by the user (reason: avoids doubts that medium held it back). At high, 3 of 32 replies were cut off at 4,096 tokens, so `tested_max_tokens` is now 8,192 (0 of 32 cut off; longest 2,801). Team sign-off still to be recorded.
- 2026-11-29: run schedule: sessions of about 6 to 7 hours in the day and 7 to 8 hours at night (user), about 14 hours a day. All 4 models, 100 problems.
- **2026-11-29: FROZEN (user): Gemma 4 12B with thinking OFF; gpt-oss-20b at reasoning MEDIUM; 5 SHARDED runs per problem × language × model.** These are the team-level decisions for the main runs; do not change them without asking. `--runs 10` can still add runs 6 to 10 later (nothing wasted). Deadline: the user confirmed 2026-11-29 that about 9 days of 14-hour sessions fits (about 2 months available).
- 2026-11-29: Translation exception (user): in 04a, the Bangla translation of shards and the instruction message may use a stronger outside model through the user's existing subscription (no API key). Sharding stays on the local simulator. Native-speaker review still applies. Which translator (Claude in this Mac session, or ChatGPT by hand) is still to be chosen. `00-context.md` rule 1 and `04a-dataset.md` step 5 were edited to match.
- 2026-11-29: Sharding decision (user): English shards for non-overlap problems are made by Codex GPT-6.2-Sol (medium), not by the local Qwen simulator (3-bit, judged too weak). Qwen's pilot shards were kept only where Claude, Gemini Neon and the automatic checks all passed them (35 of 50); the other 15 were redone by Sol. Main and reserve: Sol for all 181 non-overlap problems. Overlap problems (19, all in main) keep upstream's shards. Reviewers (Claude Opus 5.5 medium, Gemini 4 Neon medium) checked all shards; flagged Sol shards were redone and re-reviewed. Qwen's own output is archived in `data/translation/_qwen_trial/` (record only).
- 2026-11-29: Translation (user): Codex GPT-6.2-Sol (medium) translated all shards and the 2 instruction strings (pilot, main, reserve); automatic check passed (0 errors). Claude and Gemini 4 Neon (medium) review them next, then native speakers. `00-context.md` rule 1's exception now covers translation and sharding.
- 2026-11-28: `turn_checks` (per-turn answer checks) added to the log format; must be in the runner before Phase 4 runs.
- 2026-11-29: Runner now has `turn_checks`, the SNOWBALL setting, our checker (`src/our_checker.py`) and `--checker upstream|ours` (default upstream for Phase 3; use `ours` in Phase 4; both results always logged). Two upstream SNOWBALL bugs fixed (see `upstream/OUR_CHANGES.md`). Self-tests that need no server: `python scripts/test_runner.py`, `python src/our_checker.py`. Still missing for Phase 4: Bangla data loading, word-for-word shards, translated SNOWBALL message ("Just to reiterate...") and the translated labels in the runner.
- 2026-11-30: Phase 3 hand-check decisions (user). (1) Phase 4 adds an automatic check for runs where several shards (or all of them) reach the model in one turn, and flags them. If the simulator broke the rules this way and there is no answer or data leakage, the conversation is redone. The rule must say what happens to each kind of rule-break (still to be written). (2) Sampling stays as in Phase 3 (temperature 1, no cut-offs) in all later phases, so results stay comparable with the Phase 3 baselines; no change midway. Phase 3 passed the gate: Llama FULL-SHARDED 27.0 points, Phi-4 33.4 points; our P is 6 to 9 points above the paper in every row (cause not tested). Second review: results/phase3_handcheck_opus.md.

## Phase status
| Phase | Status | Report |
| --- | --- | --- |
| 01 setup | **Real smoke test passed 2026-11-29** (Llama-3.1-8B on the Mac, Qwen3.8-27B on the desktop over the network, 6 of 6 conversations, no errors, simulator thinking empty). **Checkpoint 1 approved by the user 2026-11-29.** | `docs/agent/reports/01-setup.md` (section 6) |
| 02 models | **Done 2026-11-29**: Mac part (speed, memory, parallel, Bangla token check, time estimate) and simulator timing on the desktop. Not done: simulator `-np 2` test (judged not needed), token check on real MGSM-Rev2 Bangla (after 04a). Frozen by the user 2026-11-29: Gemma thinking off, gpt-oss medium, 5 SHARDED runs. The deadline question is settled (about 9 days of sessions fits). | `docs/agent/reports/02-models.md` |
| 03 reproduce | Not started (waiting for the simulator to be started). Paper numbers done (`data/paper_numbers.csv`). Runs: Llama and Phi-4 only (user decision 2026-11-29). Report script ready: `python scripts/phase3_report.py` (P, A90, U, paper comparison, gate, 20-conversation hand-check file). | |
| 04a dataset | **Machine steps done 2026-11-29** (all three sets): English shards (Codex Sol; reviewed by Claude and Gemini Neon), Bangla translation (Codex Sol; reviewed by Claude and Gemini Neon). Splits in `data/final/splits.json` (pilot 50, main 100, reserve 100; overlap 19, all in main). Review sheets for native speakers: `data/translation/<set>/review_sheet.csv` (pilot 235 rows, main 549, reserve 558). **Not done:** native-speaker review, merge (`scripts/translation.py merge`), freeze of `data/final/pilot.json`. | `docs/translation/README.md` |
