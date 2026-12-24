"""Live terminal dashboard for a run (read-only: it only reads the log files and pings the two servers).

    python scripts/dashboard.py --phase pilot --languages bn --problems 50 --settings FULL --runs 3 --models all
    python scripts/dashboard.py                       # Phase 3 (phase "repro"), 5 runs, FULL CONCAT SHARDED, English
    python scripts/dashboard.py --once                # print once and exit
--models all  also shows the models in configs/config.yaml that have not started yet ("waiting").
Press Ctrl+C to leave it. It never changes anything and does not slow the run. NO_COLOR=1 turns colours off.
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from conv_log import is_done  # noqa: E402  (the runner's own rule for a finished conversation)
ap = argparse.ArgumentParser()
ap.add_argument("--phase", default="repro")
ap.add_argument("--runs", type=int, default=5)
ap.add_argument("--problems", type=int, default=103, help="problems per language (Phase 3: 103)")
ap.add_argument("--settings", nargs="+", default=["FULL", "CONCAT", "SHARDED"])
ap.add_argument("--languages", nargs="+", default=["en"], help="Phase 4: e.g. en bn")
ap.add_argument("--models", nargs="+", help="models to show, or 'all' (everything in config.yaml). Default: the models that have a log")
ap.add_argument("--logs", default=str(ROOT / "results" / "logs"))
ap.add_argument("--every", type=float, default=5.0, help="seconds between refreshes")
ap.add_argument("--once", action="store_true")
args = ap.parse_args()

try:
    import yaml
    cfg = yaml.safe_load(open(ROOT / "configs" / "config.yaml", encoding="utf-8"))
    ENDPOINTS = {"tested model (Mac)": cfg["endpoints"]["tested"], "simulator (desktop)": cfg["endpoints"]["simulator"]}
    CONFIG_MODELS = list(cfg["tested_models"])
except Exception:
    ENDPOINTS, CONFIG_MODELS = {}, []

COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ
if os.name == "nt":
    os.system("")          # constant empty command, no input: it only switches Windows terminals to ANSI colours


def c(code, text):
    return f"\033[{code}m{text}\033[0m" if COLOR else text


GREEN, YELLOW, RED, CYAN, DIM, BOLD = "32", "33", "31", "36", "2", "1"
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
            "setting": r["setting"], "lang": r.get("language", "en"), "problem": r["problem_id"], "run": r["run_id"],
            "flagged": bool(r.get("flags")), "counts": r.get("counts_in_results", True), "error": bool(r.get("error")), "done": is_done(r),
            "up": bool(r.get("correct_upstream")), "ours": bool(r.get("correct_ours")),
            "cut": sum(1 for t in turns if t.get("finish_reason") == "length"), "turns": len(turns),
            "tokens": sum(t.get("tokens") or 0 for t in turns),
            "start": datetime.fromisoformat(r["started_at"]), "end": datetime.fromisoformat(r["ended_at"])})
    s["pos"] += end
    return s["recs"]


def up(url):
    try:
        urllib.request.urlopen(url + "/models", timeout=2).read(1)
        return True
    except Exception:
        return False


def bar(frac, width, color=CYAN):
    n = max(0, min(width, int(round(frac * width))))
    return c(GREEN if n == width else color, "█" * n) + c(DIM, "░" * (width - n))


def hm(seconds):
    if seconds is None:
        return "?"
    h, rem = divmod(int(seconds), 3600)
    return f"{h}h {rem // 60:02d}m" if h else f"{rem // 60}m {int(rem % 60):02d}s"


def pct(rs, key):
    return f"{100 * sum(r[key] for r in rs) / len(rs):5.1f}%" if rs else "    -"


def spark(times, now, bins=12, minutes=10):
    counts = [0] * bins
    for t in times:
        k = int((now - t).total_seconds() // (60 * minutes))
        if 0 <= k < bins:
            counts[bins - 1 - k] += 1
    top = max(counts) or 1
    return "".join("·" if n == 0 else "▁▂▃▄▅▆▇█"[min(7, int(7 * n / top))] for n in counts)


def model_list(files):
    logged = {Path(p).stem[len(args.phase) + 1:]: p for p in files}
    if not args.models:
        return [(m, p) for m, p in sorted(logged.items())]
    names = CONFIG_MODELS if args.models == ["all"] else args.models
    return [(m, logged.get(m)) for m in names]


def render(level=0):      # 0 full tables, 1 one line per language, 2 one line per model (used when the window is too short)
    width = max(70, min(shutil.get_terminal_size((100, 30)).columns, 110))
    now = datetime.now(timezone.utc)
    files = sorted(glob.glob(str(Path(args.logs) / f"{args.phase}_*.jsonl")))
    models = model_list(files)
    per_model = args.problems * len(args.languages) * len(args.settings) * args.runs
    out = []

    # ---- header -------------------------------------------------------------------------
    first = None
    data = {}
    for m, p in models:
        recs = [r for r in (read_new(p) if p else []) if r["lang"] in args.languages and r["setting"] in args.settings]   # e.g. phase main also holds en/bn
        latest = {}                                    # a conversation retried after an error counts once
        for r in recs:
            if r["done"]:
                latest[(r["problem"], r["setting"], r["lang"], r["run"])] = r
        data[m] = (recs, latest)
        if recs:
            first = min(first or recs[0]["start"], min(r["start"] for r in recs))
    out.append(c(BOLD, f" Run dashboard") + c(DIM, f"  phase '{args.phase}'  ·  {' '.join(args.languages)}  ·  {' '.join(args.settings)}  ·  {args.problems} problems × {args.runs} runs  ·  {datetime.now():%H:%M:%S}"))
    status = []
    for name, url in ENDPOINTS.items():
        ok = up(url)
        status.append((c(GREEN, "●") if ok else c(RED, "●")) + f" {name} " + (c(GREEN, "up") if ok else c(RED, "NOT REACHABLE")))
    out.append(" " + "     ".join(status) + (c(DIM, f"     running for {hm((now - first).total_seconds())}") if first else ""))
    out.append(c(DIM, " " + "─" * (width - 2)))
    if not models:
        out.append(" No log files yet.")
        return out

    # ---- overall -------------------------------------------------------------------------
    total_all = per_model * len(models)
    done_all = sum(len(d[1]) for d in data.values())
    all_end = [r["end"] for d in data.values() for r in d[1].values()]
    waiting = [m for m, d in data.items() if not d[0]]
    line = f" {c(BOLD, 'Overall')}  {bar(done_all / total_all, 30)}  {done_all}/{total_all}  {100 * done_all / total_all:.1f}%"
    if waiting and done_all < total_all:
        line += c(DIM, f"   ({len(waiting)} model{'s' if len(waiting) > 1 else ''} not started)")
    out.append(line)
    if all_end:
        out.append(c(DIM, f" finished per 10 min, last 2 h  ") + c(CYAN, spark(all_end, now)) + c(DIM, "  (oldest → now)"))
    out.append("")

    # ---- one block per model --------------------------------------------------------------
    for m, _ in models:
        recs, latest = data[m]
        done = len(latest)
        if not recs:
            out.append(f" {c(DIM, '○ ' + m)}  {c(DIM, 'waiting / starting')}")
            out.append("")
            continue
        last_end = max((r["end"] for r in latest.values()), default=None)
        idle = (now - last_end).total_seconds() if last_end else None
        if done >= per_model:
            tag, col = "DONE", GREEN
        elif idle is not None and idle <= 600:
            tag, col = "RUNNING", CYAN
        else:
            tag, col = "NO PROGRESS FOR %s" % hm(idle), YELLOW
        recent = [r for r in latest.values() if (now - r["end"]).total_seconds() <= 600]
        speed = eta = None
        if len(recent) >= 5 and done < per_model:
            span = (now - min(r["end"] for r in recent)).total_seconds()
            speed = len(recent) / span * 60
            eta = (per_model - done) / (speed / 60) if speed else None
        head = f" {c(col, '●')} {c(BOLD, m)}  {c(col, tag)}  {bar(done / per_model, 24)}  {done}/{per_model}  {100 * done / per_model:.0f}%"
        if tag == "RUNNING":
            head += c(DIM, f"   {speed:.1f}/min · about {hm(eta)} left" if speed else "   warming up")
        out.append(head)
        if level == 1:
            for lang in args.languages:
                segs = []
                for st in args.settings:
                    rs = [r for r in latest.values() if r["setting"] == st and r["lang"] == lang]
                    want = args.problems * args.runs
                    segs.append(f"{st.ljust(7)} {bar(len(rs) / want, 6)} {len(rs):>3}/{want:<3} {pct([r for r in rs if r['counts']], 'ours')}")
                out.append(f"    {c(BOLD, lang.ljust(3))} " + "  ".join(segs))
            out.append("")
            continue
        if level == 2:
            out.append("")
            continue
        out.append(c(DIM, f"    {'':<10} {'':<16} {'done':>9}   {'ours':>6}  {'upstream':>8}  {'cut':>4}  {'turns':>5}  {'tokens/reply':>12}"))
        for lang in args.languages:
            for st in args.settings:
                rs = [r for r in latest.values() if r["setting"] == st and r["lang"] == lang]
                kept = [r for r in rs if r["counts"]]
                want = args.problems * args.runs
                cut = sum(r["cut"] for r in rs)
                replies = sum(r["turns"] for r in rs)
                tokens = f"{sum(r['tokens'] for r in rs) / replies:,.0f}" if replies else "-"
                turns = f"{sum(r['turns'] for r in rs) / len(rs):.1f}" if rs else "-"
                label = f"{lang} {st}"
                out.append(f"    {c(BOLD, label.ljust(10))} {bar(len(rs) / want, 16)} {len(rs):>4}/{want:<4}  {c(BOLD, pct(kept, 'ours'))}  {pct(kept, 'up'):>8}  "
                           f"{c(YELLOW if cut else DIM, f'{cut:>4}')}  {turns:>5}  {tokens:>12}")
        notes = []
        errors = sum(1 for r in recs if r["error"] and not r["done"])
        final = sum(1 for r in latest.values() if r["error"])
        flagged = sum(1 for r in recs if r["flagged"] and not r["error"])
        left_out = sum(1 for r in latest.values() if not r["counts"])
        notes.append(c(RED, f"{errors} errors (retried at the end of the run)") if errors else c(DIM, "no errors"))
        if final:
            notes.append(c(YELLOW, f"{final} ended at context full / unfinished source (final, counted wrong)"))
        if flagged:
            notes.append(c(YELLOW, f"{flagged} flagged attempts (each redone once), {left_out} left out of the results"))
        if last_end:
            notes.append(c(DIM, f"last finished {last_end.astimezone():%H:%M:%S}"))
        out.append("    " + "  ·  ".join(notes))
        out.append("")
    out.append(c(DIM, f" Ctrl+C to leave · refreshes every {args.every:.0f}s · 'ours'/'upstream' = share correct under each checker · cut = replies stopped by the token limit"))
    return out


ANSI = re.compile(r"\033\[[0-9;?]*[A-Za-z]")


def clip(line, width):
    """Cut a line to the window width (ANSI colour codes do not count), so nothing wraps and scrolls the screen."""
    out, seen, i = [], 0, 0
    while i < len(line):
        m = ANSI.match(line, i)
        if m:
            out.append(m.group())
            i = m.end()
        elif seen < width:
            out.append(line[i])
            seen += 1
            i += 1
        else:
            i += 1
    return "".join(out) + ("\033[0m" if COLOR else "")


def draw():
    size = shutil.get_terminal_size((100, 30))
    lines = render()
    if len(lines) > size.lines - 1:
        lines = render(1)                              # too tall: one line per language
    if len(lines) > size.lines - 1:
        lines = render(2)                              # still too tall: one line per model
    if len(lines) > size.lines - 1:
        lines = lines[:size.lines - 2] + [c(DIM, " ... window too short, make it taller")]
    sys.stdout.write("\033[H" + "".join(clip(l, size.columns - 1) + "\033[K\n" for l in lines).rstrip("\n") + "\033[J")
    sys.stdout.flush()


if args.once:
    print("\n".join(render()))
else:
    try:
        sys.stdout.write("\033[?1049h\033[?7l\033[2J\033[?25l")   # own screen (no scroll-back trail), no line wrap, hide the cursor; frames redraw in place
        while True:
            draw()
            time.sleep(args.every)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\033[?7h\033[?1049l")
