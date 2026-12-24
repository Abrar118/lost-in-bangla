"""Run conversations with upstream's simulators and log each one in our JSONL format.

Example (smoke test):
    python src/run_conversations.py --phase smoke --model llama3.1-8b --problems 3 --settings full sharded --runs 1

Needs the tested-model server and the simulator server running (scripts/serve.py).
Upstream code expects to run from the upstream/ folder, so this script changes into it.
"""
import argparse
import hashlib
import json
import os
import random
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from config import load_config  # noqa: E402

CFG = load_config()
UPSTREAM = ROOT / CFG["paths"]["upstream_dir"]
os.chdir(UPSTREAM)
sys.path.insert(0, str(UPSTREAM))

import conv_log  # noqa: E402
import model_local  # noqa: E402
from simulator_full import ConversationSimulatorFull  # noqa: E402
from simulator_sharded import ConversationSimulatorSharded  # noqa: E402
from simulator_snowball import ConversationSimulatorSnowball, snowball_message  # noqa: E402
from our_checker import check_ours  # noqa: E402

SETTINGS = {"full": "FULL", "concat": "CONCAT", "sharded": "SHARDED", "snowball": "SNOWBALL", "recap": "RECAP"}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def shard_order(setting, sample, trace):
    if setting == "full":
        return []
    if setting == "concat":
        return [s["shard_id"] for s in sample["shards"]]
    return [m["content"]["shard_id"] for m in trace if m["role"] == "log" and m["content"]["type"] == "shard_revealed"]


def load_set(set_name, language):
    """Phase 4: samples from data/final/<set>.json (made by scripts/build_dataset.py) in one language, in upstream's sample format.
    The translated instruction strings ride along in each sample; the shards are pasted word for word."""
    path = ROOT / "data" / "final" / f"{set_name}.json"
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    ins = data["instructions"][language]
    if set_name == "actions":  # upstream BFCL fields stay as they are; only the user-facing text is per language
        keep = ("task", "task_id", "function", "reference_answer", "language", "test_category")
        samples = [{**{k: p[k] for k in keep}, "question": p[language]["question"], "shards": p[language]["shards"],
                    "system_prompt": ins["system_prompt"], "verbatim_shards": True} for p in data["problems"]]
        return samples, path
    if set_name in ("database", "code"):  # schemas, tests and reference answers come from upstream's file; ours holds only the texts
        with open(UPSTREAM / CFG["paths"]["dataset"], encoding="utf-8") as f:
            up = {s["task_id"]: s for s in json.load(f) if s["task"] == set_name}
        samples = []
        for p in data["problems"]:
            s = {**up[p["task_id"]], "question": p[language]["question"], "shards": p[language]["shards"], "verbatim_shards": True,
                 **{k: v for k, v in ins.items() if not k.startswith("full_prompt")}}
            s["full_prompt"] = ins["full_prompt"] if set_name == "database" else ins["full_prompt_humaneval" if s["source"] == "humaneval" else "full_prompt_lcb"]
            samples.append(s)
        return samples, path
    samples = [{"task": "math", "task_id": p["task_id"], "answer": p["answer"], "question": p[language]["question"],
                "shards": p[language]["shards"], "system_prompt": ins["system_prompt"], "qa_template": ins["qa_template"],
                "verbatim_shards": True} for p in data["problems"]]
    return samples, path


def snowball_template(language):
    with open(ROOT / "data" / "final" / "snowball_message.json", encoding="utf-8") as f:
        return json.load(f)[language]


def recap_template(language):
    with open(ROOT / "data" / "final" / "recap_message.json", encoding="utf-8") as f:
        return json.load(f)[language]


def recap_text(sample, task):
    """Upstream's recap-concat message: the template around the CONCAT prompt (simulator_recap.py)."""
    return sample["recap_message"].replace("[[SAMPLE_TEXT]]", task.populate_concat_prompt(sample))


def load_sources(phase, model, language):
    """RECAP: the counted SHARDED conversations of the source run, {(problem, run): record} (records.final_records rules)."""
    from records import final_records
    path = ROOT / CFG["paths"]["logs_dir"] / f"{phase}_{model}.jsonl"
    with open(path, encoding="utf-8") as f:
        recs = [json.loads(l) for l in f if l.strip()]
    kept = final_records([r for r in recs if r["setting"] == "SHARDED" and r["language"] == language])[0]
    return {(r["problem_id"], r["run_id"]): r for r in kept}


def run_recap(sample, src, args, side):
    """RECAP (upstream simulator_recap.py): the source SHARDED conversation, word for word, plus one user turn that restates all
    shards, one reply, then the simulator's answer check and extraction. Scored on that reply only. Returns (trace, sim)."""
    sim_key = CFG["simulator"]["key"]
    sim = ConversationSimulatorSharded(sample, assistant_model=args.model, system_model=sim_key, user_model=sim_key,
                                       dataset_fn=args.dataset, log_folder=None)
    sim.task = TaskWithChecker(sim.task, args.checker, side)
    trace = [{"role": t["role"], "content": t["text"]} for t in src["turns"]]
    trace.append({"role": "user", "content": recap_text(sample, sim.task)})
    reply = model_local.generate([{"role": m["role"], "content": m["content"]} for m in trace], model=args.model, return_metadata=True)
    trace.append({"role": "assistant", "content": reply["message"]})
    verdict, _ = sim.system_agent.verify_system_response(trace)
    trace.append({"role": "log", "content": {"type": "system-verification", "response": verdict}})
    if verdict["response_type"] == "answer_attempt":
        extracted = sim.system_agent.extract_answer(trace)
        score = sim.task.evaluator_function(extracted, sample).get("score")
        trace.append({"role": "log", "content": {"type": "answer-evaluation", "exact_answer": extracted, "is_correct": score == 1.0, "score": score}})
    return trace, sim


def check_flags(setting, sample, task, trace, src=None):
    """Word-for-word runs only: reasons why the conversation broke the rules (empty list = fine).
    The tested model must see exactly one shard per turn, pasted word for word, shard 1 first, no shard twice
    (SNOWBALL: the fixed template around the shards). Then nothing else, so nothing can leak."""
    users = [m["content"] for m in trace if m["role"] == "user"]
    if setting == "recap":      # the source conversation word for word, then exactly the recap message
        before = [{"role": t["role"], "content": t["text"]} for t in src["turns"]]
        said = [{"role": m["role"], "content": m["content"]} for m in trace if m["role"] in ("system", "user", "assistant")]
        flags = [] if said[:len(before)] == before else ["the earlier turns are not the source SHARDED conversation"]
        return flags + ([] if users and users[-1] == recap_text(sample, task) and len(said) == len(before) + 2 else ["the last user turn is not the recap message"])
    ids = [m["content"]["shard_id"] for m in trace if m["role"] == "log" and m["content"]["type"] == "shard_revealed"]
    text = {s["shard_id"]: s["shard"] for s in sample["shards"]}
    if setting == "full":
        return [] if users == [task.populate_fully_specific_prompt(sample)] else ["the FULL message is not the full question"]
    if setting == "concat":
        return [] if users == [task.populate_concat_prompt(sample)] else ["the CONCAT message is not the joined shards"]
    flags = []
    if len(set(ids)) != len(ids):
        flags.append("a shard was revealed twice")
    if ids and ids[0] != sample["shards"][0]["shard_id"]:
        flags.append("shard 1 was not first")
    if len(users) != len(ids) or any(i not in text for i in ids):
        return flags + [f"{len(users)} user turns but {len(ids)} shards revealed"]
    template = sample.get("snowball_message") or snowball_message
    for n, sid in enumerate(ids):
        if setting == "snowball" and n > 0:
            want = template.format(HINTS_SO_FAR="\n".join(f"- {text[s]}" for s in ids[:n]), LAST_HINT=text[sid])
        else:
            want = text[sid]
        if users[n] != want:
            flags.append(f"user turn {n + 1} is not word for word shard {sid}")
    return flags


class TaskWithChecker:
    """Wraps the task so the simulator's answer check also records both checkers (upstream's and ours).
    --checker says which one decides: a correct answer ends the conversation."""

    def __init__(self, task, decider, side):
        self._task = task
        self._decider = decider
        self._side = side

    def __getattr__(self, name):
        return getattr(self._task, name)

    def evaluator_function(self, extracted_answer, sample):
        up = self._task.evaluator_function(extracted_answer, sample).get("score") == 1.0
        ours = up if sample["task"] == "database" else check_ours(extracted_answer, sample)   # database: upstream's rule (run the SQL) is ours too
        self._side.append({"upstream": up, "ours": ours})
        return {"score": 1.0 if (ours if self._decider == "ours" else up) else 0.0}


def build_turn_checks(trace, side):
    """One entry per assistant turn. 'turn' is the index in the logged turns list (same as show_conversation.py).
    side holds one {upstream, ours} per answer check, in order."""
    checks, index, revealed, answers, cur = [], 0, 0, 0, None
    for m in trace:
        if m["role"] in ("system", "user", "assistant"):
            if m["role"] == "assistant":
                cur = {"turn": index, "shards_revealed": revealed, "strategy": None, "is_answer_attempt": False,
                       "extracted_answer": None, "correct_upstream": None, "correct_ours": None}
                checks.append(cur)
            index += 1
        elif m["role"] == "log":
            c = m["content"]
            if c["type"] == "shard_revealed":
                revealed += 1
            elif c["type"] == "system-verification" and cur is not None:
                cur["strategy"] = c["response"].get("response_type")
                cur["is_answer_attempt"] = cur["strategy"] == "answer_attempt"
            elif c["type"] == "answer-evaluation" and cur is not None:
                s = side[answers] if answers < len(side) else {}
                answers += 1
                cur.update({"extracted_answer": c["exact_answer"], "is_answer_attempt": True,
                            "correct_upstream": s.get("upstream"), "correct_ours": s.get("ours")})
    return checks


def build_turns(trace, tested_calls):
    turns, k = [], 0
    for m in trace:
        if m["role"] not in ("system", "user", "assistant"):
            continue
        turn = {"role": m["role"], "text": m["content"]}
        if m["role"] == "assistant" and k < len(tested_calls):
            c = tested_calls[k]
            k += 1
            turn.update({"reasoning_text": c["reasoning_text"], "finish_reason": c["finish_reason"], "tokens": c["tokens"]})
        turns.append(turn)
    return turns


def run_one(job):
    """Run a conversation. A flagged one (see check_flags) is redone once with new seeds; if the redo is flagged too,
    it is still logged, but kept out of the results (counts_in_results false) and only reported."""
    first = run_attempt(job, 1)
    if first["flags"] and not first["error"]:
        run_attempt(job, 2)


def run_attempt(job, attempt):
    sample, setting, run_id, args, sim_key = job["sample"], job["setting"], job["run"], job["args"], CFG["simulator"]["key"]
    model_cfg = CFG["tested_models"][args.model]
    problem_id = sample["task_id"]
    started = now()
    model_local.start_conversation(f"{problem_id}|{setting}|{args.language}|{run_id}" + (f"|attempt{attempt}" if attempt > 1 else ""))
    sim, error, is_correct, side, trace, src = None, None, None, [], [], job.get("source")
    try:
        if setting == "recap":
            if src.get("error"):      # source ended with context full / never finished: nothing to recap, counted wrong like the source
                error = "source SHARDED conversation did not finish: " + src["error"].strip().splitlines()[-1]
            else:
                trace, sim = run_recap(sample, src, args, side)
        elif setting == "snowball":
            sim = ConversationSimulatorSnowball("math", sample, assistant_model=args.model, system_model=sim_key, user_model=sim_key)
        elif setting == "sharded":
            sim = ConversationSimulatorSharded(sample, assistant_model=args.model, system_model=sim_key, user_model=sim_key,
                                               dataset_fn=args.dataset, log_folder=None)
        else:
            sim = ConversationSimulatorFull(sample, assistant_model=args.model, system_model=sim_key,
                                            run_concat=(setting == "concat"), dataset_fn=args.dataset, log_folder=None)
        if setting != "recap":
            sim.task = TaskWithChecker(sim.task, args.checker, side)
            is_correct, _ = sim.run(save_log=False)
            trace = getattr(sim, "trace", [])
    except Exception:
        error = traceback.format_exc()
    calls = model_local.end_conversation()
    flags = check_flags(setting, sample, sim.task, trace, src) if sample.get("verbatim_shards") and not error else []
    evals = [m["content"] for m in trace if m["role"] == "log" and m["content"]["type"] == "answer-evaluation"]
    tested = [c for c in calls if c["role"] == "tested"]
    sim_name = next((c["model"] for c in calls if c["role"] == "simulator"), sim_key)  # name the server itself reports
    rec = {
        "conversation_id": hashlib.sha1(f"{args.phase}|{problem_id}|{setting}|{args.language}|{run_id}|{args.model}|{attempt}".encode()).hexdigest()[:12],
        "phase": args.phase, "task": sample["task"], "setting": SETTINGS[setting], "language": args.language,
        "problem_id": problem_id, "run_id": run_id,
        "tested_model": args.model, "tested_quant": model_cfg["quant"], "tested_file_sha256": model_cfg["sha256"],
        "simulator_model": sim_name, "simulator_quant": CFG["simulator"]["quant"] if sim_name == sim_key else "unknown (not the configured simulator)",
        "seed": {"salt": CFG["seed_salt"], "per_request": [c["seed"] for c in calls]},
        "sampling": {"tested": CFG["tested_sampling"], "simulator": "temperature set by upstream per call; rest is llama-server default"},
        "max_tokens": CFG["tested_max_tokens"],
        "shard_order": src["shard_order"] if setting == "recap" else shard_order(setting, sample, trace),
        "turns": (src["turns"] + build_turns(trace[len(src["turns"]):], tested)) if setting == "recap" and trace else build_turns(trace, tested),
        "attempt": attempt, "flags": flags, "counts_in_results": not flags,  # flagged twice: logged and reported, not counted
        "dataset_file": args.dataset,
        "checker": args.checker,  # which checker ended the conversation
        "turn_checks": (src["turn_checks"] + [dict(c, turn=len(src["turns"]) + 1, shards_revealed=len(sample["shards"])) for c in build_turn_checks(trace[len(src["turns"]):], side)])
                       if setting == "recap" and trace else build_turn_checks(trace, side),
        "extracted_answer": evals[-1]["exact_answer"] if evals else None,
        "correct_upstream": side[-1]["upstream"] if side else False,  # last answer attempt, checked by both
        "correct_ours": side[-1]["ours"] if side else False,
        "simulator_calls": [{"purpose": c["purpose"], "prompt": c["prompt"], "output": c["output"], "reasoning_text": c["reasoning_text"],
                             "finish_reason": c["finish_reason"], "seed": c["seed"], "tokens": c["tokens"]} for c in calls if c["role"] == "simulator"],
        "started_at": started, "ended_at": now(), "error": error,
    }
    if setting == "recap":      # which SHARDED conversation was recapped, and how it had ended (upstream logs the same two)
        rec.update({"source_phase": args.source_phase, "source_conversation_id": src["conversation_id"],
                    "source_correct_ours": bool(src.get("correct_ours")), "source_error": src.get("error")})
    conv_log.append(job["log_path"], rec)
    status = "ERROR" if error else ("correct" if rec["correct_" + args.checker] else "wrong")
    if flags:
        status += f", FLAGGED ({'; '.join(flags)})" + (", redoing once" if attempt == 1 else ", left out of the results")
    print(f"[{rec['conversation_id']}] {problem_id} {rec['setting']} {args.language} run{run_id}: {status}", flush=True)
    if error:
        print(error, file=sys.stderr)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, help="label written to the log, e.g. smoke, repro")
    ap.add_argument("--model", required=True, help="tested-model key from config.yaml")
    ap.add_argument("--language", default="en", choices=["en", "bn", "bl"], help="bl = Banglish (Romanized Bangla): --set actions, or --set main once data/final/main.json has it")
    ap.add_argument("--set", choices=["pilot", "main", "reserve", "actions", "database", "code"],
                    help="Phase 4: use data/final/<set>.json (both languages, translated prompts, shards word for word, our checker)")
    ap.add_argument("--ids", help="only these problems: a JSON list of problem ids, e.g. data/final/snowball_30.json")
    ap.add_argument("--dataset", default=CFG["paths"]["dataset"], help="Phase 3 only; relative to the upstream folder")
    ap.add_argument("--problems", type=int, default=None, help="use a seeded random sample of this many math problems")
    ap.add_argument("--settings", nargs="+", default=["full", "sharded"], choices=SETTINGS)
    ap.add_argument("--checker", default=None, choices=["upstream", "ours"],
                    help="which checker ends a conversation (both are always logged). Default: upstream for Phase 3, ours with --set")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--source-phase", help="RECAP: phase label of the SHARDED logs to recap (default: main for math sets, actions for --set actions)")
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()
    if args.model not in CFG["tested_models"]:
        raise SystemExit(f"Unknown model {args.model!r}; see tested_models in configs/config.yaml")

    limits = CFG.get("tested_max_tokens_by_set", {})
    CFG["tested_max_tokens"] = model_local.CFG["tested_max_tokens"] = limits.get(f"{args.set}/{args.model}", limits.get(args.set, CFG["tested_max_tokens"]))
    if args.set:
        samples, path = load_set(args.set, args.language)
        args.dataset = str(path.relative_to(ROOT))
    else:
        if args.language != "en":
            raise SystemExit("Bangla runs need --set pilot|main|reserve (Phase 3 uses upstream's English file)")
        with open(args.dataset, encoding="utf-8") as f:
            samples = sorted((s for s in json.load(f) if s["task"] == "math"), key=lambda s: s["task_id"])
    args.checker = args.checker or ("ours" if args.set else "upstream")
    if args.ids:
        with open(ROOT / args.ids if not Path(args.ids).is_absolute() else args.ids, encoding="utf-8") as f:
            wanted = json.load(f)
        samples = [s for s in samples if s["task_id"] in wanted]
        if len(samples) != len(wanted):
            raise SystemExit(f"{len(wanted) - len(samples)} of the ids in {args.ids} are not in the {args.set or 'dataset'} set")
    if "snowball" in args.settings and args.set in ("actions", "database", "code"):
        raise SystemExit("SNOWBALL is run on math only (data/final/snowball_30.json)")
    if "recap" in args.settings:
        if args.settings != ["recap"] or not args.set:
            raise SystemExit("RECAP runs alone (--settings recap) on a Phase 4 set: it recaps logged SHARDED conversations")
        args.source_phase = args.source_phase or (args.set if args.set in ("actions", "database", "code") else "main")
        samples = [dict(s, recap_message=recap_template(args.language)) for s in samples]
    if "snowball" in args.settings and args.set:
        samples = [dict(s, snowball_message=snowball_template(args.language)) for s in samples]
    if args.problems:
        samples = random.Random(CFG["seed_salt"]).sample(samples, args.problems)

    log_path = ROOT / CFG["paths"]["logs_dir"] / f"{args.phase}_{args.model}.jsonl"
    conv_log.repair(log_path)      # a run stopped hard (Ctrl+C) can leave half a line
    done = conv_log.done_keys(log_path)
    jobs = [{"sample": s, "setting": st, "run": r, "args": args, "log_path": log_path}
            for s in samples for st in args.settings for r in range(args.runs)
            if (s["task_id"], SETTINGS[st], args.language, r, args.model) not in done]
    if "recap" in args.settings:      # one RECAP per counted SHARDED conversation of the source run, same problem and run id
        sources = load_sources(args.source_phase, args.model, args.language)
        missing = [(j["sample"]["task_id"], j["run"]) for j in jobs if (j["sample"]["task_id"], j["run"]) not in sources]
        if missing:
            raise SystemExit(f"{len(missing)} RECAP jobs have no counted SHARDED source in {args.source_phase}_{args.model}.jsonl, e.g. {missing[:3]}")
        for j in jobs:
            j["source"] = sources[(j["sample"]["task_id"], j["run"])]
    print(f"{len(jobs)} conversations to run ({len(done)} already logged) -> {log_path}", flush=True)
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        list(ex.map(run_one, jobs))
    key = lambda j: (j["sample"]["task_id"], SETTINGS[j["setting"]], args.language, j["run"], args.model)
    retry = [j for j in jobs if key(j) not in conv_log.done_keys(log_path)]
    if retry:      # an error (e.g. a stuck request) did not stop the others; now try those once more
        print(f"{len(retry)} conversations ended with an error; retrying them once", flush=True)
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            list(ex.map(run_one, retry))


if __name__ == "__main__":
    main()
