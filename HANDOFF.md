# Handoff part 3: Mac Claude to Windows Claude

Written 2026-11-29 on the Mac (updated after the shards and translations were made). This replaces part 2. Read `docs/agent/00-context.md`, `docs/agent/STATE.md` and `docs/agent/reports/02-models.md` too. The hard rules in `00-context.md` still apply (no paid APIs, ask a person before anything outside the repo, never invent numbers, plain English in anything people read).

## Where things stand

- **Phase 1 is approved.** The real smoke test passed on 2026-11-29: Llama-3.1-8B on the Mac, the simulator (Qwen3.8-27B IQ3_S) on this desktop, over the network, 6 of 6 conversations, no errors, simulator thinking empty. Your firewall rule (`lost-in-bangla simulator 8081`, TCP 8081, from `192.168.0.197` only, Private profile) is in place.
- **Phase 2 is done** (report: `docs/agent/reports/02-models.md`). The Mac measured speed, memory, parallel speed-up and the token limit for all four tested models. The simulator was timed from the Mac while you had it running: 1.54 s per call in English, 1.77 s in Bangla (stand-in text), network round trip 12 ms. Nothing more is needed from this desktop for Phase 2.
- **Frozen by the user (2026-11-29):** Gemma 4 12B with thinking off; gpt-oss-20b at reasoning medium; 5 SHARDED runs. Do not reopen these.
- **Simulator slots:** a second slot (`-np 2`) was **not** tested and the estimate says it is not needed (the simulator is busy about a third of the time). Do not change `parallel` in `configs/config.yaml` or restart the simulator with more slots unless the person asks. Only about 3 GB of GPU memory is spare.
- Nothing is running on the Mac now. Start the simulator here only when the person asks.

## What you do next

1. `git pull` on `main`. Check the desktop's address still matches `endpoints.simulator` in `configs/config.yaml` (`192.168.0.229`; DHCP, so it can change).
2. **04a is done on the Mac, with outside models (the 2026-11-29 exception in `00-context.md`), not on this desktop.** Codex GPT-6.2-Sol made the English shards (pilot, main, reserve; 19 overlap problems keep upstream's shards; Qwen's pilot shards were kept only where they passed review) and translated them to Bangla. Claude and Gemini 4 Neon reviewed both. The review sheets for the native speakers are `data/translation/<set>/review_sheet.csv`. **Nothing was run on the simulator for this**, so you have nothing to do for 04a.
3. **Wait for the person's instruction.** What needs the simulator next: Phase 3 (reproduce the paper, Llama and Phi-4, runs on the Mac and calls this simulator) and the pilot (04b) once the native speakers have reviewed the pilot sheet and the pilot set is frozen. Start the simulator here only when the person asks (`serve.py simulator`, check `/health`, leave it running, stop it when told).
4. Do not touch sleep or power settings. Long overnight runs will need both machines awake. That is outside the repo, so ask the person first (rule 4).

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
