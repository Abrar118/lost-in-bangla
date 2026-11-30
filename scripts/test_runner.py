"""Self-test for src/run_conversations.py without any server: fake replies replace the two llama-server endpoints.
Checks SHARDED, SNOWBALL, FULL and CONCAT: the log fields, turn_checks, shard order, and both checkers.

    python scripts/test_runner.py
"""
import json
import re
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import run_conversations as rc  # noqa: E402  (changes into upstream/)
import model_local  # noqa: E402

TOKEN = "FINAL_ANSWER_42"
ANSWER = {"text": "3360"}   # what the fake answer extractor returns
TEMPLATES = {name: open(f"prompts/{name}.txt", encoding="utf-8").read() for name in
             ("user_agent", "user_agent_pick", "system_turn_categorization", "system_answer_extraction_gen")}
TEMPLATES["pick"] = TEMPLATES.pop("user_agent_pick")
PICK = {"which": 0}   # which of the not-yet-given shards the fake simulator picks (-1 = the last one)


def fake_post(url, body, timeout):
    msgs = body["messages"]
    if url == rc.CFG["endpoints"]["tested"]:
        users = [m for m in msgs if m["role"] == "user"]
        done = len(users) >= 3 or len(users[0]["content"]) > 150     # FULL/CONCAT prompts are long; a shard is short
        text = f"So the total is {ANSWER['text']}. {TOKEN}" if done else "Could you tell me more?"
        return {"model": "fake-tested", "choices": [{"message": {"content": text}, "finish_reason": "stop"}], "usage": {"completion_tokens": 7}}
    prompt = msgs[-1]["content"]
    if prompt.startswith(TEMPLATES["pick"][:60]):   # Phase 4 word-for-word mode: the simulator only picks a shard id
        left = json.loads(prompt.split("have not been given yet:\n")[1].split("\n")[0])
        out = {"shard_id": left[PICK["which"]]["shard_id"]}
    elif prompt.startswith(TEMPLATES["user_agent"][:60]):
        post = TEMPLATES["user_agent"].split("[[SHARDS_NOT_REVEALED]]")[1]
        not_revealed = json.loads((prompt[:-len(post)] if post else prompt).rsplit("\n", 1)[-1])
        out = {"response": not_revealed[0]["shard"], "shard_id": not_revealed[0]["shard_id"]}
    elif prompt.startswith(TEMPLATES["system_turn_categorization"][:60]):
        out = {"response_type": "answer_attempt" if TOKEN in prompt.split("[[")[0] + prompt[-400:] else "clarification"}
    else:
        out = {"answer": ANSWER["text"]}
    return {"model": "fake-sim", "choices": [{"message": {"content": json.dumps(out)}, "finish_reason": "stop"}], "usage": {"completion_tokens": 5}}


model_local._post = fake_post
sample = next(s for s in json.load(open(rc.CFG["paths"]["dataset"], encoding="utf-8")) if s["task"] == "math")
tmp = Path(tempfile.mkdtemp()) / "log.jsonl"


def run(setting, checker="ours"):
    args = SimpleNamespace(phase="test", model="llama3.1-8b", language="en", dataset=rc.CFG["paths"]["dataset"], checker=checker)
    rc.run_one({"sample": sample, "setting": setting, "run": 0, "args": args, "log_path": tmp})
    return [json.loads(l) for l in open(tmp, encoding="utf-8")][-1]


for setting in ("sharded", "snowball", "full", "concat"):
    r = run(setting)
    assert r["error"] is None, r["error"]
    assert r["setting"] == setting.upper() and r["correct_ours"] and r["correct_upstream"], setting
    tc = r["turn_checks"]
    assert [c["turn"] for c in tc] == [i for i, t in enumerate(r["turns"]) if t["role"] == "assistant"], setting
    assert tc[-1]["is_answer_attempt"] and tc[-1]["correct_ours"] and tc[-1]["extracted_answer"] == "3360", setting
    if setting in ("sharded", "snowball"):
        assert len(tc) == 3 and [c["shards_revealed"] for c in tc] == [1, 2, 3], tc
        assert [c["strategy"] for c in tc] == ["clarification", "clarification", "answer_attempt"], tc
        assert r["shard_order"] == [1, 2, 3], r["shard_order"]   # the fake user reveals the next unrevealed shard each time
    else:
        assert len(tc) == 1 and r["shard_order"] == ([] if setting == "full" else [1, 2, 3, 4]), r["shard_order"]
    if setting == "snowball":
        assert "Just to reiterate" in r["turns"][3]["text"] and sample["shards"][0]["shard"] in r["turns"][3]["text"]

# Our checker accepts "3,360.00"; upstream's compares strings and does not. The checker named in --checker ends the conversation.
ANSWER["text"] = "3,360.00"
r = run("sharded", "ours")
assert r["correct_ours"] and not r["correct_upstream"] and r["turn_checks"][-1]["correct_upstream"] is False
r = run("sharded", "upstream")
assert not r["correct_upstream"] and r["correct_ours"] and len(r["turn_checks"]) == 4, len(r["turn_checks"])  # kept going until the shards ran out
print("Phase 3 checks passed")

# ---------------- Phase 4: Bangla set, word for word shards, flags and redo -----------------
import conv_log  # noqa: E402
import user_agent  # noqa: E402

fake_root = Path(tempfile.mkdtemp())
(fake_root / "data" / "final").mkdir(parents=True)
BN_SYSTEM, BN_QA = "সিস্টেম বার্তা", "প্রশ্ন: [[QUESTION]]" + chr(10) + "উত্তর:"
long_q = " ".join(["এটি একটি লম্বা প্রশ্ন"] * 12)
shards_en = [{"shard_id": i + 1, "shard": f"English shard {i + 1}"} for i in range(4)]
shards_bn = [{"shard_id": i + 1, "shard": f"বাংলা অংশ {i + 1} !"} for i in range(4)]
json.dump({"set": "pilot", "instructions": {"en": {"system_prompt": "SYS", "qa_template": "Q: [[QUESTION]]" + chr(10) + "A:"},
                                             "bn": {"system_prompt": BN_SYSTEM, "qa_template": BN_QA}},
           "problems": [{"task_id": "mgsm-rev2/1", "task": "math", "answer": "#### 3360",
                         "en": {"question": "English question", "shards": shards_en}, "bn": {"question": long_q, "shards": shards_bn}}]},
          open(fake_root / "data" / "final" / "pilot.json", "w", encoding="utf-8"), ensure_ascii=False)
BN_SNOW = "আবার বলি," + chr(10) + "{HINTS_SO_FAR}" + chr(10) + chr(10) + "এছাড়াও," + chr(10) + chr(10) + "{LAST_HINT}" + chr(10)
json.dump({"en": "x", "bn": BN_SNOW}, open(fake_root / "data" / "final" / "snowball_message.json", "w", encoding="utf-8"), ensure_ascii=False)
real_root, rc.ROOT = rc.ROOT, fake_root
ANSWER["text"] = "3360"


def run4(setting, name, language="bn"):
    samples, path = rc.load_set("pilot", language)
    if setting == "snowball":
        samples = [dict(s, snowball_message=rc.snowball_template(language)) for s in samples]
    log = fake_root / f"{name}.jsonl"
    args = SimpleNamespace(phase="test4", model="llama3.1-8b", language=language, dataset="data/final/pilot.json", checker="ours")
    rc.run_one({"sample": samples[0], "setting": setting, "run": 0, "args": args, "log_path": log})
    return [json.loads(l) for l in open(log, encoding="utf-8")], log


def users(r):
    return [t["text"] for t in r["turns"] if t["role"] == "user"]


# SHARDED in Bangla: system message and shards are the Bangla ones, pasted word for word; the simulator picks the LAST unrevealed shard
PICK["which"] = -1
recs, _ = run4("sharded", "bn_sharded")
r = recs[0]
assert len(recs) == 1 and r["error"] is None and r["flags"] == [] and r["counts_in_results"] and r["attempt"] == 1, r["flags"]
assert r["turns"][0]["text"] == BN_SYSTEM
assert users(r) == [shards_bn[0]["shard"], shards_bn[3]["shard"], shards_bn[2]["shard"]], users(r)
assert r["shard_order"] == [1, 4, 3] and r["language"] == "bn" and r["checker"] == "ours" and r["correct_ours"]
# English set run uses the English strings
PICK["which"] = 0
recs, _ = run4("sharded", "en_sharded", "en")
assert recs[0]["turns"][0]["text"] == "SYS" and users(recs[0])[0] == "English shard 1" and recs[0]["flags"] == []
# FULL and CONCAT use the translated labels
recs, _ = run4("full", "bn_full")
assert users(recs[0]) == ["প্রশ্ন: " + long_q + chr(10) + "উত্তর:"] and recs[0]["flags"] == []
recs, _ = run4("concat", "bn_concat")
assert users(recs[0])[0].startswith("প্রশ্ন: - বাংলা অংশ 1 !") and users(recs[0])[0].endswith("উত্তর:") and recs[0]["flags"] == []
# SNOWBALL in Bangla: the translated template around the shards
recs, _ = run4("snowball", "bn_snow")
u = users(recs[0])
assert u[0] == shards_bn[0]["shard"] and u[1] == BN_SNOW.format(HINTS_SO_FAR="- " + shards_bn[0]["shard"], LAST_HINT=shards_bn[1]["shard"]), u
assert recs[0]["flags"] == [] and u[2].count("- বাংলা অংশ") == 2

# Flag, redo once: the first attempt gives two shards in one turn
real_pick = user_agent.UserAgent.pick_verbatim


def greedy_once(self, conversation, sample, temperature):
    text, sid, cost = real_pick(self, conversation, sample, temperature)
    if "attempt2" in model_local._local.seed_key:
        return text, sid, cost
    return text + " " + sample["shards"][-1]["shard"], sid, cost


user_agent.UserAgent.pick_verbatim = greedy_once
recs, log = run4("sharded", "bn_redo")
assert [(r["attempt"], bool(r["flags"]), r["counts_in_results"]) for r in recs] == [(1, True, False), (2, False, True)], recs
assert "not word for word" in recs[0]["flags"][0] and recs[0]["conversation_id"] != recs[1]["conversation_id"]
assert recs[0]["seed"] != recs[1]["seed"]                                    # the redo uses new seeds
assert ("mgsm-rev2/1", "SHARDED", "bn", 0, "llama3.1-8b") in conv_log.done_keys(log)
# Broken twice: both attempts logged, nothing more is run, and it does not count
user_agent.UserAgent.pick_verbatim = lambda self, c, s, t: (real_pick(self, c, s, t)[0] + " extra", real_pick(self, c, s, t)[1], 0.0)
recs, log = run4("sharded", "bn_twice")
assert [(r["attempt"], r["counts_in_results"]) for r in recs] == [(1, False), (2, False)] and recs[1]["flags"]
assert ("mgsm-rev2/1", "SHARDED", "bn", 0, "llama3.1-8b") in conv_log.done_keys(log)
# A first attempt that was flagged and never redone (crash in between) is not "done"
with open(fake_root / "half.jsonl", "w", encoding="utf-8") as f:
    f.write(json.dumps(recs[0], ensure_ascii=False) + chr(10))
assert not conv_log.done_keys(fake_root / "half.jsonl")
user_agent.UserAgent.pick_verbatim = real_pick
rc.ROOT = real_root
print("Phase 4 checks passed")
print("test_runner.py: all checks passed")
