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


def is_done(rec):
    """Logged without an error, or ended because the reply no longer fit the context window (HTTP 400; counted wrong,
    user decision 2026-12-06), or a RECAP of a SHARDED conversation that never finished. A rerun skips these and retries the rest.
    A flagged first attempt is not done: the redo (attempt 2) is, whether or not it was flagged again."""
    if "HTTP Error 400" in (rec.get("error") or "") or rec.get("source_error"):
        return True
    return not rec.get("error") and (rec.get("attempt", 1) > 1 or not rec.get("flags"))


def done_keys(path):
    done = set()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.endswith("\n") and line.strip():      # a last line cut off by a hard stop is not a conversation
                    rec = json.loads(line)
                    if is_done(rec):
                        done.add(key_of(rec))
    except FileNotFoundError:
        pass
    return done


def repair(path):
    """Drop a last line cut off when a run was killed mid-write (Ctrl+C), so the log stays valid JSONL. Call only while nothing
    writes to the log (the runner does it once at start). The cut-off text is kept in <log>.cut."""
    try:
        with open(path, "rb+") as f:
            data = f.read()
            if not data or data.endswith(b"\n"):
                return
            keep = data.rfind(b"\n") + 1
            with open(str(path) + ".cut", "ab") as cut:
                cut.write(data[keep:] + b"\n")
            f.truncate(keep)
    except FileNotFoundError:
        pass


def append(path, rec):
    path.parent.mkdir(parents=True, exist_ok=True)
    with _lock, open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
