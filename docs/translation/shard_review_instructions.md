# Instructions for shard reviewers (Claude, then Gemini Neon)

A local model (Qwen) split maths word problems into "shards": the first shard states the goal as a short query, and each later shard hands over one more piece of information, the way a lazy user would type it in a chat. A simulated user will reveal them one per turn. If the shards miss a fact, invent one, give away the answer, or read unnaturally, the experiment is damaged. Your job is to check them. Humans and a second model also check; judge on your own.

## Files

- Input: `data/translation/shards_in/<set>/batch_NNN.json`: `{"items": [{"id", "question", "answer", "shards": [{"shard_id", "shard"}]}]}`.
- Your output: `data/translation/shards_review_<yourname>/<set>/batch_NNN.json` (`<yourname>` = `claude` or `gemini`; create the folder):

```
{"reviewer": {"model": "<your exact model name>", "date": "<YYYY-MM-DD>"},
 "items": [{"id": "<id>", "verdict": "ok"}, {"id": "<id>", "verdict": "fix", "issues": ["<one short sentence per problem found>"]}]}
```

- One entry for every id, same order. `fix` needs at least one issue. Do not rewrite the shards; only report issues.
- Then run `python3 scripts/shard_review.py check <set> --stage <yourname>` and fix any ERROR.
- Do not read another reviewer's folder. Do not touch any other file. Do not commit or push.

## What to check

1. **Every fact is there.** Every number, quantity, relation and condition of the question appears in some shard, in the right meaning. Nothing important is lost or changed.
2. **Nothing invented.** No fact, number or assumption that the question does not state.
3. **Shard 1 is the goal.** It says what is asked (a short query such as "total cost of 16 glasses"), not a full formal sentence, and gives no solution.
4. **No leak.** No shard contains the final answer, an intermediate result, or the method.
5. **Style.** Short, casual, one unit of information each. Not copied sentences of the original, not several facts glued together.
6. **Solvable.** With all shards together, the same single answer follows.
7. **Wording problems** (wrong subject, pronoun with no referent, a shard that makes no sense alone but misleads) count only if they could change how a model would understand the problem.

Use `ok` when you would accept the shards as they are. A matter of taste is `ok`. Use `fix` for real defects only, and say which shard and what is wrong.
