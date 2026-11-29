"""Time the simulator over the network (Phase 2). Replays the simulator calls of a finished smoke-test log, in order,
one at a time, the way the runner makes them (same body as src/model_local.py). Does the same again with the
assistant replies swapped for Bangla text (a stand-in: not MGSM-Rev2, not real model replies), to see what Bangla costs.
Usage: python scripts/bench_simulator.py [--log results/logs/smoke_llama3.1-8b.jsonl] [--out results/phase2/sim_timing.jsonl]
"""
import argparse, json, pathlib, statistics, sys, time, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from config import ROOT, load_config

CFG = load_config()
BASE = CFG["endpoints"]["simulator"]          # http://host:8081/v1
TEMP = {"user_turn": 1.0, "turn_check": 0.0, "answer_extraction": 0.0}   # as upstream


def post(messages, temperature):
    body = {"model": CFG["simulator"]["key"], "temperature": temperature, "max_tokens": CFG["simulator_max_tokens"],
            "response_format": {"type": "json_object"}, "messages": messages, **CFG["simulator_sampling"], **CFG["simulator"]["request_extra"]}
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=CFG["request_timeout_s"]) as r:
        resp = json.loads(r.read())
    return resp, time.time() - t0


def bangla_version(messages, conv_turns, bn_texts):
    """Swap every assistant reply found in the prompt for Bangla text of at least the same number of characters."""
    text, k = messages[0]["content"], 0
    for t in sorted({x["text"] for x in conv_turns if x["role"] == "assistant"}, key=len, reverse=True):
        if t and t in text:
            bn = ""
            while len(bn) < len(t):
                bn += bn_texts[k % len(bn_texts)] + "\n"
                k += 1
            text = text.replace(t, bn.strip())
    return [{"role": "user", "content": text}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default="results/logs/smoke_llama3.1-8b.jsonl")
    ap.add_argument("--out", default="results/phase2/sim_timing.jsonl")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(ROOT / a.log, encoding="utf-8")]
    bn_texts = json.load(open(ROOT / "scripts/bench_texts_bn.json", encoding="utf-8"))
    out = open(ROOT / a.out, "w", encoding="utf-8")

    pings = []
    for _ in range(10):
        t0 = time.time()
        urllib.request.urlopen(BASE.rsplit("/v1", 1)[0] + "/health", timeout=10).read()
        pings.append(time.time() - t0)
    print(f"network round trip (/health), 10 tries: median {statistics.median(pings)*1000:.0f} ms, max {max(pings)*1000:.0f} ms", flush=True)

    recs = []
    for lang in ("en", "bn"):
        for row in rows:
            for c in row["simulator_calls"]:
                msgs = c["prompt"] if lang == "en" else bangla_version(c["prompt"], row["turns"], bn_texts)
                resp, wall = post(msgs, TEMP[c["purpose"]])
                tm, us = resp.get("timings", {}), resp["usage"]
                rec = {"lang": lang, "setting": row["setting"], "purpose": c["purpose"], "prompt_tokens": us["prompt_tokens"],
                       "reply_tokens": us["completion_tokens"], "wall_s": round(wall, 2), "prompt_ms": round(tm.get("prompt_ms", 0)),
                       "predicted_ms": round(tm.get("predicted_ms", 0)), "cached_tokens": tm.get("cache_n"),
                       "finish": resp["choices"][0]["finish_reason"], "thinking": bool(resp["choices"][0]["message"].get("reasoning_content"))}
                recs.append(rec)
                out.write(json.dumps(rec) + "\n"); out.flush()
                print(json.dumps(rec), flush=True)

    print("SUMMARY")
    for lang in ("en", "bn"):
        for purpose in ("user_turn", "turn_check", "answer_extraction", None):
            r = [x for x in recs if x["lang"] == lang and (purpose is None or x["purpose"] == purpose)]
            if r:
                print(json.dumps({"lang": lang, "purpose": purpose or "ALL", "n": len(r), "mean_wall_s": round(statistics.mean(x["wall_s"] for x in r), 2),
                                  "max_wall_s": max(x["wall_s"] for x in r), "mean_prompt_tokens": round(statistics.mean(x["prompt_tokens"] for x in r)),
                                  "mean_reply_tokens": round(statistics.mean(x["reply_tokens"] for x in r), 1),
                                  "cut_off": sum(x["finish"] == "length" for x in r), "thinking_seen": sum(x["thinking"] for x in r)}))


main()
