"""Database and code tasks: translation items, checks, dataset build (English -> Bangla -> Banglish, same steps as Actions and math).

    python scripts/tasks_prep.py <database|code> export            # items.json, bn_in/batch_N.json
    # translate: bn_out/batch_N.json [{"id","bn"}]
    python scripts/tasks_prep.py <task> check bn
    python scripts/tasks_prep.py <task> bt-export bn               # bn_bt_in: id, text only (blind back-translation)
    # back-translate: bn_bt/batch_N.json [{"id","en_bt"}]
    python scripts/tasks_prep.py <task> cmp-export bn              # bn_cmp_in: id, en, text, en_bt
    # compare: bn_cmp/batch_N.json [{"id","problem","fix"}], only items whose meaning differs
    python scripts/tasks_prep.py <task> final bn                   # final_bn.json = translation + every fix; must pass the check
    python scripts/tasks_prep.py <task> bl-export                  # bl_in: id, en, bn (final). Then the same steps with bl
    python scripts/tasks_prep.py <task> build                      # data/final/<task>.json

Files: data/translation/<task>/. Rules: docs/translation/db_code_instructions.md and banglish_instructions.md.
data/final/<task>.json holds only texts; schemas, tests and reference answers are read from upstream's file by the runner.
"""
import ast
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "upstream/prompts"
NUM = re.compile(r"\d+(?:[.,]\d+)*")
BN = re.compile("[" + chr(0x980) + "-" + chr(0x9FF) + "]")
BN_DIGIT = re.compile("[" + chr(0x9E6) + "-" + chr(0x9EF) + "]")
# SQL values that are ordinary words with a normal Bangla word. The checker tries the reference values in the model's query, so a
# Bangla value there is not marked wrong for the script (upstream plug_value=True)
COMMON = {"asia", "europe", "africa", "france", "cat", "dog", "english", "french", "dutch", "chinese", "republic"}


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, obj):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def read(p):
    return (P / p).read_text(encoding="utf-8")


def problems():
    return sorted((x for x in load(ROOT / "upstream/data/sharded_instructions_600.json") if x["task"] == TASK), key=lambda x: x["task_id"])


def instructions():
    if TASK == "database":
        return {"system_prompt": read("database/database_system_prompt.txt"), "full_prompt": read("database/database_full_prompt.txt"),
                "concat_header": "Consider all the following:"}
    return {"system_prompt": read("lcb/lcb_system_prompt.txt"), "full_prompt_lcb": read("lcb/lcb_full_prompt.txt"),
            "full_prompt_humaneval": read("humaneval/humaneval_full_prompt.txt"),
            "formatting_preamble": "You will use the following starter code to write the solution to the problem and enclose your code within delimiters.",
            "complete_line": "Complete the following incomplete function signature:"}


def question(p):
    return p["fully_specified_question"] if TASK == "database" else p["prompt"] if p["source"] == "humaneval" else p["question_content"]


def keep_list(text, p):
    keep = set(re.findall(r"(?<!\w)'[^'\n]{1,60}'(?!\w)|\"[^\"\n]{1,60}\"|`[^`\n]+`|\[\[[A-Z_]+\]\]", text))
    if p is None:
        return sorted(keep)
    if TASK == "database":
        for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", p["reference_sql"]):
            v = (a or b).strip("%")
            if len(v) > 1 and v.lower() not in COMMON:
                keep |= set(re.findall(rf"(?<!\w){re.escape(v)}(?!\w)", text))
        keep |= set(re.findall(r"sex = F|sex F", text))
    else:
        f = p["metadata"]["func_name"]
        if ("_" in f or f != f.lower()) and f in text and text != question(p):      # not "derivative", an ordinary word
            keep.add(f)
        keep |= {m.strip() for m in re.findall(r"^(?:Input|Output):[ \t]*(.+)$", text, re.M)} if p["source"] != "humaneval" else set()
        keep |= {m.strip() for m in re.findall(r"^.*(?:<=|\^).*$", text, re.M) if not re.search(r"[A-Za-z]{3,} [A-Za-z]{2,} ", m) and "\n" in text}
        keep |= set(re.findall(r"\[[^\[\]\n]*\d[^\[\]\n]*\]|\b[a-z]+[A-Z]\w*\b|\b[A-Za-z]+_\w+\b|\b\w+\[\w+\]", text)) if text != p.get("prompt") else set()
    return sorted(k for k in keep if not any(k != o and k in o for o in keep))


def groups():
    out = []
    for p in problems():
        q = question(p)
        out.append([{"id": f"{p['task_id']}#question", "en": q, "keep": keep_list(q, p)}] +
                   [{"id": f"{p['task_id']}#shard{s['shard_id']}", "en": s["shard"], "keep": keep_list(s["shard"], p)} for s in p["shards"]])
    out.append([{"id": f"instruction#{k}", "en": v, "keep": keep_list(v, None)} for k, v in instructions().items()])
    return out


def batches():
    gs, n = groups(), 1 if TASK == "database" else 4
    total, out, cur, size = sum(len(i["en"]) for g in gs for i in g), [], [], 0
    for g in gs:
        s = sum(len(i["en"]) for i in g)
        if cur and size + s / 2 > total / n and len(out) < n - 1:
            out.append(cur)
            cur, size = [], 0
        cur, size = cur + g, size + s
    return out + [cur]


def stage(name, key):
    return {r["id"]: r[key] for f in sorted((D / name).glob("batch_*.json")) for r in load(f)}


def write_batches(name, make):
    for i, b in enumerate(batches(), 1):
        try:
            save(D / name / f"batch_{i}.json", [make(it) for it in b])
        except KeyError as e:      # the step before is not finished for this batch
            print(f"batch {i} skipped, not ready: {e}")
    print([len(b) for b in batches()], "items ->", D / name)


def numbers(t):
    return collections.Counter(n.replace(",", "") for n in NUM.findall(t))


def code_only(src):
    """The code of a HumanEval prompt without its docstrings (comments are not in the tree)."""
    tree = ast.parse(src)
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.Module)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant):
            n.body[0].value.value = ""
    return ast.dump(tree)


def check(lang, texts=None):
    texts, bad = stage(f"{lang}_out", lang) if texts is None else texts, []
    its = {i["id"]: i for g in groups() for i in g}
    ps = {p["task_id"]: p for p in problems()}
    bad += [(i, "not an item") for i in texts if i not in its]
    for i, it in its.items():
        t, en = texts.get(i), it["en"]
        if not (t or "").strip():
            bad.append((i, "missing"))
            continue
        if lang == "bn" and not BN.search(t):
            bad.append((i, "no Bangla letters"))
        if (BN if lang == "bl" else BN_DIGIT).search(t):
            bad.append((i, "Bangla letters or digits left"))
        if numbers(en) != numbers(t):
            bad.append((i, f"numbers differ: lost {dict(numbers(en) - numbers(t))} extra {dict(numbers(t) - numbers(en))}"))
        bad += [(i, f"kept piece missing: {k}") for k in it["keep"] if k not in t]
        if en.count("```") != t.count("```") or en.count("[[") != t.count("[["):
            bad.append((i, "code fence or placeholder count differs"))
        p = ps.get(i.split("#")[0]) if "/" in i or "spider" in i else None
        if i.endswith("#question") and TASK == "code":
            if p["source"] == "humaneval":
                try:
                    same = code_only(en) == code_only(t)
                except SyntaxError as e:
                    same = False
                if not same:
                    bad.append((i, "the code around the docstring changed or no longer parses"))
                bad += [(i, f"doctest line changed: {l.strip()}") for l in en.splitlines() if l.strip().startswith(">>>") and l.strip() not in t]
            if abs(en.count("\n") - t.count("\n")) > 2:
                bad.append((i, f"line breaks: {en.count(chr(10))} -> {t.count(chr(10))}"))
    for b in bad:
        print(*b, sep=" | ")
    print(f"{len(texts)} {lang} texts of {len(its)}, {len(bad)} problems")
    return bad


def final(lang):
    texts = stage(f"{lang}_out", lang)
    fixes = [r for f in sorted((D / f"{lang}_cmp").glob("batch_*.json")) for r in load(f)]
    for r in fixes:
        if r["id"] not in texts:
            sys.exit(f"fix for an unknown id: {r['id']}")
        texts[r["id"]] = r["fix"]
    if check(lang, texts):
        sys.exit("problems left; final file not written")
    save(D / f"final_{lang}.json", texts)
    print(len(fixes), "fixes applied ->", D / f"final_{lang}.json")


def build():
    t = {l: load(D / f"final_{l}.json") for l in ("bn", "bl") if (D / f"final_{l}.json").exists()}
    def ends(en, x):      # translators may drop outer white space; the prompt keeps upstream's
        return en[:len(en) - len(en.lstrip())] + x.strip() + en[len(en.rstrip()):]
    ins, ps = {"en": instructions()}, []
    for l, x in t.items():
        ins[l] = {k: ends(v, x[f"instruction#{k}"]) for k, v in ins["en"].items()}
    for p in problems():
        q = {"task_id": p["task_id"], "task": TASK, "en": {"question": question(p), "shards": p["shards"]}}
        for l, x in t.items():
            q[l] = {"question": ends(question(p), x[f"{p['task_id']}#question"]),
                    "shards": [{"shard_id": s["shard_id"], "shard": x[f"{p['task_id']}#shard{s['shard_id']}"].strip()} for s in p["shards"]]}
        ps.append(q)
    out = json.dumps({"set": TASK, "language_keys": list(ins), "instructions": ins, "problems": ps}, ensure_ascii=False, indent=1) + "\n"
    (ROOT / f"data/final/{TASK}.json").write_text(out, encoding="utf-8")
    print(len(ps), "problems,", list(ins), f"-> data/final/{TASK}.json  SHA256", hashlib.sha256(out.encode()).hexdigest())


if __name__ == "__main__":
    TASK, cmd, lang = sys.argv[1], sys.argv[2], (sys.argv + [None])[3]
    assert TASK in ("database", "code")
    D = ROOT / "data/translation" / TASK
    if cmd == "export":
        write_batches("bn_in", lambda i: i)
    elif cmd == "check":
        sys.exit(bool(check(lang)))
    elif cmd == "bt-export":
        x = stage(f"{lang}_out", lang)
        write_batches(f"{lang}_bt_in", lambda i: {"id": i["id"], lang: x[i["id"]]})
    elif cmd == "cmp-export":
        x, bt = stage(f"{lang}_out", lang), stage(f"{lang}_bt", "en_bt")
        write_batches(f"{lang}_cmp_in", lambda i: {**i, lang: x[i["id"]], "en_bt": bt[i["id"]]})
    elif cmd == "final":
        final(lang)
    elif cmd == "bl-export":
        x = load(D / "final_bn.json")
        write_batches("bl_in", lambda i: {**i, "bn": x[i["id"]]})
    elif cmd == "build":
        build()
    else:
        sys.exit(__doc__)
