"""Fill findings/ (the one folder for readers and reviewers) and rebuild results/summary.md.

    python scripts/build_findings.py
findings/README.md is written by hand. Everything else in findings/ is a copy or is made here: edit the source, not the copy.
Checks that the shares in scores.csv equal the main tables; stops if they don't.
"""
import contextlib
import csv
import io
import json
import re
import runpy
import shutil
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES, OUT = ROOT / "results", ROOT / "findings"
REPORTS = [("1_main_results_math.md", "main_report.md"), ("2_main_results_actions.md", "actions_report.md"),
           ("3_failure_analysis_math.md", "failure_report.md"), ("4_failure_analysis_actions.md", "failure_report_actions.md"),
           ("5_more_analyses_math.md", "analysis_report.md"), ("6_more_analyses_actions.md", "analysis_report_actions.md"),
           ("7_simulator_check.md", "sim_check/judgement.md"), ("8_simulator_check_second_review.md", "sim_check/second_review.md")]
FIELDS = ["domain", "model", "language", "setting", "problem_id", "run", "right", "finished", "answer_pulled_out", "correct_answer", "conversation_id", "log_file"]


def rows(domain):
    """One row per counted conversation, scored by scripts/main_report.py itself."""
    phase = {"math": "main", "actions": "actions"}[domain]
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        sys.argv = ["main_report.py", "--phase", phase, "--draws", "50", "--out", f"{tmp}/x.md", "--recap-phase", "none"]
        G = runpy.run_path(str(ROOT / "scripts" / "main_report.py"))
    for ph in ((phase, "recap", "snowball") if domain == "math" else (phase, "actions_recap")):
        for m in G["models"]:
            log = RES / "logs" / f"{ph}_{m}.jsonl"
            recs = [json.loads(l) for l in open(log, encoding="utf-8") if l.strip()]
            for r in G["final_records"](recs)[0]:
                bad = bool(r.get("error") or r.get("source_error"))
                gold = G["GOLD"][r["problem_id"]] if domain == "math" else json.dumps(G["SAMPLE"][r["problem_id"]]["reference_answer"], ensure_ascii=False)
                yield [domain, m, r["language"], r["setting"], r["problem_id"], r["run_id"], int(not bad and bool(G["correct"](r)[0])), int(not bad),
                       r.get("extracted_answer") or "", gold, r["conversation_id"], log.name]


def table(path):
    """{(model, language, setting): P} from section 1 of a main report."""
    return {(m, l, s): float(p) for m, l, s, p in re.findall(r"^\| (\S+) \| (en|bn|bl) \| (FULL|CONCAT|SHARDED) \| \d+ \| \d+ \| ([\d.]+) \|", path.read_text(encoding="utf-8"), re.M)}


data = [r for d in ("math", "actions") for r in rows(d)]
for domain, report in (("math", "main_report.md"), ("actions", "actions_report.md")):
    got = defaultdict(list)
    for r in data:
        if r[0] == domain and r[3] in ("FULL", "CONCAT", "SHARDED"):
            got[tuple(r[1:4])].append(r[6])
    want = table(RES / report)
    assert len(want) == 36 and got.keys() == want.keys(), (domain, len(want), len(got))
    for k, p in want.items():
        assert abs(100 * sum(got[k]) / len(got[k]) - p) < 0.06, (domain, k, p)
with open(OUT / "scores.csv", "w", newline="", encoding="utf-8-sig") as f:      # -sig: Excel then shows Bangla correctly
    csv.writer(f).writerows([FIELDS] + data)

for name, src in REPORTS:
    shutil.copyfile(RES / src, OUT / name)
for sub, files in (("plots", (RES / "plots").glob("*.png")), ("conversations", (RES / "sim_check").glob("*_*.md"))):
    (OUT / sub).mkdir(exist_ok=True)
    for f in files:
        if f.name != "second_review.md":
            shutil.copyfile(f, OUT / sub / f.name)

parts = [(OUT / "README.md").read_text(encoding="utf-8").strip()]
for name, _ in REPORTS:      # full reports one heading level down
    parts.append(re.sub(r"^(#+ )", r"#\1", (OUT / name).read_text(encoding="utf-8").strip(), flags=re.M))
(RES / "summary.md").write_text("<!-- Made by scripts/build_findings.py: findings/README.md, then the full reports. Edit those, not this file. -->\n\n" + "\n\n---\n\n".join(parts) + "\n", encoding="utf-8")
print(f"{len(data)} conversations in scores.csv, shares equal the main tables; findings/ and results/summary.md written")
