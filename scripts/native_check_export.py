"""Build native_check/: every text a native speaker should check, as plain CSVs (UTF-8 with BOM, opens in Excel). Nothing else goes in that folder.

    python scripts/native_check_export.py      # (re)writes native_check/*.csv; run again after math Banglish is final
    python scripts/native_check_export.py database code      # only the sheets of these tasks (07 to 10); every other file stays as it is

Each sheet has the texts side by side, then three empty columns for the checker: ok (yes/no), corrected, comment.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "native_check"
F = ROOT / "data/final"
CHECK = ["ok (yes/no)", "corrected", "comment"]


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sheet(name, header, rows):
    with open(OUT / name, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header + CHECK)
        for r in rows:
            w.writerow(list(r) + [""] * len(CHECK))
    print(f"{name}: {len(rows)} rows")
    return len(rows)


def parts(p, lang):
    yield "question", p[lang]["question"]
    for s in p[lang]["shards"]:
        yield f"piece {s['shard_id']}", s["shard"]


def new_task(task):
    """One Bangla and one Banglish sheet for the database or code task: instructions first, then questions and pieces.
    Never overwrites a sheet: a checker may already have written in it."""
    d, first = load(F / f"{task}.json"), {"database": 7, "code": 9}[task]
    for i, (lang, cols) in enumerate((("bangla", ("en", "bn")), ("banglish", ("en", "bn", "bl")))):
        name = f"{first + i:02d}_{task}_{lang}.csv"
        if (OUT / name).exists():
            sys.exit(f"native_check/{name} exists; move it away first if you want a fresh one")
        rows = [["instruction", k.replace("_", " ")] + [d["instructions"][l][k] for l in cols] for k in d["instructions"]["en"]]
        for p in d["problems"]:
            rows += [[p["task_id"], x[0][0]] + [y[1] for y in x] for x in zip(*(parts(p, l) for l in cols))]
        sheet(name, ["problem", "part", "english", "bangla", "banglish"][:2 + len(cols)], rows)


def main():
    OUT.mkdir(exist_ok=True)
    if sys.argv[1:]:
        for task in sys.argv[1:]:
            new_task(task)
        return
    for old in OUT.iterdir():
        old.unlink()
    main_, act = load(F / "main.json"), load(F / "actions.json")
    snow, recap = load(F / "snowball_message.json"), load(F / "recap_message.json")
    fixed = {x["task_id"] for x in load(ROOT / "data/translation/main/question_fixes.json")["fixes"]}
    has_bl = "bl" in main_["instructions"]
    n = {}

    how = [
        ["What this is: every Bangla and Banglish text the tested AI models read in our study. Please check each row."],
        ["Each sheet shows the English (the meaning to keep) and our Bangla and/or Banglish (Bangla typed in English letters)."],
        ["Fill the last three columns: 'ok (yes/no)', 'corrected' (only when not ok: write the full corrected text), 'comment' (optional)."],
        ["Mark 'no' only when the meaning differs from the English, the Bangla is wrong or unnatural enough to confuse a reader, or a number is wrong."],
        ["Do not change: numbers, names written in English letters, anything in [[double brackets]], or the line breaks."],
        ["Small style choices (spelling variants of a Banglish word, tumi vs apni when used consistently) are fine: mark them ok."],
        ["Pieces ('piece 1', 'piece 2', ...) are parts of one problem that the AI receives one per message; read them together with that problem's question."],
        ["Sheets: 01 fixed messages; 02 math Bangla pieces; 03 math Banglish; 04 function-call Bangla; 05 function-call Banglish; 06 accepted Bangla/Banglish answer words."],
        ["02: the math questions are the published MGSM Bangla translation, so only the 5 questions we corrected are included, plus all pieces."],
        ["06: words an AI may write in Bangla or Banglish instead of the English value; each must mean the English value. Mark 'no' if a word could mean something else."],
    ]
    with open(OUT / "00_how_to_check.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([["how to check"]] + how)

    langs = ["en", "bn"] + (["bl"] if has_bl else [])
    rows = []
    for k in ("system_prompt", "qa_template"):
        rows.append([f"math {k.replace('_', ' ')}"] + [main_["instructions"][l][k] for l in langs] + ([""] if not has_bl else []))
    rows.append(["function-call system prompt"] + [act["instructions"][l]["system_prompt"] for l in ("en", "bn", "bl")])
    rows.append(["math 'repeat earlier pieces' message (SNOWBALL)", snow["en"], snow["bn"], "(not used)"])
    rows.append(["recap message (RECAP, math and function calls)", recap["en"], recap["bn"], recap["bl"]])
    n["01"] = sheet("01_fixed_messages.csv", ["message", "english", "bangla", "banglish"], rows)

    rows = []
    for p in main_["problems"]:
        for (part, en), (_, bn) in zip(parts(p, "en"), parts(p, "bn")):
            if part != "question" or p["task_id"] in fixed:
                rows.append([p["task_id"], part, en, bn])
    n["02"] = sheet("02_math_bangla.csv", ["problem", "part", "english", "bangla"], rows)

    if has_bl:
        rows = [[p["task_id"], part, en, bn, bl] for p in main_["problems"]
                for (part, en), (_, bn), (_, bl) in zip(parts(p, "en"), parts(p, "bn"), parts(p, "bl"))]
        n["03"] = sheet("03_math_banglish.csv", ["problem", "part", "english", "bangla", "banglish"], rows)
    else:
        print("03_math_banglish.csv: skipped (math Banglish not built yet)")

    rows = [[p["task_id"], part, en, bn] for p in act["problems"] for (part, en), (_, bn) in zip(parts(p, "en"), parts(p, "bn"))]
    n["04"] = sheet("04_function_calls_bangla.csv", ["problem", "part", "english", "bangla"], rows)
    rows = [[p["task_id"], part, en, bn, bl] for p in act["problems"]
            for (part, en), (_, bn), (_, bl) in zip(parts(p, "en"), parts(p, "bn"), parts(p, "bl"))]
    n["05"] = sheet("05_function_calls_banglish.csv", ["problem", "part", "english", "bangla", "banglish"], rows)

    nat = ROOT / "data/translation/actions/natural"
    rows, seen = [], set()
    for fname, lang in (("gold_bn.json", "bangla"), ("gold_bn_all.json", "bangla"), ("gold_bl.json", "banglish")):
        for pid, vals in load(nat / fname).items():
            for en, forms in vals.items():
                for form in forms:
                    if (pid, en, lang, form) not in seen:
                        seen.add((pid, en, lang, form))
                        rows.append([pid, en, lang, form])
    n["06"] = sheet("06_accepted_answer_words.csv", ["problem", "english value", "language", "accepted word"], rows)
    print("total rows to check:", sum(n.values()))


if __name__ == "__main__":
    main()
