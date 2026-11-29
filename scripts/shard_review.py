"""Review loop for the English shards: export for reviewers, check their files, list problems to redo, apply redone shards.
  python3 scripts/shard_review.py todo     <set> [--batch-size 5]       -> data/translation/shards_todo/<set>/batch_NNN.json (problems for Codex to shard; overlap problems excluded)
  python3 scripts/shard_review.py assemble <set>                        -> english_<set>.json from shards_sol/<set>/ (Codex) plus upstream's shards for the overlap problems
  python3 scripts/shard_review.py export   <set> [--batch-size 25]     -> data/translation/shards_in/<set>/batch_NNN.json
  python3 scripts/shard_review.py check    <set> --stage claude|gemini  -> is the review file complete and well formed?
  python3 scripts/shard_review.py failures <set>                        -> data/translation/shards_redo/<set>/in.json (problems a reviewer or an automatic check flagged)
  python3 scripts/shard_review.py apply    <set>                        -> puts the Codex shards of shards_sol/<set>/ into english_<set>.json (backup: english_<set>.before_redo.json)
See docs/translation/shard_review_instructions.md.
"""
import argparse, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
T = ROOT / "data/translation"
sys.path.insert(0, str(ROOT / "scripts"))
from make_shards import check_shards

IGNORED_AUTO = ("may not state the goal",)   # weak heuristic: reviewers judge this


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


def save(p, o):
    p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


def todo(a):
    splits = load(ROOT / "data/final/splits.json")
    import csv
    mg = list(csv.reader(open(ROOT / "data/raw/mgsm_rev2/mgsm_en.tsv", encoding="utf-8"), delimiter="\t"))
    items = [{"id": f"mgsm-rev2/{n}", "question": mg[n - 1][0].strip()} for n in splits[a.set] if str(n) not in splits["overlap"]]
    for n in range(0, len(items), a.batch_size):
        save(T / "shards_todo" / a.set / f"batch_{n // a.batch_size + 1:03d}.json", {"set": a.set, "items": items[n:n + a.batch_size]})
    print(f"{len(items)} problems in {-(-len(items) // a.batch_size)} batch files -> {T / 'shards_todo' / a.set}")


def assemble(a):
    import csv
    splits = load(ROOT / "data/final/splits.json")
    mg = list(csv.reader(open(ROOT / "data/raw/mgsm_rev2/mgsm_en.tsv", encoding="utf-8"), delimiter="\t"))
    up = {x["task_id"]: x for x in load(ROOT / "upstream/data/sharded_instructions_600.json")}
    sol, model = {}, set()
    for f in sorted((T / "shards_sol" / a.set).glob("batch_*.json")):
        d = load(f)
        model.add(d.get("model", {}).get("name", "?"))
        sol.update({i["id"]: i["shards"] for i in d["items"]})
    out, missing = [], []
    for n in splits[a.set]:
        pid, question, answer = f"mgsm-rev2/{n}", mg[n - 1][0].strip(), mg[n - 1][1].strip()
        ov = splits["overlap"].get(str(n))
        if ov:
            shards, src = up[ov["upstream_task_id"]]["shards"], f"upstream:{ov['upstream_task_id']}"
            flags = check_shards(question, answer, shards)
            if ov["text_ratio"] < 0.999:
                flags.append("question was reworded in MGSM-Rev2: a person must check the upstream shards against the Rev2 text")
        elif pid in sol:
            shards, src, flags = sol[pid], "codex:" + "/".join(sorted(model)), check_shards(question, answer, sol[pid])
        else:
            missing.append(pid); continue
        out.append({"task_id": pid, "question": question, "answer": "#### " + answer, "shard_source": src, "shards": shards, "flags": flags})
    if missing:
        sys.exit(f"{len(missing)} problems have no Codex shards yet: {missing[:5]} ...")
    save(T / f"english_{a.set}.json", out)
    print(f"{len(out)} problems -> english_{a.set}.json; automatic flags: {sum(bool(x['flags']) for x in out)}; models: {sorted(model)}")


def export(a):
    items = [{"id": x["task_id"], "question": x["question"], "answer": x["answer"].split("####")[-1].strip(), "shards": x["shards"]} for x in load(T / f"english_{a.set}.json")]
    for n in range(0, len(items), a.batch_size):
        save(T / "shards_in" / a.set / f"batch_{n // a.batch_size + 1:03d}.json", {"set": a.set, "items": items[n:n + a.batch_size]})
    print(f"{len(items)} problems in {-(-len(items) // a.batch_size)} batch files -> {T / 'shards_in' / a.set}")


def check(a):
    errors = []
    for f in sorted((T / "shards_in" / a.set).glob("batch_*.json")):
        out = T / f"shards_review_{a.stage}" / a.set / f.name
        if not out.exists():
            errors.append(f"{out.relative_to(ROOT)} not found"); continue
        src, rv = load(f), load(out)
        if [i["id"] for i in src["items"]] != [i.get("id") for i in rv.get("items", [])]:
            errors.append(f"{f.name}: ids differ from the input or order changed")
        if not rv.get("reviewer", {}).get("model"):
            errors.append(f"{f.name}: missing reviewer model")
        for i in rv.get("items", []):
            if i.get("verdict") not in ("ok", "fix"):
                errors.append(f"{i.get('id')}: verdict must be ok or fix")
            elif i["verdict"] == "fix" and not i.get("issues"):
                errors.append(f"{i.get('id')}: fix needs issues")
    print(f"stage {a.stage}: {len(errors)} errors")
    for e in errors:
        print("ERROR", e)
    sys.exit(1 if errors else 0)


def failures(a):
    eng = {x["task_id"]: x for x in load(T / f"english_{a.set}.json")}
    why = {k: [] for k in eng}
    for k, x in eng.items():
        why[k] += [f"automatic check: {f}" for f in x["flags"] if not any(s in f for s in IGNORED_AUTO) and "reworded in MGSM-Rev2" not in f]
    for d in sorted(T.glob("shards_review_*")):
        for f in sorted((d / a.set).glob("batch_*.json")):
            for i in load(f)["items"]:
                if i["verdict"] == "fix":
                    why[i["id"]] += [f"{d.name[len('shards_review_'):]}: {s}" for s in i["issues"]]
    redo = [{"id": k, "question": eng[k]["question"], "issues": v} for k, v in why.items() if v and not eng[k]["shard_source"].startswith("upstream")]
    save(T / "shards_redo" / a.set / "in.json", redo)
    for n in range(0, len(redo), 5):      # batches for Codex (items carry the issues found)
        save(T / "shards_todo" / a.set / f"redo_{n // 5 + 1:03d}.json", {"set": a.set, "items": redo[n:n + 5]})
    print(f"{len(redo)} of {len(eng)} problems need new shards -> {T / 'shards_todo' / a.set} ({-(-len(redo) // 5)} redo files)")


def apply(a):
    p = T / f"english_{a.set}.json"
    eng = load(p)
    bak = T / f"english_{a.set}.before_redo.json"
    if not bak.exists():
        save(bak, eng)
    new = {i["id"]: i["shards"] for f in sorted((T / "shards_sol" / a.set).glob("redo_*.json")) for i in load(f)["items"]}
    n = 0
    for x in eng:
        if x["task_id"] in new:
            x["shards"], x["shard_source"] = new[x["task_id"]], "codex:gpt-6.2-sol (redo)"
            x["flags"] = check_shards(x["question"], x["answer"].split("####")[-1].strip(), x["shards"])
            n += 1
    save(p, eng)
    print(f"{n} problems replaced in {p.name}; automatic flags left: {sum(bool(x['flags']) for x in eng)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("todo", todo), ("assemble", assemble), ("export", export), ("check", check), ("failures", failures), ("apply", apply)):
        p = sub.add_parser(name); p.add_argument("set"); p.set_defaults(fn=fn)
        if name in ("export", "todo"):
            p.add_argument("--batch-size", type=int, default=25 if name == "export" else 5)
        if name == "check":
            p.add_argument("--stage", required=True)
    a = ap.parse_args(); a.fn(a)
