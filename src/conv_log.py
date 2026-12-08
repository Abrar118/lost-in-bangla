"""One JSONL line per finished conversation (format: docs/agent/00-context.md). Append-only."""
import json
import threading

_lock = threading.Lock()


def key_of(rec):
    return (rec["problem_id"], rec["setting"], rec["language"], rec["run_id"], rec["tested_model"])


def counts(rec):
    """False for a conversation that was flagged and redone, or flagged twice (logged and reported, left out of the results).
    Phase 3 records have no such field and always count."""
    return rec.get("counts_in_results", True)


def done_keys(path):
    """Conversations already logged without an error, or that ended because the reply no longer fit the context window
    (HTTP 400; counted wrong, user decision 2026-12-06). A rerun skips these and retries the rest.
    A flagged first attempt is not done: the redo (attempt 2) is, whether or not it was flagged again."""
    done = set()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    if "HTTP Error 400" in (rec.get("error") or ""):
                        done.add(key_of(rec))
                    elif not rec.get("error") and (rec.get("attempt", 1) > 1 or not rec.get("flags")):
                        done.add(key_of(rec))
    except FileNotFoundError:
        pass
    return done


def append(path, rec):
    path.parent.mkdir(parents=True, exist_ok=True)
    with _lock, open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
