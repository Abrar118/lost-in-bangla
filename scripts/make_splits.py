"""04a steps 2 and 3: which upstream math items are also MGSM-Rev2 problems, and the pilot / main / reserve split.
Run once: python scripts/make_splits.py   -> data/final/splits.json (do not edit by hand; the seed is fixed).
Match rule: normalised question text (lower case, letters and digits only) with difflib ratio >= 0.9, and the same final answer.
"""
import csv, difflib, json, pathlib, random, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SEED, N_PILOT, N_MAIN = 42, 50, 100


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def num(s):
    return float(s.replace(",", "").strip())


mg = list(csv.reader(open(ROOT / "data/raw/mgsm_rev2/mgsm_en.tsv", encoding="utf-8"), delimiter="\t"))
up = [x for x in json.load(open(ROOT / "upstream/data/sharded_instructions_600.json", encoding="utf-8")) if x["task"] == "math"]
overlap = {}   # mgsm id (1-based) -> upstream item
for u in up:
    best = max(range(len(mg)), key=lambda i: difflib.SequenceMatcher(None, norm(u["question"]), norm(mg[i][0])).ratio())
    r = difflib.SequenceMatcher(None, norm(u["question"]), norm(mg[best][0])).ratio()
    if r >= 0.9 and num(u["answer"].split("####")[-1]) == num(mg[best][1]):
        overlap[best + 1] = {"upstream_task_id": u["task_id"], "text_ratio": round(r, 3)}
ids = list(range(1, len(mg) + 1))
rest = [i for i in ids if i not in overlap]
random.Random(SEED).shuffle(rest)
pilot = sorted(rest[:N_PILOT])
main = sorted(list(overlap) + rest[N_PILOT:N_PILOT + N_MAIN - len(overlap)])
reserve = sorted(rest[N_PILOT + N_MAIN - len(overlap):])
assert len(pilot) == N_PILOT and len(main) == N_MAIN and len(reserve) == len(ids) - N_PILOT - N_MAIN
assert not (set(pilot) & set(main)) and not (set(pilot) & set(reserve)) and not (set(main) & set(reserve))
out = {"seed": SEED, "source": "data/raw/mgsm_rev2/mgsm_en.tsv (ids are 1-based line numbers; problem id is mgsm-rev2/<n>)",
       "overlap": {str(k): v for k, v in sorted(overlap.items())}, "pilot": pilot, "main": main, "reserve": reserve}
(ROOT / "data/final").mkdir(parents=True, exist_ok=True)
(ROOT / "data/final/splits.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(f"overlap {len(overlap)} (identical text {sum(v['text_ratio'] >= 0.999 for v in overlap.values())}, reworded in Rev2 {sum(v['text_ratio'] < 0.999 for v in overlap.values())}); pilot {len(pilot)}, main {len(main)}, reserve {len(reserve)}")
