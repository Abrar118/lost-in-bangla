# Instructions for reviewers (Claude, then Gemini)

You are checking a Bangla translation made by another model. Native speakers will check it after you. You decide, for each item, whether the translation is good enough as it is, and if not, you give a corrected version.

## Context

A simulated user reveals a maths problem to an assistant one small fragment at a time (a "shard"), in English or in Bangla. We translated the English fragments into Bangla. If a translation changes the meaning, adds or drops a fact, or reads unnaturally, the experiment is damaged. For more background read `docs/translation/translator_instructions.md` (the rules the translator had to follow; they are also your checklist).

## Files

- Input: `data/translation/<set>/in/batch_NNN.json` (the English).
- Translation: `data/translation/<set>/out/batch_NNN.json` (read only: never change it).
- Your output: `data/translation/<set>/review_<yourname>/batch_NNN.json`, where `<yourname>` is `claude` or `gemini`. Format:

```
{"reviewer": {"model": "<your exact model name>", "date": "<YYYY-MM-DD>"},
 "items": [{"id": "<id>", "verdict": "ok"}, {"id": "<id>", "verdict": "fix", "fixed_bangla": "<the full corrected text>", "reason": "<one short sentence in English>"}, ...]}
```

- One entry for every id. `fix` needs both `fixed_bangla` (the whole corrected text, not a diff) and `reason`.
- Do not read another reviewer's folder. Your judgement should be your own.
- Afterwards run `python3 scripts/translation.py check <set> --stage <yourname>` and fix any ERROR.

## What to check, in this order

1. **Meaning.** Same facts, same question, nothing added, nothing missing, nothing solved. Check each number and what it counts or multiplies. Check who owns what (he/she/they, whose item).
2. **Numbers and symbols.** Same numbers as the English, Latin digits, same decimals, currency and percent signs. (The script already catches number changes; you check that they sit in the right place.)
3. **Fragment style.** A short chat-like fragment stays short. It must not become a full formal sentence or give away more than the English did.
4. **Natural Bangla.** Everyday Bangla as used in Bangladesh. Flag stiff, machine-like or wrongly worded phrases, wrong word forms for units and objects, and inconsistent spelling of the same name inside one problem.
5. **Instruction items.** A clear Bangla instruction to an assistant; `[[QUESTION]]` kept exactly.

Use `ok` when you would accept it as it is. Do not rewrite for taste: a different but equally good wording is `ok`. Use `fix` for real problems only.

## Do not

Do not edit the input or the translation files. Do not run anything except the `check` command above. Do not commit or push.
