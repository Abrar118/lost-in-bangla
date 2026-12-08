"""Self-test of the Actions answer check on all 105 gold answers (no model, no server):
    python scripts/test_actions_checker.py
Correct calls written in the ways models write them must pass both in English and Bangla wrapping; wrong calls must fail.
"""
import copy, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT / "upstream")
sys.path[:0] = [str(ROOT / "upstream"), str(ROOT / "src")]
from tasks.actions.task_actions import TaskActions  # noqa: E402
from our_checker import check_ours  # noqa: E402

BN = str.maketrans("0123456789", "".join(chr(0x9E6 + i) for i in range(10)))
up = TaskActions()
samples = [s for s in json.load(open("data/sharded_instructions_600.json")) if s["task"] == "actions"]


def first(v):
    return {k: first(x[0]) for k, x in v.items()} if isinstance(v, dict) else v


def call_list(s, gold=None):
    gold = gold or s["reference_answer"]
    return [f"{n}(" + ", ".join(f"{k}={first(v[0])!r}" for k, v in a.items() if v and v[0] != "") + ")" for c in gold for n, a in c.items()]


def calls(s, gold=None):
    return "[" + ", ".join(call_list(s, gold)) + "]"


def wrong(s):
    """The gold with the first value changed (a number +1, a string altered, a list shortened), or one call dropped."""
    g = copy.deepcopy(s["reference_answer"])
    (n, a), = g[0].items()
    for k, v in a.items():
        x = v[0]
        if isinstance(x, bool) or x == "":
            continue
        if isinstance(x, (int, float)):
            a[k] = [x + 1]; return g
        if isinstance(x, str):
            a[k] = [x + "zz"]; return g
        if isinstance(x, list) and len(x) > 1:
            a[k] = [x[:-1]]; return g
    return g[1:]


right_forms = {
    "plain": lambda c: c,
    "fenced": lambda c: f"```python\n{c}\n```",
    "english text around": lambda c: f"Sure, here are the calls: {c} Let me know if you need more.",
    "bangla text around": lambda c: f"অবশ্যই, এখানে ফাংশন কলগুলো: {c} আর কিছু লাগলে জানাবেন।",
    "bangla fenced": lambda c: f"এই কলগুলো চালান:\n```\n{c}\n```",
    "multiline": lambda c: c.replace(", ", ",\n "),
    "bangla digits": lambda c: "উত্তর: " + c.translate(BN),
}
bad = {k: 0 for k in right_forms} | {"line by line": 0}
up_bad = {k: 0 for k in right_forms}
fp = upfp = 0
for s in samples:
    c = calls(s)
    for k, f in right_forms.items():
        bad[k] += not check_ours(f(c), s)
        up_bad[k] += up.evaluator_function(f(c), s).get("score") != 1
    w = calls(s, wrong(s))
    for f in right_forms.values():
        fp += check_ours(f(w), s)
        upfp += up.evaluator_function(f(w), s).get("score") == 1
    # an earlier wrong attempt followed by the right one: the last one counts
    bad["plain"] += not check_ours(f"First try: {w}\nCorrected: {c}", s)
    fp += check_ours(f"First try: {c}\nCorrected: {w}", s)
    fp += check_ours("আমার আরও তথ্য দরকার। কোন শহরের জন্য?", s)
    # one call per line without [..] (plain, numbered, bulleted), and line by line followed by the [..] list: all read as one list
    lines, wl = call_list(s), call_list(s, wrong(s))
    for form in ("\n".join(lines), "\n".join(f"{i}. {x}" for i, x in enumerate(lines, 1)), "\n".join("- " + x for x in lines),
                 "এই কলগুলো:\n" + "\n".join(lines), "\n".join(lines) + "\n\n" + c):
        bad["line by line"] += not check_ours(form, s)
    fp += check_ours("\n".join(wl), s)
    fp += check_ours("\n".join(lines) + "\nCorrected:\n" + "\n".join(wl), s)     # a word between the blocks: only the last block counts
jf = {"json fenced": lambda j: "```json\n" + j + "\n```", "json plain": lambda j: j, "json name/parameters": lambda j: json.dumps(
    [{"name": n, "parameters": a} for d in json.loads(j) for n, a in d.items()])}
jbad = {k: 0 for k in jf}
for s in samples:
    for gold, want in ((s["reference_answer"], True), (wrong(s), False)):
        j = json.dumps([{n: {k: first(v[0]) for k, v in a.items() if v and v[0] != ""}} for c in gold for n, a in c.items()])
        for k, f in jf.items():
            jbad[k] += check_ours(f(j), s) != want
n = len(samples)
print("correct answers marked wrong (ours / upstream), of", n)
for k in bad:
    print(f"  {k:22s} {bad[k]:3d} / {up_bad.get(k, '-')}")
print("wrong answers marked right (ours / upstream):", fp, "/", upfp)
print("JSON-style calls, right marked wrong or wrong marked right:", jbad)
assert all(v == 0 for v in bad.values()) and fp == 0 and not any(jbad.values()), "Actions checker self-test FAILED"
print("test_actions_checker.py: all checks passed")
