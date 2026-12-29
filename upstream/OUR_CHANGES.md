# Our changes to the upstream code

Base: https://github.com/microsoft/lost_in_conversation at commit `c865793fe34a929d316119b0451d01bd9183bcfd` (MIT licence).
We copied everything except the `.git` folder. Any file not listed here is unchanged.

| File | Change | Why |
| --- | --- | --- |
| `model_openai.py` | Whole file replaced by a 3-line link to `src/model_local.py`. | The original called the paid OpenAI / Azure API and needed keys. Keeping the file name means no other file needs a new import. |
| `user_agent.py` | Added `purpose="user_turn"` to its one `generate_json` call. | Our logger records what each simulator call was for. No change in behaviour. |
| `system_agent.py` | Added `purpose="turn_check"` and `purpose="answer_extraction"` to its two `generate_json` calls. | Same as above. |
| `simulator_full.py` | Added `self.trace = trace` after the trace is built. | The sharded simulator already keeps its trace; the full one did not. Our runner needs it to log the conversation. |
| `tasks/math/task_math.py` | The system message and the "Q: ... A:" template are taken from the sample (`system_prompt`, `qa_template`) when it has them. | Phase 4 Bangla runs use the translated message and labels ("প্রশ্ন:" / "উত্তর:"). Samples without these keys behave as before (Phase 3). |
| `user_agent.py` (second edit) | If the sample has `verbatim_shards`, turns 2 and later only ask the simulator which shard to give next (new prompt `prompts/user_agent_pick.txt`) and paste that shard's text word for word. | Decision for Phase 4: shards are pasted, not reworded, in both languages. Without the key, upstream's behaviour is unchanged. |
| `tasks/actions/task_actions.py` | The system message and the FULL question are taken from the sample (`system_prompt`, `question`) when it has them. | Actions domain (2026-12-06): Bangla runs use the translated message and question. Samples without these keys behave as before. |
| `simulator_snowball.py` (second edit) | The "Just to reiterate" template is taken from the sample (`snowball_message`) when it has one. | The Bangla runs need the translated template. |
| `simulator_snowball.py` | (1) The shard log type "hint_revealed" is now "shard_revealed". (2) Added the line `if score == 1.0 and not is_correct: is_correct = True` after the answer is scored. | (1) The simulated user (`user_agent.py`) only looks for "shard_revealed", so with "hint_revealed" it never saw which shards were already revealed. (2) Math's checker returns only a score; without this line a correct answer never ended the SNOWBALL conversation, and it was counted as wrong. `simulator_sharded.py` already has this line. |

## What `src/model_local.py` does differently from the old `model_openai.py`

- Calls our own `llama-server` endpoints (`configs/config.yaml`). No API key, no paid service.
- `generate_json` (simulated user, turn check, answer extraction) always goes to the **simulator** server. The `model` name passed in is ignored, so every `gpt-4o` / `gpt-4o-mini` default ends up there.
- `generate` (the tested model) needs a tested-model key from the config. Any other name, such as a leftover `gpt-4o-mini`, raises an error instead of going to the wrong server.
- Temperature, top_p, top_k, min_p, token limit, timeout and seed for the tested model come from the config. The caller's `max_tokens` and `timeout` are ignored. The simulator keeps the caller's temperature (upstream sets it per call).
- The cost calculator is gone; `total_usd` is always 0 (it used to raise an error for unknown model names).
- Thinking text is split from the reply: the server's `reasoning_content` field, or a `<think>...</think>` block. The visible reply never contains it. It is stored in the log.
- Every call is recorded (prompt, output, thinking, finish reason, tokens, seed) for the log.

## Files we did not touch but do not use

`run_simulations.py`, `simulator_recap.py` and `utils_log.py` are unchanged. We run conversations with `src/run_conversations.py` instead, which logs in our own format. RECAP (2026-12-11) is `run_conversations.py --settings recap`: the same steps as `simulator_recap.py` (recap-concat message, one reply, `verify_system_response`, `extract_answer`, the task's evaluator), with the translated message from `data/final/recap_message.json`.
`run_simulations.py` and the two simulators' `__main__` blocks still default to `gpt-4o-mini` for the tested model; with our client that now raises an error, so they cannot be run by accident.

## Paid-API search

Searched all of `upstream/` (after our edits) for `openai`, `azure`, `anthropic`, `google`, `api_key`. Results are in the Phase 1 report: `docs/agent/reports/01-setup.md`.

## Database and code tasks (2026-12-23)

| File | Change | Why |
| --- | --- | --- |
| `tasks/database/task_database.py`, `tasks/code/task_code.py` | The system message, prompt templates, fixed lines and question are taken from the sample when it has them. | Bangla and Banglish runs. Without these keys the prompts are upstream's (checked for all 207 problems by `scripts/test_tasks.py`). |
| `tasks/code/task_code.py` | `check_correctness` comes from `src/code_sandbox.py`; a reply that mentions `class Solution` outside any code block now counts as no answer. | Upstream ran model-written code without protection, and crashed on such replies. The tests and the pass rule are upstream's (`eval_code.py` is unchanged). |
| `tasks/database/eval_spider_exec.py` | Databases are opened read-only and only reading is allowed (no `ATTACH`, `VACUUM INTO` or `PRAGMA`); a query is stopped after 60 s (upstream's own limit, which could not interrupt sqlite) or 1,000,000 rows. | A model's `DROP` or a runaway join must not damage the data or stop the run. |

Scoring: database = upstream's rule during the runs (it ends the chats). The report scores every answer again with `src/db_checker.py` (2026-12-30; its header lists the differences) and shows upstream's score next to it. Code = upstream's extraction and tests; our checker differs in one point: it adds the expected function name as a second name, where upstream replaces the model's name everywhere in the text (which breaks a function called `f` or `sum`). Both verdicts are logged.
