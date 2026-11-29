# Handoff part 3: Mac Claude to Windows Claude

Written 2026-11-29 on the Mac. This replaces part 2. Read `docs/agent/00-context.md`, `docs/agent/STATE.md` and `docs/agent/reports/02-models.md` too. The hard rules in `00-context.md` still apply (no paid APIs, ask a person before anything outside the repo, never invent numbers, plain English in anything people read).

## Where things stand

- **Phase 1 is approved.** The real smoke test passed on 2026-11-29: Llama-3.1-8B on the Mac, the simulator (Qwen3.8-27B IQ3_S) on this desktop, over the network, 6 of 6 conversations, no errors, simulator thinking empty. Your firewall rule (`lost-in-bangla simulator 8081`, TCP 8081, from `192.168.0.197` only, Private profile) is in place.
- **Phase 2 is done** (report: `docs/agent/reports/02-models.md`). The Mac measured speed, memory, parallel speed-up and the token limit for all four tested models. The simulator was timed from the Mac while you had it running: 1.54 s per call in English, 1.77 s in Bangla (stand-in text), network round trip 12 ms. Nothing more is needed from this desktop for Phase 2.
- **Frozen by the user (2026-11-29):** Gemma 4 12B with thinking off; gpt-oss-20b at reasoning medium; 5 SHARDED runs. Do not reopen these.
- **Simulator slots:** a second slot (`-np 2`) was **not** tested and the estimate says it is not needed (the simulator is busy about a third of the time). Do not change `parallel` in `configs/config.yaml` or restart the simulator with more slots unless the person asks. Only about 3 GB of GPU memory is spare.
- Nothing is running on the Mac now. Start the simulator here only when the person asks.

## What you do next

1. `git pull` on `main`. Check the desktop's address still matches `endpoints.simulator` in `configs/config.yaml` (`192.168.0.229`; DHCP, so it can change).
2. **Wait for the person's instruction.** The next phase that can start is **04a** (English-Bangla dataset: `docs/agent/04a-dataset.md`). It only needs the simulator, so it is the natural job for this desktop. Phase 3 (reproduce the paper) needs the Mac and the simulator together and has not been started either. Do not start either one without the person's go-ahead.
3. **If 04a runs on this desktop:** the simulator is local here (`http://127.0.0.1:8081/v1`), but `configs/config.yaml` points to the LAN address, and there must stay **one** config file (rule 5). Ask the person how to handle this (for example, use the LAN address from here too, or add one clearly named setting). Do not copy the config.
4. 04a's first step is to find MGSM-Rev2 and **show the person the source, licence and version before using it**. Nothing is downloaded or translated before that.
5. Do not touch sleep or power settings. Long overnight runs will need both machines awake. That is outside the repo, so ask the person first (rule 4).

## What the Mac does (for your information)

The Mac runs the tested models (one at a time, port 8080, `127.0.0.1` only, no open port) and the conversation runner, which calls this desktop's simulator. Its models are in `~/models/lost-in-bangla/` on the Mac only.

## Things that will bite you

- **Memory:** llama-server's RAM prompt cache (default 8 GiB) grows to the cap. `--cache-ram 0` is already in the config for both servers. Measure GPU memory with `nvidia-smi`. The simulator uses about 13.3 GB of the 16 GB.
- **Run from the right folder.** `src/run_conversations.py` changes into `upstream/` itself; run it from the repo root.
- **Routing:** `generate_json` calls (simulated user, turn check, answer extraction) always go to the simulator. `generate` (the tested model) needs a key from `tested_models`.
- **Simulator reply limit** is 1,024 tokens (no simulator call has been cut off so far). If you see `finish_reason: length` on a simulator call, report it.
- **Simulator sampling** apart from temperature is llama-server's default. It is logged; do not hide it.
- **`results/` is git-ignored.** Logs do not travel through git. The Phase 2 raw results are on the Mac only.
- **The address 192.168.0.197 (Mac) and 192.168.0.229 (this desktop) come from DHCP.** If the rule or the endpoint suddenly stops working after a restart, check the addresses first.
- Upstream prints harmless `SyntaxWarning` lines at start. Ignore them.

## When you finish

Update `STATE.md`, commit and push if the person asks, and stop. Delete this file once its contents are in `STATE.md` and the reports.
