"""Checks for the database and code tasks, without any model server.

    python scripts/test_tasks.py

Database: every reference query is right, a wrong one is wrong, a Bangla value is accepted, the data cannot be changed, a runaway
query is stopped. Code: known solutions pass, stubs fail, odd replies do not crash. Both: the English prompts are exactly upstream's,
and whole FULL / CONCAT / SHARDED conversations run through the runner with fake servers in every language present.
"""
import copy
import hashlib
import json
import os
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import run_conversations as rc  # noqa: E402  (changes into upstream/)
import model_local  # noqa: E402
import tasks.database.eval_spider_exec as sp  # noqa: E402
from our_checker import check_ours  # noqa: E402
from tasks.code.task_code import TaskCode  # noqa: E402
from tasks.database.task_database import TaskDatabase  # noqa: E402

raw = json.load(open(rc.CFG["paths"]["dataset"], encoding="utf-8"))
up = {t: {x["task_id"]: x for x in raw if x["task"] == t} for t in ("database", "code")}
langs = {t: json.load(open(rc.ROOT / f"data/final/{t}.json", encoding="utf-8"))["language_keys"] for t in up}
db, code = TaskDatabase(), TaskCode()

# ---- the English prompts are upstream's own, for every problem
for name, task in (("database", db), ("code", code)):
    ours = rc.load_set(name, "en")[0]
    assert len(ours) == len(up[name]) == {"database": 107, "code": 100}[name]
    for s in ours:
        u = up[name][s["task_id"]]
        for f in (task.generate_system_prompt, task.populate_fully_specific_prompt, task.populate_concat_prompt):
            assert f(s) == f(u), (s["task_id"], f.__name__)
    for l in langs[name][1:]:      # translated prompts: nothing English left from the templates, no placeholder left
        for s in rc.load_set(name, l)[0]:
            for f in (task.generate_system_prompt, task.populate_fully_specific_prompt, task.populate_concat_prompt):
                t = f(s)
                for bad in ("[[SCHEMA]]", "[[USER_QUERY]]", "[[QUESTION]]", "[[INSTRUCTION]]", "[[FORMATTING", "[[DATABASE_SCHEMA]]", "Consider all",
                            "You must", "You are", "Complete the following", "### Answer"):
                    assert bad not in t, (s["task_id"], l, f.__name__, bad)
print("prompts: English equal to upstream for all 207 problems; languages", langs)

# ---- database scoring
folder = Path("data/spider/databases")
snap = lambda: {str(p): hashlib.md5(p.read_bytes()).hexdigest() for p in sorted(folder.glob("*/*.sqlite"))}
before, t0 = snap(), time.time()
score = lambda sql, s: db.evaluator_function(sql, s)["score"]
with ThreadPoolExecutor(4) as ex:      # threads, as in the runner
    items = list(up["database"].values())
    right = list(ex.map(lambda s: score(f"```sql\n{s['reference_sql']}\n```", s), items))
    wrong = list(ex.map(lambda s: score("SELECT 'no such answer'", s), items))
empty = [s["task_id"] for s in items if any(sp.asyncio.run(sp.exec_on_db(str(p), s["reference_sql"]))[1] == [] for p in (folder / s["db_id"]).glob("*.sqlite"))]
assert all(r == 1.0 for r in right), [s["task_id"] for s, r in zip(items, right) if r != 1.0]
assert not any(wrong), [s["task_id"] for s, r in zip(items, wrong) if r]
print(f"database: 107 of 107 reference queries right, 107 wrong ones wrong, {time.time() - t0:.0f} s; {len(before)} database files; "
      f"reference result empty in some file: {len(empty)}")
asia = up["database"]["sharded-spider-val-720-hard"]
assert score(asia["reference_sql"].replace("Asia", "এশিয়া"), asia) == 1.0      # reference values are tried in the model's query
for bad in ("DROP TABLE country", "DELETE FROM country", "", "not sql"):
    assert score(bad, asia) == 0.0
sp.TIMEOUT, t0 = 2, time.time()
assert score("SELECT count(*) FROM city a, city b, city c, city d", asia) == 0.0 and time.time() - t0 < 30
sp.TIMEOUT = 60
with tempfile.TemporaryDirectory() as tmp:      # a model's SQL must not create files anywhere
    one = str(next((folder / asia["db_id"]).glob("*.sqlite")))
    for bad in (f"ATTACH '{tmp}/a.db' AS e", f"VACUUM INTO '{tmp}/b.db'"):
        assert sp.asyncio.run(sp.exec_on_db(one, bad))[0] == "exception" and not os.listdir(tmp), bad
assert snap() == before, "a query changed the test databases"

# ---- code scoring
SENIORS, NAMES = up["code"]["sharded-livecodebench/2727"], up["code"]["sharded-HumanEval/105"]
good = "class Solution:\n    def countSeniors(self, details: List[str]) -> int:\n        return sum(int(d[11:13]) > 60 for d in details)"
plain = "def sum_old(details):\n    return sum(int(d[11:13]) > 60 for d in details)"
names = 'def f(arr):\n    w = ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"]\n    return [w[i - 1] for i in sorted((x for x in arr if 1 <= x <= 9), reverse=True)]'
both = lambda reply, s: (code.evaluator_function(code.extract_answer(reply), s)["score"] == 1, check_ours(code.extract_answer(reply), s))
assert both(f"Here:\n```python\n{good}\n```", SENIORS) == (True, True)
assert both(f"```python\n{plain}\n```", SENIORS) == (True, True)
assert both(f"```python\n{plain.replace('> 60', '>= 60')}\n```", SENIORS)[1] is False
assert both(f"```python\n{plain.replace('sum_old', 'sum')}\n```", SENIORS)[1] is False      # calls itself: really wrong
assert both(f"```python\n{names}\n```", NAMES)[1] is True                                  # upstream's renaming breaks a function called "f"
for odd in ("", "class Solution is what you need, no code", "```python\nx = 1\n```", "```python\ndef f(:\n```", "def"):
    assert both(odd, SENIORS) == (False, False), odd
t0 = time.time()
with ThreadPoolExecutor(4) as ex:
    stubs = list(ex.map(lambda s: check_ours("def stub(*a):\n    return 'no such answer'", s), up["code"].values()))
assert not any(stubs), stubs
print(f"code: known solutions right, 100 stubs wrong, {time.time() - t0:.0f} s")

# ---- whole conversations with fake servers
REPLY = {}
PICK = open("prompts/user_agent_pick.txt", encoding="utf-8").read()[:60]
CAT = "You must classify the response of the assistant"


def fake_post(url, body, timeout):
    msgs = body["messages"]
    if url == rc.CFG["endpoints"]["tested"]:
        users = [m for m in msgs if m["role"] == "user"]
        done = len(users) >= 3 or len(users[0]["content"]) > 300
        out, name = (REPLY["text"] if done else "আরেকটু বলুন?"), "fake-tested"
    else:
        p, name = msgs[-1]["content"], "fake-sim"
        if p.startswith(PICK):
            out = json.dumps({"shard_id": json.loads(p.split("have not been given yet:\n")[1].split("\n")[0])[0]["shard_id"]})
        elif CAT in p:
            out = json.dumps({"response_type": "answer_attempt" if REPLY["answer"] in p else "clarification"})
        else:
            out = json.dumps({"answer": REPLY["answer"]})
    return {"model": name, "choices": [{"message": {"content": out}, "finish_reason": "stop"}], "usage": {"completion_tokens": 1}}


model_local._post, log = fake_post, Path(tempfile.mkdtemp()) / "log.jsonl"
for name, pid, text, answer in (("database", asia["task_id"], f"উত্তর:\n```sql\n{asia['reference_sql']}\n```", asia["reference_sql"]),
                                ("code", SENIORS["task_id"], f"এই নিন:\n```python\n{good}\n```", good)):
    REPLY.update(text=text, answer=answer)
    for l in langs[name]:
        s = next(x for x in rc.load_set(name, l)[0] if x["task_id"] == pid)
        for setting in ("full", "concat", "sharded"):
            args = SimpleNamespace(phase="test", model="llama3.1-8b", language=l, dataset=f"data/final/{name}.json", checker="ours")
            rc.run_one({"sample": copy.deepcopy(s), "setting": setting, "run": 0, "args": args, "log_path": log})
            r = [json.loads(x) for x in open(log, encoding="utf-8")][-1]
            assert r["error"] is None and not r["flags"], (name, l, setting, r["error"], r["flags"])
            assert r["correct_ours"] and r["correct_upstream"] and r["task"] == name, (name, l, setting, r["extracted_answer"])
            if setting == "sharded":
                assert r["shard_order"] == [1, 2, 3] and [t["text"] for t in r["turns"] if t["role"] == "user"] == [x["shard"] for x in s["shards"][:3]]
print("conversations: FULL, CONCAT, SHARDED run, logged and scored for both tasks")
print("test_tasks.py: all checks passed")
