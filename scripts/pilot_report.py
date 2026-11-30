"""04b numbers from the logs: the Bangla FULL pilot table (30% rule) and the noise run (how wide the 95% range for Delta would be).

    python scripts/pilot_report.py                       # reads results/logs/pilot_<model>.jsonl and noise_<model>.jsonl
    python scripts/pilot_report.py --noise-model phi4    # which model's noise run to use
Writes results/pilot_report.md. Conversations flagged twice (counts_in_results false) are left out and counted separately.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from config import load_config  # noqa: E402
import conv_log  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--logs", default=str(ROOT / "results" / "logs"))
ap.add_argument("--out", default=str(ROOT / "results" / "pilot_report.md"))
ap.add_argument("--noise-model", help="model of the noise run (default: the one with a noise log)")
ap.add_argument("--threshold", type=float, default=5.0, help="half-width limit in points (04b rule, approved 2026-11-28)")
ap.add_argument("--draws", type=int, default=10000)
args = ap.parse_args()
CFG = load_config()


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
    except FileNotFoundError:
        return []


def final_records(recs):
    """One record per conversation (the last attempt without an error), split into counted and left-out ones."""
    last = {}
    for r in recs:
        if not r.get("error"):
            last[conv_log.key_of(r)] = r
    kept = [r for r in last.values() if conv_log.counts(r)]
    return kept, len(last) - len(kept)


out = ["# Pilot report (04b)", ""]
# ---- 1. Bangla FULL pilot: 30% rule --------------------------------------------------------
out += ["## Bangla FULL pilot, 3 runs per problem", "", "| Model | Conversations | Correct (ours) | Correct (upstream) | Replies cut off | Flagged twice (left out) | At least 30%? |", "| --- | --- | --- | --- | --- | --- | --- |"]
for m in CFG["tested_models"]:
    kept, left_out = final_records([r for r in read(Path(args.logs) / f"pilot_{m}.jsonl") if r["language"] == "bn" and r["setting"] == "FULL"])
    if not kept:
        out.append(f"| {m} | not run | | | | | |")
        continue
    acc = 100 * np.mean([r["correct_ours"] for r in kept])
    up = 100 * np.mean([r["correct_upstream"] for r in kept])
    replies = [t for r in kept for t in r["turns"] if t["role"] == "assistant"]
    cut = 100 * np.mean([t.get("finish_reason") == "length" for t in replies])
    out.append(f"| {m} | {len(kept)} | {acc:.1f}% | {up:.1f}% | {cut:.2f}% | {left_out} | {'yes' if acc >= 30 else 'NO: replace this model (ask the user)'} |")
out += ["", "A model under 30% is replaced, not dropped (user rule, 2026-12-01). A cut-off rate above 1% means: raise the token limit and rerun.", ""]

# ---- 2. Noise run -----------------------------------------------------------------------------
noise = [m for m in CFG["tested_models"] if (Path(args.logs) / f"noise_{m}.jsonl").exists()]
model = args.noise_model or (noise[0] if noise else None)
if model:
    kept, left_out = final_records(read(Path(args.logs) / f"noise_{model}.jsonl"))
    cell = {}
    for r in kept:
        cell.setdefault((r["problem_id"], r["language"], r["setting"]), []).append(100.0 * r["correct_ours"])
    mean = {k: float(np.mean(v)) for k, v in cell.items()}
    out += [f"## Noise run: {model}", "", "| Language | CONCAT | SHARDED | CONCAT - SHARDED |", "| --- | --- | --- | --- |"]
    gap = {}
    for lang in ("en", "bn"):
        c = np.mean([v for (p, l, s), v in mean.items() if l == lang and s == "CONCAT"]) if mean else float("nan")
        s_ = np.mean([v for (p, l, s), v in mean.items() if l == lang and s == "SHARDED"]) if mean else float("nan")
        gap[lang] = c - s_
        out.append(f"| {lang} | {c:.1f}% | {s_:.1f}% | {c - s_:.1f} |")
    pids = sorted({p for (p, _, _) in mean})
    deltas = [(mean[(p, "bn", "CONCAT")] - mean[(p, "bn", "SHARDED")]) - (mean[(p, "en", "CONCAT")] - mean[(p, "en", "SHARDED")])
              for p in pids if all((p, l, s) in mean for l in ("en", "bn") for s in ("CONCAT", "SHARDED"))]
    out += ["", f"Delta in this run (Bangla gap minus English gap): {gap['bn'] - gap['en']:.1f} points. Problems with all four cells: {len(deltas)} of {len(pids)}. Conversations flagged twice and left out: {left_out}.", ""]
    if len(deltas) >= 10:
        rng = np.random.default_rng(42)
        d = np.array(deltas)
        half = {}
        for n in (100, 200):
            means = d[rng.integers(0, len(d), size=(args.draws, n))].mean(axis=1)
            lo, hi = np.percentile(means, [2.5, 97.5])
            half[n] = (hi - lo) / 2
        out += [f"## How wide would the 95% range for Delta be?", "",
                f"We drew N problems with replacement from the {len(d)} pilot problems, took the mean Delta, and repeated {args.draws:,} times (fixed seed 42).", "",
                "| Problems in the main set | Expected half-width (points) |", "| --- | --- |", f"| 100 | +-{half[100]:.1f} |", f"| 200 | +-{half[200]:.1f} |", "",
                "With 3 runs per problem here and 5 in the main runs, this slightly overstates the noise.", ""]
        if half[100] <= args.threshold:
            out.append(f"**Decision by the rule: keep 100 problems** (half-width +-{half[100]:.1f} is within +-{args.threshold:.0f}).")
        elif half[200] <= args.threshold:
            out.append(f"**Decision by the rule: grow to 200 problems** (+-{half[100]:.1f} at 100 is wider than +-{args.threshold:.0f}; +-{half[200]:.1f} at 200 is within it).")
        else:
            out.append(f"**Decision by the rule: use 200 problems, the most we have**, and say so plainly: even 200 gives +-{half[200]:.1f}, wider than +-{args.threshold:.0f}.")
        out.append("Growing to 200 doubles the main runs: recompute the time estimate and ask before any cuts (design change).")
    else:
        out.append("Not enough complete problems to estimate the range yet.")
else:
    out += ["## Noise run", "", "No noise log found (results/logs/noise_<model>.jsonl)."]
text = "\n".join(out) + "\n"
Path(args.out).write_text(text, encoding="utf-8")
print(text)
