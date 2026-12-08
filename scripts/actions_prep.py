"""Actions domain (upstream BFCL "parallel", 105 problems): translation items, checks, dataset build.

    python scripts/actions_prep.py export     # data/translation/actions/items.json and in/batch_N.json
    python scripts/actions_prep.py check      # mechanical check of out/batch_N.json (numbers, kept English values)
    python scripts/actions_prep.py gold       # self-test: upstream's checker accepts every gold answer
    python scripts/actions_prep.py sheet      # review_sheet.csv (after the Sonnet back-translation and meaning check)
    python scripts/actions_prep.py merge      # final_bangla.json from the reviewed sheet; then check-final
    python scripts/actions_prep.py merge-accept-all   # same, every flagged row takes its suggested fix
    python scripts/actions_prep.py build      # data/final/actions.json from final_bangla.json (after native review)

Rule (user, 2026-12-06): Bangla sentences, but every value a function needs (names, places, units, codes, paths, enum words,
lists) stays in English/Latin script as written, and digits stay ASCII. So the gold answers and the checker are the same
in both languages.
"""
import hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from translation import numbers, BN_LETTER  # noqa: E402

D = ROOT / "data/translation/actions"
SRC = ROOT / "upstream/data/sharded_instructions_600.json"
SYS = ROOT / "upstream/prompts/actions/actions_system_prompt.txt"
QUOTED = re.compile(r"(?<![A-Za-z])'[^'\n]{1,40}'(?![A-Za-z])|\[[^\]]*\]")   # short 'quoted' values and [lists]


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


def save(p, obj):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def problems():
    return sorted((x for x in load(SRC) if x["task"] == "actions"), key=lambda x: int(x["task_id"].rsplit("_", 1)[1]))


def strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, (list, tuple)):
        for i in v:
            yield from strings(i)
    elif isinstance(v, dict):
        for i in v.values():
            yield from strings(i)


def keep_list(text, p):
    """Latin pieces that must appear in the Bangla text exactly as in English."""
    low = text.lower()
    vals = {text[low.index(s.lower()):low.index(s.lower()) + len(s)] for s in strings(p["reference_answer"]) if len(s) > 1 and s.lower() in low}
    vals |= {f["name"] for f in p["function"] if f["name"] in text}
    vals |= set(QUOTED.findall(text))
    return sorted(v for v in vals if not any(v != w and v in w for w in vals))   # drop pieces inside longer ones


def items():
    out = []
    for p in problems():
        q = p["fully_specified_question"][0][0]["content"]
        out.append({"id": f"{p['task_id']}#question", "en": q, "keep": keep_list(q, p)})
        for sh in p["shards"]:
            out.append({"id": f"{p['task_id']}#shard{sh['shard_id']}", "en": sh["shard"], "keep": keep_list(sh["shard"], p)})
    text = SYS.read_text(encoding="utf-8")
    prose = text[:text.index("[[FUNCTIONS]]")].strip()
    out.append({"id": "instruction#system", "en": prose, "keep": []})
    return out


def export():
    its = items()
    save(D / "items.json", its)
    size = -(-len(its) // 4)      # 4 batches; never split one problem across two files
    batches, cur = [], []
    for it in its:
        key = it["id"].split("#")[0]
        if len(cur) >= size and key != cur[-1]["id"].split("#")[0]:
            batches.append(cur); cur = []
        cur.append(it)
    batches.append(cur)
    for i, b in enumerate(batches, 1):
        save(D / f"in/batch_{i}.json", b)
    print(len(its), "items in", len(batches), "batches:", [len(b) for b in batches])


def check(final=False):
    """Mechanical check of the machine translation (fix files win), or with final=True of final_bangla.json."""
    its = {it["id"]: it for it in load(D / "items.json")}
    got, bad = load(D / "final_bangla.json") if final else translations()[0], []
    bv = bangla_values()
    for i, it in its.items():
        bn = got.get(i)
        if bn is None:
            bad.append((i, "missing")); continue
        if not BN_LETTER.search(bn):
            bad.append((i, "no Bangla letters"))
        if numbers(it["en"]) != numbers(bn) or re.search("[০-৯]", bn):
            bad.append((i, "numbers differ or Bangla digits used"))
        for k in it["keep"]:
            if k not in bn and not any(b in bn for b in bv.get(i.split("#")[0], {}).get(k.lower(), [])):
                bad.append((i, f"kept value missing (neither English nor an accepted Bangla form): {k}"))
        rest = bn
        for k in sorted(it["keep"], key=len, reverse=True):
            rest = rest.replace(k, "")
        if re.search(r"[A-Za-z][A-Za-z ,.'()-]{50,}", rest) and i != "instruction#system":
            bad.append((i, "long English text left untranslated"))
    for i, why in bad:
        print(i, "|", why)
    print(f"{len(got)} translated, {len(its) - len([i for i in its if i in got])} missing, {len(bad)} problems")
    return not bad


def gold():
    sys.path.insert(0, str(ROOT / "upstream"))
    import os
    os.chdir(ROOT / "upstream")
    from tasks.actions.task_actions import TaskActions
    t, fails = TaskActions(), []
    for p in problems():
        calls = []
        for c in p["reference_answer"]:
            (name, args), = c.items()
            first = lambda v: {k: first(x[0]) for k, x in v.items()} if isinstance(v, dict) else v   # nested dicts list alternatives too
            calls.append(f"{name}(" + ", ".join(f"{k}={first(v[0])!r}" for k, v in args.items() if v and v[0] != "") + ")")
        r = t.evaluator_function("[" + ", ".join(calls) + "]", p)
        if not r["is_correct"]:
            fails.append((p["task_id"], r["error"]))
    print(f"gold answers accepted: {105 - len(fails)} of {len(problems())}", fails[:5])


def translations():
    """{id: Bangla} from out/ (fix files win), {id: back-translation}, {id: flag}. Flags: Sonnet meaning check (cmp/) and the
    native-wording scan (natural/all.json, user rule 2026-12-06: natural Bangla words, e.g. বর্গমিটার); the wording fix wins."""
    out = lambda sub, key: {r["id"]: r[key] for f in sorted((D / sub).glob("batch_*.json")) + sorted((D / sub).glob("fix*.json")) for r in load(f)}
    flags = {r["id"]: dict(r) for f in sorted((D / "cmp").glob("batch_*.json")) for r in load(f)}
    nat = D / "natural/all.json"
    for r in (load(nat) if nat.exists() else []):
        old = flags.get(r["id"], {}).get("problem")
        flags[r["id"]] = {"id": r["id"], "fix": r["fix"], "problem": (old + " | " if old else "") + f"wording: {r['problem']}"}
    return out("out", "bn"), out("bt", "en_bt"), flags


def banglish_texts():
    p = D / "banglish/out"
    return {r["id"]: r["bl"] for f in sorted(p.glob("batch_*.json")) + sorted(p.glob("fix*.json")) for r in load(f)} if p.exists() else {}


def check_banglish():
    """Banglish: Latin letters only, same numbers as English, every value in English or an accepted Bangla/Banglish form."""
    its, bl, bv = {it["id"]: it for it in load(D / "items.json")}, banglish_texts(), bangla_values()
    bad = []
    for i, it in its.items():
        t = bl.get(i)
        if t is None:
            bad.append((i, "missing")); continue
        if BN_LETTER.search(t):
            bad.append((i, "Bangla letters in Banglish"))
        if numbers(it["en"]) != numbers(t):
            bad.append((i, "numbers differ"))
        low = t.lower()
        stem = lambda b: b.lower()[:max(4, len(b) - 2)]     # Banglish case endings: Shukro -> Shukrer, rajjo -> rajjer
        for k in it["keep"]:
            if k.lower() not in low and not any(stem(b) in low for b in bv.get(i.split("#")[0], {}).get(k.lower(), [])):
                bad.append((i, f"value missing (neither English nor an accepted form): {k}"))
    for i, why in bad:
        print(i, "|", why)
    print(f"{len(bl)} Banglish, {len(bad)} problems")


def bangla_values():
    """{task_id: {english gold value (lower case): [Bangla forms]}}, accepted as extra gold answers. Union of
    natural/gold_bn.json (forms used in the Bangla texts) and natural/gold_bn_all.json (standard Bangla for every gold value)."""
    out = {}
    for name in ("gold_bn.json", "gold_bn_all.json", "gold_bl.json"):   # gold_bl: Banglish (romanized) forms
        p = D / "natural" / name
        for t, m in (load(p) if p.exists() else {}).items():
            for k, v in m.items():
                cur = out.setdefault(t, {}).setdefault(k.lower(), [])
                cur += [b for b in v if b not in cur]
    return out


def sheet():
    """review_sheet.csv for the native speaker. decision: empty = keep bn; "fix" = take suggested_fix; or write your own Bangla in my_text."""
    import csv
    bn, bt, flags = translations()
    with open(D / "review_sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "flagged", "english", "bangla", "back_translation", "problem", "suggested_fix", "decision", "my_text"])
        for it in load(D / "items.json"):
            fl = flags.get(it["id"], {})
            w.writerow([it["id"], "yes" if fl else "", it["en"], bn[it["id"]], bt[it["id"]], fl.get("problem", ""), fl.get("fix", ""), "", ""])
    print(len(bn), "rows,", len(flags), "flagged ->", D / "review_sheet.csv")


def merge(accept_all=False):
    """accept_all: every flagged row takes its suggested fix (user decision 2026-12-06, no row-by-row review)."""
    import csv
    final = {}
    for r in csv.DictReader(open(D / "review_sheet.csv", encoding="utf-8-sig")):
        dec = "fix" if accept_all and r["suggested_fix"] else r["decision"].strip().lower()
        final[r["id"]] = r["my_text"].strip() or (r["suggested_fix"] if dec == "fix" else r["bangla"])
    save(D / "final_bangla.json", final)
    print(len(final), "->", D / "final_bangla.json; now run: python scripts/actions_prep.py check-final, then build")


def with_bangla(gold, forms):
    """Gold answers plus the Bangla forms of string values: each alternative list of a parameter gets the Bangla forms of
    its strings (and of a list of strings, the same list in Bangla). Same gold for every language."""
    def alts(v):
        extra = []
        for a in v:
            if isinstance(a, str):
                extra += [b for b in forms.get(a.lower(), []) if b not in v + extra]
            elif isinstance(a, list) and a and all(isinstance(x, str) for x in a) and any(x.lower() in forms for x in a):
                bl = [forms[x.lower()][0] if x.lower() in forms else x for x in a]
                if bl not in v + extra:
                    extra.append(bl)
        return v + extra
    return [{n: {k: alts(v) if isinstance(v, list) else v for k, v in args.items()}} for c in gold for n, args in c.items()]


def ambiguous(gold, forms):
    """Bangla forms given for two English values that are not alternatives of one parameter (would let a wrong answer pass)."""
    groups = [{a.lower() for a in v if isinstance(a, str)} for c in gold for args in c.values() for v in args.values() if isinstance(v, list)]
    owner = {}
    for k, fs in forms.items():
        for f in fs:
            owner.setdefault(f, set()).add(k)
    return {f: ks for f, ks in owner.items() if len(ks) > 1 and not any(ks <= g for g in groups)}


def build():
    fb = load(D / "final_bangla.json")
    blf = D / "banglish/final_banglish.json"       # bl = Banglish (Romanized Bangla), added once it is final
    bl = load(blf) if blf.exists() else {}
    bv = bangla_values()
    for p in problems():
        bad = ambiguous(p["reference_answer"], bv.get(p["task_id"], {}))
        if bad:
            sys.exit(f"{p['task_id']}: a Bangla form stands for two different values: {bad}")
    ps = []
    for p in problems():
        en_q = p["fully_specified_question"][0][0]["content"]
        bn = lambda k: fb[f"{p['task_id']}#{k}"]
        ps.append({"task_id": p["task_id"], "task": "actions", "function": p["function"],
                   "reference_answer": with_bangla(p["reference_answer"], bv.get(p["task_id"], {})),
                   "language": p["language"], "test_category": p["test_category"],
                   "en": {"question": en_q, "shards": p["shards"]},
                   "bn": {"question": bn("question"), "shards": [{"shard_id": s["shard_id"], "shard": bn(f"shard{s['shard_id']}")} for s in p["shards"]]}})
        if bl:
            g = lambda k: bl[f"{p['task_id']}#{k}"]
            ps[-1]["bl"] = {"question": g("question"), "shards": [{"shard_id": s["shard_id"], "shard": g(f"shard{s['shard_id']}")} for s in p["shards"]]}
    text = SYS.read_text(encoding="utf-8")
    cut = text.index("[[FUNCTIONS]]")
    tail = text[len(text[:cut].rstrip()):cut]           # same whitespace before the function list
    ins = {"en": {"system_prompt": text}, "bn": {"system_prompt": fb["instruction#system"].strip() + tail + text[cut:]}}
    if bl:
        ins["bl"] = {"system_prompt": bl["instruction#system"].strip() + tail + text[cut:]}
    data = {"set": "actions", "language_keys": ["en", "bn"] + (["bl"] if bl else []), "instructions": ins, "problems": ps}
    out = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    (ROOT / "data/final/actions.json").write_text(out, encoding="utf-8")
    print(len(ps), "problems -> data/final/actions.json  SHA256", hashlib.sha256(out.encode()).hexdigest())


if __name__ == "__main__":
    {"sheet": sheet, "merge": merge, "merge-accept-all": lambda: merge(accept_all=True), "export": export, "items": lambda: save(D / "items.json", items()), "check": check, "check-final": lambda: check(final=True), "check-banglish": check_banglish, "gold": gold, "build": build}[sys.argv[1]]()
