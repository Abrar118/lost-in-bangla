"""Token counts for 04d analysis 3, with each tested model's own tokeniser (its llama-server /tokenize). Starts one server at a time.

    python scripts/token_counts.py                    # math: writes results/analysis/tokens.json (about 5 minutes)
    python scripts/token_counts.py --domain actions   # Actions: writes results/analysis/tokens_actions.json
Per model it stores: tokens and words of every problem's shard text (math: en, bn; Actions: en, bn, bl); the conversation length of every counted
SHARDED conversation (system message + all user messages + all replies, tokens of the text only, chat-template tokens not counted);
and the visible tokens of each reply for gpt-oss, and for any other conversation with a reply that holds thinking text
(the logged 'tokens' of such a reply also counts the thinking).
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from config import load_config  # noqa: E402
from records import final_records  # noqa: E402

CFG = load_config()
BASE = CFG["endpoints"]["tested"].rsplit("/v1", 1)[0]
ap = argparse.ArgumentParser()
ap.add_argument("--domain", choices=("math", "actions"), default="math")
ACT = ap.parse_args().domain == "actions"
OUT = ROOT / "results" / "analysis" / ("tokens_actions.json" if ACT else "tokens.json")
LANGS = ("en", "bn", "bl") if ACT else ("en", "bn")


def count(text):
    req = urllib.request.Request(BASE + "/tokenize", data=json.dumps({"content": text}).encode(), headers={"Content-Type": "application/json"})
    return len(json.loads(urllib.request.urlopen(req, timeout=120).read())["tokens"])


def up(model):
    try:
        return model in urllib.request.urlopen(CFG["endpoints"]["tested"] + "/models", timeout=3).read().decode()
    except Exception:
        return False


problems = json.load(open(ROOT / "data" / "final" / ("actions.json" if ACT else "main.json"), encoding="utf-8"))["problems"]
if not ACT and "bl" in problems[0]:
    LANGS = ("en", "bn", "bl")      # math Banglish (2026-12-11)
result = json.load(open(OUT)) if OUT.exists() else {}
for model in CFG["tested_models"]:
    if model in result and all(f"{p['task_id']}|{l}" in result[model]["shards"] for p in problems for l in LANGS):
        continue      # counted already for every language (a model counted before math Banglish existed is counted again)
    if up(model):
        sys.exit("Something already answers on port 8080. Stop it first.")
    srv = subprocess.Popen([sys.executable, "scripts/serve.py", model, "--slots", "1"], cwd=ROOT, stdout=open(ROOT / "results" / f"serve_{model}.log", "a"),
                           stderr=subprocess.STDOUT, start_new_session=True)
    try:
        for _ in range(60):
            if up(model):
                break
            time.sleep(5)
        else:
            sys.exit(f"{model}: server did not come up")
        with ThreadPoolExecutor(8) as pool:
            shards = {}
            for p in problems:
                for lang in LANGS:
                    text = "\n".join(s["shard"] for s in p[lang]["shards"])
                    shards[f"{p['task_id']}|{lang}"] = [count(text), len(text.split())]
            recs = [json.loads(l) for l in open(ROOT / "results" / "logs" / f"{'actions' if ACT else 'main'}_{model}.jsonl", encoding="utf-8") if l.strip()]
            kept = [r for r in final_records(recs)[0] if r["setting"] == "SHARDED" and not r.get("error")]
            texts = {r["conversation_id"]: "\n".join(t["text"] or "" for t in r["turns"]) for r in kept}
            ids = list(texts)
            context = dict(zip(ids, pool.map(count, [texts[i] for i in ids])))
            visible = {}
            for r in kept:      # gpt-oss: every conversation; other models: only conversations with a reply that leaked thinking text
                if model == "gpt-oss-20b" or any(t.get("reasoning_text") for t in r["turns"]):
                    visible[r["conversation_id"]] = list(pool.map(count, [t["text"] or " " for t in r["turns"] if t["role"] == "assistant"]))
        result[model] = {"shards": shards, "context": context, "visible": visible}
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(result), encoding="utf-8")
        print(model, "done", len(context), "conversations", flush=True)
    finally:
        try:
            os.killpg(os.getpgid(srv.pid), signal.SIGTERM)
            srv.wait(timeout=20)
        except Exception:
            try:
                os.killpg(os.getpgid(srv.pid), signal.SIGKILL)
            except Exception:
                pass
        time.sleep(8)
