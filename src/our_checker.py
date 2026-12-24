"""Our answer checker (Phase 4). Rules from docs/agent/00-context.md:
take the final number, turn Bangla digits into 0-9, drop thousands separators and units, compare as numbers (exactly equal).
"""
import ast
import json
import re
from decimal import Decimal, InvalidOperation

_DIGITS = str.maketrans("".join(chr(0x9E6 + i) for i in range(10)), "0123456789")
_NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?|-?\.\d+")


def to_number(text):
    """The last number in the text as a Decimal, or None."""
    found = _NUMBER.findall((text or "").translate(_DIGITS))
    if not found:
        return None
    try:
        return Decimal(found[-1].replace(",", ""))
    except InvalidOperation:
        return None


_BOXED = re.compile(r"\\boxed\{((?:[^{}]|\{[^{}]*\})*)\}")
_MARK = re.compile(r"final answer|the answer is|answer\s*[:：]|\*\*answer|উত্তর|\b(?:uttor|uttar)\b", re.I)   # "উত্তর" / Banglish "uttor" = answer
_CONCLUDE = re.compile(r"\b(?:therefore|thus|hence|so,|that is,|i\.e\.)|অতএব|সুতরাং|অর্থাৎ|এইভাবে|এভাবে|তাই,|\b(?:otoeb|shutorang|sutorang|orthat|tai,)", re.I)   # therefore, so, that is, thus (English, Bangla, Banglish)
_BOLD = re.compile(r"\*\*([^*]*\d[^*]*)\*\*")
_THIN = chr(0x2009) + chr(0x202F)


def _tidy(text):
    """Make LaTeX and spaced thousands readable for to_number: 95{,}200 and 114 200 -> 95,200 and 114,200."""
    text = (text or "").translate(_DIGITS).replace("{,}", ",").replace("\\,", "").replace("\\!", "")
    return re.sub(r"(\d)[ " + _THIN + r"](\d{3})(?!\d)", r"\1,\2", text)


def fallback_answer(reply):
    """The final answer of a reply the simulator's extractor returned nothing for (04d, user 2026-12-04). Decided without the gold:
    the last \\boxed{} (its last number); else, if a marker ('Answer:', 'Final answer', 'The answer is', 'উত্তর') starts the last
    300 characters or less, the first number in a bold piece after the marker, else the last number after it; else None (no answer).
    A reply with no marker at all may close with a concluding word instead ('Therefore', 'So,', 'Thus', 'That is,', 'অতএব', 'সুতরাং',
    'তাই,', 'এইভাবে', 'অর্থাৎ'): read the same way (2026-12-11; same words in English and Bangla, used only when no answer marker exists)."""
    boxed = _BOXED.findall(reply or "")
    if boxed:
        return to_number(_tidy(boxed[-1]))
    marks = list(_MARK.finditer(reply or "")) or list(_CONCLUDE.finditer(reply or ""))
    if not marks or len(reply) - marks[-1].start() > 300:
        return None
    tail = _tidy(reply[marks[-1].start():])
    bold = _BOLD.findall(tail)
    return to_number(bold[0]) if bold else to_number(tail)


def gold_answer(sample):
    return sample["answer"].split("####")[-1].strip()


def check_ours(extracted_answer, sample):
    if sample.get("task") == "actions":
        return check_actions(extracted_answer, sample)
    if sample.get("task") == "code":
        return check_code(extracted_answer, sample)
    got, gold = to_number(extracted_answer), to_number(gold_answer(sample))
    return got is not None and gold is not None and got == gold


def _close(text, i):
    """Index just past the bracket group that opens at or after text[i] (brackets counted, quotes skipped), or None."""
    depth, q = 0, None
    for j in range(i, len(text)):
        c = text[j]
        if q:
            q = None if c == q else q
        elif c in "'\"":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                return j + 1
    return None


def call_candidates(text):
    """Pieces of a reply that may hold the function calls, in reply order: ```fenced blocks```, [..] lists that start with a call,
    and bare calls name(...). Brackets are matched by counting (quotes are skipped)."""
    out = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r"```[a-z_]*\s*(.*?)```", text, re.S)]
    for m in re.finditer(r"\[\s*[A-Za-z_][\w.]*\s*\(|(?<![\w.\[])[A-Za-z_][\w.]*\s*\(", text):
        end = _close(text, m.start())
        if end:
            out.append((m.start(), end, text[m.start():end]))
    out.sort(key=lambda x: (x[0], -x[1]))
    top, end = [], -1
    for a, b, s in out:            # drop pieces that sit inside an earlier piece (a call inside a list)
        if b > end:
            top.append(s)
            end = b
    return top


_CALL = re.compile(r"(?<![\w.])[A-Za-z_][\w.]*\s*\(")
_GAP = re.compile(r"[\s,;\x60*\-0-9.:]*")


def last_block(text):
    """The last run of 2 or more calls name(...) with only spaces, new lines, commas, semicolons, backticks, *, - or list numbers
    between them (calls written one per line instead of in a [..] list), as one '[call, call]' list; else None.
    Any word or bracket between two calls ends the run, so a draft and a correction, or a draft and a [..] list, are never joined."""
    calls, end = [], 0
    for m in _CALL.finditer(text):
        if m.start() < end:
            continue                      # a call inside an argument of the previous call
        e = _close(text, m.start())
        if e:
            calls.append((m.start(), e))
            end = e
    run = calls[-1:]
    for a, b in reversed(calls[:-1]):
        if not _GAP.fullmatch(text[b:run[0][0]]):
            break
        run.insert(0, (a, b))
    return "[" + ", ".join(text[a:b] for a, b in run) + "]" if len(run) > 1 else None


def json_calls(text):
    """Calls written as JSON instead of name(args): [{"name": {"arg": value}}] or [{"name": "name", "parameters": {...}}]
    (user decision 2026-12-07, so a model that ignores the call format is not marked down for it). Returns upstream's parsed form or None."""
    s = re.sub(r"^```\w*|```$", "", (text or "").strip()).strip()
    for load in (json.loads, ast.literal_eval):
        try:
            data = load(s)
        except Exception:
            continue
        items = data if isinstance(data, list) else [data]
        out = []
        for it in items:
            if isinstance(it, dict) and isinstance(it.get("name"), str) and isinstance(it.get("parameters", it.get("arguments")), dict):
                out.append({it["name"]: it.get("parameters", it.get("arguments"))})
            elif isinstance(it, dict) and len(it) == 1 and isinstance(next(iter(it.values())), dict):
                out.append(it)
            else:
                break
        else:
            return out or None
    return None


def parse_calls(reply, language="Python", strict=False):
    """The calls a reply holds, in upstream's parsed form, or None: the whole reply first (upstream's way); else the last block of
    calls written one per line (last_block); else the LAST piece of the reply that parses as function calls (name(args) or JSON).
    Bangla digits become 0-9 first. strict=True: exactly upstream's rule, the whole reply only and no digit change (the strict-format
    sensitivity check)."""
    from tasks.actions.eval_bfcl import ast_parse
    text = (reply or "") if strict else (reply or "").translate(_DIGITS)
    for cand in [text] if strict else [text, last_block(text)] + call_candidates(text)[::-1]:
        if not cand:
            continue
        try:
            parsed = ast_parse(cand.strip(), language)
        except Exception:
            parsed = None if strict else json_calls(cand)
        if parsed:
            return parsed
    return None


def check_actions(reply, sample, strict=False):
    """Actions: upstream's AST checker on the calls parse_calls finds. Never the piece that happens to be right: one piece is
    chosen without looking at the gold answer."""
    from tasks.actions.eval_bfcl import ast_checker
    parsed = parse_calls(reply, sample["language"], strict)
    if not parsed:
        return False
    try:
        return bool(ast_checker(sample["function"], parsed, sample["reference_answer"], sample["language"],
                                sample["test_category"], "gpt-4o")["valid"])
    except Exception:
        return False


def check_code(code, sample):
    """Code: upstream's extraction and upstream's tests. One difference: upstream gives the function its expected name by replacing the
    model's name everywhere in the text, which breaks code whose function is called e.g. "sum" or "f"; we add the expected name as a
    second name instead."""
    from tasks.code.task_code import TaskCode
    from code_sandbox import check_correctness
    code = (code or "").replace("```python", "").replace("```", "")
    want = sample["metadata"]["func_name"]
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return False
    cls = next((n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Solution"), None)
    names = [n.name for n in (cls or tree).body if isinstance(n, ast.FunctionDef)]
    if not names:
        return False
    if want not in names:
        public = [n for n in names if not n.startswith("_")] or names
        code += f"\nSolution.{want} = Solution.{public[0]}\n" if cls else f"\n{want} = {names[-1]}\n"
    if "prompt" in sample:      # HumanEval: the imports of the given function header
        imports = [ast.unparse(n) for n in ast.parse(sample["prompt"]).body if isinstance(n, (ast.Import, ast.ImportFrom))]
        code = "\n".join(imports + [code])
    results, _ = check_correctness(sample, code, TaskCode.load_test_cases(None, sample), timeout=6)
    return bool(results) and all(r is True for r in results)


if __name__ == "__main__":  # self-test: python src/our_checker.py
    bn = lambda s: "".join(chr(0x9E6 + int(c)) for c in s)
    cases = [("18", "18", True), ("18.00", "18", True), ("$1,234", "1234", True), ("The answer is 18.", "18", True),
             (bn("12"), "12", True), (bn("114200") + " taka", "114,200", True), ("114,200", "114200", True),
             ("18 dollars", "19", False), ("", "5", False), ("no number", "5", False), ("-5", "5", False)]
    for ans, gold, want in cases:
        assert check_ours(ans, {"answer": f"x #### {gold}"}) == want, (ans, gold, want)
    # fallback: a reply closing with a concluding word and no answer marker (main logs: Phi-4 Bangla '... অতএব, ... ৬০% ...')
    fb = [("12/20 x 100 = 60%\n\nঅতএব, মোট ছাত্রছাত্রীর " + bn("60") + "% হিপ-হপ নৃত্যে ভর্তি।", 60),
          ("400 / 4 = 100 pounds\n\nSo, David does 100 pounds of laundry.", 100),
          ("Answer: **7**\n\nTherefore, 9 more steps.", 7),       # an answer marker still wins over a concluding word
          ("If n = 1, time = 5 hours. Tell me n.", None),          # no marker, no concluding word: still no answer
          ("12 + 6 = 18\n\nUttor: Janet protidin $18 ay kore.", 18),   # Banglish answer label (math Banglish, 2026-12-11)
          ("16 - 3 - 4 = 9, 9 x 2 = 18\n\nShutorang, Janet 18 dollar pay.", 18)]   # Banglish concluding word
    for reply, want in fb:
        assert fallback_answer(reply) == want, (reply, want)
    print("our_checker.py: all checks passed")
