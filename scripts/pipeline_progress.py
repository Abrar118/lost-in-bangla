"""Live progress of the whole English->Bangla pipeline, per set. Run: python3 scripts/pipeline_progress.py  (Ctrl+C stops it).
Counts batch files per stage: shards made by Codex Sol (pilot: only the 15 problems Qwen failed), translated by Codex Sol, translation reviewed by Claude, by Gemini Neon."""
import json, pathlib, time

R = pathlib.Path(__file__).resolve().parents[1]
T = R / "data/translation"


def count(p):
    return len(list(p.glob("batch_*.json"))) if p.exists() else 0


t0 = time.time()
while True:
    print("\033[2J\033[H", end="")
    print("Pipeline progress (Ctrl+C to stop)   watching %d min\n" % ((time.time() - t0) / 60))
    print(f"{'set':8} {'shards':>14} {'translated':>14} {'claude':>14} {'gemini':>14}")
    for s in ("pilot", "main", "reserve"):
        si, so = count(T / "shards_todo" / s), count(T / "shards_sol" / s)
        ti = count(T / s / "in")
        cells = [f"{so}/{si} batches" if si else "-", f"{count(T / s / 'out')}/{ti} batches" if ti else "-",
                 f"{count(T / s / 'review_claude')}/{ti} batches" if ti else "-", f"{count(T / s / 'review_gemini')}/{ti} batches" if ti else "-"]
        print(f"{s:8} " + " ".join(f"{c:>14}" for c in cells))
    time.sleep(5)
