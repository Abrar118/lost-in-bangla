"""Small runnable check for scripts/translation.py: python scripts/test_translation.py
Builds a tiny fake set 'selftest' under data/translation/, runs the four commands, checks that errors are caught, then removes it."""
import json, pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = ROOT / "data/translation"
T = ROOT / "scripts/translation.py"
EN = S / "english_selftest.json"
D = S / "selftest"


def run(*a):
    return subprocess.run([sys.executable, str(T), *a], capture_output=True, text=True)


def write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


try:
    write(EN, [{"task_id": "t/1", "question": "q", "answer": "x #### 1,200", "shards": [{"shard_id": 1, "shard": "she has 12 apples"}, {"shard_id": 2, "shard": "each costs $3.5"}]}])
    r = run("export", "selftest"); assert r.returncode == 0, r.stderr
    src = json.loads((D / "in/batch_001.json").read_text(encoding="utf-8"))
    ids = [i["id"] for i in src["items"]]
    assert ids == ["t/1#1", "t/1#2", "instruction#system", "instruction#qa_template"], ids
    good = {"আমার ১২টি আপেল আছে": 0}
    bangla = {"t/1#1": "তার কাছে ১২টি আপেল আছে", "t/1#2": "প্রতিটির দাম $3.5", "instruction#system": "আপনি একজন দক্ষ সমস্যা সমাধানকারী। ধাপে ধাপে সমাধান করুন।", "instruction#qa_template": "প্রশ্ন: [[QUESTION]]\nউত্তর:"}
    out = {"translator": {"model": "test", "date": "2026-11-29"}, "items": [{"id": i, "bangla": bangla[i]} for i in ids]}
    write(D / "out/batch_001.json", out)
    r = run("check", "selftest"); assert r.returncode == 0, r.stdout       # Bengali digits and Latin digits both count
    out["items"][0]["bangla"] = "তার কাছে ১৩টি আপেল আছে"; write(D / "out/batch_001.json", out)
    r = run("check", "selftest"); assert r.returncode == 1 and "numbers differ" in r.stdout, r.stdout
    out["items"][0]["bangla"] = bangla["t/1#1"]; out["items"][3]["bangla"] = "প্রশ্ন:\nউত্তর:"; write(D / "out/batch_001.json", out)
    r = run("check", "selftest"); assert r.returncode == 1 and "placeholder" in r.stdout, r.stdout
    out["items"][3]["bangla"] = "প্রশ্ন: [[QUESTION]]\\nউত্তর:"; write(D / "out/batch_001.json", out)   # literal backslash-n
    r = run("check", "selftest"); assert r.returncode == 1 and "line breaks" in r.stdout, r.stdout
    out["items"][3]["bangla"] = bangla["instruction#qa_template"]; write(D / "out/batch_001.json", out)
    rev = {"reviewer": {"model": "test", "date": "2026-11-29"}, "items": [{"id": i, "verdict": "ok"} for i in ids]}
    rev["items"][1] = {"id": "t/1#2", "verdict": "fix", "fixed_bangla": "প্রতিটির দাম $3.5 টাকা", "reason": "x"}
    write(D / "review_claude/batch_001.json", rev)
    r = run("check", "selftest", "--stage", "claude"); assert r.returncode == 0, r.stdout
    r = run("sheet", "selftest"); assert r.returncode == 0, r.stderr
    r = run("merge", "selftest"); assert r.returncode != 0                  # nothing reviewed by a human yet
    import csv
    rows = list(csv.DictReader(open(D / "review_sheet.csv", encoding="utf-8-sig")))
    assert rows[0]["answer"] == "1200" and rows[1]["claude_verdict"] == "fix" and len(rows) == 4
    for x in rows:
        x["ok"] = "yes"
    rows[1]["ok"], rows[1]["fixed_bangla"] = "no", "প্রতিটির দাম $3.5 টাকা"
    with open(D / "review_sheet.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    r = run("merge", "selftest"); assert r.returncode == 0, r.stdout + r.stderr
    final = json.loads((D / "final_bangla.json").read_text(encoding="utf-8"))
    assert final["t/1#2"].endswith("টাকা") and final["t/1#1"] == bangla["t/1#1"]
    print("translation.py: all checks passed")
finally:
    shutil.rmtree(D, ignore_errors=True)
    EN.unlink(missing_ok=True)
