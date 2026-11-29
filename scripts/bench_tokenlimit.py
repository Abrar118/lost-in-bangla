"""Token-limit check for a running llama-server: 8 upstream math problems as FULL prompts, English and Bangla, 2 samples each.

Usage: python scripts/bench_tokenlimit.py <model-key> [--url http://127.0.0.1:8080] [--repeats 2]
Bangla questions in scripts/phase2_bn_problems.json are ad-hoc translations for this check only (not MGSM-Rev2).
Uses tested_max_tokens from configs/config.yaml, and the same sampling and request_extra as real runs.
"answer_in_tail" is a rough check (Bengali digits turned into 0-9; the right number appears in the last 300 characters).
"""
import argparse, json, pathlib, sys, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from config import ROOT, load_config

SYS = {"en": "As an expert problem solver solve step by step the following mathematical questions.",
       "bn": "একজন দক্ষ সমস্যা সমাধানকারী হিসেবে নিচের গাণিতিক প্রশ্নগুলো ধাপে ধাপে সমাধান করুন।"}
Q = {"en": "Q: {q}\nA:", "bn": "প্রশ্ন: {q}\nউত্তর:"}
DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--repeats", type=int, default=2)
    a = ap.parse_args()
    cfg = load_config()
    en = {x["task_id"]: x["question"] for x in json.load(open(ROOT / "upstream/data/sharded_instructions_600.json", encoding="utf-8")) if x["task"] == "math"}
    bn = json.load(open(ROOT / "scripts/phase2_bn_problems.json", encoding="utf-8"))
    for lang in ("en", "bn"):
        for tid, item in bn.items():
            q = en[tid] if lang == "en" else item["bn"]
            for rep in range(a.repeats):
                body = {"model": a.model, "messages": [{"role": "system", "content": SYS[lang]}, {"role": "user", "content": Q[lang].format(q=q)}],
                        "max_tokens": cfg["tested_max_tokens"], **cfg["tested_sampling"], **cfg["tested_models"][a.model]["request_extra"]}
                r = post(a.url + "/v1/chat/completions", body)
                ch = r["choices"][0]
                text = (ch["message"].get("content") or "").translate(DIGITS).replace(",", "")
                print(json.dumps({"model": a.model, "lang": lang, "problem": tid, "rep": rep, "tokens": r["usage"]["completion_tokens"],
                                  "finish": ch["finish_reason"], "answer_in_tail": item["answer"] in text[-300:],
                                  "had_reasoning": bool(ch["message"].get("reasoning_content"))}, ensure_ascii=False), flush=True)


main()
