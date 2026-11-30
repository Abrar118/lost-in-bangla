"""Build the Phase 4 dataset file for one set (pilot, main or reserve): English and Bangla side by side.

    python scripts/build_dataset.py pilot            # reads the reviewed sheet result and writes data/final/pilot.json
    python scripts/build_dataset.py pilot --bangla X.json --out Y.json     # for tests

Sources: data/translation/english_<set>.json (English shards, gold answer), data/raw/mgsm_rev2/mgsm_{en,bn}.tsv (the FULL
question text in each language), data/translation/<set>/final_bangla.json (reviewed Bangla shards and instruction strings; made
by "python scripts/translation.py merge <set>"). The output has no timestamps, so building twice gives the same SHA256.
Never edit the output after runs that use it have started (04a, step 7).
"""
import argparse
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from translation import numbers  # noqa: E402  (same number check the translation pipeline uses)

ENGLISH_PROMPTS = {"system_prompt": "upstream/prompts/math/math_system_prompt.txt", "qa_template": "upstream/prompts/math/math_full_prompt.txt"}


def tsv_rows(lang):
    lines = (ROOT / f"data/raw/mgsm_rev2/mgsm_{lang}.tsv").read_text(encoding="utf-8").splitlines()
    return [ln.rsplit("\t", 1) for ln in lines if ln.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set", choices=["pilot", "main", "reserve"])
    ap.add_argument("--bangla", help="final_bangla.json (default: data/translation/<set>/final_bangla.json)")
    ap.add_argument("--out", help="output file (default: data/final/<set>.json)")
    a = ap.parse_args()
    bangla_path = pathlib.Path(a.bangla or ROOT / f"data/translation/{a.set}/final_bangla.json")
    out_path = pathlib.Path(a.out or ROOT / f"data/final/{a.set}.json")
    if not bangla_path.exists():
        sys.exit(f"{bangla_path} not found. Review the sheet, then run: python scripts/translation.py merge {a.set}")

    english = json.loads((ROOT / f"data/translation/english_{a.set}.json").read_text(encoding="utf-8"))
    bn_final = json.loads(bangla_path.read_text(encoding="utf-8"))
    en_rows, bn_rows = tsv_rows("en"), tsv_rows("bn")
    splits = json.loads((ROOT / "data/final/splits.json").read_text(encoding="utf-8"))
    ids = [f"mgsm-rev2/{n}" if isinstance(n, int) else n for n in splits[a.set]]
    if sorted(p["task_id"] for p in english) != sorted(ids):
        sys.exit(f"english_{a.set}.json and splits.json list different problems")

    problems, warnings = [], []
    for p in english:
        n = int(p["task_id"].split("/")[1])
        en_q, en_a = en_rows[n - 1]
        bn_q, bn_a = bn_rows[n - 1]
        gold = p["answer"].split("####")[-1].strip()
        if en_a.strip() != gold or bn_a.strip() != gold:
            sys.exit(f"{p['task_id']}: gold answer differs (shards file {gold}, en tsv {en_a}, bn tsv {bn_a})")
        if en_q.strip() != p["question"].strip():
            warnings.append(f"{p['task_id']}: English question in the shards file differs from MGSM-Rev2 English (the TSV text is used for FULL)")
        bn_shards = []
        for sh in p["shards"]:
            key = f"{p['task_id']}#{sh['shard_id']}"
            if key not in bn_final:
                sys.exit(f"{key} missing in {bangla_path}")
            bn_shards.append({"shard_id": sh["shard_id"], "shard": bn_final[key]})
        problems.append({"task_id": p["task_id"], "task": "math", "answer": p["answer"],
                         "en": {"question": en_q.strip(), "shards": p["shards"]},
                         "bn": {"question": bn_q.strip(), "shards": bn_shards}})

    instructions = {"en": {}, "bn": {}}
    for key, rel in ENGLISH_PROMPTS.items():
        raw = (ROOT / rel).read_text(encoding="utf-8")
        tail = raw[len(raw.rstrip()):]                       # keep the same trailing whitespace in Bangla
        bn = bn_final[f"instruction#{'system' if key == 'system_prompt' else 'qa_template'}"]
        instructions["en"][key] = raw
        instructions["bn"][key] = bn.strip() + tail
    if instructions["bn"]["qa_template"].count("[[QUESTION]]") != 1:
        sys.exit("the Bangla qa_template must contain [[QUESTION]] exactly once")

    for p in problems:  # the numbers in the Bangla shards must match the English ones (the pipeline checked this once already)
        for en_sh, bn_sh in zip(p["en"]["shards"], p["bn"]["shards"]):
            if numbers(en_sh["shard"]) != numbers(bn_sh["shard"]):
                warnings.append(f"{p['task_id']}#{en_sh['shard_id']}: numbers differ between English and Bangla shard")

    data = {"set": a.set, "language_keys": ["en", "bn"], "instructions": instructions, "problems": problems}
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    print(f"{len(problems)} problems -> {out_path}")
    print("SHA256", hashlib.sha256(text.encode("utf-8")).hexdigest())
    for w in warnings:
        print("warning", w)


if __name__ == "__main__":
    main()
