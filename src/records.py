"""Which conversations count, shared by scripts/main_report.py and scripts/analysis_04d.py (same rules, one place)."""
from collections import defaultdict

import conv_log


def context_full(r):
    return "HTTP Error 400" in (r.get("error") or "")


def source_unfinished(r):
    """RECAP of a SHARDED conversation that itself never finished (context full / never finished): counted wrong, like its source."""
    return bool(r.get("source_error"))


def final_records(recs):
    """(counted records, context-full count, other-error count, flagged-twice count)."""
    ok, full, other, tries = {}, {}, {}, defaultdict(int)
    for r in recs:
        k = conv_log.key_of(r)
        tries[k] += bool(r.get("error"))
        if not r.get("error"):
            ok[k] = r
        elif context_full(r) or source_unfinished(r):
            full[k] = {**r, "correct_ours": False, "correct_upstream": False}
        else:
            other[k] = r
    ok.update(full)        # context full is the outcome even if a later retry fitted (no retrying until it fits)
    stuck = {k: {**r, "correct_ours": False, "correct_upstream": False} for k, r in other.items() if k not in ok and tries[k] >= 3}
    ok.update(stuck)
    kept = [r for r in ok.values() if conv_log.counts(r)]
    return kept, len(full), len(stuck), len(set(other) - set(ok)), len(ok) - len(kept)
