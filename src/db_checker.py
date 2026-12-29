"""Our database checker (2026-12-30). Like upstream's (tasks/database/eval_spider_exec.py), it runs the model's query and the reference
query on every Spider test database and compares the rows. It differs where upstream's rule rejects a right query or accepts a wrong one:

1. Comments are taken out first. Upstream joins all lines into one, so "-- a note" switches off the rest of the query.
2. Markdown escapes are undone (Has\\_Pet -> Has_Pet). As in upstream, only the first statement counts.
3. Rows that appear twice count once. Upstream deletes DISTINCT from the model's query and then fails it for the repeated rows.
   DISTINCT inside COUNT, SUM or AVG keeps its meaning; only COUNT(DISTINCT id of the thing counted) may stand for COUNT(*) (KEYS),
   because the generated test databases repeat ids that are unique in real data.
4. Ties: any order among equal keys, and any (or all) of the tied rows when the reference takes the top k. An unknown (NULL) value
   does not have to count as the smallest.
5. A text value may be replaced by the reference's only if it is the same word: other capitals or spaces, or the word the question
   itself uses in Bangla or Banglish (WORDS; the model is not told how values are stored). Upstream replaces any value by any other,
   so "Sales > 15" passes for "Sales > 300000". Numbers and LIKE patterns must be right.
6. Two reference queries are corrected (GOLD, ALSO).

check_sql(query, sample) -> "right", "extra columns" (right rows, but more columns than asked) or "wrong".
"""
import asyncio
import contextlib
import functools
import io
import itertools
import re
import sys
import unicodedata
from pathlib import Path

import sqlparse
from sqlparse import tokens as T

UPSTREAM = Path(__file__).resolve().parent.parent / "upstream"
sys.path.insert(0, str(UPSTREAM))
import tasks.database.eval_spider_exec as sp  # noqa: E402

PRE = "sharded-spider-val-"
# the original compares with "english" and "t", which the data never holds: its result is always empty, so every empty answer passed
GOLD = {PRE + "754-extra": "SELECT T1.name FROM country AS T1 JOIN countrylanguage AS T2 ON T1.code = T2.countrycode WHERE T2.language IN ('English', 'Dutch') AND T2.isofficial = 'T'"}
# "at least two types of treatments": the original counts treatments, not types; both readings are accepted
ALSO = {PRE + "942-medium": "SELECT T1.professional_id, T1.cell_number FROM Professionals AS T1 JOIN Treatments AS T2 ON T1.professional_id = T2.professional_id GROUP BY T1.professional_id HAVING count(DISTINCT T2.treatment_type_code) >= 2"}
# "the number of concerts in the stadium with the highest capacity": all stadiums that share the highest capacity are accepted too
ALSO[PRE + "43-hard"] = "SELECT count(*) FROM concert WHERE stadium_id IN (SELECT stadium_id FROM stadium WHERE capacity = (SELECT max(capacity) FROM stadium))"
# "whose name has the substring the computer" (sic): searching for exactly that is accepted too
ALSO[PRE + "531-medium"] = "SELECT department_description FROM Departments WHERE department_name LIKE '%the computer%'"
KEYS = {PRE + "53-hard": "petid", PRE + "79-medium": "petid", PRE + "80-medium": "petid", PRE + "551-medium": "student_course_id", PRE + "571-hard": "transcript_id",
        PRE + "910-hard": "friend_id"}
# The only reference values that our Bangla and Banglish questions translate (names and codes stay in Latin letters there), with the
# questions' words and their usual spellings. Made from data/final/database.json, not from the models' answers.
WORDS = {
    "cat": "বিড়াল বিড়াল বেড়াল biral bidal beral", "dog": "কুকুর kukur kukkur",
    "asia": "এশিয়া এশিয়া eshia eshiya", "europe": "ইউরোপ iurop europ", "africa": "আফ্রিকা afrika",
    "france": "ফ্রান্স frans", "english": "ইংরেজি ইংরেজী ইংলিশ inglish ingreji ingrezi engreji", "french": "ফরাসি ফরাসী ফ্রেঞ্চ forashi forasi",
    "dutch": "ডাচ ওলন্দাজ dach olondaj", "chinese": "চীনা চাইনিজ চিনা china chainij chinese", "republic": "প্রজাতন্ত্র projatontro",
    "t": "true yes y হ্যাঁ হ্যা সত্য সরকারি অফিশিয়াল অফিসিয়াল দাপ্তরিক ha hae hya shorkari sorkari official", "f": "female মেয়ে মেয়ে মহিলা নারী meye mohila nari",
    "l": "left lefthand left-hand lefthanded left-handed lhand বাঁ বাম বাঁ-হাতি বাঁহাতি বামহাতি ba bam ba-hati bahati",
}
WORDS = {k: set(unicodedata.normalize("NFC", v).split()) for k, v in WORDS.items()}
MAX_TRIES = 100      # value replacements per query, as upstream


def _run(db, query):
    flag, rows = asyncio.run(sp.exec_on_db(db, query))
    return None if flag == "exception" else rows


def _tokens(query):
    """First statement as (type, text), without comments, fences and markdown escapes."""
    query = re.sub(r"\\([_*<>%])", r"\1", re.sub(r"```(?:\w*sql\w*)?", "", query, flags=re.I))
    for st in sqlparse.parse(query):
        toks = [(t.ttype, " " if t.is_whitespace or t.ttype in T.Comment else t.value) for t in st.flatten()]
        if any(v not in (" ", ";") for _, v in toks):
            return toks
    return []


def _text(toks):
    return sp.postprocess(re.sub(r"\s+", " ", "".join(v for _, v in toks)).strip())


def _groups(rows):
    """Rows (key, *columns) sorted by key -> one list of rows per key, each row once."""
    return [list(dict.fromkeys(r[1:] for r in g)) for _, g in itertools.groupby(rows, key=lambda r: r[0])]


@functools.lru_cache(None)
def _reference(query, db_id):
    """(databases, text values, column names, rows per database, (limit, keyed rows per database) for an ORDER BY query)"""
    dbs = sorted(str(p) for p in (UPSTREAM / "data/spider/databases" / db_id).glob("*.sqlite"))
    assert dbs, f"no test databases for {db_id}"
    toks = _tokens(query)
    q = _text(toks)
    texts = list(dict.fromkeys(v[1:-1] for t, v in toks if t in T.String))
    cols = set()
    conn = sp.sqlite3.connect(f"file:{dbs[0]}?mode=ro", uri=True)
    for (table,) in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall():
        cols |= {c[1].lower() for c in conn.execute(f'PRAGMA table_info("{table}")')}
    conn.close()
    rows = [_run(d, q) for d in dbs]
    assert None not in rows, f"reference query fails: {q}"
    m, keyed = re.match(r"(?is)select (.*?) from (.*) order by (.*?)( asc| desc)?(?: limit (\d+))?\s*;?$", q), None
    if m and m[3].count("(") == m[3].count(")"):      # not an ORDER BY inside a subquery
        what, rest, key, way, limit = m.groups()
        kq = f"SELECT {key}, {what} FROM {rest} ORDER BY {key}{way or ''}"
        keyed = (int(limit) if limit else None, [_run(d, kq) for d in dbs])
        assert None not in keyed[1], f"keyed reference query fails: {kq}"
    return dbs, texts, cols, rows, keyed


def _columns(gold, pred, extra, subset):
    """Every way to pick the reference's columns from the model's (any order)."""
    n, m = len(gold[0]), len(pred[0])
    if m < n or (m > n and not extra):
        return
    gs, ps = [{r[j] for r in gold} for j in range(n)], [{r[j] for r in pred} for j in range(m)]
    options = [[j for j in range(m) if (ps[j] <= g if subset else ps[j] == g)] for g in gs]
    yield from itertools.islice((pick for pick in itertools.product(*options) if len(set(pick)) == n), 5000)


def _same(gold, pred, keyed, limit, extra):
    """Do the model's rows answer the question on this database?"""
    if not gold or not pred:
        return not gold and not pred
    if keyed is None:
        want = set(gold)
        return any({tuple(r[j] for j in pick) for r in pred} == want for pick in _columns(gold, pred, extra, False))
    known, unknown = [r for r in keyed if r[0] is not None], [r for r in keyed if r[0] is None]
    orders = [keyed]
    if known and unknown:      # unknown keys may come first, last or (LIMIT) be left out
        orders += [known + unknown, unknown + known] if limit is None else [known]
    if limit:                  # SELECT DISTINCT ... LIMIT k: the first k different rows
        orders += [list({r[1:]: r for r in reversed(f)}.values())[::-1] for f in orders]
    for full in orders:
        for pick in _columns([r[1:] for r in full], pred, extra, limit is not None):
            got = [tuple(r[j] for j in pick) for r in pred]
            if limit is None:      # every row, in an order that never goes back to an earlier key
                where, at, ok = {}, 0, True
                for i, g in enumerate(_groups(full)):
                    for r in g:
                        where.setdefault(r, []).append(i)
                for r in got:
                    later = [i for i in where.get(r, []) if i >= at]
                    if not later:
                        ok = False
                        break
                    at = later[0]
                if ok and set(got) == set(where):
                    return True
            else:                  # the rows before the tie at the k-th place, plus tied rows up to k or all of them
                last = full[min(limit, len(full)) - 1][0]
                before = {r[1:] for r in full[:limit] if r[0] != last}
                allowed = before | {r[1:] for r in full if r[0] == last}
                once = len({r[1:] for r in full[:limit]})      # different rows among the first k
                if before <= set(got) <= allowed and (len(set(got)) in (once, min(limit, len(allowed))) or set(got) == allowed):
                    return True
    return False


def _same_word(own, ref):
    a, b = ("".join(unicodedata.normalize("NFC", x).lower().split()) for x in (own, ref))
    return a == b or a in WORDS.get(b, ())


def _passes(toks, reference, run):
    """"right", "extra columns" or None"""
    dbs, texts, cols, rows, keyed = reference
    slots = [i for i, (t, v) in enumerate(toks) if t in T.String.Single or (t in T.String.Symbol and v[0] == '"' and v[1:-1].lower() not in cols)]
    options = [[toks[i]] + [(T.String.Single, "'" + x.replace("'", "''") + "'") for ref in texts if _same_word(toks[i][1][1:-1], ref) for x in dict.fromkeys((ref, ref.lower())) if x != toks[i][1][1:-1]] for i in slots]      # lower case: for LOWER(column) = ...
    best = None
    for n, values in enumerate(itertools.islice(itertools.product(*options), MAX_TRIES)):
        new = list(toks)
        for i, v in zip(slots, values):
            new[i] = v
        query, exact = _text(new), True
        for k, db in enumerate(dbs):
            got = run(db, query)
            if got is None and n == 0:
                return None      # does not run; other values will not help
            args = (rows[k], got, keyed and keyed[1][k], keyed and keyed[0])
            exact = exact and got is not None and _same(*args, False)
            if got is None or not (exact or _same(*args, True)):
                break
        else:
            if exact:
                return "right"
            best = "extra columns"
    return best


def check_sql(query, sample):
    toks = _tokens(query or "")
    if not toks:
        return "wrong"
    with contextlib.redirect_stdout(io.StringIO()):
        pid = sample["task_id"]
        refs = [GOLD.get(pid, sample["reference_sql"])] + ([ALSO[pid]] if pid in ALSO else [])
        text, forms = _text(toks), [toks]
        if pid in KEYS:
            plain = re.sub(rf"(?i)count\s*\(\s*distinct\s+((?:\w+\s*\.\s*)?{KEYS[pid]})\s*\)", r"count(\1)", text)
            forms += [_tokens(plain)] if plain != text else []
        run = functools.lru_cache(None)(_run)      # the same query on the same database runs once
        found = [_passes(f, _reference(r, sample["db_id"]), run) for r in refs for f in forms]
    if "right" in found:
        return "right"
    if "extra columns" in found:
        return "extra columns"
    return "wrong"


if __name__ == "__main__":      # [[sample, query], ...] on stdin -> verdicts on stdout, 8 at a time (used by scripts/main_report.py)
    import json
    from concurrent.futures import ProcessPoolExecutor
    pairs = json.load(sys.stdin)
    with ProcessPoolExecutor(8) as ex:
        json.dump(list(ex.map(check_sql, [q for _, q in pairs], [s for s, _ in pairs], chunksize=50)), sys.stdout)
