"""Why conversations fail: failure kinds, dropped facts, like-for-like problems and the RECAP split. Reads the saved logs only (no model calls).

    python scripts/failure_analysis.py                    # math: results/failure_report.md
    python scripts/failure_analysis.py --domain actions   # Actions: results/failure_report_actions.md
Counting and scoring come from scripts/main_report.py itself (run in-process), so P is the main table's. The failure kinds of one
conversation never overlap, so their losses add up exactly to CONCAT - SHARDED (asserted below).
95% ranges: problems resampled with replacement (10,000 draws, seed 42), each problem's runs, languages and models kept together.
"""
import argparse
import contextlib
import io
import json
import re
import runpy
import sys
import tempfile
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore", category=SyntaxWarning)      # model text with backslashes, parsed as calls

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--domain", choices=("math", "actions"), default="math")
ap.add_argument("--draws", type=int, default=10000)
args = ap.parse_args()
ACT = args.domain == "actions"
PHASE, RECAP = ("actions", "actions_recap") if ACT else ("main", "recap")
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["main_report.py", "--phase", PHASE, "--draws", "50", "--out", f"{tmp}/x.md", "--recap-phase", "none"]
    G = runpy.run_path(str(ROOT / "scripts" / "main_report.py"))
from our_checker import _tidy, fallback_answer  # noqa: E402  (main_report.py put src/ on the path)

MODELS, CELLS, LANGS = G["models"], G["cells"], G["LANGS"]
NAME = {"en": "English", "bn": "Bangla", "bl": "Banglish"}
PROB = {p["task_id"]: p for p in json.load(open(ROOT / "data" / "final" / ("actions.json" if ACT else "main.json"), encoding="utf-8"))["problems"]}
PIDS = sorted(PROB)
rng = np.random.default_rng(42)
DRAW = rng.integers(0, len(PIDS), (args.draws, len(PIDS)))


def records(phase, m):
    return G["final_records"]([json.loads(l) for l in open(ROOT / "results" / "logs" / f"{phase}_{m}.jsonl", encoding="utf-8") if l.strip()])[0]


def ok(r):
    return False if r.get("error") or r.get("source_error") else bool(G["correct"](r)[0])


def replies(r):
    return [t["text"] or "" for t in r["turns"] if t["role"] == "assistant"]


def users(r):
    return [t["text"] for t in r["turns"] if t["role"] == "user"]


def nums(text):
    return {float(x) for x in re.findall(r"\d+(?:\.\d+)?", _tidy(text).replace(",", ""))}


# ---- failure kind of one wrong conversation ----
if ACT:
    from our_checker import parse_calls
    from tasks.actions.eval_bfcl import find_description, simple_function_checker
    KINDS = ("no call at all", "fewer calls than asked", "more calls than asked", "right number of calls, wrong content")

    def call_ok(call, gold, p):
        name = next(iter(gold))
        d = find_description(p["function"], name)
        try:
            return d is not None and bool(simple_function_checker(d, call, gold, p["language"], "gpt-4o")["valid"])
        except Exception:
            return False

    def values(x):
        if isinstance(x, dict):
            return [v for y in x.values() for v in values(y)]
        return [v for y in x for v in values(y)] if isinstance(x, (list, tuple)) else [x]

    def kind(r):
        """(kind, detail). detail for 'fewer': are the calls that are there all right? for 'wrong content': is a wrong call holding a value copied in Bangla / Banglish?"""
        p, reps = PROB[r["problem_id"]], replies(r)
        text = r.get("extracted_answer") or (reps[-1] if reps else "")
        calls = parse_calls(text, p["language"]) if not r.get("error") else None
        if not calls:
            return KINDS[0], False
        gold, left = p["reference_answer"], list(p["reference_answer"])
        bad = []
        for c in calls:
            hit = next((g for g in left if call_ok(c, g, p)), None)
            left.remove(hit) if hit else bad.append(c)
        if len(calls) < len(gold):
            return KINDS[1], not bad
        if len(calls) > len(gold):
            return KINDS[2], False
        said, en = " ".join(users(r)).lower(), (json.dumps(p["function"]) + p["en"]["question"] + " ".join(s["shard"] for s in p["en"]["shards"])).lower()
        local = any(isinstance(v, str) and (re.search("[\u0980-\u09ff]", v) or (r["language"] == "bl" and any(len(w) > 3 and w in said and w not in en for w in re.findall(r"[a-z]+", v.lower())))) for c in bad for v in values(c))
        return KINDS[3], local
else:
    KINDS = ("no answer at all", "kept an old answer (none after the last piece)", "wrong final answer")

    def kind(r):
        reps = replies(r)
        if r.get("error") or (r.get("extracted_answer") in (None, "") and fallback_answer(reps[-1] if reps else "") is None):
            return KINDS[0], False
        last = max([c["turn"] for c in r.get("turn_checks") or [] if c["is_answer_attempt"]], default=None)
        if r["setting"] == "SHARDED" and last is not None and last < len(r["turns"]) - 1:
            return KINDS[1], False
        return KINDS[2], False


REC = {m: records(PHASE, m) for m in MODELS}
by = defaultdict(list)                       # (model, problem, language, setting) -> [(right, kind, detail, record)]
for m in MODELS:
    for r in REC[m]:
        good = ok(r)
        by[m, r["problem_id"], r["language"], r["setting"]].append((good, *((None, False) if good else kind(r)), r))
for m in MODELS:                             # same score as the main table, cell by cell
    for (p, l, s), v in CELLS[m].items():
        assert sorted(v) == sorted(float(x[0]) for x in by[m, p, l, s]), (m, p, l, s)


def arr(f, ms):
    """Per-problem value (mean over models), nan where f gives None."""
    a = np.array([[np.nan if (v := f(m, p)) is None else v for m in ms] for p in PIDS], dtype=float)
    return a


def ci(a):
    """a: problems x models (nan = not used). Mean per model, then over models; 95% range over problems."""
    keep = ~np.isnan(a).all(0)
    a = a[:, keep]
    est = np.nanmean(a, 0).mean()
    z, n = np.nan_to_num(a), ~np.isnan(a)
    b = (z[DRAW].sum(1) / np.maximum(n[DRAW].sum(1), 1)).mean(1)
    return est, np.percentile(b, 2.5), np.percentile(b, 97.5)


def f3(t):
    return f"{t[0]:+.1f} ({t[1]:.1f} to {t[2]:.1f})"


def share(m, p, l, s, k):
    v = by[m, p, l, s]
    return 100 * np.mean([x[1] == k for x in v])


out = [f"# Why conversations fail: {'Actions/Function Calls' if ACT else 'math'}", "",
       "Made by scripts/failure_analysis.py from the saved logs. Points are percentage points. Brackets: 95% range (problems resampled 10,000 times). "
       "The kinds are read by rule from the logs, so they describe how a conversation failed; they do not prove the cause.", ""]

# 1. kinds of failure
out += ["## 1. How split (SHARDED) conversations end, % of conversations", "", "| Model | Language | Right | " + " | ".join(KINDS) + " |", "| --- " * (3 + len(KINDS)) + "|"]
for m in MODELS + ["all models (mean)"]:
    for l in LANGS:
        ms = MODELS if m.startswith("all") else [m]
        col = [np.mean([share(x, p, l, "SHARDED", k) for x in ms for p in PIDS]) for k in KINDS]
        out.append(f"| {m} | {l} | {100 - sum(col):.1f} | " + " | ".join(f"{c:.1f}" for c in col) + " |")
if ACT:
    out += ["", "Detail (all models, SHARDED):", "", "| Language | Fewer calls: every call that is there is right | Wrong content: a wrong call holds a value left in Bangla / Banglish |", "| --- | --- | --- |"]
    for l in LANGS:
        d = [x for m in MODELS for p in PIDS for x in by[m, p, l, "SHARDED"]]
        a, b = [x[2] for x in d if x[1] == KINDS[1]], [x[2] for x in d if x[1] == KINDS[3]]
        out.append(f"| {l} | {sum(a)} of {len(a)} ({100 * np.mean(a):.0f}%) | " + (f"{sum(b)} of {len(b)} ({100 * np.mean(b):.0f}%) |" if l != "en" else "- |"))

    out += ["", "\"Fewer calls\" looked at more closely (all models, SHARDED): had the model already written the missing calls, all right, earlier in the same chat? And did the simulator's extraction lose calls that the reply holds?", "",
            "| Language | Fewer-calls chats | Every missing call was right earlier, then dropped | Some were | None was (never written right) | Last attempt's reply holds more calls than the extraction |", "| --- " * 6 + "|"]
    for l in LANGS:
        c = [0, 0, 0, 0, 0]
        for m in MODELS:
            for p in PIDS:
                for _, k, _, r in by[m, p, l, "SHARDED"]:
                    if k != KINDS[1]:
                        continue
                    pr, att = PROB[p], [t for t in r["turn_checks"] if t["is_answer_attempt"] and t["extracted_answer"]]
                    left, seen = list(pr["reference_answer"]), []
                    text = r.get("extracted_answer") or replies(r)[-1]
                    final = parse_calls(text, pr["language"])
                    for x in final:
                        hit = next((g for g in left if call_ok(x, g, pr)), None)
                        if hit:
                            left.remove(hit)
                    for t in att:
                        seen += parse_calls(t["extracted_answer"], pr["language"]) or []
                    had = [any(call_ok(x, g, pr) for x in seen) for g in left]
                    c[0] += 1
                    c[1 if all(had) else 2 if any(had) else 3] += 1
                    c[4] += bool(att) and len(parse_calls(r["turns"][att[-1]["turn"]]["text"], pr["language"]) or []) > len(final)
        out.append(f"| {l} | {c[0]} | " + " | ".join(f"{x} ({100 * x / c[0]:.0f}%)" for x in c[1:]) + " |")

    # lenient reading: a call counts once written right anywhere in the chat (a real tool-using assistant may not repeat a finished call)
    def anywhere(m, p, l):
        pr, hits = PROB[p], []
        for good, _, _, r in by[m, p, l, "SHARDED"]:
            seen = [c for t in r.get("turn_checks") or [] if t["is_answer_attempt"] and t["extracted_answer"] for c in parse_calls(t["extracted_answer"], pr["language"]) or []]
            hits.append(good or all(any(call_ok(x, g, pr) for x in seen) for g in pr["reference_answer"]))
        return 100 * np.mean(hits)
    A2 = {l: arr(lambda m, p: anywhere(m, p, l), MODELS) for l in LANGS}
    C2 = {l: arr(lambda m, p: 100 * np.mean(CELLS[m][p, l, "CONCAT"]), MODELS) for l in LANGS}
    out += ["", "What if a call counts as done once it was written right anywhere in the chat? (Upstream, and our main score, want every call in the final answer. "
            "But an assistant that really runs tools might not repeat a finished call, so this is the generous reading. It ignores wrong extra calls, so it is an upper limit.)", "",
            "| Model | Language | CONCAT | SHARDED, main score | SHARDED, generous | Delta, main score | Delta, generous |", "| --- " * 7 + "|"]
    for name, ix in [(m, [i]) for i, m in enumerate(MODELS)] + [("all models (mean)", list(range(len(MODELS))))]:
        for l in LANGS:
            S1 = {x: arr(lambda m, p: 100 * np.mean(CELLS[m][p, x, "SHARDED"]), MODELS) for x in ("en", l)}
            d = lambda S: f3(ci(((C2[l] - S[l]) - (C2["en"] - S["en"]))[:, ix])) if l != "en" else ""
            out.append(f"| {name} | {l} | {C2[l][:, ix].mean():.1f} | {S1[l][:, ix].mean():.1f} | {A2[l][:, ix].mean():.1f} | {d(S1)} | {d(A2)} |")

# 2. which kinds make up the loss and Delta
out += ["", "## 2. Which kinds of failure make up the loss and Delta (all models)", "",
        "For each kind: how much more often it happens in SHARDED than in CONCAT. The rows add up exactly to the loss, and to Delta.", "",
        "| Kind | " + " | ".join(f"Loss {l}" for l in LANGS) + " | " + " | ".join(f"Delta {l}" for l in LANGS[1:]) + " |", "| --- " * (2 * len(LANGS)) + "|"]
sums = np.zeros(2 * len(LANGS) - 1)
for k in KINDS:
    L = {l: arr(lambda m, p: share(m, p, l, "SHARDED", k) - share(m, p, l, "CONCAT", k), MODELS) for l in LANGS}
    row = [ci(L[l]) for l in LANGS] + [ci(L[l] - L["en"]) for l in LANGS[1:]]
    sums += [r[0] for r in row]
    out.append(f"| {k} | " + " | ".join(f3(r) for r in row) + " |")
acc = lambda m, p, l, s: 100 * np.mean(CELLS[m][p, l, s])
loss = {l: arr(lambda m, p: acc(m, p, l, "CONCAT") - acc(m, p, l, "SHARDED"), MODELS) for l in LANGS}
tot = [ci(loss[l]) for l in LANGS] + [ci(loss[l] - loss["en"]) for l in LANGS[1:]]
assert np.allclose(sums, [t[0] for t in tot]), (sums, tot)
out.append("| **Total** | " + " | ".join(f3(t) for t in tot) + " |")
out += ["", "Delta per model and kind (points):", "", "| Model | Language | " + " | ".join(KINDS) + " | Delta |", "| --- " * (3 + len(KINDS)) + "|"]
for m in MODELS:
    for l in LANGS[1:]:
        d = [np.mean([(share(m, p, l, "SHARDED", k) - share(m, p, l, "CONCAT", k)) - (share(m, p, "en", "SHARDED", k) - share(m, p, "en", "CONCAT", k)) for p in PIDS]) for k in KINDS]
        out.append(f"| {m} | {l} | " + " | ".join(f"{x:+.1f}" for x in d) + f" | {sum(d):+.1f} |")

# 3. like for like
out += ["", "## 3. Delta on problems the model can already do", "",
        "Only problems the model gets right in at least 4 of 5 runs in FULL, in English and in the other language. The choice uses FULL runs only, the loss uses CONCAT and SHARDED, so no run is used twice. This removes most of the \"Bangla starts lower\" effect.", "",
        "| Model | Language | Problems | CONCAT en / other | SHARDED en / other | Loss en | Loss other | Delta |", "| --- " * 8 + "|"]
for l in LANGS[1:]:
    can = lambda m, p: min(np.mean(CELLS[m][p, "en", "FULL"]), np.mean(CELLS[m][p, l, "FULL"])) >= 0.8
    n = {m: sum(can(m, p) for p in PIDS) for m in MODELS}
    use = [m for m in MODELS if n[m] >= 20]
    pick = lambda g: arr(lambda m, p: g(m, p) if can(m, p) else None, use)
    q = lambda g, m: np.nanmean(pick(g)[:, use.index(m)])
    A = {(x, s): (lambda m, p, x=x, s=s: acc(m, p, x, s)) for x in ("en", l) for s in ("CONCAT", "SHARDED")}
    lo = {x: (lambda m, p, x=x: acc(m, p, x, "CONCAT") - acc(m, p, x, "SHARDED")) for x in ("en", l)}
    for m in MODELS:
        if m not in use:
            out.append(f"| {m} | {l} | {n[m]} | too few problems (under 20) | | | | |")
            continue
        D = pick(lambda mm, p: lo[l](mm, p) - lo["en"](mm, p))[:, [use.index(m)]]
        out.append(f"| {m} | {l} | {n[m]} | {q(A['en', 'CONCAT'], m):.1f} / {q(A[l, 'CONCAT'], m):.1f} | {q(A['en', 'SHARDED'], m):.1f} / {q(A[l, 'SHARDED'], m):.1f} | {q(lo['en'], m):.1f} | {q(lo[l], m):.1f} | {f3(ci(D))} |")
    out.append(f"| mean of the {len(use)} models above | {l} | {sum(n[m] for m in use)} | | | {ci(pick(lo['en']))[0]:.1f} | {ci(pick(lo[l]))[0]:.1f} | {f3(ci(pick(lambda m, p: lo[l](m, p) - lo['en'](m, p))))} |")

out += ["", "Same result with other cut-offs (mean of the models with 20 or more problems; how many models in brackets):", "", "| Language | At least 3 of 5 right in FULL | 4 of 5 | 5 of 5 |", "| --- | --- | --- | --- |"]
for l in LANGS[1:]:
    row = []
    for cut in (0.6, 0.8, 1.0):
        can = lambda m, p: min(np.mean(CELLS[m][p, "en", "FULL"]), np.mean(CELLS[m][p, l, "FULL"])) >= cut - 1e-9
        use = [m for m in MODELS if sum(can(m, p) for p in PIDS) >= 20]
        g = lambda m, p: (acc(m, p, l, "CONCAT") - acc(m, p, l, "SHARDED") - acc(m, p, "en", "CONCAT") + acc(m, p, "en", "SHARDED")) if can(m, p) else None
        row.append(f"{f3(ci(arr(g, use)))} [{len(use)}]")
    out.append(f"| {l} | " + " | ".join(row) + " |")

# 4. RECAP split
SH = {(m, r["problem_id"], r["language"], r["run_id"]): r for m in MODELS for r in REC[m] if r["setting"] == "SHARDED"}
rec = {m: records(RECAP, m) for m in MODELS}
q = defaultdict(list)
for m in MODELS:
    for r in rec[m]:
        q[m, r["problem_id"], r["language"]].append((ok(SH[m, r["problem_id"], r["language"], r["run_id"]]), ok(r)))
con = lambda m, p, l: acc(m, p, l, "CONCAT")
sh = lambda m, p, l: 100 * np.mean([x[0] for x in q[m, p, l]])
rc = lambda m, p, l: 100 * np.mean([x[1] for x in q[m, p, l]])
out += ["", "## 4. Two parts of the loss, from RECAP", "",
        "RECAP keeps the whole split chat and then restates every piece in one last message. So RECAP - SHARDED is the part won back by having all pieces together; CONCAT - RECAP is the part that stays because the earlier chat is still there. SHARDED here = the 2 recapped runs.", "",
        "| Models | Language | Pieces scattered (RECAP - SHARDED) | Earlier chat (CONCAT - RECAP) | Extra vs English: scattered | Extra vs English: earlier chat |", "| --- " * 6 + "|"]
for name, ms in [("all (mean)", MODELS)] + [(m, [m]) for m in MODELS]:
    for l in LANGS:
        s_, h_ = (lambda l: arr(lambda m, p: rc(m, p, l) - sh(m, p, l), ms)), (lambda l: arr(lambda m, p: con(m, p, l) - rc(m, p, l), ms))
        out.append(f"| {name} | {l} | {f3(ci(s_(l)))} | {f3(ci(h_(l)))} | " + ("| |" if l == "en" else f"{f3(ci(s_(l) - s_('en')))} | {f3(ci(h_(l) - h_('en')))} |"))

# 5. dropped facts
if not ACT:
    out += ["", "## 5. Facts missing from the final reply", "",
            "For every piece that holds a number: is that number missing from the model's last reply? By when the piece was given. Only chats where the last reply gives an answer, 4 or more pieces. "
            "A right solution can also leave a number out (it may reuse an earlier result), so compare wrong with right chats, not with zero.", "",
            "| Models | Language | Outcome | Last piece | Piece before it | Earlier pieces | Number of chats |", "| --- " * 7 + "|"]
    for name, ms in [("gemma4-12b + gpt-oss-20b", ["gemma4-12b", "gpt-oss-20b"]), ("llama3.1-8b + phi4", ["llama3.1-8b", "phi4"])]:
        for l in LANGS:
            for want in (True, False):
                miss, n = {0: [], 1: [], 2: []}, 0
                for m in ms:
                    for p in PIDS:
                        for good, k, _, r in by[m, p, l, "SHARDED"]:
                            u = users(r)
                            if good != want or r.get("error") or k in KINDS[:2] or len(u) < 4:
                                continue
                            n += 1
                            have = nums(replies(r)[-1])
                            for i, t in enumerate(reversed(u)):
                                if nums(t):
                                    miss[min(i, 2)].append(not (nums(t) & have))
                if n >= 20:
                    out.append(f"| {name} | {l} | {'right' if want else 'wrong'} | " + " | ".join(f"{100 * np.mean(miss[i]):.0f}%" for i in range(3)) + f" | {n} |")

dst = ROOT / "results" / ("failure_report_actions.md" if ACT else "failure_report.md")
dst.write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
