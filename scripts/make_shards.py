"""04a step 4: English shards for one set (pilot / main / reserve) from data/final/splits.json.

Overlap problems (also in upstream's math set) reuse upstream's shards. Every other problem is sharded on the local simulator with
upstream's prompts: prompts/math/gsm8k_lazification_segment.txt, then gsm8k_lazification_conversational.txt, then lazification_verification.txt.
Automatic checks flag problems for a person (they do not drop them): see check_shards(). Finished problems are kept in <out>.jsonl and skipped on a re-run.

  python scripts/make_shards.py pilot [--limit 3] [--out data/translation/english_pilot.json] [--attempts 3]
Writes <out> (list of items, the format scripts/translation.py reads) and <out>.log.jsonl (every simulator call: prompt, reply, seconds).
"""
import argparse, collections, csv, json, pathlib, re, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from model_local import generate_json   # routes to the simulator in configs/config.yaml

PROMPTS = ROOT / "upstream/prompts"
NUM = re.compile(r"\d+(?:[.,]\d+)*")


def prompt(name):
    return (PROMPTS / name).read_text(encoding="utf-8")


def numbers(text):
    return collections.Counter(n.replace(",", "") for n in NUM.findall(text))


def squash(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def call(log, pid, purpose, name, variables, temperature):
    t0 = time.time()
    r = generate_json([{"role": "user", "content": prompt(name)}], variables=variables, temperature=temperature, return_metadata=True, purpose=purpose)
    log.write(json.dumps({"problem": pid, "purpose": purpose, "temperature": temperature, "seconds": round(time.time() - t0, 2), "prompt_tokens": r["prompt_tokens"],
                          "reply_tokens": r["completion_tokens"], "finish": r["finish_reason"], "reply": r["message"]}, ensure_ascii=False) + "\n")
    log.flush()
    return r["message"]


def check_shards(question, answer, shards, segments=None):
    """Automatic checks from 04a: shard 1 states the goal, all shards together hold every number of the question, the answer is not leaked."""
    flags, texts = [], [s["shard"] for s in shards]
    if not 2 <= len(shards) <= 10:
        flags.append(f"{len(shards)} shards (expected 2 to 10)")
    if "?" not in texts[0] and not re.search(r"\b(how|what|calculate|find|total|many|much)\b", texts[0].lower()):
        flags.append("shard 1 may not state the goal")
    q, s = numbers(question), numbers(" ".join(texts))
    if q - s:
        flags.append(f"numbers of the question missing from the shards: {dict(q - s)}")
    ans = answer.replace(",", "").strip()
    if ans and ans not in q and s.get(ans):
        flags.append(f"the final answer {ans} appears in the shards but not in the question (possible leak)")
    if segments:
        low = squash(question)
        bad = [x["segment"] for x in segments if squash(x["segment"]) not in low]
        if bad:
            flags.append(f"{len(bad)} segment(s) are not exact excerpts of the question, e.g. {bad[0][:60]!r}")
    return flags


def shard_one(pid, question, answer, log, attempts):
    best = None
    for k in range(attempts):
        temp = 0.0 if k == 0 else 0.7           # first try is deterministic; retries must differ
        try:
            seg = call(log, pid, "segment", "math/gsm8k_lazification_segment.txt", {"QUESTION": question}, temp)
            segs = seg["segments"] if isinstance(seg, dict) else seg
            con = call(log, pid, "conversational", "math/gsm8k_lazification_conversational.txt",
                       {"QUESTION": question, "SEGMENTS": json.dumps(segs, ensure_ascii=False)}, temp)
            shards = [{"shard_id": 1, "shard": con["initial_query"].strip()}] + [{"shard_id": i + 2, "shard": h["hint"].strip()} for i, h in enumerate(con["hints"])]
            ver_in = {"initial_segment": con["initial_segment"], "initial_shard": con["initial_query"],
                      "shards": [{"segment": h["segment"], "shard": h["hint"]} for h in con["hints"]]}
            ver = call(log, pid, "verification", "lazification_verification.txt", {"QUERY": question, "SHARDS": json.dumps(ver_in, ensure_ascii=False)}, temp)
        except Exception as e:                  # bad JSON, missing key, server error: try again
            best = best or {"shards": [], "flags": [f"attempt {k + 1} failed: {type(e).__name__}: {e}"], "attempts": k + 1}
            continue
        flags = check_shards(question, answer, shards, segs)
        if "complete" not in [str(v).lower() for v in ver.values()]:
            flags.append(f"verification says incomplete: {json.dumps(ver, ensure_ascii=False)[:200]}")
        best = {"shards": shards, "flags": flags, "attempts": k + 1}
        if not flags:
            break
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set", choices=["pilot", "main", "reserve"])
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out")
    ap.add_argument("--attempts", type=int, default=3)
    a = ap.parse_args()
    out = pathlib.Path(a.out) if a.out else ROOT / f"data/translation/english_{a.set}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".jsonl")
    done = {json.loads(l)["task_id"]: json.loads(l) for l in open(part, encoding="utf-8")} if part.exists() else {}
    splits = json.load(open(ROOT / "data/final/splits.json", encoding="utf-8"))
    mg = list(csv.reader(open(ROOT / "data/raw/mgsm_rev2/mgsm_en.tsv", encoding="utf-8"), delimiter="\t"))
    up = {x["task_id"]: x for x in json.load(open(ROOT / "upstream/data/sharded_instructions_600.json", encoding="utf-8"))}
    ids = splits[a.set][:a.limit]
    t_start, times = time.time(), []
    with open(part, "a", encoding="utf-8") as pf, open(out.with_suffix(".log.jsonl"), "a", encoding="utf-8") as log:
        for n in ids:
            pid = f"mgsm-rev2/{n}"
            if pid in done:
                continue
            question, answer = mg[n - 1][0].strip(), mg[n - 1][1].strip()
            t0 = time.time()
            ov = splits["overlap"].get(str(n))
            if ov:
                shards = up[ov["upstream_task_id"]]["shards"]
                flags = check_shards(question, answer, shards)
                if ov["text_ratio"] < 0.999:
                    flags.append("question was reworded in MGSM-Rev2: a person must check the upstream shards against the Rev2 text")
                res = {"shards": shards, "flags": flags, "attempts": 0}
            else:
                res = shard_one(pid, question, answer, log, a.attempts)
            item = {"task_id": pid, "question": question, "answer": "#### " + answer, "shard_source": f"upstream:{ov['upstream_task_id']}" if ov else "simulator", **res}
            item["seconds"] = round(time.time() - t0, 1)
            pf.write(json.dumps(item, ensure_ascii=False) + "\n"); pf.flush()
            done[pid] = item
            times.append(item["seconds"] if not ov else 0)
            print(f"{pid}: {len(item['shards'])} shards, {item['attempts']} attempt(s), {item['seconds']} s, flags: {item['flags'] or 'none'}", flush=True)
    items = [done[f"mgsm-rev2/{n}"] for n in ids if f"mgsm-rev2/{n}" in done and done[f"mgsm-rev2/{n}"]["shards"]]
    out.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    sim = [x["seconds"] for x in done.values() if x["shard_source"] == "simulator"]
    print(f"\n{len(items)} problems written to {out}; flagged: {sum(bool(x['flags']) for x in items)}; no shards: {sum(1 for n in ids if not done.get(f'mgsm-rev2/{n}', {}).get('shards'))}")
    if sim:
        print(f"simulator-sharded problems: {len(sim)}, mean {sum(sim) / len(sim):.1f} s each, this run {time.time() - t_start:.0f} s")


if __name__ == "__main__":
    main()
