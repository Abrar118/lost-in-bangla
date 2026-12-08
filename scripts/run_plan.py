"""Run a plan without anyone watching: for each tested model start its server, run the conversations, stop the server.
Resumable: finished conversations are skipped, and a run that stops early is restarted (up to 3 times).

    python scripts/run_plan.py --phase pilot --set pilot --languages bn --settings full --runs 3
    python scripts/run_plan.py --phase pilot --set pilot --languages bn --settings full --runs 3 --dry-run   # only print the plan
    python scripts/run_plan.py --phase noise --set pilot --models phi4 --languages en bn --settings concat sharded --runs 3
    python scripts/run_plan.py --phase actions_pilot --set actions --languages en bn bl --settings full concat sharded --runs 1 --problems 5
    python scripts/run_plan.py --phase snowball --set main --ids data/final/snowball_30.json --languages en bn --settings snowball --runs 5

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
SETTING = {"full": "FULL", "concat": "CONCAT", "sharded": "SHARDED", "snowball": "SNOWBALL"}
ap = argparse.ArgumentParser()
ap.add_argument("--phase", required=True, help="log label, e.g. pilot, noise, main, snowball")
ap.add_argument("--set", required=True, choices=["pilot", "main", "reserve", "actions"])
ap.add_argument("--models", nargs="+", default=list(CFG["tested_models"]))
ap.add_argument("--languages", nargs="+", default=["bn"], choices=["en", "bn", "bl"])
ap.add_argument("--settings", nargs="+", required=True, choices=list(SETTING))
ap.add_argument("--runs", type=int, required=True)
ap.add_argument("--ids", help="only these problems: a JSON list of ids")
ap.add_argument("--problems", type=int, help="only a seeded random sample of this many problems (same sample as run_conversations.py)")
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


run = None      # the running run_conversations.py, so the cleanup below can stop it too
for sig in ("SIGTERM", "SIGHUP"):      # closing the terminal or 'kill' must clean up like Ctrl+C does
    if hasattr(signal, sig):
        signal.signal(getattr(signal, sig), lambda *a: sys.exit(1))


def run_cmd(model, lang, slots):
    cmd = [sys.executable, "src/run_conversations.py", "--phase", args.phase, "--model", model, "--language", lang, "--set", args.set,
           "--settings", *args.settings, "--runs", str(args.runs), "--workers", str(slots)]
    return cmd + (["--ids", args.ids] if args.ids else []) + (["--problems", str(args.problems)] if args.problems else [])


total = len(args.models) * len(args.languages) * len(args.settings) * PER_CELL
say(f"plan '{args.phase}': {len(args.models)} models x {args.languages} x {args.settings} x {len(ids)} problems x {args.runs} runs = {total} conversations")
for m in args.models:
    slots = CFG["tested_models"][m]["run_slots"]
    say(f"{m}: {slots} slots; left: " + ", ".join(f"{l} {left(m, l)}" for l in args.languages))
    if args.dry_run:
        print("  server: " + " ".join([sys.executable, "scripts/serve.py", m, "--slots", str(slots)]))
        for l in args.languages:
            print("  run:    " + " ".join(run_cmd(m, l, slots)))
if args.dry_run:
    sys.exit(0)

if not up(CFG["endpoints"]["simulator"]):
    sys.exit("The simulator is not reachable. Start it on the desktop first.")
if up(CFG["endpoints"]["tested"]):
    sys.exit("Something already answers on the tested-model port (8080). Stop that server first.")
if shutil.which("caffeinate"):
    subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])   # keep the Mac awake while this script runs

for m in args.models:
    if all(left(m, l) == 0 for l in args.languages):
        say(f"{m}: nothing left, skipping")
        continue
    slots = CFG["tested_models"][m]["run_slots"]
    say(f"{m}: starting the server")
    srv = subprocess.Popen([sys.executable, "scripts/serve.py", m, "--slots", str(slots)], cwd=ROOT, stdout=open(ROOT / "results" / f"serve_{m}.log", "a"),
                           stderr=subprocess.STDOUT, start_new_session=(os.name != "nt"))
    try:
        for _ in range(60):
            if up(CFG["endpoints"]["tested"], m):
                break
            time.sleep(5)
        else:
            say(f"{m}: the server did not come up (see results/serve_{m}.log); stopping the plan")
            sys.exit(1)
        for lang in args.languages:
            prev = None
            for attempt in range(1, 5):
                if left(m, lang) == 0 or left(m, lang) == prev:      # done, or the last try finished none (same seed, same failure)
                    break
                prev = left(m, lang)
                say(f"{m} {lang}: {left(m, lang)} left" + (f", restart {attempt - 1} of 3" if attempt > 1 else ""))
                run = subprocess.Popen(run_cmd(m, lang, slots), cwd=ROOT, stdout=open(ROOT / "results" / f"{args.phase}_{m}.out", "a"), stderr=subprocess.STDOUT)
                last = 0
                while run.poll() is None:
                    time.sleep(30)
                    if time.time() - last > 600:
                        write_progress()
                        last = time.time()
            if left(m, lang) > 5:
                say(f"{m} {lang}: {left(m, lang)} still left after the restarts; stopping the plan")
                sys.exit(1)
            if left(m, lang):      # a few conversations fail every time (e.g. a runaway reply too long for the simulator): go on, list them
                say(f"{m} {lang}: {left(m, lang)} conversation(s) fail every time; skipped, see the 'error' records in the log")
        write_progress()
    finally:
        say(f"{m}: stopping the run and the server")
        if run is not None and run.poll() is None:
            run.kill()      # its worker threads would otherwise keep sending requests to the server
        stop(srv)
        time.sleep(8)
say("plan finished")
