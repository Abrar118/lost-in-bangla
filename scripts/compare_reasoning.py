"""Does gpt-oss-20b get more right at reasoning 'high' than at 'medium'? (Decision check, no simulator needed.)

Usage: python scripts/compare_reasoning.py [--url http://127.0.0.1:8080] [--workers 4] [--reps 2]
Sends upstream's 103 math problems as FULL prompts (English), plus the 8 ad-hoc Bangla problems from scripts/phase2_bn_problems.json,
at each reasoning level, with the same seeds for both levels. The answer is the LAST number in the reply (Bengali digits turned
into 0-9, commas removed), compared with the GSM8K answer as numbers. This is a rough check for a decision, not the real pipeline
(which asks the simulator to pull out the answer). Prints one JSON line per request and a summary at the end.
"""
import argparse, json, pathlib, re, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from config import ROOT, load_config

SYS = {"en": "As an expert problem solver solve step by step the following mathematical questions.",
       "bn": "একজন দক্ষ সমস্যা সমাধানকারী হিসেবে নিচের গাণিতিক প্রশ্নগুলো ধাপে ধাপে সমাধান করুন।"}
Q = {"en": "Q: {q}\nA:", "bn": "প্রশ্ন: {q}\nউত্তর:"}
DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.loads(r.read())


def numbers(text):
    return [float(x) for x in NUM.findall(text.translate(DIGITS).replace(",", ""))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--bn-reps", type=int, default=5)
    ap.add_argument("--levels", nargs="+", default=["medium", "high"])
    ap.add_argument("--limit", type=int, default=None, help="only the first N problems")
    a = ap.parse_args()
    cfg = load_config()
    data = [x for x in json.load(open(ROOT / "upstream/data/sharded_instructions_600.json", encoding="utf-8")) if x["task"] == "math"]
    bn = json.load(open(ROOT / "scripts/phase2_bn_problems.json", encoding="utf-8"))
    jobs = []
    for level in a.levels:
        for x in data[:a.limit]:
            for r in range(a.reps):
                jobs.append((level, "en", x["task_id"], r, x["question"], float(x["answer"].split("####")[-1].strip().replace(",", ""))))
        for tid, item in (bn.items() if a.bn_reps else []):
            for r in range(a.bn_reps):
                jobs.append((level, "bn", tid, r, item["bn"], float(item["answer"])))
    lock, out = threading.Lock(), []

    def work(j):
        level, lang, tid, rep, q, gold = j
        body = {"model": "gpt-oss-20b", "messages": [{"role": "system", "content": SYS[lang]}, {"role": "user", "content": Q[lang].format(q=q)}],
                "max_tokens": cfg["tested_max_tokens"], **cfg["tested_sampling"], "seed": abs(hash((tid, rep))) % 2**31 if False else (sum(map(ord, tid)) * 31 + rep) % 2**31,
                "chat_template_kwargs": {"reasoning_effort": level}}
        t0 = time.time()
        r = post(a.url + "/v1/chat/completions", body)
        ch = r["choices"][0]
        nums = numbers(ch["message"].get("content") or "")
        rec = {"level": level, "lang": lang, "problem": tid, "rep": rep, "tokens": r["usage"]["completion_tokens"], "finish": ch["finish_reason"],
               "correct_last": bool(nums) and abs(nums[-1] - gold) < 1e-6, "correct_tail": any(abs(n - gold) < 1e-6 for n in nums[-3:]), "secs": round(time.time() - t0, 1)}
        with lock:
            out.append(rec)
            print(json.dumps(rec), flush=True)

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        list(ex.map(work, jobs))
    print("SUMMARY")
    for level in a.levels:
        for lang in ("en", "bn"):
            r = [x for x in out if x["level"] == level and x["lang"] == lang]
            if not r:
                continue
            print(json.dumps({"level": level, "lang": lang, "n": len(r), "correct_last": sum(x["correct_last"] for x in r), "correct_tail": sum(x["correct_tail"] for x in r),
                              "cut_off": sum(x["finish"] == "length" for x in r), "mean_tokens": round(sum(x["tokens"] for x in r) / len(r))}))


main()
