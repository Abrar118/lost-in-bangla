"""Our answer checker (Phase 4). Rules from docs/agent/00-context.md:
take the final number, turn Bangla digits into 0-9, drop thousands separators and units, compare as numbers (exactly equal).
"""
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


def gold_answer(sample):
    return sample["answer"].split("####")[-1].strip()


def check_ours(extracted_answer, sample):
    got, gold = to_number(extracted_answer), to_number(gold_answer(sample))
    return got is not None and gold is not None and got == gold


if __name__ == "__main__":  # self-test: python src/our_checker.py
    bn = lambda s: "".join(chr(0x9E6 + int(c)) for c in s)
    cases = [("18", "18", True), ("18.00", "18", True), ("$1,234", "1234", True), ("The answer is 18.", "18", True),
             (bn("12"), "12", True), (bn("114200") + " taka", "114,200", True), ("114,200", "114200", True),
             ("18 dollars", "19", False), ("", "5", False), ("no number", "5", False), ("-5", "5", False)]
    for ans, gold, want in cases:
        assert check_ours(ans, {"answer": f"x #### {gold}"}) == want, (ans, gold, want)
    print("our_checker.py: all checks passed")
