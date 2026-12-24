"""04d analyses 1-4 (docs/agent/04d-analysis.md items 9-12) from the main logs, one domain per run.

    python scripts/analysis_04d.py                    # math (en, bn): results/analysis_report.md, results/plots/math_*.png
    python scripts/analysis_04d.py --domain actions   # Actions (en, bn, bl): results/analysis_report_actions.md, results/plots/actions_*.png
Needs the token counts of scripts/token_counts.py (results/analysis/tokens.json, tokens_actions.json). Writes the drift hand-check sample to
results/analysis/drift_sample_<domain>.json and reads the verdicts from results/analysis/drift_handcheck_<domain>.json when present.
Same counting and scoring as scripts/main_report.py: the script stops if its P per model x language x setting, or its Delta, differs from that report.
95% ranges: resample problems with replacement (10,000 draws, seed 42), each problem's runs in every language kept together.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from itertools import product
from math import comb, log
from pathlib import Path

import matplotlib
import numpy as np
from scipy.stats import rankdata
from statsmodels.discrete.conditional_models import ConditionalLogit

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from config import load_config  # noqa: E402
from records import final_records  # noqa: E402
from our_checker import fallback_answer, gold_answer, to_number  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--domain", choices=("math", "actions"), default="math")
ap.add_argument("--draws", type=int, default=10000)
ap.add_argument("--seed", type=int, default=42)
args = ap.parse_args()
ACT = args.domain == "actions"
CFG = load_config()
PHASE = "actions" if ACT else "main"
LANGS = ("en", "bn", "bl") if ACT else ("en", "bn")
if not ACT and any('"language": "bl"' in f.read_text(encoding="utf-8") for f in (ROOT / "results" / "logs").glob("main_*.jsonl")):
    LANGS = ("en", "bn", "bl")      # math Banglish (2026-12-11), once its runs are in the main logs (same rule as main_report.py)
TARGETS = LANGS[1:]
NAME = {"en": "English", "bn": "Bangla", "bl": "Banglish"}
SETTINGS = ("FULL", "CONCAT", "SHARDED")
LOGS, AN, PLOTS = ROOT / "results" / "logs", ROOT / "results" / "analysis", ROOT / "results" / "plots"
OUT = ROOT / "results" / ("analysis_report_actions.md" if ACT else "analysis_report.md")
REPORT = ROOT / "results" / ("actions_report.md" if ACT else "main_report.md")
COLOR = {"en": "#0072B2", "bn": "#D55E00", "bl": "#E69F00"}     # Okabe-Ito colors, made for color-blind readers (checked with a validator)
HATCH = {"en": "", "bn": "///", "bl": "..."}                    # second cue on bars, so no reader needs the color
LINE = {"en": ("-", "o"), "bn": ("--", "s"), "bl": (":", "^")}  # second cue on lines: dash pattern and marker shape

PROBLEMS = {p["task_id"]: p for p in json.load(open(ROOT / "data" / "final" / ("actions.json" if ACT else "main.json"), encoding="utf-8"))["problems"]}
NSH = {(pid, l): len(p[l]["shards"]) for pid, p in PROBLEMS.items() for l in LANGS}
if ACT:
    sys.path.insert(0, str(ROOT / "upstream"))
    from our_checker import check_actions, parse_calls  # noqa: E402
    SAMPLE = {pid: {k: p[k] for k in ("function", "reference_answer", "language", "test_category")} for pid, p in PROBLEMS.items()}
else:
    GOLD = {pid: to_number(gold_answer(p)) for pid, p in PROBLEMS.items()}


def right(r):
    """Scored exactly as scripts/main_report.py: error records keep their logged outcome (counted wrong); otherwise the simulator's
    extraction, or the last reply when the extraction is empty; Actions rescored with the current checker."""
    if r.get("error"):
        return bool(r["correct_ours"])
    replies = [t["text"] for t in r["turns"] if t["role"] not in ("user", "system")]
    empty = r.get("extracted_answer") in (None, "")
    if ACT:
        return bool(check_actions((replies[-1] if replies else "") if empty else r["extracted_answer"], SAMPLE[r["problem_id"]]))
    if not empty:
        return bool(r["correct_ours"])
    got = fallback_answer(replies[-1]) if replies else None
    return got is not None and got == GOLD[r["problem_id"]]


def attempt_ok(tc, pid):
    """One answer attempt inside a conversation (turn_checks): math as logged; Actions rescored with the current checker."""
    if ACT:
        return bool(tc.get("extracted_answer")) and bool(check_actions(tc["extracted_answer"], SAMPLE[pid]))
    return bool(tc.get("correct_ours"))


def same_answer(a, b, pid):
    """Math: the same number. Actions: the same parsed calls. Otherwise (nothing parses): the same text, spaces ignored."""
    if ACT:
        ca, cb = (parse_calls(x or "", SAMPLE[pid]["language"]) for x in (a, b))
        if ca and cb:
            return json.dumps(ca, sort_keys=True, default=str) == json.dumps(cb, sort_keys=True, default=str)
    else:
        x, y = to_number(a), to_number(b)
        if x is not None and y is not None:
            return x == y
    return " ".join((a or "").split()) == " ".join((b or "").split())


def load(path):
    recs = []
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            r.pop("simulator_calls", None)
            recs.append(r)
    return recs


models = [m for m in CFG["tested_models"] if (LOGS / f"{PHASE}_{m}.jsonl").exists()]
TOK = json.load(open(AN / ("tokens_actions.json" if ACT else "tokens.json"), encoding="utf-8"))
if any(m not in TOK for m in models):
    sys.exit("Token counts missing; run scripts/token_counts.py" + (" --domain actions" if ACT else ""))
KEPT, OK, CELL = {}, {}, {}
for m in models:
    KEPT[m] = final_records(load(LOGS / f"{PHASE}_{m}.jsonl"))[0]
    OK[m] = {r["conversation_id"]: right(r) for r in KEPT[m]}
    assert len(OK[m]) == len(KEPT[m]), "conversation ids are not unique"
    CELL[m] = defaultdict(list)
    for r in KEPT[m]:
        CELL[m][(r["problem_id"], r["language"], r["setting"])].append(1.0 if OK[m][r["conversation_id"]] else 0.0)
    print(m, len(KEPT[m]), "conversations", flush=True)

# ---- check against the main report: P and Delta must match exactly --------------------------------------------------------------
rep_p, rep_d = {}, {}
for line in REPORT.read_text(encoding="utf-8").splitlines():
    a = re.match(r"\| (\S+) \| (en|bn|bl) \| (FULL|CONCAT|SHARDED) \| (\d+) \| (\d+) \| ([\d.]+) \|", line)
    if a and (a[1], a[2], a[3]) not in rep_p:
        rep_p[(a[1], a[2], a[3])] = (int(a[5]), a[6])
    b = re.match(r"\| ([^|]+?) \| (bn|bl) \| (\d+) \|[^|]*\|[^|]*\| (-?[\d.]+) \| (-?[\d.]+) to (-?[\d.]+) \|[^|]+\| ([^|]+?) \|", line)
    if b and (b[1], b[2]) not in rep_d:      # first Delta table only (the strict-format appendix repeats it)
        rep_d[(b[1], b[2])] = (b[4], b[5], b[6], b[7])
bad = []
for m in models:
    for l in LANGS:
        for s in SETTINGS:
            v = [x for (p, ll, st), xs in CELL[m].items() if ll == l and st == s for x in xs]
            if v and rep_p.get((m, l, s)) != (len(v), f"{100 * np.mean(v):.1f}"):
                bad.append((m, l, s, len(v), f"{100 * np.mean(v):.1f}", rep_p.get((m, l, s))))
if bad or not rep_p:
    sys.exit(f"P differs from {REPORT.name}: {bad}")
N_CHECKED = sum(1 for m in models for l in LANGS for s in SETTINGS if (m, l, s) in rep_p)

# ---- problem bootstrap -----------------------------------------------------------------------------------------------------------
_IDX = {}


def draws(n):
    if n not in _IDX:
        _IDX[n] = np.random.default_rng(args.seed).integers(0, n, size=(args.draws, n))
    return _IDX[n]


def boot(X, stat, null=0.0):
    """X: one row per problem, columns summed per problem; stat: function of column sums (vectorised over leading axes).
    Returns (value, low, high, two-sided bootstrap p for 'stat = null')."""
    X = np.asarray(X, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        v = float(stat(X.sum(0)))
        b = stat(X[draws(len(X))].sum(1))
    b = b[np.isfinite(b)]
    lo, hi = np.percentile(b, [2.5, 97.5])
    p = min(1.0, max(2 * min(np.mean(b <= null), np.mean(b >= null)), 1 / (args.draws + 1)))
    return v, lo, hi, p


DIFF = lambda S: S[..., 2] / S[..., 3] - S[..., 0] / S[..., 1]
RATIO = lambda S: (S[..., 2] / S[..., 3]) / (S[..., 0] / S[..., 1])


def complete(ms, setting="SHARDED"):
    """Problems with conversations in every language for every model in ms."""
    return sorted(set.intersection(*[{p for p in PROBLEMS if all((p, l, setting) in CELL[m] for l in LANGS)} for m in ms]))


def fmt(v, kind, diff=False):
    if kind == "pct":
        return f"{100 * v:+.1f}" if diff else f"{100 * v:.1f}%"
    if kind == "tok":
        return f"{v:+.0f}" if diff else f"{v:.0f}"
    return f"{v:+.2f}" if diff else f"{v:.2f}"


def read(lo, hi, t, null=0.0, more="higher", less="lower"):
    return f"{more} in {NAME[t]}" if lo > null else f"{less} in {NAME[t]}" if hi < null else "can't tell"


GROUPS = [(m, [m]) for m in models] + [("all models (pooled)", models)]

# ---- Analysis 1 (and the per-conversation token measures of analysis 3) ---------------------------------------------------------
ACC = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))          # (model, problem, language) -> measure -> [sum, count]
BYTURN = defaultdict(lambda: defaultdict(list))                       # (model, language) -> reply number -> visible tokens
FIRST = defaultdict(list)                                             # (model, language) -> share of shards at the first attempt, or None
THINK = {m for m in models if m == "gpt-oss-20b"}
for m in models:
    vis_cache, ctx = TOK[m]["visible"], TOK[m]["context"]
    for r in KEPT[m]:
        if r["setting"] != "SHARDED":
            continue
        pid, lang, cid = r["problem_id"], r["language"], r["conversation_id"]
        a = ACC[(m, pid, lang)]

        def add(k, num, den=1):
            a[k][0] += float(num)
            a[k][1] += den
            a[k + "#"][0] += 1          # how many conversations (sticking: wrong attempts) the measure rests on
        ok, n = OK[m][cid], NSH[(pid, lang)]
        att = [t for t in (r.get("turn_checks") or []) if t.get("is_answer_attempt")]
        add("noans", not att)
        add("tries", len(att))
        early = False
        if att:
            early = att[0]["shards_revealed"] < n
            add("first", att[0]["shards_revealed"] / n)
            add("early", early)
            add("firstok", attempt_ok(att[0], pid))
            add("ok_if_early" if early else "ok_if_late", ok)
            for x, y in zip(att, att[1:]):
                if not attempt_ok(x, pid):
                    add("stick", same_answer(x["extracted_answer"], y["extracted_answer"], pid))
        FIRST[(m, lang)].append(att[0]["shards_revealed"] / n if att else None)
        if not ok:
            add("failearly", early)
        asst = [t for t in r["turns"] if t["role"] == "assistant"]
        if asst:
            add("cutoff", sum(t.get("finish_reason") == "length" for t in asst), len(asst))
        if m in THINK or cid in vis_cache:
            vis = vis_cache.get(cid)            # visible tokens counted with the model's tokeniser (thinking text excluded)
        else:
            vis = [t["tokens"] for t in asst]   # no thinking text: the logged completion tokens are the visible reply
        if vis is not None and asst:
            assert len(vis) == len(asst), (m, cid)
            add("reply_tokens", sum(vis), len(vis))
            if len(vis) >= 2:
                add("growth", vis[-1], vis[0])
            for i, x in enumerate(vis):
                BYTURN[(m, lang)][i].append(x)
            if m in THINK:
                th = [t["tokens"] - x for t, x in zip(asst, vis)]
                add("think_tokens", sum(th), len(th))
        if cid in ctx:
            add("context", ctx[cid])
print("analysis 1 collected", flush=True)


def cols(ms, pids, key, t):
    return np.array([[sum(ACC[(m, p, l)][key][i] for m in ms) for l in ("en", t) for i in (0, 1)] for p in pids])


def measure_rows(measures, t, ratio=False):
    rows = []
    for key, label, kind in measures:
        for gname, ms in GROUPS:
            if key == "think_tokens" and not all(m in THINK for m in ms):
                continue
            X = cols(ms, complete(ms), key, t)
            if (X[:, 1] == 0).all() or (X[:, 3] == 0).all():
                continue
            S = X.sum(0)
            en, tv = S[0] / S[1], S[2] / S[3]
            if ratio:
                v, lo, hi, _ = boot(X, RATIO, 1.0)
                rows.append(f"| {label} | {gname} | {fmt(en, kind)} | {fmt(tv, kind)} | {v:.2f}x | {lo:.2f} to {hi:.2f} | {read(lo, hi, t, 1.0, 'more', 'fewer')} |")
            else:
                v, lo, hi, _ = boot(X, DIFF)
                cnt = cols(ms, complete(ms), key + "#", t).sum(0)
                rows.append(f"| {label} | {gname} | {fmt(en, kind)} | {fmt(tv, kind)} | {fmt(v, kind, True)} | {fmt(lo, kind, True)} to {fmt(hi, kind, True)} | {read(lo, hi, t)} | {int(cnt[0])} / {int(cnt[2])} |")
    return rows


M1 = [("first", "How early: share of shards revealed at the first answer attempt", "pct"),
      ("early", "Early answer: first attempt before every shard was revealed", "pct"),
      ("noans", "Never attempted an answer", "pct"),
      ("tries", "Tries: answer attempts per conversation", "num"),
      ("firstok", "First attempt right", "pct"),
      ("stick", "Sticking: a wrong attempt repeated on the next attempt", "pct"),
      ("ok_if_early", "Final answer right, when it answered early", "pct"),
      ("ok_if_late", "Final answer right, when it waited for every shard", "pct"),
      ("failearly", "Where failures come from: failures with an early answer", "pct"),
      ("reply_tokens", "Visible tokens per reply", "tok"),
      ("cutoff", "Replies cut off at the token limit (finish_reason = length)", "pct"),
      ("growth", "Reply growth: last reply / first reply (visible tokens)", "num")]
M3 = [("reply_tokens", "Visible tokens per reply", "tok"),
      ("think_tokens", "Thinking tokens per reply (gpt-oss)", "tok"),
      ("context", "Context length at the last turn (tokens)", "tok")]

# ---- Analysis 2: language drift ------------------------------------------------------------------------------------------------
FENCE = re.compile(chr(96) * 3 + r".*?(" + chr(96) * 3 + r"|$)", re.S)
INLINE = re.compile(chr(96) + r"[^" + chr(96) + r"\n]*" + chr(96))
LATEX = re.compile(r"\\[A-Za-z]+")
CALL = re.compile(r"[A-Za-z_][\w.]*\([^()]*\)")
NOT_BN_LETTER = set(range(0x9E6, 0x9F0)) | set(range(0x9F2, 0x9FC))      # Bangla digits, currency and number signs
WORD = re.compile(r"[A-Za-z]+")


def clean(text):
    """Leave out what is Latin by design: code blocks, inline code, LaTeX commands, and (Actions) function calls."""
    text = LATEX.sub(" ", INLINE.sub(" ", FENCE.sub(" ", text or "")))
    return CALL.sub(" ", text) if ACT else text


def letters(text):
    bn = sum(1 for c in text if 0x980 <= ord(c) <= 0x9FF and ord(c) not in NOT_BN_LETTER)
    return bn, sum(1 for c in text if ("a" <= c <= "z") or ("A" <= c <= "Z"))


def bn_label(text):
    """Spec rule for Bangla conversations: letters only; Bangla if 80% or more are Bangla, English if 20% or less, else mixed."""
    bn, la = letters(clean(text))
    if bn + la < 5:
        return "no text", None
    s = bn / (bn + la)
    return ("Bangla" if s >= 0.8 else "English" if s <= 0.2 else "mixed"), s


def data_words(lang, pids):
    return {w.lower() for p in pids for t in [PROBLEMS[p][lang]["question"]] + [s["shard"] for s in PROBLEMS[p][lang]["shards"]] for w in WORD.findall(t)}


BL_CUT, EN_CUT = 0.4, 0.2


def bl_label(text, bl_lex, en_lex):
    """Banglish conversations (same letters, so a letter count cannot tell Banglish from English): Bangla script if 80% or more of the
    letters are Bangla, mixed if more than 20%; otherwise known words decide. A word is Banglish if it is in the Banglish problem texts but
    not in the English ones; English if it is in the English problem texts or the English conversations' replies. Banglish if 40% or more
    of the known words are Banglish (Banglish keeps many English loanwords: 'play time', 'minute'), English if 20% or less, else mixed."""
    t = clean(text)
    bn, la = letters(t)
    if bn + la < 5:
        return "no text", None
    if bn / (bn + la) >= 0.8:
        return "Bangla script", None
    if bn / (bn + la) > 0.2:
        return "mixed", None
    ws = [w.lower() for w in WORD.findall(t)]
    b = sum(w in bl_lex for w in ws)
    e = sum(w in en_lex and w not in bl_lex for w in ws)
    if b + e < 5:
        return "no text", None
    s = b / (b + e)
    return ("Banglish" if s >= BL_CUT else "English" if s <= EN_CUT else "mixed"), s


EN_REPLY_WORDS = {w.lower() for m in models for r in KEPT[m] if r["language"] == "en" for t in r["turns"] if t["role"] == "assistant"
                  for w in WORD.findall(clean(t["text"]))}
if "bl" in LANGS:
    BL_LEX = data_words("bl", PROBLEMS) - data_words("en", PROBLEMS)
    EN_LEX = data_words("en", PROBLEMS) | EN_REPLY_WORDS
    half = np.random.default_rng(args.seed).permutation(sorted(PROBLEMS))
    A_, B_ = list(half[: len(half) // 2]), list(half[len(half) // 2:])
    cal_bl = data_words("bl", A_) - data_words("en", A_)
    cal_en = data_words("en", A_) | EN_REPLY_WORDS
    CAL = {}
    for l, want in (("en", "English"), ("bl", "Banglish")):
        labs = Counter(bl_label(t, cal_bl, cal_en)[0] for p in B_ for t in [PROBLEMS[p][l]["question"]] + [s["shard"] for s in PROBLEMS[p][l]["shards"]])
        CAL[l] = (labs[want], sum(labs.values()) - labs["no text"], labs["no text"])


def label_of(text, lang):
    return bn_label(text)[0] if lang == "bn" else bl_label(text, BL_LEX, EN_LEX)[0]


DRIFT = {"English", "mixed"}
DR = {}                                    # (model, language, setting) -> Counter of labels; plus conversations with a drifted reply
DRC = defaultdict(lambda: [0, 0])
DACC = defaultdict(lambda: defaultdict(lambda: [0.0] * 4))     # (model, language) -> problem -> [right drifted, drifted, right clean, clean]
POOL = defaultdict(list)                   # (model, language) -> labelled replies for the hand check
for m in models:
    for r in KEPT[m]:
        lang = r["language"]
        if lang == "en":
            continue
        labs = []
        attempt = {tc["turn"]: tc.get("is_answer_attempt") for tc in (r.get("turn_checks") or [])}
        assert all(r["turns"][j]["role"] == "assistant" for j in attempt if j < len(r["turns"])), r["conversation_id"]
        for i, t in enumerate(x for x in r["turns"] if x["role"] == "assistant"):
            if ACT and attempt.get(2 * i + 2) is not False:
                continue        # Actions: only replies that are not answer attempts (questions, clarifications, refusals); see the note
            lab = label_of(t["text"], lang)
            labs.append(lab)
            if lab != "no text":
                POOL[(m, lang)].append({"id": f"{m}|{r['conversation_id']}|{i}", "model": m, "language": NAME[lang], "setting": r["setting"],
                                        "label": lab, "text": t["text"]})
        DR.setdefault((m, lang, r["setting"]), Counter()).update(labs)
        drifted = any(x in DRIFT for x in labs)
        DRC[(m, lang, r["setting"])][0] += drifted
        DRC[(m, lang, r["setting"])][1] += 1
        if r["setting"] == "SHARDED":
            v = DACC[(m, lang)][r["problem_id"]]
            okv = OK[m][r["conversation_id"]]
            v[0 if drifted else 2] += okv
            v[1 if drifted else 3] += 1
print("analysis 2 collected", flush=True)

rng = np.random.default_rng(args.seed)
sample = []
for (m, lang), pool in sorted(POOL.items(), key=lambda kv: kv[0] if ACT else (kv[0][1] == "bl", kv[0])):      # math: Bangla first, so the sample checked before Banglish existed stays the same
    by = defaultdict(list)
    for x in pool:
        by[x["label"]].append(x)
    pick = []
    for lab in sorted(by, key=lambda k: k in ("Bangla", "Banglish", "Bangla script")):      # drifted labels first, up to 7 each
        k = 20 - len(pick) if lab in ("Bangla", "Banglish") else min(7, 20 - len(pick))
        idx = rng.permutation(len(by[lab]))[:k]
        pick += [by[lab][i] for i in idx]
    sample += pick[:20]
AN.mkdir(parents=True, exist_ok=True)
(AN / f"drift_sample_{args.domain}.json").write_text(json.dumps(sample, ensure_ascii=False, indent=1), encoding="utf-8")
HC_PATH = AN / f"drift_handcheck_{args.domain}.json"
HC = {x["id"]: x for x in json.load(open(HC_PATH, encoding="utf-8"))} if HC_PATH.exists() else {}

# ---- Analysis 4: conditional logistic regression ------------------------------------------------------------------------------
FEAT = np.array([[0, 0, 0], [0, 1, 0], [1, 0, 0], [1, 1, 1]], float)   # cells en CONCAT, en SHARDED, T CONCAT, T SHARDED -> terms T, sharded, T x sharded
CELLS = [("en", "CONCAT"), ("en", "SHARDED"), (None, "CONCAT"), (None, "SHARDED")]


class CondLogit:
    """Conditional logistic regression grouped by problem (one group per problem, or per problem and model when pooled), outcome right or
    wrong, terms T, sharded and T x sharded. Rows in a group differ only by cell, so a group's conditional likelihood depends only on its
    runs and right answers per cell: every way to spread its K right answers over the cells is listed, each weighted by its binomial count.
    The same model statsmodels ConditionalLogit fits (checked on the real data below); this form is fast enough for 10,000 resamples."""

    def __init__(self, n, k):
        self.k = k.astype(float)
        keys, gkey = {}, []
        for ni, ki in zip(n, k):
            gkey.append(keys.setdefault((tuple(int(x) for x in ni), int(ki.sum())), len(keys)))
        self.gkey = np.array(gkey)
        Xs, Ls = [], []
        for ni, K in keys:
            J = np.array([j for j in product(*(range(c + 1) for c in ni)) if sum(j) == K], float)
            Xs.append(J @ FEAT)
            Ls.append(np.array([sum(log(comb(c, int(x))) for c, x in zip(ni, j)) for j in J]))
        M = max(len(x) for x in Xs)
        self.X, self.L = np.zeros((len(Xs), M, 3)), np.full((len(Xs), M), -np.inf)
        for i, (x, lc) in enumerate(zip(Xs, Ls)):
            self.X[i, :len(x)], self.L[i, :len(lc)] = x, lc
        self.useful = np.array([0 < K < sum(ni) for ni, K in keys])     # all right or all wrong: no information, drops out
        self.dropped = int((~self.useful[self.gkey]).sum())

    def fit(self, w, b0=None):
        """w: weight per group (1 = once; a bootstrap draw gives each group its problem's count). Newton's method."""
        use = self.useful[self.gkey]
        W = np.bincount(self.gkey[use], weights=w[use], minlength=len(self.X))
        S = (w[use, None] * self.k[use]).sum(0) @ FEAT
        b = np.zeros(3) if b0 is None else b0.copy()
        for _ in range(60):
            a = self.L + self.X @ b
            p = np.exp(a - a.max(1, keepdims=True))
            p /= p.sum(1, keepdims=True)
            mu = np.einsum("km,kmj->kj", p, self.X)
            H = np.einsum("k,km,kmi,kmj->ij", W, p, self.X, self.X) - np.einsum("k,ki,kj->ij", W, mu, mu)
            try:
                step = np.linalg.solve(H, S - W @ mu)
            except np.linalg.LinAlgError:
                return b, False
            b = b + step
            if np.abs(step).max() < 1e-9:
                return b, True
            if np.abs(b).max() > 25:
                return b, False
        return b, False


def fit4(ms, t):
    pids = sorted({p for m in ms for (p, l, s) in CELL[m]})
    pidx = {p: i for i, p in enumerate(pids)}
    n, k, gp, rows = [], [], [], []
    for m in ms:
        for p in pids:
            runs = [CELL[m].get((p, l or t, s), []) for l, s in CELLS]
            if sum(map(len, runs)) == 0:
                continue
            n.append([len(x) for x in runs])
            k.append([sum(x) for x in runs])
            gp.append(pidx[p])
    n, k, gp = np.array(n), np.array(k), np.array(gp)
    cl = CondLogit(n, k)
    est, conv = cl.fit(np.ones(len(n)))
    assert conv, "conditional logit did not converge"
    y, X, g = [], [], []
    for gi, (ni, ki) in enumerate(zip(n, k)):
        for c in range(4):
            y += [1] * int(ki[c]) + [0] * int(ni[c] - ki[c])
            X += [FEAT[c]] * int(ni[c])
            g += [gi] * int(ni[c])
    model = ConditionalLogit(np.array(y), np.array(X), groups=np.array(g))
    # Same model check: statsmodels' default fit lands within 0.01 (its optimiser stops early on flat likelihoods); at the fast fit's
    # estimate statsmodels' own score (gradient) is zero and its likelihood is at least as high, so that estimate is the maximum.
    default = np.asarray(model.fit(disp=0).params)
    assert np.allclose(default, est, atol=1e-2), ("own fit differs from statsmodels", default, est)
    assert np.abs(model.score(est)).max() < 1e-6 and model.loglike(est) >= model.loglike(default) - 1e-9, "not the maximum"
    est = np.asarray(model.fit(start_params=est, disp=0).params)     # the reported estimate: statsmodels, started at the maximum
    counts = np.array([np.bincount(row, minlength=len(pids)) for row in draws(len(pids))])
    B, nconv = [], 0
    for c in counts:
        b, ok = cl.fit(c[gp].astype(float), est)
        B.append(b)
        nconv += not ok
    B = np.array(B)
    return est, B, cl.dropped, len(n), nconv


# ---- Report --------------------------------------------------------------------------------------------------------------------
out = [f"# Analyses 1-4: {'Actions/Function Calls' if ACT else 'math'} (04d items 9-12)", "",
       f"Made by scripts/analysis_04d.py from the main logs ({', '.join(models)}). Counting and scoring are the main table's: the script "
       f"checked that its P matches {REPORT.name} in all {N_CHECKED} model x language x setting cells, and that its Delta matches too.",
       "95% range: we reshuffled the problem list 10,000 times (problems resampled with replacement, seed 42, each problem's runs in every "
       "language kept together). These analyses show patterns that go together, not proof of cause. Unless stated, only SHARDED conversations are used. "
       "'all models (pooled)' adds up the conversations of all models on the problems every model has.", ""]

out += ["## Analysis 1: how the model gets lost (SHARDED)", "",
        "One row per measure and model. Shares are of conversations, except sticking (of wrong attempts that have a next attempt) and the two "
        "'Final answer right' rows (of conversations with that kind of first attempt). Reply growth = total last-reply tokens / total first-reply "
        "tokens. Difference in points for shares. Count = conversations (English / other language) behind the row; for sticking, wrong attempts. These ranges are not corrected "
        "for the number of measures, so read single rows with care.", ""]
for t in TARGETS:
    out += [f"### English vs {NAME[t]}", "", f"| Measure | Model | English | {NAME[t]} | {NAME[t]} - English | 95% range | Reading | Count |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |"] + measure_rows(M1, t) + [""]
out += [f"Plots: results/plots/{args.domain}_analysis1.png (when the first answer comes; visible reply tokens per reply number).", ""]

out += ["## Analysis 2: language drift (visible replies, thinking text excluded)", "",
        "Bangla conversations: letters only (no digits or punctuation), Bangla script U+0980-U+09FF, Latin A-Z and a-z; Bangla if 80% or more of the "
        "letters are Bangla, English if 20% or less, mixed otherwise; fewer than 5 letters = no text, left out. Code blocks, inline code and LaTeX "
        "commands are not counted (Latin by design)" + ("; neither are function calls such as name(args). Actions: only replies that are not answer "
        "attempts are labelled (the model talking to the user: questions, clarifications, refusals). Answer attempts are function calls whose names, "
        "keys and many values (names such as Taylor Swift) are English by design in every language, so a letter or word count cannot show drift in them." if ACT else ".")]
if ACT:
    out += ["", "Banglish conversations use the same letters as English, so a letter count cannot tell them apart. Words decide instead: a word is "
            "Banglish if it appears in the Banglish problem texts but not in the English ones, English if it appears in the English problem texts or "
            f"in the replies of the English conversations; other words are not counted. Banglish if {BL_CUT:.0%} or more of the known words are Banglish "
            f"(Banglish keeps many English loanwords), English if {EN_CUT:.0%} or less, mixed otherwise; fewer than 5 known words = no text. A reply "
            "written mostly in Bangla script is labelled 'Bangla script' (not drift); one with 20-80% Bangla letters is mixed.",
            "", f"Check of the word rule on held-out problem texts (word lists built from half of the problems, tested on the other half): "
            f"{CAL['bl'][0]} of {CAL['bl'][1]} Banglish texts labelled Banglish, {CAL['en'][0]} of {CAL['en'][1]} English texts labelled English "
            f"({CAL['bl'][2] + CAL['en'][2]} short texts had too few known words)."]
out += ["", "| Model | Language | Setting | Replies with text | No text (left out) | Main language | Mixed | English | Conversations with a drifted reply |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
for m in models:
    for t in TARGETS:
        for s in SETTINGS:
            c = DR.get((m, t, s))
            if not c:
                continue
            nt = sum(v for k, v in c.items() if k != "no text")
            dc = DRC[(m, t, s)]
            if not nt:
                out.append(f"| {m} | {NAME[t]} | {s} | 0 | {c['no text']} | | | | {100 * dc[0] / dc[1]:.1f}% |")
                continue
            main = c["Bangla"] if t == "bn" else c["Banglish"]
            extra = f" (+{100 * c['Bangla script'] / nt:.1f}% Bangla script)" if t == "bl" and c["Bangla script"] else ""
            out.append(f"| {m} | {NAME[t]} | {s} | {nt} | {c['no text']} | {100 * main / nt:.1f}%{extra} | {100 * c['mixed'] / nt:.1f}% | {100 * c['English'] / nt:.1f}% | {100 * dc[0] / dc[1]:.1f}% |")
out += ["", "Drifted reply = labelled English or mixed. Below: SHARDED accuracy with and without a drifted reply. This links the two; it does not show "
        "that drift causes failure (a model that is already lost may also switch language).", "",
        "| Model | Language | P with drift | Conversations | P without drift | Conversations | Difference (with - without) | 95% range |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
for t in TARGETS:
    for gname, ms in GROUPS:
        if len(ms) > 1:         # pooling would mix models (one that drifts more may also score higher): average the models' differences
            pids = sorted({p for m in ms for p in DACC[(m, t)]})
            X = np.array([[DACC[(m, t)][p][i] if p in DACC[(m, t)] else 0 for m in ms for i in (2, 3, 0, 1)] for p in pids])
            per = lambda S: np.stack([S[..., 4 * j + 2] / S[..., 4 * j + 3] - S[..., 4 * j] / S[..., 4 * j + 1] for j in range(len(ms))], -1)
            S = X.sum(0)
            okm = np.isfinite(per(S))
            v, lo, hi, _ = boot(X, lambda S: np.mean(per(S)[..., okm], -1))
            out.append(f"| mean of the models with drift ({int(okm.sum())}) | {NAME[t]} | | {int(sum(S[4 * j + 3] for j in range(len(ms))))} | | {int(sum(S[4 * j + 1] for j in range(len(ms))))} | {100 * v:+.1f} | {100 * lo:+.1f} to {100 * hi:+.1f} |")
            continue
        pids = sorted({p for m in ms for p in DACC[(m, t)]})
        X = np.array([[sum(DACC[(m, t)][p][i] if p in DACC[(m, t)] else 0 for m in ms) for i in (2, 3, 0, 1)] for p in pids])
        S = X.sum(0)
        if S[3] == 0 or S[1] == 0:
            out.append(f"| {gname} | {NAME[t]} | - | {int(S[3])} | {100 * S[0] / max(S[1], 1):.1f}% | {int(S[1])} | no drifted conversations | |")
            continue
        v, lo, hi, _ = boot(X, DIFF)
        out.append(f"| {gname} | {NAME[t]} | {100 * S[2] / S[3]:.1f}% | {int(S[3])} | {100 * S[0] / S[1]:.1f}% | {int(S[1])} | {100 * v:+.1f} | {100 * lo:+.1f} to {100 * hi:+.1f} |")
out += ["", "### Hand check of the labels", ""]
if HC:
    out += ["20 labelled replies per model and language (drifted labels oversampled, up to 7 English and 7 mixed), each read and judged.", "",
            "| Model | Language | Checked | Wrong labels | Wrong label details |", "| --- | --- | --- | --- | --- |"]
    for (m, lang) in sorted(POOL):
        got = [HC[x["id"]] for x in sample if x["model"] == m and x["language"] == NAME[lang] and x["id"] in HC]
        wrong = [g for g in got if g["verdict"] == "wrong"]
        det = "; ".join(f"{g['label']} -> {g.get('correct_label', '?')}" for g in wrong)
        out.append(f"| {m} | {NAME[lang]} | {len(got)} | {len(wrong)} | {det} |")
else:
    out.append(f"Not done yet: the sample is in results/analysis/drift_sample_{args.domain}.json; verdicts go in {HC_PATH.name}.")

out += ["", "## Analysis 3: token cost", "", "### Tokens per word, each model's own tokeniser (all shard texts of every problem)", "",
        "| Model | Language | Tokens per word | Tokens for the same shard text, vs English | 95% range |", "| --- | --- | --- | --- | --- |"]
TPW = {}
for m in models:
    sh = TOK[m]["shards"]
    pids = sorted(PROBLEMS)
    for l in LANGS:
        tk, wd = sum(sh[f"{p}|{l}"][0] for p in pids), sum(sh[f"{p}|{l}"][1] for p in pids)
        TPW[(m, l)] = tk / wd
        if l == "en":
            out.append(f"| {m} | {NAME[l]} | {tk / wd:.2f} | 1.00x | |")
            continue
        X = np.array([[sh[f"{p}|en"][0], 1, sh[f"{p}|{l}"][0], 1] for p in pids])
        v, lo, hi, _ = boot(X, RATIO, 1.0)
        TPW[(m, l, "ratio")] = v
        out.append(f"| {m} | {NAME[l]} | {tk / wd:.2f} | {v:.2f}x | {lo:.2f} to {hi:.2f} |")
out += ["", "Words are counted by spaces, so tokens per word is not comparable across languages on its own; the 'same shard text' ratio is.", ""]
for t in TARGETS:
    out += [f"### Replies and context, English vs {NAME[t]} (SHARDED)", "", f"| Measure | Model | English | {NAME[t]} | {NAME[t]} / English | 95% range | Reading |",
            "| --- | --- | --- | --- | --- | --- | --- |"] + measure_rows(M3, t, ratio=True) + [""]
out += ["Visible tokens: the logged completion tokens for models without thinking text; for gpt-oss (and the few Gemma replies that held thinking "
        "text) the reply text counted with the model's tokeniser. Thinking tokens = completion tokens - visible tokens (includes a few "
        "format tokens). Context length = tokens of the system message, every user turn and every visible reply of the conversation (chat-template "
        "tokens not counted; earlier thinking is not sent back to the model).", ""]

out += ["### Does a problem's token ratio go with its own Delta?", "", "Spearman rank correlation across problems between the problem's "
        "(other language / English) shard-token ratio and its Delta (points). Above 0 = problems that cost more tokens lose more.", "",
        "| Model | Language | Problems | Spearman rho | 95% range | Reading |", "| --- | --- | --- | --- | --- | --- |"]


def spearman(x, y):
    rx, ry = rankdata(x, axis=-1), rankdata(y, axis=-1)
    rx, ry = rx - rx.mean(-1, keepdims=True), ry - ry.mean(-1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (rx * ry).sum(-1) / np.sqrt((rx ** 2).sum(-1) * (ry ** 2).sum(-1))


DELTA = {}
for t in TARGETS:
    for gname, ms in GROUPS:
        pids = [p for p in PROBLEMS if all((p, l, s) in CELL[m] for m in ms for l in LANGS for s in ("CONCAT", "SHARDED"))]
        mean = lambda m, p, l, s: 100 * np.mean(CELL[m][(p, l, s)])
        d = np.array([np.mean([(mean(m, p, t, "CONCAT") - mean(m, p, t, "SHARDED")) - (mean(m, p, "en", "CONCAT") - mean(m, p, "en", "SHARDED")) for m in ms]) for p in pids])
        r = np.array([np.mean([TOK[m]["shards"][f"{p}|{t}"][0] / TOK[m]["shards"][f"{p}|en"][0] for m in ms]) for p in pids])
        DELTA[(gname, t)] = (float(d.mean()), len(pids))
        rho = float(spearman(r, d))
        I = draws(len(pids))
        b = spearman(r[I], d[I])
        b = b[np.isfinite(b)]
        lo, hi = np.percentile(b, [2.5, 97.5])
        out.append(f"| {gname} | {NAME[t]} | {len(pids)} | {rho:+.2f} | {lo:+.2f} to {hi:+.2f} | {'higher ratio goes with a larger Delta' if lo > 0 else 'higher ratio goes with a smaller Delta' if hi < 0 else 'no clear link'} |")
mism = [(g, t, f"{DELTA[(g, t)][0]:.1f}", rep_d.get((g if g in models else "all models (mean)", t), ("?",))[0]) for g, _ in GROUPS for t in TARGETS
        if f"{DELTA[(g, t)][0]:.1f}" != rep_d.get((g if g in models else "all models (mean)", t), ("?",))[0]]
if mism:
    sys.exit(f"Delta differs from {REPORT.name}: {mism}")
out += ["", "### Model level (described, not tested)", "", f"With only {len(models)} models, a link between tokenisation and a model's Delta can only be described, not tested.", "",
        "| Model | Language | Tokens per word | Same text vs English | Delta (points) |", "| --- | --- | --- | --- | --- |"]
for m in models:
    for t in TARGETS:
        out.append(f"| {m} | {NAME[t]} | {TPW[(m, t)]:.2f} (English {TPW[(m, 'en')]:.2f}) | {TPW[(m, t, 'ratio')]:.2f}x | {DELTA[(m, t)][0]:+.1f} |")

out += ["", "## Analysis 4: one overall test (conditional logistic regression)", "",
        "A test that compares each problem only with itself, so easy and hard problems don't blur the result. Data: CONCAT and SHARDED conversations "
        "in English and the other language, one row per conversation, right or wrong scored as in the main table. Terms: language, sharded, and "
        "language x sharded. The language x sharded term is the test. It is shown as an odds ratio (odds = right answers per wrong answer): below 1 "
        "means splitting cuts the odds of a right answer more in the other language than in English, the same direction as Delta above 0. "
        "Problems that are all right or all wrong in every row carry no information and drop out. 95% range: problems resampled 10,000 times "
        "(not the model's own error bars, since runs of the same problem are not independent). The estimate comes from statsmodels ConditionalLogit; "
        "the resampling refits the same model with a fast exact fit that the script checks against statsmodels on the real data. "
        "p (Holm) corrects for the per-model rows of one language.", ""]
for t in TARGETS:
    out += [f"### English vs {NAME[t]}", "",
            "| Model | Groups | Dropped (all right or all wrong) | Splitting, English (odds ratio) | Splitting, " + NAME[t] + " (odds ratio) | Language x sharded (odds ratio) | 95% range | Reading | p (raw) | p (Holm) | Delta (main report) | Delta reading | Agree? |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    rows, holm = [], []
    for gname, ms in GROUPS:
        est, B, dropped, ng, nconv = fit4(ms, t)
        lo, hi = np.exp(np.percentile(B[:, 2], [2.5, 97.5]))
        p = min(1.0, max(2 * min(np.mean(B[:, 2] <= 0), np.mean(B[:, 2] >= 0)), 1 / (args.draws + 1)))
        rd = f"splitting hurts more in {NAME[t]}" if hi < 1 else f"splitting hurts less in {NAME[t]}" if lo > 1 else "can't tell"
        dkey = (gname if gname in models else "all models (mean)", t)
        dv, dlo, dhi, dread = rep_d[dkey]
        dsign = "more" if float(dlo) > 0 else "less" if float(dhi) < 0 else "?"
        osign = "more" if hi < 1 else "less" if lo > 1 else "?"
        agree = "yes" if dsign == osign else "no: both shown, see note"
        sp1 = np.exp(np.percentile(B[:, 1], [2.5, 97.5]))
        sp2 = np.exp(np.percentile(B[:, 1] + B[:, 2], [2.5, 97.5]))
        if gname in models:
            holm.append((len(rows), p))
        conv_note = f" ({nconv} of {args.draws} resamples did not converge)" if nconv else ""
        rows.append(f"| {gname} | {ng} | {dropped} | {np.exp(est[1]):.2f} ({sp1[0]:.2f} to {sp1[1]:.2f}) | {np.exp(est[1] + est[2]):.2f} ({sp2[0]:.2f} to {sp2[1]:.2f}) | "
                    f"{np.exp(est[2]):.2f} | {lo:.2f} to {hi:.2f}{conv_note} | {rd} | {p:.3f} | @@ | {dv} ({dlo} to {dhi}) | {dread} | {agree} |")
        print("analysis 4", t, gname, flush=True)
    run = 0.0
    for j, (i, p) in enumerate(sorted(holm, key=lambda x: x[1])):
        run = max(run, min(1.0, (len(holm) - j) * p))
        rows[i] = rows[i].replace("@@", f"{run:.3f}")
    rows = [r.replace("@@", "(pooled, not adjusted)") for r in rows]
    out += rows + [""]
out += ["Groups = problems (pooled: problem x model). 'Splitting' columns: how much splitting changes the odds of a right answer in each language "
        "(below 1 = fewer right answers when split). Language x sharded = the second divided by the first. Agree? compares this test's reading with "
        "Delta's reading in the main report; where they differ, the two measure the loss on different scales (odds vs points) and both are reported.", ""]

# ---- Plots ---------------------------------------------------------------------------------------------------------------------
PLOTS.mkdir(parents=True, exist_ok=True)


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e5e5e5", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=8, colors="#444444")


def bars(ax, x, ys, l):
    return ax.bar(x, ys, w - 0.03, color=COLOR[l], hatch=HATCH[l], edgecolor="white", linewidth=0, label=NAME[l])


fig, axes = plt.subplots(1, len(models), figsize=(3.3 * len(models), 3.4), sharey=True)
w = 0.8 / len(LANGS)
for ax, m in zip(axes, models):
    for j, l in enumerate(LANGS):
        ys = [100 * np.mean([x for (p, ll, s), xs in CELL[m].items() if ll == l and s == st for x in xs]) for st in SETTINGS]
        ax.bar_label(bars(ax, np.arange(3) + (j - (len(LANGS) - 1) / 2) * w, ys, l), fmt="%.0f", fontsize=7.5, color="#191919", padding=1)
    ax.set_xticks(range(3), SETTINGS)
    ax.set_title(m, fontsize=10, color="#191919")
    ax.set_ylim(0, 105)
    ax.set_yticks(range(0, 101, 20))
    style(ax)
axes[0].set_ylabel("P (% right)", fontsize=9)
fig.suptitle(f"{'Actions' if ACT else 'Math'}: P by setting and language", fontsize=11)
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.93), ncols=len(LANGS), frameon=False, fontsize=9, handlelength=2.6, handleheight=1.3)
fig.tight_layout(rect=(0, 0, 1, 0.9))
fig.savefig(PLOTS / f"{args.domain}_p_by_setting.png", dpi=200)
plt.close(fig)

BUCKETS = ["never", "1-25%", "26-50%", "51-75%", "76-99%", "100%"]


def bucket(v):
    return 0 if v is None else 5 if v >= 1 else 1 if v <= 0.25 else 2 if v <= 0.5 else 3 if v <= 0.75 else 4


fig, axes = plt.subplots(2, len(models), figsize=(3.3 * len(models), 7.2))
for c, m in enumerate(models):
    ax = axes[0, c]
    for j, l in enumerate(LANGS):
        v = FIRST[(m, l)]
        h = np.bincount([bucket(x) for x in v], minlength=6) / max(len(v), 1) * 100
        bars(ax, np.arange(6) + (j - (len(LANGS) - 1) / 2) * w, h, l)
    ax.set_xticks(range(6), BUCKETS, rotation=35)
    ax.set_title(m, fontsize=10)
    style(ax)
    ax = axes[1, c]
    for l in LANGS:
        xs = [i for i in sorted(BYTURN[(m, l)]) if len(BYTURN[(m, l)][i]) >= 20]
        ax.plot([i + 1 for i in xs], [np.mean(BYTURN[(m, l)][i]) for i in xs], color=COLOR[l], lw=2, ls=LINE[l][0], marker=LINE[l][1], ms=6, mec="white", mew=0.8, label=NAME[l])
    ax.set_xlabel("reply number", fontsize=8)
    ax.set_ylim(bottom=0)
    style(ax)
axes[0, 0].set_ylabel("% of conversations\n(shards revealed at first answer)", fontsize=8)
axes[1, 0].set_ylabel("mean visible tokens per reply", fontsize=8)
fig.suptitle(f"{'Actions' if ACT else 'Math'} SHARDED: when the first answer comes, and reply length per reply (replies with 20+ conversations)", fontsize=10)
for row, y in ((0, 0.965), (1, 0.475)):
    fig.legend(*axes[row, 0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, y), ncols=len(LANGS), frameon=False, fontsize=9, handlelength=3.2, handleheight=1.3)
fig.tight_layout(rect=(0, 0, 1, 0.93), h_pad=5)
fig.savefig(PLOTS / f"{args.domain}_analysis1.png", dpi=200)
plt.close(fig)

OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
print("wrote", OUT)
