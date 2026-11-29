"""Live progress of scripts/make_shards.py. Run from anywhere: python3 scripts/shard_progress.py  (Ctrl+C stops it)."""
import json, os, pathlib, time

R = pathlib.Path(__file__).resolve().parents[1]
splits = json.load(open(R / "data/final/splits.json"))
t0 = time.time()
while True:
    print("\033[2J\033[H", end="")
    print("English shards (Ctrl+C to stop)   watching %d min\n" % ((time.time() - t0) / 60))
    for s in ("pilot", "main", "reserve"):
        p = R / f"data/translation/english_{s}.jsonl"
        rows = [json.loads(l) for l in open(p, encoding="utf-8")] if p.exists() else []
        sim = [r["seconds"] for r in rows if r["shard_source"] == "simulator"]
        line = f"{s:8} {len(rows):3}/{len(splits[s])} problems"
        if sim:
            left = sum(1 for n in splits[s] if str(n) not in splits["overlap"]) - len(sim)
            line += f"   flagged {sum(bool(r['flags']) for r in rows)}   retries {sum(r['attempts'] > 1 for r in rows)}   avg {sum(sim)/len(sim):.1f} s   about {max(left,0)*sum(sim)/len(sim)/60:.0f} min left"
        print(line)
    time.sleep(5)
