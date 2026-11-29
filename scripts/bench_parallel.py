"""Parallel test for a running llama-server: N conversations at once, each ~2,000-token prompt and up to 300-token reply.

Usage: python scripts/bench_parallel.py <model-key> <N> [--url http://127.0.0.1:8080] [--rounds 2]
The server must be started with -np N and a context of N x the per-conversation size (see HANDOFF / Phase 2 report).
Prints the time for all N to finish and the total reply tokens per second. English prompts only (Bangla speed was measured by bench_speed.py).
"""
import argparse, json, pathlib, sys, threading, time, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from config import ROOT, load_config

TARGET = 2000


def post(url, body, timeout=1800):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def prompt_for(base, k):
    paras = [p.strip() for p in (ROOT / "upstream" / "README.md").read_text(encoding="utf-8").split("\n\n") if len(p.strip()) > 80]
    text, i = f"Document {k}.\n\n", k * 3
    while len(post(base + "/tokenize", {"content": text})["tokens"]) < TARGET:
        text += f"[{i}] {paras[i % len(paras)]}\n\n"
        i += 1
    return text + "Write a detailed summary of the text above, in at least 400 words."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("n", type=int)
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args()
    cfg = load_config()
    extra = cfg["tested_models"][a.model]["request_extra"]
    prompts = [prompt_for(a.url, k) for k in range(a.n)]
    for rnd in range(a.rounds):
        out = [None] * a.n

        def work(k):
            body = {"model": a.model, "messages": [{"role": "user", "content": prompts[k] + f" (round {rnd})"}], "max_tokens": 300,
                    "cache_prompt": False, **cfg["tested_sampling"], **extra}
            out[k] = post(a.url + "/v1/chat/completions", body)

        t0 = time.time()
        ts = [threading.Thread(target=work, args=(k,)) for k in range(a.n)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        wall = time.time() - t0
        toks = sum(o["usage"]["completion_tokens"] for o in out)
        print(json.dumps({"model": a.model, "parallel": a.n, "round": rnd, "wall_s": round(wall, 1), "reply_tokens_total": toks,
                          "reply_tok_s_total": round(toks / wall, 1),
                          "per_request_reply_tok_s": [round(o["timings"]["predicted_per_second"], 1) for o in out]}))


main()
