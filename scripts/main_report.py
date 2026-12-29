"""04d tasks 1, 2, 3, 5 and 6 (SNOWBALL, math, from results/logs/snowball_<model>.jsonl when present) from the main logs: P, A90, U per model x language x setting; L_EN, L_BN, Delta and the share of score lost, with 95% ranges.

    python scripts/main_report.py            # reads results/logs/main_<model>.jsonl, writes results/main_report.md
    python scripts/main_report.py --phase database   # writes results/database_report.md; our checker (src/db_checker.py); upstream's logged verdicts in Appendix A
Rules: one record per conversation (the last one without an error). A conversation whose only outcome is the tested
server refusing the request because it no longer fits the context window (HTTP 400) counts as wrong, reason "context full"
(user decision 2026-12-06), also when a later retry of it finished. A conversation that failed on 3 or more attempts and never finished (it fails every time, e.g. the model wrote a reply the server could not read, or a runaway reply the simulator could not fit) counts as wrong too, reason "never finished" (user decision 2026-12-08). Other errors (e.g. server stopped) are left out and counted. Flagged-twice conversations are left out.
95% ranges: resample problems with replacement (10,000 draws, seed 42), keeping a problem's English and Bangla runs together.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from config import load_config  # noqa: E402
import conv_log  # noqa: E402
from our_checker import fallback_answer, gold_answer, to_number  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--logs", default=str(ROOT / "results" / "logs"))
ap.add_argument("--phase", default="main", help="log label: main (math, en/bn) or actions (Actions/Function Calls, en/bn/bl) or database (en/bn/bl)")
ap.add_argument("--out", default=None)
ap.add_argument("--recap-phase", default=None, help="RECAP log label (default: recap for math, actions_recap for actions)")
ap.add_argument("--draws", type=int, default=10000)
ap.add_argument("--seed", type=int, default=42)
args = ap.parse_args()
CFG = load_config()
ACT, DB = args.phase == "actions", args.phase == "database"
MATH_PHASE = not ACT and not DB
args.out = args.out or str(ROOT / "results" / ("actions_report.md" if ACT else "database_report.md" if DB else "main_report.md"))
LANGS, SETTINGS = (("en", "bn") if MATH_PHASE else ("en", "bn", "bl")), ("FULL", "CONCAT", "SHARDED")
if MATH_PHASE and any('"language": "bl"' in open(f, encoding="utf-8").read() for f in Path(args.logs).glob(f"{args.phase}_*.jsonl")):
    LANGS = ("en", "bn", "bl")      # math Banglish (added 2026-12-11): report it once its runs are in the main logs
args.recap_phase = args.recap_phase or ("recap" if MATH_PHASE else f"{args.phase}_recap")


from records import context_full, final_records  # noqa: E402


if ACT:
    sys.path.insert(0, str(ROOT / "upstream"))
    from our_checker import check_actions, parse_calls  # noqa: E402
    SAMPLE = {p["task_id"]: {k: p[k] for k in ("function", "reference_answer", "language", "test_category")}
              for p in json.load(open(ROOT / "data" / "final" / "actions.json", encoding="utf-8"))["problems"]}
MATH = {} if not MATH_PHASE else {p["task_id"]: p for p in json.load(open(ROOT / "data" / "final" / "main.json", encoding="utf-8"))["problems"]}
GOLD = {k: to_number(gold_answer(p)) for k, p in MATH.items()}
if MATH_PHASE:
    sys.path.insert(0, str(ROOT / "upstream"))
    from tasks.math.task_math import TaskMath  # noqa: E402
    upstream_math = lambda text, pid: TaskMath.evaluator_function(None, text or "", MATH[pid]).get("score") == 1.0
RATES = defaultdict(lambda: [0, 0, 0])   # (model, language) -> [conversations, empty final reply, no answer in the final reply]
FB = defaultdict(lambda: [0, 0, 0])      # model -> [empty extractions, fallback found an answer, newly right]
GEN = defaultdict(lambda: defaultdict(list))      # database: model -> cells when extra columns are allowed
SQL = {}                                 # database: (problem, query) -> verdict of src/db_checker.py


def check_queries(recs):
    """Fill SQL for every answer attempt. Verdicts are kept in results/analysis/db_checks.json until the checker changes."""
    import hashlib
    import subprocess
    checker = ROOT / "src" / "db_checker.py"
    path = ROOT / "results" / "analysis" / "db_checks.json"
    version = hashlib.sha256(checker.read_bytes()).hexdigest()
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if old.get("checker") == version:
        SQL.update({(p, q): v for p, q, v in old["verdicts"]})
    with open(ROOT / "upstream" / CFG["paths"]["dataset"], encoding="utf-8") as f:
        samples = {s["task_id"]: s for s in json.load(f) if s["task"] == "database"}
    todo = sorted({(r["problem_id"], c["extracted_answer"]) for r in recs for c in r.get("turn_checks") or [] if c["extracted_answer"]} - SQL.keys())
    if todo:
        fields = ("task_id", "db_id", "reference_sql")
        done = subprocess.run([sys.executable, "-W", "ignore", str(checker)], input=json.dumps([[{k: samples[p][k] for k in fields}, q] for p, q in todo]),
                              capture_output=True, text=True, check=True).stdout
        SQL.update(zip(todo, json.loads(done), strict=True))
        path.write_text(json.dumps({"checker": version, "verdicts": [[p, q, v] for (p, q), v in SQL.items()]}, ensure_ascii=False), encoding="utf-8")


SLIP = defaultdict(lambda: [0, 0])       # (model, language) -> [calls not in upstream's [..] list format, right only because our checker read them]


def correct(r):
    """(right, right under upstream's checker on the same text: Actions upstream's strict format; math upstream's evaluator). The simulator's extraction decides. If it returned nothing,
    read the final answer from the last reply (04d fallback, same rule in both domains, never the reasoning text).
    Actions are rescored here with the current checker (src/our_checker.py), not read from the log."""
    replies = [t["text"] for t in r["turns"] if t["role"] not in ("user", "system")]
    key = (r["tested_model"], r["language"])
    rate = RATES[key]
    rate[0] += 1
    rate[1] += not (replies and (replies[-1] or "").strip())
    empty = r.get("extracted_answer") in (None, "")
    if DB:
        rate[2] += empty      # here: the simulator pulled out no query
        # a right answer ends the chat, so every attempt counts: one that upstream's checker wrongly refused would have ended it
        found = {SQL[r["problem_id"], c["extracted_answer"]] for c in r["turn_checks"] if c["extracted_answer"]}
        GEN[r["tested_model"]][r["problem_id"], r["language"], r["setting"]].append(float(bool(found & {"right", "extra columns"})))
        return "right" in found, bool(r["correct_upstream"])
    if ACT:
        s = SAMPLE[r["problem_id"]]
        rate[2] += not (replies and parse_calls(replies[-1], s["language"]))
        text = (replies[-1] if replies else "") if empty else r["extracted_answer"]
        ok, strict = check_actions(text, s), check_actions(text, s, strict=True)
        SLIP[key][0] += bool(parse_calls(text, s["language"])) and not parse_calls(text, s["language"], strict=True)
        SLIP[key][1] += ok and not strict
        if empty:
            FB[r["tested_model"]][0] += 1
            FB[r["tested_model"]][2] += ok
        return ok, strict
    if not empty:
        return bool(r["correct_ours"]), bool(r["correct_upstream"])      # math checkers unchanged since the run: logged verdicts on the extraction
    rate[2] += not (replies and fallback_answer(replies[-1]) is not None)
    FB[r["tested_model"]][0] += 1
    got = fallback_answer(replies[-1]) if replies else None
    up = upstream_math(replies[-1], r["problem_id"]) if replies else False
    if got is None:
        return False, up
    FB[r["tested_model"]][1] += 1
    ok = got == GOLD[r["problem_id"]]
    FB[r["tested_model"]][2] += ok
    return ok, up


def scores(kept):
    """({(problem, language, setting): [0/1 per run]}, the same under upstream's strict format (Actions only))"""
    cell, strict = defaultdict(list), defaultdict(list)
    for r in kept:
        k = (r["problem_id"], r["language"], r["setting"])
        ok, st = (r["correct_ours"], False) if r.get("error") else correct(r)
        cell[k].append(1.0 if ok else 0.0)
        strict[k].append(1.0 if st else 0.0)
    return cell, strict


def pau(runs):
    runs = [np.array(v) for v in runs]
    return (100 * np.mean(np.concatenate(runs)), 100 * np.mean([np.percentile(v, 90) for v in runs]),
            100 * np.mean([np.percentile(v, 90) - np.percentile(v, 10) for v in runs]))


def boot(per_problem, stat, rng):
    """per_problem: dict pid -> tuple of numbers; stat: function of an (n, k) array -> float. Returns (value, low, high)."""
    pids = sorted(per_problem)
    X = np.array([per_problem[p] for p in pids], dtype=float)
    idx = rng.integers(0, len(pids), size=(args.draws, len(pids)))
    vals = np.array([stat(X[i]) for i in idx])
    p = max(2 * min(np.mean(vals <= 0), np.mean(vals >= 0)), 1 / (args.draws + 1))      # two-sided bootstrap p-value for "no difference"
    return stat(X), np.percentile(vals, 2.5), np.percentile(vals, 97.5), min(p, 1.0)


models = [m for m in CFG["tested_models"] if (Path(args.logs) / f"{args.phase}_{m}.jsonl").exists()]
out = [f"# {'Actions/Function Calls' if ACT else 'Database (SQL)' if DB else 'Main'} runs report (04d tasks 1, 2, 3, 5)", "",
       "Checker: ours (upstream AST check on the calls, written as a [..] list, name(args) inside text, JSON, or one call per line; section 8 counts answers not in upstream's list format; Appendix A scores with upstream's strict format)." if ACT else
       "Checker: ours (src/db_checker.py: the query is run on the Spider test databases, as upstream does; its header lists the differences). Any answer attempt may be the right one. Appendix A scores with upstream's checker, Appendix B also accepts extra columns. No query pulled out by the simulator = wrong (section 7)." if DB else "Checker: ours, with the fallback for empty extractions (section 6). Includes the 5 fixed Bangla questions (FULL rerun).", ""]
out += ["## 1. Main table", "", "| Model | Language | Setting | Problems | Conversations | P | A90 | U |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
info, cells, strict_cells = [], {}, {}
for m in models:
    recs = [json.loads(l) for l in open(Path(args.logs) / f"{args.phase}_{m}.jsonl", encoding="utf-8") if l.strip()]
    kept, n_full, n_stuck, n_err, n_flag = final_records(recs)
    if DB:
        check_queries(kept)
    cell, strict_cells[m] = scores(kept)
    cells[m] = cell
    info.append(f"| {m} | {len(kept)} | {n_full} | {n_stuck} | {n_err} | {n_flag} |")
    for lang in LANGS:
        for s in SETTINGS:
            runs = [v for (p, l, st), v in cell.items() if l == lang and st == s]
            if runs:
                P, A, U = pau(runs)
                out.append(f"| {m} | {lang} | {s} | {len(runs)} | {sum(map(len, runs))} | {P:.1f} | {A:.1f} | {U:.1f} |")
out += ["", "| Model | Counted conversations | Of which context full (counted wrong) | Of which never finished (counted wrong) | Left out: other errors | Left out: flagged twice |", "| --- | --- | --- | --- | --- | --- |"] + info

rng = np.random.default_rng(args.seed)
TARGETS = LANGS[1:]                      # languages compared with English
NAME = {"bn": "Bangla", "bl": "Banglish"}
verdict = lambda lang, lo, hi: f"{NAME[lang]} loses more" if lo > 0 else f"{NAME[lang]} loses less" if hi < 0 else "can't tell"


def delta_section(cells, title):
    """The Delta table (Holm-adjusted p over its per-model rows) and the share-lost rows, for one way of scoring."""
    rows = ["", title, "",
            "| Model | Language | Problems (complete) | L_EN | L_LANG | Delta | 95% range | Half-width | Reading | p (raw) | p (Holm) |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    holm_rows = []      # (index in rows, raw p): one family per table, the per-model rows only
    share = ["", "## 5. Share of the score lost, (CONCAT - SHARDED) / CONCAT", "", "| Model | Language | Share lost | 95% range |", "| --- | --- | --- | --- |"]
    pooled = defaultdict(list)
    for m in models:
        cell = cells[m]
        pp = {}
        for p in {k[0] for k in cell}:
            need = [(p, l, s) for l in LANGS for s in ("CONCAT", "SHARDED")]
            if all(k in cell for k in need):
                pp[p] = tuple(100 * np.mean(cell[k]) for k in need)      # per language, English first: CONCAT, SHARDED
        if len(pp) < 2:
            rows.append(f"| {m} | | {len(pp)} | not enough data yet | | | | | |")
            continue
        for p, v in pp.items():
            pooled[p].append(v)
        A = np.array(list(pp.values()))
        le = lambda X: np.mean(X[:, 0] - X[:, 1])
        for i, lang in enumerate(TARGETS, 1):
            lt = lambda X, i=i: np.mean(X[:, 2 * i] - X[:, 2 * i + 1])
            dd, lo, hi, pv = boot(pp, lambda X, lt=lt: lt(X) - le(X), rng)
            holm_rows.append((len(rows), pv))
            rows.append(f"| {m} | {lang} | {len(pp)} | {le(A):.1f} | {lt(A):.1f} | {dd:.1f} | {lo:.1f} to {hi:.1f} | {(hi - lo) / 2:.1f} | {verdict(lang, lo, hi)} | {pv:.3f} | @@ |")
        for j, lang in enumerate(LANGS):
            v, lo, hi, _ = boot(pp, lambda X, c=2 * j, s=2 * j + 1: 100 * (X[:, c].mean() - X[:, s].mean()) / X[:, c].mean(), rng)
            share.append(f"| {m} | {lang} | {v:.1f}% | {lo:.1f} to {hi:.1f} |")
    full = {p: tuple(np.mean(v, axis=0)) for p, v in pooled.items() if len(v) == len(models)}
    if len(full) > 1:
        for i, lang in enumerate(TARGETS, 1):
            dd, lo, hi, pv = boot(full, lambda X, i=i: np.mean((X[:, 2 * i] - X[:, 2 * i + 1]) - (X[:, 0] - X[:, 1])), rng)
            rows.append(f"| all models (mean) | {lang} | {len(full)} | | | {dd:.1f} | {lo:.1f} to {hi:.1f} | {(hi - lo) / 2:.1f} | {verdict(lang, lo, hi)} | {pv:.3f} | (primary test, not adjusted) |")
    run = 0
    for k, (idx, pv) in enumerate(sorted(holm_rows, key=lambda t: t[1])):      # Holm: smallest p x m, next x (m-1), ...; never below the one before
        run = max(run, min(1.0, (len(holm_rows) - k) * pv))
        rows[idx] = rows[idx].replace("@@", f"{run:.3f}")
    rows += ["", "Reading: range entirely above 0 = that language loses more than English; entirely below 0 = loses less; includes 0 = we can't tell. p (Holm) = p-value corrected for running one test per model and language (" + str(len(holm_rows)) + " tests here); below 0.05 = still significant after the correction."]
    return rows, share


d, share = delta_section(cells, "## 2-3. Losses (CONCAT - SHARDED, points) and Delta = L_LANG - L_EN, with 95% ranges")
out += d + share
if MATH_PHASE:
    out += ["", "## 6. Checker fallback (empty extractions read from the last reply)", "", "| Model | Empty extractions | Fallback found an answer | Of those, right |", "| --- | --- | --- | --- |"]
    out += [f"| {m} | {FB[m][0]} | {FB[m][1]} | {FB[m][2]} |" for m in models]
elif ACT:
    out += ["", "## 6. Checker fallback (empty extractions, last reply read; same rule as math)", "", "| Model | Empty extractions | Right when the last reply is read |", "| --- | --- | --- |"]
    out += [f"| {m} | {FB[m][0]} | {FB[m][2]} |" for m in models]
out += ["", "## 7. Replies without an answer, per language (all counted as wrong answers" + ("" if DB else "; not parsing errors, checked on gpt-oss 2026-12-08") + ")", "",
        "| Model | Language | Conversations | Empty final reply | " + ("No query pulled out by the simulator" if DB else "No " + ("function call" if ACT else "answer") + " in the final reply") + " |", "| --- | --- | --- | --- | --- |"]
out += [f"| {m} | {l} | {RATES[(m, l)][0]} | {100 * RATES[(m, l)][1] / max(1, RATES[(m, l)][0]):.1f}% | {100 * RATES[(m, l)][2] / max(1, RATES[(m, l)][0]):.1f}% |" for m in models for l in LANGS]
if ACT:
    out += ["", "## 8. Format slips per language (calls not written as upstream's plain [..] list; our checker still reads them)", "",
            "| Model | Language | Conversations | Calls not in upstream's list format | Right only because our checker read them |", "| --- | --- | --- | --- | --- |"]
    out += [f"| {m} | {l} | {RATES[(m, l)][0]} | {100 * SLIP[(m, l)][0] / max(1, RATES[(m, l)][0]):.1f}% | {100 * SLIP[(m, l)][1] / max(1, RATES[(m, l)][0]):.1f}% |" for m in models for l in LANGS]
    out += ["", "## Appendix A. Strict-format sensitivity check: upstream's own rule (the whole answer must parse as one [..] list of calls)", "",
            "| Model | Language | P FULL | P CONCAT | P SHARDED |", "| --- | --- | --- | --- | --- |"]
    for m in models:
        for l in LANGS:
            out.append(f"| {m} | {l} | " + " | ".join(f"{100 * np.mean(np.concatenate([v for (p, ll, st), v in strict_cells[m].items() if ll == l and st == s])):.1f}" for s in SETTINGS) + " |")
    out += delta_section(strict_cells, "### Delta under upstream's strict format")[0]
if DB:
    for name, title, cc in (("A", "upstream's checker (the original paper's rule)", strict_cells), ("B", "our checker, extra columns allowed (right rows, but more columns than asked)", GEN)):
        out += ["", f"## Appendix {name}. Scores with {title}", "", "| Model | Language | P FULL | P CONCAT | P SHARDED |", "| --- | --- | --- | --- | --- |"]
        for m in models:
            out += [f"| {m} | {l} | " + " | ".join(f"{100 * np.mean(np.concatenate([v for (p, ll, st), v in cc[m].items() if ll == l and st == s])):.1f}" for s in SETTINGS) + " |" for l in LANGS]
        out += delta_section(cc, f"### Delta, Appendix {name}")[0]
if MATH_PHASE:      # 04d task 6: SNOWBALL's gain over SHARDED on the same 30 problems (logs: results/logs/snowball_<model>.jsonl)
    out += ["", "## 8. SNOWBALL: gain over SHARDED on the same 30 problems (points, 95% range)", "",
            "| Model | Language | Problems | P SHARDED | P SNOWBALL | Gain | 95% range |", "| --- | --- | --- | --- | --- | --- | --- |"]
    pooled = defaultdict(list)
    snow_models = [m for m in models if (Path(args.logs) / f"snowball_{m}.jsonl").exists()]
    for m in snow_models:
        recs = [json.loads(l) for l in open(Path(args.logs) / f"snowball_{m}.jsonl", encoding="utf-8") if l.strip()]
        snow = scores(final_records(recs)[0])[0]
        for lang in LANGS:
            pp = {p: (100 * np.mean(v), 100 * np.mean(cells[m][(p, lang, "SHARDED")])) for (p, l, s), v in snow.items()
                  if l == lang and s == "SNOWBALL" and (p, lang, "SHARDED") in cells[m]}
            if len(pp) < 2:
                out.append(f"| {m} | {lang} | {len(pp)} | not enough data yet | | | |")
                continue
            for p, v in pp.items():
                pooled[(p, lang)].append(v)
            A = np.array(list(pp.values()))
            g, lo, hi, _ = boot(pp, lambda X: np.mean(X[:, 0] - X[:, 1]), rng)
            out.append(f"| {m} | {lang} | {len(pp)} | {A[:, 1].mean():.1f} | {A[:, 0].mean():.1f} | {g:.1f} | {lo:.1f} to {hi:.1f} |")
    for lang in LANGS:
        full = {p: tuple(np.mean(v, axis=0)) for (p, l), v in pooled.items() if l == lang and len(v) == len(snow_models) == len(models)}
        if len(full) > 1:
            g, lo, hi, _ = boot(full, lambda X: np.mean(X[:, 0] - X[:, 1]), rng)
            out.append(f"| all models (mean) | {lang} | {len(full)} | | | {g:.1f} | {lo:.1f} to {hi:.1f} |")
    out += ["", "Gain = P(SNOWBALL) - P(SHARDED) on the same problems; SHARDED comes from the main runs. Range above 0 = repeating the earlier shards helps."]
# 04d task 8: other checks. Cut-offs and checker disagreement read the logged fields of the counted conversations
# (errored ones, e.g. context full, are left out: they have no checked answer); the FULL - CONCAT gap uses the scores above.
n9 = 9
done = [r for m in models for r in final_records([json.loads(l) for l in open(Path(args.logs) / f"{args.phase}_{m}.jsonl", encoding="utf-8") if l.strip()])[0] if not r.get("error")]
out += ["", f"## {n9}. Cut-off replies per language (the reply hit the token limit, finish_reason \"length\")", "",
        "| Model | Language | Conversations | With a cut-off reply | Replies | Cut-off replies |", "| --- | --- | --- | --- | --- | --- |"]
for m in models:
    for l in LANGS:
        rs = [r for r in done if r["tested_model"] == m and r["language"] == l]
        fr = [[t.get("finish_reason") == "length" for t in r["turns"] if t["role"] not in ("user", "system")] for r in rs]
        nrep, ncut = sum(map(len, fr)), sum(map(sum, fr))
        out.append(f"| {m} | {l} | {len(rs)} | {sum(map(any, fr))} ({100 * sum(map(any, fr)) / max(1, len(rs)):.1f}%) | {nrep} | {ncut} ({100 * ncut / max(1, nrep):.2f}%) |")
out += ["", f"## {n9 + 1}. How often the two checkers disagree, on the same text the main table scores", "",
        "| Model | Language | Setting | Conversations | Disagree | Upstream's checker right, ours wrong | Ours right, upstream's checker wrong |", "| --- | --- | --- | --- | --- | --- | --- |"]
for m in models:
    for l in LANGS:
        for s in SETTINGS:
            pairs = [(o, u) for k in cells[m] if k[1:] == (l, s) for o, u in zip(cells[m][k], strict_cells[m][k])]
            uo, ou = sum(u > o for o, u in pairs), sum(o > u for o, u in pairs)
            out.append(f"| {m} | {l} | {s} | {len(pairs)} | {uo + ou} ({100 * (uo + ou) / max(1, len(pairs)):.1f}%) | {uo} | {ou} |")
out += ["", "Ours = the checker of the main table (section 1), including the fallback of section 6. Upstream's checker = " + ("upstream's own rule (the whole answer must parse as one [..] list of calls, as in Appendix A)." if ACT else "the original paper's, logged during the run (it ended the chats)." if DB else "upstream's math checker (GSM8K-style string match on the last number).") + " Both read the same text: the simulator's extraction, or the last reply when it is empty. Conversations counted wrong without a checked answer (context full, never finished) count as agreeing."]
out += ["", f"## {n9 + 2}. FULL - CONCAT gap per language, a check on the shard translations (points, 95% range)", "",
        "| Model | Language | Problems | FULL - CONCAT | 95% range | Minus English's gap | 95% range |", "| --- | --- | --- | --- | --- | --- | --- |"]
pooled = defaultdict(list)
for m in models:
    cell = cells[m]
    need = [(l, s) for l in LANGS for s in ("FULL", "CONCAT")]
    pp = {p: tuple(100 * np.mean(cell[(p, l, s)]) for l, s in need) for p in {k[0] for k in cell} if all((p, l, s) in cell for l, s in need)}
    if len(pp) < 2:
        out.append(f"| {m} | | {len(pp)} | not enough data yet | | | |")
        continue
    for p, v in pp.items():
        pooled[p].append(v)
    for j, lang in enumerate(LANGS):
        g, lo, hi, _ = boot(pp, lambda X, j=j: np.mean(X[:, 2 * j] - X[:, 2 * j + 1]), rng)
        vs = "" if j == 0 else "| {:.1f} | {:.1f} to {:.1f} ".format(*boot(pp, lambda X, j=j: np.mean((X[:, 2 * j] - X[:, 2 * j + 1]) - (X[:, 0] - X[:, 1])), rng)[:3])
        out.append(f"| {m} | {lang} | {len(pp)} | {g:.1f} | {lo:.1f} to {hi:.1f} " + (vs or "| | ") + "|")
full = {p: tuple(np.mean(v, axis=0)) for p, v in pooled.items() if len(v) == len(models)}
if len(full) > 1:
    for j, lang in enumerate(LANGS[1:], 1):
        d, lo, hi, _ = boot(full, lambda X, j=j: np.mean((X[:, 2 * j] - X[:, 2 * j + 1]) - (X[:, 0] - X[:, 1])), rng)
        out.append(f"| all models (mean) | {lang} | {len(full)} | | | {d:.1f} | {lo:.1f} to {hi:.1f} |")
out += ["", "FULL is the original problem text; CONCAT is our shards joined. A gap much bigger than English's (range entirely above 0 in the last column) would warn that the shard translation lost or changed something" + (" (Actions FULL in Bangla and Banglish is also our translation, so here it checks the sharding more than the translation)." if ACT else " (Database FULL in Bangla and Banglish is also our translation, so here it checks the sharding more than the translation)." if DB else ".")]
# RECAP (upstream simulator_recap.py): one extra turn restating every shard, added to each counted SHARDED conversation.
# Scored on the recap reply only. Gain = P(RECAP) - P(SHARDED), same problems and runs; "of the loss" = gain / (CONCAT - SHARDED).
recap_models = [m for m in models if (Path(args.logs) / f"{args.recap_phase}_{m}.jsonl").exists()]
if recap_models:
    out += ["", f"## {n9 + 3}. RECAP: gain over SHARDED (points, 95% range)", "",
            "| Model | Language | Problems | P SHARDED | P RECAP | P CONCAT | Gain | 95% range | Share of the loss won back |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    pooled = defaultdict(list)
    for m in recap_models:
        recs = [json.loads(l) for l in open(Path(args.logs) / f"{args.recap_phase}_{m}.jsonl", encoding="utf-8") if l.strip()]
        rc = final_records(recs)[0]
        rc_cells, paired = scores(rc)[0], {(r["problem_id"], r["language"], r["run_id"]) for r in rc}
        main = final_records([json.loads(l) for l in open(Path(args.logs) / f"{args.phase}_{m}.jsonl", encoding="utf-8") if l.strip()])[0]
        # only the SHARDED runs that were recapped (RECAP has 2 runs, SHARDED 5)
        sh = scores([r for r in main if r["setting"] == "SHARDED" and (r["problem_id"], r["language"], r["run_id"]) in paired])[0]
        for lang in LANGS:
            pp = {p: (100 * np.mean(v), 100 * np.mean(sh[(p, lang, "SHARDED")]), 100 * np.mean(cells[m][(p, lang, "CONCAT")]))
                  for (p, l, s), v in rc_cells.items() if l == lang and s == "RECAP" and (p, lang, "SHARDED") in sh and (p, lang, "CONCAT") in cells[m]}
            if len(pp) < 2:
                continue
            for p, v in pp.items():
                pooled[(p, lang)].append(v)
            A = np.array(list(pp.values()))
            g, lo, hi, _ = boot(pp, lambda X: np.mean(X[:, 0] - X[:, 1]), rng)
            loss = A[:, 2].mean() - A[:, 1].mean()
            out.append(f"| {m} | {lang} | {len(pp)} | {A[:, 1].mean():.1f} | {A[:, 0].mean():.1f} | {A[:, 2].mean():.1f} | {g:.1f} | {lo:.1f} to {hi:.1f} | " + (f"{100 * g / loss:.0f}%" if loss > 0 else "no loss") + " |")
    for lang in LANGS:
        full = {p: tuple(np.mean(v, axis=0)) for (p, l), v in pooled.items() if l == lang and len(v) == len(recap_models) == len(models)}
        if len(full) > 1:
            g, lo, hi, _ = boot(full, lambda X: np.mean(X[:, 0] - X[:, 1]), rng)
            out.append(f"| all models (mean) | {lang} | {len(full)} | | | | {g:.1f} | {lo:.1f} to {hi:.1f} | |")
    for lang in LANGS[1:]:      # does RECAP help English more than the other language? (gain in the language minus gain in English)
        both = {p: tuple(np.mean(v, axis=0)) for p in {k[0] for k in pooled}
                for v in [[a + b for a, b in zip(pooled[(p, "en")], pooled[(p, lang)])]] if len(pooled[(p, "en")]) == len(pooled[(p, lang)]) == len(models)}
        if len(both) > 1:
            d, lo, hi, _ = boot(both, lambda X: np.mean((X[:, 3] - X[:, 4]) - (X[:, 0] - X[:, 1])), rng)
            out.append(f"| gain {lang} minus gain en (mean) | {lang} | {len(both)} | | | | {d:.1f} | {lo:.1f} to {hi:.1f} | |")
    out += ["", "Gain = P(RECAP) - P(SHARDED) on the same problems and runs (each RECAP is its SHARDED conversation plus one turn that restates every shard; the recap reply alone is scored, as upstream does). P SHARDED here covers only the recapped runs, so it differs a little from section 1. Share of the loss won back = gain / (CONCAT - SHARDED); CONCAT uses all its runs. A SHARDED conversation that did not finish (context full, never finished) is counted wrong in RECAP too."]
Path(args.out).write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
