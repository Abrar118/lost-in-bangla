"""Math Banglish (bl, Romanized Bangla) for the main set, made from the final Bangla the same way as the Actions Banglish.

Steps (files in data/translation/main/banglish/):
    python scripts/math_banglish.py export      # in/batch_N.json: id, en, bn (4 batches; one problem never split)
    # translate: out/batch_N.json  [{"id", "bl"}]                 (Sonnet, from the Bangla; English for meaning only)
    python scripts/math_banglish.py check       # every id once, no Bangla letters, same numbers as the Bangla, placeholders kept
    python scripts/math_banglish.py bt-export   # bt_in/batch_N.json: id, bl only (blind back-translation)
    # back-translate: bt/batch_N.json  [{"id", "en_bt"}]
    python scripts/math_banglish.py cmp-export  # cmp_in/batch_N.json: id, en, bn, bl, en_bt
    # compare: cmp/batch_N.json  [{"id", "problem", "fix"}]  (only items whose meaning differs)
    python scripts/math_banglish.py final       # final_banglish.json = out + cmp fixes (all fixes taken, as for Actions); runs check
    python scripts/math_banglish.py build       # adds "bl" to data/final/main.json (en and bn untouched; old file kept as main_v2.json)
"""
import collections
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data/translation/main/banglish"
MAIN = ROOT / "data/final/main.json"
DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
NUM = re.compile(r"\d+(?:[.,]\d+)*")
BN_LETTER = re.compile("[" + chr(0x980) + "-" + chr(0x9FF) + "]")


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def numbers(text):
    return collections.Counter(n.replace(",", "") for n in NUM.findall(text.translate(DIGITS)))


def main_data():
    return load(MAIN)


def items():
    """One item per text the tested model reads: each question, each shard, the two instruction strings. Grouped per problem."""
    d = main_data()
    groups = []
    for p in d["problems"]:
        g = [{"id": f"{p['task_id']}#question", "en": p["en"]["question"], "bn": p["bn"]["question"]}]
        g += [{"id": f"{p['task_id']}#shard{s['shard_id']}", "en": s["shard"], "bn": b["shard"]}
              for s, b in zip(p["en"]["shards"], p["bn"]["shards"])]
        groups.append(g)
    groups.append([{"id": f"instruction#{k}", "en": d["instructions"]["en"][k], "bn": d["instructions"]["bn"][k]}
                   for k in ("system_prompt", "qa_template")])
    return groups


def batches(n=4):
    groups = items()
    size = -(-sum(map(len, groups)) // n)
    out, cur = [], []
    for g in groups:
        if cur and len(cur) + len(g) > size and len(out) < n - 1:
            out.append(cur)
            cur = []
        cur += g
    return out + [cur] if cur else out


def read(stage, key):
    return {r["id"]: r[key] for f in sorted((D / stage).glob("batch_*.json")) for r in load(f)} if (D / stage).exists() else {}


def export():
    for i, b in enumerate(batches(), 1):
        save(D / "in" / f"batch_{i}.json", b)
    print([len(b) for b in batches()], "items ->", D / "in")


def problems_in(texts):
    """[(id, reason)] for a {id: bl} map: missing or extra ids, Bangla letters, numbers that differ from the Bangla, lost placeholders."""
    its = {it["id"]: it for g in items() for it in g}
    bad = [(i, "missing") for i in its if not (texts.get(i) or "").strip()] + [(i, "not an item") for i in texts if i not in its]
    for i, t in texts.items():
        if i not in its or not t:
            continue
        if BN_LETTER.search(t):
            bad.append((i, "Bangla letters left"))
        if numbers(t) != numbers(its[i]["bn"]):
            bad.append((i, f"numbers differ: bn {dict(numbers(its[i]['bn']))} bl {dict(numbers(t))}"))
        for ph in ("[[QUESTION]]",):
            if ph in its[i]["bn"] and t.count(ph) != its[i]["bn"].count(ph):
                bad.append((i, "placeholder [[QUESTION]] lost"))
        if t.count("$") != its[i]["bn"].count("$") or t.count("%") != its[i]["bn"].count("%"):
            bad.append((i, "$ or % count differs from the Bangla"))
    return bad


def check(texts=None):
    texts = read("out", "bl") if texts is None else texts
    bad = problems_in(texts)
    for b in bad:
        print(*b, sep="  ")
    print(f"{len(texts)} Banglish texts, {len(bad)} problems")
    return bad


def bt_export():
    bl = read("out", "bl")
    for i, b in enumerate(batches(), 1):
        save(D / "bt_in" / f"batch_{i}.json", [{"id": it["id"], "bl": bl[it["id"]]} for it in b])
    print("->", D / "bt_in")


def cmp_export():
    bl, bt = read("out", "bl"), read("bt", "en_bt")
    for i, b in enumerate(batches(), 1):
        save(D / "cmp_in" / f"batch_{i}.json", [{**it, "bl": bl[it["id"]], "en_bt": bt[it["id"]]} for it in b])
    print("->", D / "cmp_in")


def final():
    bl = read("out", "bl")
    fixes = [r for f in sorted((D / "cmp").glob("batch_*.json")) for r in load(f)]
    for r in fixes:
        if r["id"] not in bl:
            raise SystemExit(f"fix for an unknown id: {r['id']}")
        bl[r["id"]] = r["fix"]
    save(D / "fixes_applied.json", fixes)
    if check(bl):
        raise SystemExit("final Banglish has problems; not written")
    save(D / "final_banglish.json", bl)
    print(len(fixes), "fixes applied ->", D / "final_banglish.json")


def build():
    bl = load(D / "final_banglish.json")
    d = main_data()
    before = json.dumps({"i": {k: d["instructions"][k] for k in ("en", "bn")}, "p": [{k: p[k] for k in p if k != "bl"} for p in d["problems"]]}, ensure_ascii=False, sort_keys=True)
    backup = ROOT / "data/final/main_v2.json"
    if not backup.exists():
        shutil.copy2(MAIN, backup)
    for p in d["problems"]:
        p["bl"] = {"question": bl[f"{p['task_id']}#question"],
                   "shards": [{"shard_id": s["shard_id"], "shard": bl[f"{p['task_id']}#shard{s['shard_id']}"]} for s in p["en"]["shards"]]}
    d["instructions"]["bl"] = {k: bl[f"instruction#{k}"] for k in ("system_prompt", "qa_template")}
    d["language_keys"] = 3
    after = json.dumps({"i": {k: d["instructions"][k] for k in ("en", "bn")}, "p": [{k: p[k] for k in p if k != "bl"} for p in d["problems"]]}, ensure_ascii=False, sort_keys=True)
    assert before == after, "en/bn content changed"
    out = json.dumps(d, ensure_ascii=False, indent=1)
    MAIN.write_text(out, encoding="utf-8")
    print(len(d["problems"]), "problems -> data/final/main.json (en, bn, bl)  SHA256", hashlib.sha256(out.encode()).hexdigest())


if __name__ == "__main__":
    {"export": export, "check": check, "bt-export": bt_export, "cmp-export": cmp_export, "final": final, "build": build}[sys.argv[1]]()
