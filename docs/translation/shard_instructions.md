# Instructions for the sharder (Codex CLI, GPT-6.2-Sol, medium)

You split maths word problems into "shards" for a research project on multi-turn conversations. A simulated, lazy user will reveal the shards to an assistant **one per turn**, so the assistant starts with only shard 1 and learns the rest slowly. Everything in the study depends on these shards being faithful, so be careful.

## Method (upstream's three prompts, in one pass)

Read these files first; they are the method this study copies from the original paper:
- `upstream/prompts/math/gsm8k_lazification_segment.txt` (step 1: cut the question into segments, one unit of information each)
- `upstream/prompts/math/gsm8k_lazification_conversational.txt` (step 2: choose the initial query, turn the other segments into conversational hints, most important first)
- `upstream/prompts/lazification_verification.txt` (step 3: check that the shards together hold all the information; if not, fix them)

Do all three steps for each problem, then write the result.

## Rules

1. **Shard 1** is the goal as a short search-engine style query (for example "total cost of 16 glasses", "how many meters he runs per week"). It carries no numbers unless the goal needs them, and no solution.
2. **Every other shard** is one unit of information in casual, short, lazy-user wording (for example "each sprint is 60 meters", "she plays 40 games a year"). Ordered from most to least important.
3. **Nothing lost, nothing invented.** Every number, quantity, unit, relation and condition of the question must appear in some shard with the same meaning (keep "each day", "per week", "twice as many", the exact object names such as "roll-ups", the unit asked for such as "minutes"). Do not add facts or assumptions. Do not do any arithmetic: no total or intermediate result may appear in a shard.
4. **No answer, no method.** No shard states the final answer or says how to compute it.
5. **Each shard stands on its own** well enough not to mislead: no pronoun without a referent, no vague "the water". Between 2 and 10 shards in total.
6. If a question is truly ambiguous, shard it as written and add a `"note"` to the problem explaining the doubt. Do not resolve the ambiguity yourself.

## Files

- Input: `data/translation/shards_todo/<set>/batch_NNN.json`: `{"items": [{"id", "question"}]}`. (Some inputs carry `"issues"`: faults found in an earlier attempt for that problem. Avoid them, but still follow all the rules.)
- Output: `data/translation/shards_sol/<set>/batch_NNN.json` (create the folder), same batch number:

```
{"model": {"name": "<your exact model name as the CLI shows it>", "date": "<YYYY-MM-DD>", "instructions": "docs/translation/shard_instructions.md"},
 "items": [{"id": "<same id>", "shards": [{"shard_id": 1, "shard": "<goal query>"}, {"shard_id": 2, "shard": "<hint>"}, ...]}]}
```

- Same ids, same order, valid JSON, UTF-8. Do not touch any other file. Do not commit or push. Do not use any other tool or service.
