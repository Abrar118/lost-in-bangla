"""Translation pipeline helper (04a, step 5): export jobs, check translations and reviews, build the review sheet, merge fixes.

English input (made by 04a step 4): data/translation/english_<set>.json, a list of upstream-style items:
  {"task_id": ..., "question": ..., "answer": "... #### 42", "shards": [{"shard_id": 1, "shard": "..."}, ...]}
Files for set S live in data/translation/S/:  in/batch_NNN.json   out/batch_NNN.json   review_<name>/batch_NNN.json
See docs/translation/README.md.

  python scripts/translation.py export <set> [--batch-size 100]
  python scripts/translation.py check  <set> [--stage out|<reviewer name>]
  python scripts/translation.py sheet  <set>        # review_sheet.csv for the humans
  python scripts/translation.py merge  <set>        # final_bangla.json from the reviewed sheet
"""
import argparse, collections, csv, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
NUM = re.compile(r"\d+(?:[.,]\d+)*")
BN_LETTER, LATIN = re.compile("[" + chr(0x980) + "-" + chr(0x9FF) + "]"), re.compile(r"[A-Za-z]")   # Bengali block
INSTRUCTIONS = [  # fixed strings shown to the tested model in the math task (upstream prompts/math/)
    ("instruction#system", (ROOT / "upstream/prompts/math/math_system_prompt.txt").read_text(encoding="utf-8").strip()),
    ("instruction#qa_template", (ROOT / "upstream/prompts/math/math_full_prompt.txt").read_text(encoding="utf-8").strip())]
PLACEHOLDER = "[[QUESTION]]"


def sdir(s):
    return ROOT / "data/translation" / s


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


def save(p, obj):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def numbers(text):
    return collections.Counter(n.replace(",", "") for n in NUM.findall(text.translate(DIGITS)))


def answer_of(item):
    return item["answer"].split("####")[-1].strip().replace(",", "")


def problems_of(s):
    return load(ROOT / "data/translation" / f"english_{s}.json")


def export(a):
    problems, batches, cur = problems_of(a.set), [], []
    groups = [[{"id": f"{p['task_id']}#{sh['shard_id']}", "kind": "shard", "english": sh["shard"]} for sh in p["shards"]] for p in problems]
    groups.append([{"id": i, "kind": "instruction", "english": t} for i, t in INSTRUCTIONS])
    for g in groups:                       # never split one problem across two files
        if cur and len(cur) + len(g) > a.batch_size:
            batches.append(cur); cur = []
        cur += g
    if cur:
        batches.append(cur)
    for n, items in enumerate(batches, 1):
        save(sdir(a.set) / "in" / f"batch_{n:03d}.json", {"set": a.set, "items": items})
    print(f"{sum(len(b) for b in batches)} items in {len(batches)} batch files -> {sdir(a.set) / 'in'}")


def check_translation(src, out, errors, warns):
    ids = [i["id"] for i in src["items"]]
    got = {i.get("id"): i for i in out.get("items", [])}
    if [i.get("id") for i in out.get("items", [])] != ids:
        errors.append(f"ids differ from the input (missing: {[i for i in ids if i not in got][:5]}, extra: {[i for i in got if i not in ids][:5]}) or order changed")
    if not out.get("translator", {}).get("model"):
        errors.append('missing "translator": {"model": ..., "date": ...} at the top of the file')
    for it in src["items"]:
        o = got.get(it["id"])
        if not o:
            continue
        bn = o.get("bangla")
        if not isinstance(bn, str) or not bn.strip():
            errors.append(f"{it['id']}: empty or missing bangla"); continue
        if numbers(it["english"]) != numbers(bn):
            errors.append(f"{it['id']}: numbers differ. english {dict(numbers(it['english']))} bangla {dict(numbers(bn))}")
        if (PLACEHOLDER in it["english"]) != (PLACEHOLDER in bn):
            errors.append(f"{it['id']}: the placeholder {PLACEHOLDER} must be kept exactly once")
        if "\\" in bn or it["english"].count("\n") != bn.count("\n"):
            errors.append(f"{it['id']}: line breaks differ from the English, or a literal backslash is in the text")
        b, l = len(BN_LETTER.findall(bn)), len(LATIN.findall(bn))
        if b + l and b / (b + l) < 0.6 and it["kind"] == "shard":
            warns.append(f"{it['id']}: only {b / (b + l):.0%} of its letters are Bangla (names and units may explain it)")


def check_review(src, out, errors, warns):
    ids = [i["id"] for i in src["items"]]
    got = {i.get("id"): i for i in out.get("items", [])}
    if set(got) != set(ids):
        errors.append(f"review ids differ from the input (missing: {[i for i in ids if i not in got][:5]})")
    if not out.get("reviewer", {}).get("model"):
        errors.append('missing "reviewer": {"model": ..., "date": ...} at the top of the file')
    for i, o in got.items():
        if o.get("verdict") not in ("ok", "fix"):
            errors.append(f"{i}: verdict must be ok or fix")
        elif o["verdict"] == "fix" and not (o.get("fixed_bangla") or "").strip():
            errors.append(f"{i}: verdict fix needs fixed_bangla")
        elif o["verdict"] == "fix" and not o.get("reason"):
            warns.append(f"{i}: fix without a reason")


def check(a):
    errors, warns, n = [], [], 0
    for f in sorted((sdir(a.set) / "in").glob("batch_*.json")):
        out = sdir(a.set) / ("out" if a.stage == "out" else f"review_{a.stage}") / f.name
        if not out.exists():
            errors.append(f"{out.relative_to(ROOT)} not found"); continue
        (check_translation if a.stage == "out" else check_review)(load(f), load(out), errors, warns)
        n += 1
    print(f"checked {n} batch files, stage {a.stage}: {len(errors)} errors, {len(warns)} warnings")
    for m in errors:
        print("ERROR  ", m)
    for m in warns[:50]:
        print("warning", m)
    sys.exit(1 if errors else 0)


def reviewers(s):
    return sorted(d.name[len("review_"):] for d in sdir(s).glob("review_*") if d.is_dir())


def sheet(a):
    answers = {p["task_id"]: answer_of(p) for p in problems_of(a.set)}
    revs, rows = reviewers(a.set), []
    for f in sorted((sdir(a.set) / "in").glob("batch_*.json")):
        out = {i["id"]: i for i in load(sdir(a.set) / "out" / f.name)["items"]}
        rv = {r: {i["id"]: i for i in load(sdir(a.set) / f"review_{r}" / f.name)["items"]} for r in revs}
        for it in load(f)["items"]:
            pid, _, sid = it["id"].partition("#")
            row = {"problem_id": pid, "shard_id": sid, "english": it["english"], "bangla": out[it["id"]]["bangla"], "answer": answers.get(pid, "")}
            for r in revs:
                x = rv[r].get(it["id"], {})
                row.update({f"{r}_verdict": x.get("verdict", ""), f"{r}_fixed_bangla": x.get("fixed_bangla", ""), f"{r}_reason": x.get("reason", "")})
            row.update({"ok": "", "fixed_bangla": "", "notes": ""})
            rows.append(row)
    p = sdir(a.set) / "review_sheet.csv"
    with open(p, "w", encoding="utf-8-sig", newline="") as fh:   # utf-8-sig so Excel shows Bangla correctly
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} rows, reviewers {revs} -> {p}")


def merge(a):
    final, fixed, missing = {}, 0, []
    with open(sdir(a.set) / "review_sheet.csv", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            key = f"{r['problem_id']}#{r['shard_id']}" if r["shard_id"] else r["problem_id"]
            ok = r["ok"].strip().lower()
            if ok not in ("yes", "no") or (ok == "no" and not r["fixed_bangla"].strip()):
                missing.append(key); continue
            final[key] = r["fixed_bangla"].strip() if ok == "no" else r["bangla"]
            fixed += ok == "no"
    if missing:
        sys.exit(f"{len(missing)} rows are not reviewed yet (ok must be yes, or no with fixed_bangla): {missing[:5]} ...")
    save(sdir(a.set) / "final_bangla.json", final)
    print(f"{len(final)} items, {fixed} fixed by reviewers -> final_bangla.json")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("export", export), ("check", check), ("sheet", sheet), ("merge", merge)):
        p = sub.add_parser(name); p.add_argument("set"); p.set_defaults(fn=fn)
        if name == "export":
            p.add_argument("--batch-size", type=int, default=100)
        if name == "check":
            p.add_argument("--stage", default="out", help="out (the translator) or a reviewer name, e.g. claude, gemini")
    a = ap.parse_args()
    a.fn(a)
