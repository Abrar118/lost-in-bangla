# Handoff part 2: Mac Claude to Windows Claude

Written 2026-11-29 on the Mac. This replaces the first handoff. Read `docs/agent/00-context.md`, `docs/agent/STATE.md` and `docs/agent/reports/01-setup.md` too. The hard rules in `00-context.md` still apply (no paid APIs, ask a person before anything outside the repo, never invent numbers, plain English in anything people read).

## Where things stand

- Your Windows set-up (venv, build 11039, simulator fits at 13.3 GB, thinking off on one call) is merged on the Mac. Thanks.
- **The Mac side is ready.** Three more tested models are downloaded and checked (Llama-3.1-8B, Phi-4, gpt-oss-20b, in `~/models/lost-in-bangla/` on the Mac only; you do not need them). `endpoints.simulator` in `configs/config.yaml` now points to this desktop: `http://192.168.0.229:8081/v1`.
- **Placement is decided.** The simulator runs here on the desktop. The tested model and the runner run on the Mac. The Mac calls this desktop; this desktop never calls the Mac. So **the Mac needs no open port and no firewall change**. Only this desktop opens one port.
- **The smoke test now uses Llama-3.1-8B** (`llama3.1-8b`), not Gemma. Llama does not write thinking text, so the smoke test does not depend on the open Gemma thinking decision.
- The Mac cannot reach this desktop yet: ping gets no answer and port 8081 is closed (expected, since the simulator is not running and no rule exists).

## What you do (in order)

1. `git pull` on `main`. Check `endpoints.simulator` in `configs/config.yaml` still says `192.168.0.229`. If the desktop has a different address now (`ipconfig`), tell the person and fix it.
2. **Firewall: ask the person first** (rule 4). Proposed rule: allow inbound TCP **8081**, only from the Mac's address **192.168.0.197**, **private network profile only**. Do not open it wider; llama-server has no login, so this rule is the only access control. Check that the network profile of this connection really is "Private" (`Get-NetConnectionProfile`). If it is "Public", tell the person; do not change it yourself.
   Example (run only after approval, as administrator): `New-NetFirewallRule -DisplayName "lost-in-bangla simulator 8081" -Direction Inbound -Protocol TCP -LocalPort 8081 -RemoteAddress 192.168.0.197 -Profile Private -Action Allow`
3. Start the simulator: `.venv\Scripts\python scripts\serve.py simulator`. It listens on `0.0.0.0:8081`. Leave it running. If its command line shows another host or port, stop and tell the person.
4. Check it from this desktop: `curl http://127.0.0.1:8081/health` should say `{"status":"ok"}`. Then tell the person to run the next step on the Mac. You cannot do it for them.
5. The Mac then runs `curl http://192.168.0.229:8081/health`. If that fails while step 4 worked, the cause is the firewall rule, the network profile, or a changed address. Fix that, not the code.
6. While the smoke test runs, watch `nvidia-smi` and the server window. Note the peak GPU memory and any error. Do not stop the server until the Mac says the test is done.
7. After the smoke test: stop the simulator, record anything you saw in `docs/agent/STATE.md` (Windows section), then stop and wait. Do not start Phase 2 or Phase 4a.

## What the Mac does (for your information)

`python scripts/serve.py llama3.1-8b`, then `python src/run_conversations.py --phase smoke --model llama3.1-8b --problems 3 --settings full sharded --runs 1`. It checks that `reasoning_text` is empty in every simulator call, prints one SHARDED conversation, and writes the result into `docs/agent/reports/01-setup.md`.

## Open questions (do not decide these yourself)

- **Gemma thinking on or off.** Still open. Needs the person and, if wanted, a 50-problem comparison later.
- **Phase 2 and the parallel check:** how many conversations each server can handle at once. Not now.

## Things that will bite you

- **Memory:** llama-server's RAM prompt cache (default 8 GiB) grows to the cap. `--cache-ram 0` is already in the config for both servers. Measure GPU memory with `nvidia-smi`.
- **Run from the right folder.** `src/run_conversations.py` changes into `upstream/` itself; run it from the repo root. (The runner runs on the Mac, so this only matters if you test locally.)
- **Routing:** `generate_json` calls (simulated user, turn check, answer extraction) always go to the simulator. `generate` (the tested model) needs a key from `tested_models`.
- **Simulator reply limit** is 1,024 tokens (a guess). If you see `finish_reason: length` on a simulator call, report it.
- **Simulator sampling** apart from temperature is llama-server's default. It is logged; do not hide it.
- **`results/` is git-ignored.** Logs do not travel through git.
- **The address 192.168.0.197 (Mac) and 192.168.0.229 (this desktop) come from DHCP.** If a rule or an endpoint suddenly stops working after a restart, check the addresses first.
- Upstream prints harmless `SyntaxWarning` lines at start. Ignore them.

## When you finish

Update `STATE.md`, commit and push if the person asks, and stop. Delete this file once its contents are in `STATE.md` and the reports.
