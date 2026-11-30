"""Phase 3 report: P, A90 and U per model and setting, next to the paper's P, plus a hand-check file.

    python scripts/phase3_report.py                  # reads results/logs/repro_<model>.jsonl for the two models
    python scripts/phase3_report.py --logs DIR       # another folder (used by the self-test)

Metrics as in paper section 4.2 (numpy's default percentile method):
  P    mean score over runs and problems
  A90  for each problem the 90th percentile of its run scores, then the mean over problems
  U    for each problem the 90th minus the 10th percentile, then the mean over problems
Score = 1 if the last answer attempt was correct (upstream's checker, as the paper used), else 0.
"""
import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MODELS = {"llama3.1-8b": "Llama-3.1-8B-Instruct", "phi4": "Phi-4"}
SETTINGS = ["FULL", "CONCAT", "SHARDED"]

ap = argparse.ArgumentParser()
ap.add_argument("--logs", default=str(ROOT / "results" / "logs"))
ap.add_argument("--phase", default="repro")
ap.add_argument("--out", default=str(ROOT / "results"))
args = ap.parse_args()

paper = {(r["model"], r["setting"]): float(r["value"]) for r in csv.DictReader(open(ROOT / "data" / "paper_numbers.csv", encoding="utf-8"))}
out_dir = Path(args.out)
rows, errors, sharded = [], defaultdict(int), []
for key, name in MODELS.items():
    path = Path(args.logs) / f"{args.phase}_{key}.jsonl"
    if not path.exists():
        continue
    recs = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    latest = {}                                    # a rerun may log a conversation again; keep the last one without an error
    for r in recs:
        k = (r["problem_id"], r["setting"], r["run_id"])
        if r.get("error"):
            errors[key] += 1
            continue
        latest[k] = r
    for setting in SETTINGS:
        by_problem = defaultdict(list)
        for (pid, st, run), r in latest.items():
            if st == setting:
                by_problem[pid].append(1.0 if r["correct_upstream"] else 0.0)
        if not by_problem:
            continue
        runs = [np.array(v) for v in by_problem.values()]
        P = 100 * np.mean(np.concatenate(runs))
        A90 = 100 * np.mean([np.percentile(v, 90) for v in runs])
        U = 100 * np.mean([np.percentile(v, 90) - np.percentile(v, 10) for v in runs])
        rows.append({"model": name, "setting": setting, "problems": len(runs), "conversations": sum(len(v) for v in runs),
                     "P": P, "A90": A90, "U": U, "paper_P": paper.get((name, setting))})
    sharded += [r for r in latest.values() if r["setting"] == "SHARDED"]

lines = ["| Model | Setting | Problems | Conversations | P (ours) | P (paper) | A90 | U |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
for r in rows:
    pp = f"{r['paper_P']:.1f}" if r["paper_P"] is not None else "n/a"
    lines.append(f"| {r['model']} | {r['setting']} | {r['problems']} | {r['conversations']} | {r['P']:.1f} | {pp} | {r['A90']:.1f} | {r['U']:.1f} |")
lines += ["", "Gate (SHARDED at least 10 points below FULL, for both models):"]
for key, name in MODELS.items():
    p = {r["setting"]: r["P"] for r in rows if r["model"] == name}
    if "FULL" in p and "SHARDED" in p:
        gap = p["FULL"] - p["SHARDED"]
        lines.append(f"- {name}: FULL - SHARDED = {gap:.1f} points -> {'pass' if gap >= 10 else 'FAIL'}")
    else:
        lines.append(f"- {name}: not enough data yet")
lines.append(f"\nConversations that ended in an error (retried by a rerun): {dict(errors) or 'none'}")
text = "\n".join(lines)
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "phase3_table.md").write_text(text + "\n", encoding="utf-8")
print(text)

# Hand-check file: 20 random SHARDED conversations (10 per model if both exist), fixed seed.
if sharded:
    rng = random.Random(42)
    pick = []
    for key in MODELS:
        mine = sorted((r for r in sharded if r["tested_model"] == key), key=lambda r: r["conversation_id"])
        pick += rng.sample(mine, min(10, len(mine)))
    md = ["# Phase 3 hand-check: 20 SHARDED conversations", "",
          "For each one tick: (1) simulator revealed too much at once, (2) simulator leaked the answer, (3) a correct answer marked wrong or the reverse.", ""]
    for r in pick:
        md += [f"## {r['conversation_id']} - {r['tested_model']} - {r['problem_id']} - run {r['run_id']}",
               f"Shard order: {r['shard_order']}. Marked {'correct' if r['correct_upstream'] else 'wrong'} by upstream's checker; extracted answer: {r['extracted_answer']!r}", ""]
        for i, t in enumerate(r["turns"]):
            md += [f"**{t['role']} (turn {i})**", "", t["text"], ""]
        md += ["Check: revealed too much [ ]   leaked answer [ ]   marking wrong [ ]   notes:", ""]
    (out_dir / "phase3_handcheck.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\nhand-check file: {out_dir / 'phase3_handcheck.md'} ({len(pick)} conversations)")
