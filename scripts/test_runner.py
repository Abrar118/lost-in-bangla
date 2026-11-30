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
             ("user_agent", "system_turn_categorization", "system_answer_extraction_gen")}


def fake_post(url, body, timeout):
    msgs = body["messages"]
    if url == rc.CFG["endpoints"]["tested"]:
        users = [m for m in msgs if m["role"] == "user"]
        done = len(users) >= 3 or len(users[0]["content"]) > 150     # FULL/CONCAT prompts are long; a shard is short
        text = f"So the total is {ANSWER['text']}. {TOKEN}" if done else "Could you tell me more?"
        return {"model": "fake-tested", "choices": [{"message": {"content": text}, "finish_reason": "stop"}], "usage": {"completion_tokens": 7}}
    prompt = msgs[-1]["content"]
    if prompt.startswith(TEMPLATES["user_agent"][:60]):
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
print("test_runner.py: all checks passed")
