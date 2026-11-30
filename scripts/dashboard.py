"""Live terminal dashboard for a run (read-only: it only reads the log files and pings the two servers).

    python scripts/dashboard.py                       # Phase 3 (phase "repro"), 5 runs, FULL CONCAT SHARDED
    python scripts/dashboard.py --phase repro --runs 5 --settings FULL CONCAT SHARDED --problems 103
    python scripts/dashboard.py --once                # print once and exit
Press Ctrl+C to leave it. It never changes anything and does not slow the run.
"""
import argparse
import glob
import json
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--phase", default="repro")
ap.add_argument("--runs", type=int, default=5)
ap.add_argument("--problems", type=int, default=103, help="problems per language (Phase 3: 103)")
ap.add_argument("--settings", nargs="+", default=["FULL", "CONCAT", "SHARDED"])
ap.add_argument("--languages", nargs="+", default=["en"], help="Phase 4: e.g. en bn")
ap.add_argument("--logs", default=str(ROOT / "results" / "logs"))
ap.add_argument("--every", type=float, default=5.0, help="seconds between refreshes")
ap.add_argument("--once", action="store_true")
args = ap.parse_args()

try:
    import yaml
    cfg = yaml.safe_load(open(ROOT / "configs" / "config.yaml", encoding="utf-8"))
    ENDPOINTS = {"tested model (Mac)": cfg["endpoints"]["tested"], "simulator (desktop)": cfg["endpoints"]["simulator"]}
except Exception:
    ENDPOINTS = {}

state = {}   # path -> {"pos": bytes read, "recs": list of small dicts}


def read_new(path):
    s = state.setdefault(path, {"pos": 0, "recs": []})
    with open(path, "rb") as f:
        f.seek(s["pos"])
        data = f.read()
    end = data.rfind(b"\n") + 1            # only whole lines (a line may still be being written)
    for line in data[:end].splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        turns = [t for t in r.get("turns", []) if t["role"] == "assistant"]
        s["recs"].append({
            "model": r["tested_model"], "setting": r["setting"], "lang": r.get("language", "en"), "flagged": bool(r.get("flags")), "counts": r.get("counts_in_results", True), "problem": r["problem_id"], "run": r["run_id"],
            "ok": bool(r.get("correct_upstream")), "ours": bool(r.get("correct_ours")), "error": bool(r.get("error")),
            "cut": sum(1 for t in turns if t.get("finish_reason") == "length"), "turns": len(turns),
            "start": datetime.fromisoformat(r["started_at"]), "end": datetime.fromisoformat(r["ended_at"])})
    s["pos"] += end
    return s["recs"]


def ping(url):
    try:
        urllib.request.urlopen(url + "/models", timeout=2).read(1)
        return "up"
    except Exception:
        return "NOT REACHABLE"


def bar(frac, width=24):
    n = int(round(frac * width))
    return "[" + "#" * n + "-" * (width - n) + "]"


def hms(seconds):
    if seconds is None:
        return "unknown"
    h, rem = divmod(int(seconds), 3600)
    return f"{h}h {rem // 60:02d}m"


def render():
    out = [f"Run dashboard - phase '{args.phase}' - {datetime.now().strftime('%H:%M:%S')} - refreshes every {args.every:.0f}s (Ctrl+C to leave)", ""]
    for name, url in ENDPOINTS.items():
        out.append(f"  {name}: {ping(url)}")
    out.append("")
    files = sorted(glob.glob(str(Path(args.logs) / f"{args.phase}_*.jsonl")))
    if not files:
        out.append("No log files yet.")
        return "\n".join(out)
    now = datetime.now(timezone.utc)
    for path in files:
        recs = read_new(path)
        model = Path(path).stem[len(args.phase) + 1:]
        good = [r for r in recs if not r["error"]]
        latest = {}                                   # a conversation retried after an error counts once
        for r in good:
            latest[(r["problem"], r["setting"], r["lang"], r["run"])] = r
        total = args.problems * len(args.languages) * len(args.settings) * args.runs
        done = len(latest)
        out.append(f"{model}   {done}/{total} done  {bar(done / total)} {100 * done / total:.1f}%")
        out.append(f"  {'setting':<13}{'done':>12}{'correct (upstream)':>20}{'correct (ours)':>16}{'cut off':>9}{'avg turns':>11}")
        for lang, st in [(l, s) for l in args.languages for s in args.settings]:
            rs = [r for r in latest.values() if r["setting"] == st and r["lang"] == lang]
            want = args.problems * args.runs
            if rs:
                acc = f"{100 * sum(r['ok'] for r in rs) / len(rs):.1f}%"
                ours = f"{100 * sum(r['ours'] for r in rs) / len(rs):.1f}%"
                cut = sum(r["cut"] for r in rs)
                turns = f"{sum(r['turns'] for r in rs) / len(rs):.1f}"
            else:
                acc = ours = turns = "-"
                cut = 0
            out.append(f"  {lang + ' ' + st:<13}{len(rs):>5}/{want:<6}{acc:>20}{ours:>16}{cut:>9}{turns:>11}")
        errors = sum(1 for r in recs if r["error"])
        flagged = sum(1 for r in recs if r["flagged"] and not r["error"])
        left_out = sum(1 for r in latest.values() if not r["counts"])
        if flagged:
            out.append(f"  flagged attempts: {flagged} (each is redone once); left out of the results after a second flag: {left_out}")
        recent = [r for r in good if (now - r["end"]).total_seconds() <= 600]
        if len(recent) >= 5:
            span = (now - min(r["end"] for r in recent)).total_seconds()
            rate = len(recent) / span                  # conversations per second over the last 10 minutes
            eta = (total - done) / rate if rate else None
            out.append(f"  speed: {rate * 3600:.0f} conversations/hour (last 10 min)   time left: about {hms(eta)}")
        else:
            out.append("  speed: not enough recent data yet")
        out.append(f"  errors logged: {errors} (a restart retries them)   last finished: {max((r['end'] for r in good), default=None) and max(r['end'] for r in good).astimezone().strftime('%H:%M:%S')}")
        out.append("")
    return "\n".join(out)


if args.once:
    print(render())
else:
    try:
        while True:
            text = render()
            print("\033[2J\033[H" + text, flush=True)
            time.sleep(args.every)
    except KeyboardInterrupt:
        pass
