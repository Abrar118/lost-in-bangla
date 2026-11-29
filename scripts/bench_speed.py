"""Speed test for a running llama-server: ~2,000-token prompt, up to 300-token reply, English and Bangla.

Usage: python scripts/bench_speed.py <model-key> [--url http://127.0.0.1:8080] [--runs 3]
Reads sampling and request_extra from configs/config.yaml. Prompt text is built from repeated paragraphs
(English: upstream/README.md; Bangla: scripts/bench_texts_bn.json), cut to the token count with the server's /tokenize.
cache_prompt is off, so the whole prompt is processed every time. Memory is measured outside this script.
"""
import argparse, json, pathlib, sys, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from config import ROOT, load_config

TARGET = 2000
ASK = {"en": "Write a detailed summary of the text above, in at least 400 words.",
       "bn": "উপরের লেখাটির একটি বিস্তারিত সারসংক্ষেপ লিখুন, কমপক্ষে ৪০০ শব্দে।"}


def post(url, body, timeout=900):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def n_tokens(base, text):
    return len(post(base + "/tokenize", {"content": text})["tokens"])


def paragraphs(lang):
    if lang == "bn":
        return json.loads((ROOT / "scripts" / "bench_texts_bn.json").read_text(encoding="utf-8"))
    text = (ROOT / "upstream" / "README.md").read_text(encoding="utf-8")
    return [p.strip() for p in text.split("\n\n") if len(p.strip()) > 80]


def build_prompt(base, lang):
    paras, text, i = paragraphs(lang), "", 0
    while n_tokens(base, text + ASK[lang]) < TARGET:
        text += f"[{i + 1}] {paras[i % len(paras)]}\n\n"
        i += 1
    return text + ASK[lang]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--max-tokens", type=int, default=300)
    a = ap.parse_args()
    cfg = load_config()
    extra = cfg["tested_models"][a.model]["request_extra"]
    for lang in ("en", "bn"):
        prompt = build_prompt(a.url, lang)
        for run in range(a.runs):
            body = {"model": a.model, "messages": [{"role": "user", "content": prompt}], "max_tokens": a.max_tokens,
                    "cache_prompt": False, **cfg["tested_sampling"], **extra}
            r = post(a.url + "/v1/chat/completions", body)
            t, ch = r["timings"], r["choices"][0]
            print(json.dumps({"model": a.model, "lang": lang, "run": run, "prompt_tokens": t["prompt_n"],
                              "prompt_tok_s": round(t["prompt_per_second"], 1), "reply_tokens": t["predicted_n"],
                              "reply_tok_s": round(t["predicted_per_second"], 1), "finish": ch["finish_reason"],
                              "had_reasoning": bool(ch["message"].get("reasoning_content"))}, ensure_ascii=False))


main()
