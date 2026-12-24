"""04d task 7: export 30 random counted SHARDED conversations per domain x language for a simulator-error check.

    python scripts/sim_check_export.py      # writes results/sim_check/<domain>_<lang>.md (math en, bn; actions en, bn, bl)

Counted = records.final_records (same rules as the reports). Sample: seed 42, spread over the tested models (8, 8, 7, 7 in config order).
Final verdict is scored as in scripts/main_report.py (extraction; last reply when the extraction is empty; Actions rescored).
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "upstream"))
from config import load_config  # noqa: E402
from records import final_records  # noqa: E402
from our_checker import check_actions, fallback_answer, gold_answer, to_number  # noqa: E402

N, SEED = 30, 42
DOMAINS = {"math": ("main", "main.json", ("en", "bn")), "actions": ("actions", "actions.json", ("en", "bn", "bl"))}
if any('"language": "bl"' in f.read_text(encoding="utf-8") for f in (ROOT / "results" / "logs").glob("main_*.jsonl")):
    DOMAINS["math"] = ("main", "main.json", ("en", "bn", "bl"))      # math Banglish (2026-12-11), once run
OUT = ROOT / "results" / "sim_check"
OUT.mkdir(parents=True, exist_ok=True)
CFG = load_config()


def right(r, p, act):
    """Same scoring as scripts/main_report.py correct()."""
    if r.get("error"):
        return bool(r["correct_ours"])
    replies = [t["text"] for t in r["turns"] if t["role"] not in ("user", "system")]
    empty = r.get("extracted_answer") in (None, "")
    if act:
        sample = {k: p[k] for k in ("function", "reference_answer", "language", "test_category")}
        return bool(check_actions((replies[-1] if replies else "") if empty else r["extracted_answer"], sample))
    if not empty:
        return bool(r["correct_ours"])
    got = fallback_answer(replies[-1]) if replies else None
    return got is not None and got == to_number(gold_answer(p))


def block(text):
    return "````text\n" + (text or "").strip() + "\n````"


for domain, (phase, data, langs) in DOMAINS.items():
    act = domain == "actions"
    problems = {p["task_id"]: p for p in json.load(open(ROOT / "data" / "final" / data, encoding="utf-8"))["problems"]}
    models = [m for m in CFG["tested_models"] if (ROOT / "results" / "logs" / f"{phase}_{m}.jsonl").exists()]
    kept = {m: final_records([json.loads(l) for l in open(ROOT / "results" / "logs" / f"{phase}_{m}.jsonl", encoding="utf-8") if l.strip()])[0]
            for m in models}
    for lang in langs:
        rng = random.Random(f"{SEED}-{domain}-{lang}")
        picked = []
        for i, m in enumerate(models):
            pool = sorted((r for r in kept[m] if r["setting"] == "SHARDED" and r["language"] == lang), key=lambda r: r["conversation_id"])
            picked += rng.sample(pool, N // len(models) + (i < N % len(models)))
        jobs = [(f"{domain}_{lang}", f"{domain}, {lang}, {len(picked)} counted SHARDED conversations", picked)]
        if domain == "math" and lang == "bl":      # extra sample (2026-12-23): counted as "no answer" - did the simulator miss one?
            seen = {r["conversation_id"] for r in picked}
            pool = sorted((r for m in models for r in kept[m] if r["language"] == lang and not r.get("error") and r["conversation_id"] not in seen
                           and r.get("extracted_answer") in (None, "") and fallback_answer(([t["text"] for t in r["turns"] if t["role"] == "assistant"] or [""])[-1]) is None),
                          key=lambda r: r["conversation_id"])
            none = random.Random(f"{SEED}-noanswer").sample(pool, 20)
            jobs.append(("math_bl_noanswer", f"math, bl, 20 of the {len(pool)} conversations with no answer found (any setting, the 30 of math_bl.md left out)", none))
        for name, title, picked in jobs:
            out = [f"# Simulator check: {title}",
                   "", f"Made by scripts/sim_check_export.py (seed {SEED}). Shards are pasted word for word by the code; the simulator only picks "
                   "which shard comes next, labels each reply (answer attempt or not), and pulls out the answer.", ""]
            for n, r in enumerate(picked, 1):
                p = problems[r["problem_id"]]
                sample = {k: p[k] for k in ("function", "reference_answer", "language", "test_category")} if act else None
                shards = {s["shard_id"]: s["shard"] for s in p[lang]["shards"]}
                en = {s["shard_id"]: s["shard"] for s in p["en"]["shards"]}
                gold = json.dumps(p["reference_answer"], ensure_ascii=False) if act else gold_answer(p)
                out += [f"## {n}. {r['conversation_id']} - {r['tested_model']} - {r['problem_id']} - run {r['run_id']}", "",
                        f"Gold: `{gold}`", "", "**Problem**", "", block(p[lang]["question"]), ""]
                if lang != "en":
                    out += ["**Problem (English)**", "", block(p["en"]["question"]), ""]
                out += ["**Shards**", ""] + [f"- {i}: {s}" + (f"  \n  (en: {en.get(i)})" if lang != "en" else "") for i, s in shards.items()] + [""]
                if act:
                    out += ["**System message (function list)**", "", block(r["turns"][0]["text"]), ""]
                checks = {c["turn"]: c for c in r.get("turn_checks") or []}
                users = 0
                for t_i, t in enumerate(r["turns"]):
                    if t["role"] == "user":
                        sid = r["shard_order"][users] if users < len(r["shard_order"]) else None
                        users += 1
                        same = "word for word" if shards.get(sid) == t["text"] else "NOT the shard text"
                        out += [f"### Turn {t_i}: simulated user (shard {sid}, {same})", "", block(t["text"]), ""]
                    elif t["role"] == "assistant":
                        out += [f"### Turn {t_i}: tested model ({t.get('tokens')} tokens, finish {t.get('finish_reason')})", "", block(t["text"]), ""]
                        c = checks.get(t_i)
                        if c:
                            lab = f"**Simulator label:** {c['strategy']}"
                            if c["is_answer_attempt"]:
                                ok = check_actions(c["extracted_answer"] or "", sample) if act else c["correct_ours"]
                                lab += f"; extracted answer: `{c['extracted_answer']}`; marked {'right' if ok else 'wrong'}"
                            out += [lab, ""]
                out += [f"**Final:** extracted answer `{r['extracted_answer']}`; counted as **{'RIGHT' if right(r, p, act) else 'WRONG'}**"
                        + (f"; error: {r['error'][:200]}" if r.get("error") else "") + (f"; flags: {r['flags']}" if r.get("flags") else ""), ""]
            (OUT / f"{name}.md").write_text("\n".join(out), encoding="utf-8")
            print(name, len(picked), sorted({r["tested_model"] for r in picked}))
