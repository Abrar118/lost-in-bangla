"""All pilots on one screen (read-only: it only reads the logs).

    python scripts/pilot_dashboard.py           # refreshes every 5 s, Ctrl+C to leave
    python scripts/pilot_dashboard.py --once
ours = share right under our checker; cut = replies stopped by the reply limit; errors = chats with no good attempt yet.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import conv_log  # noqa: E402
from config import load_config  # noqa: E402

CFG = load_config()
NEW = ["qwen3.5-9b", "tigerllm-12b"]
PILOTS = [  # (title, phase, models, chats per model), in the order they run
    ("1. Math, Bangla", "pilot", NEW, 150),
    ("2. Database small test", "database_smoke", NEW, 27),
    ("3. Code small test", "code_smoke", NEW, 27),
    ("4. Database, Bangla", "database_pilot", list(CFG["tested_models"]), 150),
    ("5. Code, Bangla", "code_pilot", list(CFG["tested_models"]), 150),
]


def read(path):
    out = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:      # a line that is still being written
                pass
    return out


def screen():
    running = subprocess.run(["pgrep", "-f", "run_conversations.py"], capture_output=True).returncode == 0
    since = (datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat()
    lines, total, done_all = [], 0, 0
    for title, phase, models, n in PILOTS:
        lines.append(f"\n{title}")
        for m in models:
            path = ROOT / CFG["paths"]["logs_dir"] / f"{phase}_{m}.jsonl"
            recs = read(path)
            good = {conv_log.key_of(r): r for r in recs if not r.get("error")}
            bad = len({conv_log.key_of(r) for r in recs if r.get("error")} - set(good))
            kept = [r for r in good.values() if conv_log.counts(r)]
            done, total, done_all = len(kept), total + n, done_all + len(kept)
            ours = f"{100 * sum(r['correct_ours'] for r in kept) / done:5.1f}%" if done else "     -"
            cut = sum(t.get("finish_reason") == "length" for r in kept for t in r["turns"] if t["role"] == "assistant")
            if done >= n:
                state = "done"
            elif running and recs and time.time() - path.stat().st_mtime < 600:
                rate = sum((r.get("ended_at") or "") > since for r in kept) / 10
                state = "RUNNING" + (f", about {(n - done) / rate:.0f} min left" if rate else "")
            else:
                state = "stopped" if recs else "waiting"
            bar = ("#" * round(20 * done / n)).ljust(20, ".")
            lines.append(f"  {m:14} {bar} {done:4}/{n:<4} ours {ours}  cut {cut:<3} errors {bad:<3} {state}")
    head = f"All pilots  {datetime.now():%H:%M:%S}   {done_all}/{total} chats ({100 * done_all / total:.1f}%)   runner: {'on' if running else 'off'}"
    return "\n".join([head, *lines])


while True:
    text = screen()
    print(("" if "--once" in sys.argv else "\033[2J\033[H") + text, flush=True)
    if "--once" in sys.argv:
        break
    try:
        time.sleep(5)
    except KeyboardInterrupt:
        break
