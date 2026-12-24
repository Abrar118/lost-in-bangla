"""Run a plan without anyone watching: for each tested model start its server, run the conversations, stop the server.
Resumable: finished conversations are skipped, so Ctrl+C and the same command again continues where it stopped.
Fault tolerant: a conversation that errors (e.g. a stuck request, caught after 120 s with no progress) does not stop the others;
the runner retries it at the end, a run that stops early is restarted (up to 3 times), and nothing stops the plan: what still
fails is tried once more in a sweep at the end (fresh server). A rerun of the same command retries whatever is still left.
Watchdog: if the tested server crashes (e.g. the Mac GPU runs out of memory), the simulator is unreachable for a minute, or no
conversation finishes for 45 minutes, the run is stopped, the server restarted (or the simulator waited for) and the run resumed.

    python scripts/run_plan.py --phase pilot --set pilot --languages bn --settings full --runs 3
    python scripts/run_plan.py --phase pilot --set pilot --languages bn --settings full --runs 3 --dry-run   # only print the plan
    python scripts/run_plan.py --phase noise --set pilot --models phi4 --languages en bn --settings concat sharded --runs 3
    python scripts/run_plan.py --phase actions_pilot --set actions --languages en bn bl --settings full concat sharded --runs 1 --problems 5
    python scripts/run_plan.py --phase snowball --set main --ids data/final/snowball_30.json --languages en bn --settings snowball --runs 5
    python scripts/run_plan.py --phase recap --set main --languages en bn bl --settings recap --runs 5                 # recaps main SHARDED
    python scripts/run_plan.py --phase actions_recap --set actions --languages en bn bl --settings recap --runs 5     # recaps actions SHARDED

The simulator (Windows desktop) must be running first; the tested-model port (8080) must be free.
Log: results/plan_<phase>.log      Status file (refreshed every 10 minutes): results/progress.md
Slots per model: run_slots in configs/config.yaml. On a Mac it keeps the machine awake with caffeinate.
"""
import argparse
import json
import os
import random
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from config import load_config  # noqa: E402
import conv_log  # noqa: E402

CFG = load_config()
SETTING = {"full": "FULL", "concat": "CONCAT", "sharded": "SHARDED", "snowball": "SNOWBALL", "recap": "RECAP"}
ap = argparse.ArgumentParser()
ap.add_argument("--phase", required=True, help="log label, e.g. pilot, noise, main, snowball")
ap.add_argument("--set", required=True, choices=["pilot", "main", "reserve", "actions", "database", "code"])
ap.add_argument("--models", nargs="+", default=list(CFG["tested_models"]))
ap.add_argument("--languages", nargs="+", default=["bn"], choices=["en", "bn", "bl"])
ap.add_argument("--settings", nargs="+", required=True, choices=list(SETTING))
ap.add_argument("--runs", type=int, required=True)
ap.add_argument("--ids", help="only these problems: a JSON list of ids")
ap.add_argument("--problems", type=int, help="only a seeded random sample of this many problems (same sample as run_conversations.py)")
ap.add_argument("--source-phase", help="RECAP: phase of the SHARDED logs to recap (runner default: main, or actions for --set actions)")
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()

LOG = ROOT / "results" / f"plan_{args.phase}.log"
problems = json.loads((ROOT / "data/final" / f"{args.set}.json").read_text(encoding="utf-8"))["problems"]
ids = {p["task_id"] for p in problems}
if args.problems:      # the same sample the runner picks: seeded, drawn from the set in file order
    ids = {p["task_id"] for p in random.Random(CFG["seed_salt"]).sample(problems, args.problems)}
if args.ids:
    ids &= set(json.loads((ROOT / args.ids).read_text(encoding="utf-8")))
PER_CELL = len(ids) * args.runs            # conversations per model, language and setting


def say(text):
    line = f"{datetime.now():%F %T} {text}"
    print(line, flush=True)
    if not args.dry_run:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def log_path(model):
    return ROOT / CFG["paths"]["logs_dir"] / f"{args.phase}_{model}.jsonl"


def done_counts(model):
    """{(language, setting): finished conversations} for this plan."""
    counts = {}
    for pid, setting, lang, run, _ in conv_log.done_keys(log_path(model)):
        if pid in ids and run < args.runs and lang in args.languages and setting in [SETTING[s] for s in args.settings]:
            counts[(lang, setting)] = counts.get((lang, setting), 0) + 1
    return counts


def left(model, lang):
    c = done_counts(model)
    return sum(PER_CELL - c.get((lang, SETTING[s]), 0) for s in args.settings)


def write_progress():
    rows = [f"# Progress ({datetime.now():%F %T})", "", f"Plan '{args.phase}': set {args.set}, languages {args.languages}, settings {args.settings}, {args.runs} runs, {len(ids)} problems.", "",
            "| model | language | setting | done | total |", "| --- | --- | --- | --- | --- |"]
    for m in args.models:
        c = done_counts(m)
        for lang in args.languages:
            for s in args.settings:
                rows.append(f"| {m} | {lang} | {SETTING[s]} | {c.get((lang, SETTING[s]), 0)} | {PER_CELL} |")
    flagged = 0
    for m in args.models:
        try:
            with open(log_path(m), encoding="utf-8") as f:
                flagged += sum(1 for line in f if line.strip() and json.loads(line).get("flags"))
        except FileNotFoundError:
            pass
    rows += ["", f"Flagged attempts so far (each is redone once): {flagged}"]
    (ROOT / "results" / "progress.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def up(url, alias=None):
    try:
        body = urllib.request.urlopen(url + "/models", timeout=3).read().decode()
        return alias is None or alias in body
    except Exception:
        return False


def stop(p):
    """Stop the server and everything it started (llama-server is its child). SIGTERM first; if it is still there after 15 s, SIGKILL."""
    try:
        os.killpg(os.getpgid(p.pid), signal.SIGTERM) if os.name != "nt" else p.terminate()
        p.wait(timeout=15)
    except Exception:
        pass
    try:
        os.killpg(os.getpgid(p.pid), signal.SIGKILL) if os.name != "nt" else p.kill()
    except Exception:
        pass


STALL_S = 45 * 60      # no conversation finished for this long = stuck (longest healthy gap seen in the main and Actions runs: 23 min)
MAX_RECOVERIES = 20    # per model and language


def start_server(m, slots):
    say(f"{m}: starting the server")
    p = subprocess.Popen([sys.executable, "scripts/serve.py", m, "--slots", str(slots)], cwd=ROOT, stdout=open(ROOT / "results" / f"serve_{m}.log", "a"),
                         stderr=subprocess.STDOUT, start_new_session=(os.name != "nt"))
    for _ in range(60):
        if up(CFG["endpoints"]["tested"], m):
            return p
        if p.poll() is not None:
            break
        time.sleep(5)
    stop(p)
    raise ServerDown(f"{m}: the server did not come up (see results/serve_{m}.log)")


class ServerDown(Exception):
    pass


def restart_server(p, m, slots):
    stop(p)
    time.sleep(8)      # let the GPU memory go back
    return start_server(m, slots)


def tested_ok(p, m):
    return p.poll() is None and up(CFG["endpoints"]["tested"], m)


def wait_for_simulator():
    if up(CFG["endpoints"]["simulator"]):
        return
    say("the simulator is not reachable; waiting for it (checking every minute)")
    while not up(CFG["endpoints"]["simulator"]):
        time.sleep(60)
    say("the simulator is back")


def watch(run, srv, m):
    """Wait for the runner to end. Returns None, or what went wrong: the tested server died (e.g. the Mac GPU ran out of memory),
    the simulator could not be reached for a minute, or no conversation finished for STALL_S seconds."""
    last_progress, bad_tested, bad_sim, start = 0, 0, 0, time.time()
    while run.poll() is None:
        time.sleep(10)
        if time.time() - last_progress > 600:
            write_progress()
            last_progress = time.time()
        if srv.poll() is not None:
            return "the tested server stopped (crashed)"
        bad_tested = 0 if up(CFG["endpoints"]["tested"], m) else bad_tested + 1
        if bad_tested >= 6:
            return "the tested server has not answered for a minute"
        bad_sim = 0 if up(CFG["endpoints"]["simulator"]) else bad_sim + 1
        if bad_sim >= 6:
            return "the simulator has not answered for a minute"
        log = log_path(m)
        newest = max(start, log.stat().st_mtime if log.exists() else 0)
        if time.time() - newest > STALL_S:
            return f"no conversation finished for {STALL_S // 60} minutes"
    return None


run = None      # the running run_conversations.py, so the cleanup below can stop it too
for sig in ("SIGTERM", "SIGHUP"):      # closing the terminal or 'kill' must clean up like Ctrl+C does
    if hasattr(signal, sig):
        signal.signal(getattr(signal, sig), lambda *a: sys.exit(1))


def run_cmd(model, lang, slots):
    cmd = [sys.executable, "src/run_conversations.py", "--phase", args.phase, "--model", model, "--language", lang, "--set", args.set,
           "--settings", *args.settings, "--runs", str(args.runs), "--workers", str(slots)]
    return cmd + (["--ids", args.ids] if args.ids else []) + (["--problems", str(args.problems)] if args.problems else []) + (["--source-phase", args.source_phase] if args.source_phase else [])


total = len(args.models) * len(args.languages) * len(args.settings) * PER_CELL
say(f"plan '{args.phase}': {len(args.models)} models x {args.languages} x {args.settings} x {len(ids)} problems x {args.runs} runs = {total} conversations")
for m in args.models:
    slots = CFG["tested_models"][m]["run_slots"]
    say(f"{m}: {slots} slots; left: " + ", ".join(f"{l} {left(m, l)}" for l in args.languages))
    if args.dry_run:
        print("  server: " + " ".join([sys.executable, "scripts/serve.py", m, "--slots", str(slots)]))
        for l in args.languages:
            print("  run:    " + " ".join(run_cmd(m, l, slots)))
say("dashboard (in another terminal): " + " ".join(["python", "scripts/dashboard.py", "--phase", args.phase, "--models", *args.models,
                                                    "--languages", *args.languages, "--settings", *[SETTING[s] for s in args.settings],
                                                    "--problems", str(len(ids)), "--runs", str(args.runs)]))
if args.dry_run:
    sys.exit(0)


def check_simulator():
    """One tiny request through the runner's own client: the simulator must stream a whole reply with its token count."""
    import model_local
    try:
        r = model_local.generate_json([{"role": "user", "content": 'Reply with the JSON {"ok": true}.'}], return_metadata=True)
    except Exception as e:
        sys.exit(f"The simulator did not answer a test request: {e}")
    if r["finish_reason"] is None or r["completion_tokens"] is None:
        sys.exit(f"The simulator's streamed reply has no finish reason or token count: {r}")


def run_model(m):
    """Run every language of one model. Never stops the plan: what still fails is left for the retry sweep at the end."""
    global run
    slots = CFG["tested_models"][m]["run_slots"]
    srv = None
    try:
        srv = start_server(m, slots)
        for lang in args.languages:
            prev, attempt, recoveries = None, 0, 0
            while attempt < 4:
                if left(m, lang) == 0 or left(m, lang) == prev:      # done, or the last try finished none (same seed, same failure)
                    break
                wait_for_simulator()
                if not tested_ok(srv, m):
                    srv = restart_server(srv, m, slots)
                prev = left(m, lang)
                attempt += 1
                say(f"{m} {lang}: {left(m, lang)} left" + (f", restart {attempt - 1} of 3" if attempt > 1 else ""))
                run = subprocess.Popen(run_cmd(m, lang, slots), cwd=ROOT, stdout=open(ROOT / "results" / f"{args.phase}_{m}.out", "a"), stderr=subprocess.STDOUT)
                problem = watch(run, srv, m)
                if problem:      # a server died, the simulator went away, or nothing finished for too long: fix it, try again (not counted)
                    recoveries += 1
                    say(f"{m} {lang}: {problem}; stopping this run and recovering ({recoveries} of {MAX_RECOVERIES})")
                    run.kill()
                    run.wait()
                    if recoveries > MAX_RECOVERIES:
                        say(f"{m} {lang}: too many recoveries; moving on (the retry sweep at the end tries again)")
                        break
                    srv = restart_server(srv, m, slots)
                    prev, attempt = None, attempt - 1
            if left(m, lang):      # e.g. a runaway reply too long for the simulator: go on, the sweep at the end tries once more
                say(f"{m} {lang}: {left(m, lang)} conversation(s) still fail; moving on, see the 'error' records in the log")
        write_progress()
    except ServerDown as e:
        say(f"{e}; skipping this model for now")
    finally:
        say(f"{m}: stopping the run and the server")
        if run is not None and run.poll() is None:
            run.kill()      # its worker threads would otherwise keep sending requests to the server
            run.wait()
        if srv is not None:
            stop(srv)
        time.sleep(8)


def left_all(m):
    return sum(left(m, l) for l in args.languages)


def on_ctrl_c(*_):
    signal.signal(signal.SIGINT, signal.SIG_IGN)      # a second Ctrl+C must not cut the cleanup (stopping the runner and server) short
    raise KeyboardInterrupt


signal.signal(signal.SIGINT, on_ctrl_c)
try:
    if not up(CFG["endpoints"]["simulator"]):
        sys.exit("The simulator is not reachable. Start it on the desktop first.")
    if up(CFG["endpoints"]["tested"]):
        sys.exit("Something already answers on the tested-model port (8080). Stop that server first.")
    check_simulator()
    if shutil.which("caffeinate"):
        subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])   # keep the Mac awake while this script runs
    for m in args.models:
        if left_all(m) == 0:
            say(f"{m}: nothing left, skipping")
            continue
        run_model(m)
    for m in [m for m in args.models if left_all(m)]:      # one more try for what failed, with a fresh server
        say(f"retry sweep: {m}, {left_all(m)} left")
        run_model(m)
    write_progress()
    still = {m: left_all(m) for m in args.models if left_all(m)}
    say("plan finished" + (f"; still not done (see the 'error' records; the same command retries them): {still}" if still else ""))
except KeyboardInterrupt:
    say("stopped with Ctrl+C; run the same command to continue where it stopped")
