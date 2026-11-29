# Instructions for the translator (Codex CLI, GPT "6.2 Sol", medium)

You are translating short English text into Bangla for a university research project on how language models cope with Bangla conversations. Your output will be checked by two other models and by native speakers, so be careful and literal rather than clever.

## What the text is

In this study a simulated user reveals a maths problem to an assistant **one small piece at a time**. Each piece (a "shard") is a short, casual, often incomplete fragment, such as "she plays 40 games per year on average" or "what's the total?". Your job is to translate each fragment so that it reads like what a real Bangla speaker would type in a chat. The assistant's answer will depend on these fragments, so any change in meaning changes the experiment.

## Files

- Input: `data/translation/<set>/in/batch_NNN.json` (the set is named in the task you are given). Format: `{"set": ..., "items": [{"id": ..., "kind": "shard" | "instruction", "english": ...}]}`.
- Output: `data/translation/<set>/out/batch_NNN.json`, the same file name, written next to it in `out/`. Format:

```
{"translator": {"model": "<your exact model name as the CLI shows it>", "date": "<today, YYYY-MM-DD>", "instructions": "docs/translation/translator_instructions.md"},
 "items": [{"id": "<same id>", "bangla": "<your translation>"}, ...]}
```

- Keep every item, in the same order, with the same `id`. Do not add, drop, merge or split items. Do not edit the input file. Do not write anywhere else.
- Items of one problem are consecutive. Translate them together so names and wording stay consistent across the problem's shards.
- Work through all the batch files you were asked to do. After each batch, run `python3 scripts/translation.py check <set>` and fix every ERROR it reports for your batches. (Errors for batches you have not done yet are expected.)

## Rules

1. **Meaning exactly.** Translate what is there. Do not solve the problem, explain, add facts, remove facts, or make the fragment more complete or more polite than the English. A fragment stays a fragment. A question stays a question.
2. **Numbers.** Every number stays, written with Latin digits 0-9 (as in the MGSM-Rev2 Bangla file). Keep decimals, commas in big numbers, percent signs and currency symbols (for example `$3.5`, `20%`) as in the English. Do not turn number words into digits or the reverse. Do not convert units or currencies.
3. **Names.** Write English personal names in Bangla script the usual way (Janet becomes জেনেট). Use the same spelling for the same name everywhere in the problem.
4. **Register.** Everyday standard Bangla as used in Bangladesh, the way a person types in a chat. Informal, short. Avoid heavy literary words and avoid mixing in English words when a common Bangla word exists. If the English is lower-case slang or clipped, the Bangla can be clipped too.
5. **Instructions** (`kind: "instruction"`): translate the whole string as a natural Bangla instruction to an assistant. In `instruction#qa_template`, keep the text `[[QUESTION]]` exactly as it is, once.
6. Output must be valid JSON, UTF-8, Bangla written directly (no \u escapes).
7. If an English fragment is unclear, translate it as literally as you can and add an optional `"note"` field to that item explaining the doubt. Do not guess the missing meaning.

## Do not

Do not use any other model, translation website or API. Do not run anything outside `scripts/translation.py check`. Do not commit or push.
