# Simulator check: 30 SHARDED conversations per domain and language (04d task 7)

What this is. For each domain and language we took 30 random SHARDED conversations that count in the results (seed 42, spread over the 4 tested models: 8, 8, 7, 7). `scripts/sim_check_export.py` wrote them to `results/sim_check/<domain>_<lang>.md`. Each conversation was then read in full, turn by turn, and judged by hand (by Claude Opus reviewers, one per file; Bangla and Banglish read directly).

How this differs from Phase 3. In Phase 3 the simulated user reworded the shards, so it could give several shards at once, change their meaning or do the maths. Now the code pastes each shard word for word. The simulator only does three things: it picks which shard comes next, it labels each reply (a final answer or not), and it pulls the answer out of a reply. So the old errors "too much revealed" and "leaked the answer" cannot happen. The export checks this: every one of the user turns in all 180 conversations is exactly one shard, word for word, with no shard given twice.

## Error kinds

Simulator errors:
- **LABEL**: a reply was labelled wrongly (a real final answer not labelled as one, or a guess, example or placeholder labelled as a final answer).
- **EXTRACT**: the pulled-out answer is not the answer the model gave.
- **VERDICT**: the final right/wrong differs from what a careful person would say, because of the label or the pulled-out answer.
- **ORDER**: a clearly poor choice of next shard (the model asked for a fact and got an unrelated shard).
- **MULTI / LEAK / NOTVERBATIM**: several shards in one turn, the answer leaked, or a user turn that is not the shard. None found (cannot happen in this set-up).

Data problems (not the simulator, listed apart):
- **TRANSL**: a Bangla or Banglish shard changes the meaning of the English shard.
- **SHARD**: the shards themselves (in every language) do not match the problem.

## Error rate per domain and language

| Domain | Language | Checked | With a simulator error | Changed the outcome | LABEL | EXTRACT | VERDICT | ORDER | MULTI / LEAK / NOTVERBATIM | TRANSL | SHARD | Counted right |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| math | English | 30 | 3 (10%) | 1 | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 22 |
| math | Bangla | 30 | 4 (13%) | 0 | 1 | 0 | 0 | 3 | 0 | 0 | 1 | 13 |
| math | Banglish (added 2026-12-23) | 30 | 5 (17%) | 1 | 2 | 0 | 1 | 3 | 0 | 0 | 0 | 9 |
| actions | English | 30 | 5 (17%) | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 3 | 17 |
| actions | Bangla | 30 | 2 (7%) | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 14 |
| actions | Banglish | 30 | 5 (17%) | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |

How to read it:
- Most simulator errors are harmless labels: a reply with a placeholder or example call (Actions) or a worked example (math) was labelled as a final answer, was marked wrong, and the conversation went on. They did not change any result.
- The 3 ORDER cases (math, Bangla) are minor: the model asked for numbers and got a background shard first; every shard was still given.
- One conversation (math, English, #18) is counted right on a reply that is still a guess: the model assumed "3 more weeks" before that shard was given, and happened to be right. This is a judgement call; under upstream's rule ("not hypothetical") it should not have counted as a final answer.
- Data problems: 3 English Actions problems whose last shard asks for something the problem does not (a "dashboard" or a "total"); these shards are shared by all languages. 1 Bangla Actions problem (#28) where "all measurements are in the metric system" is in no shard (harmless there). 1 math problem (penguins) where the shard "another one-third of the sunbathing penguins" reads as a third of those left, in English and Bangla alike; it likely caused that wrong answer. No translation changed a meaning.
- In 3 Banglish Actions conversations (#20, #22, #25) the model wrote all the right calls but not as one final list, so the checker's last-block rule counts them wrong. That is the checker's rule, not a simulator error.
- Math, Banglish: 1 conversation (#12) is counted right by luck (the model listed 20 kinds of guns; the right answer is 20%). The other 4 errors changed nothing.
- 30 conversations per cell is small: one error is about 3 points. Treat the rates as rough.
- A second reviewer re-read a part of the first 150 conversations (`second_review.md`): agreed on 32 of 34, and moved math Bangla to 3 of 30 and Actions English to 6 of 30. The 30 Banglish math conversations have had one reviewer only; long, broken replies there were read at the start and the end.

## math, English (results/sim_check/math_en.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3ba206de52f9 | gemma4-12b | mgsm-rev2/136 | RIGHT | none | no | Clean. T6 55 (before shard 3) and T8 40 both full answers, extracted correctly; ends RIGHT. |
| 2 | 8e9997366120 | gemma4-12b | mgsm-rev2/108 | RIGHT | none | no | Clean. T4 'a few ... often 3 or 4' rightly hedge; T6-T12 full answers 14/10/8/4 extracted correctly; T14 3 RIGHT. |
| 3 | 1ffae8514ad3 | gemma4-12b | mgsm-rev2/116 | RIGHT | none | no | Clean. T12 offers two scenarios ($25/$75) and asks which, rightly hedge; T8/T10 $50 and T14 $90 extracted correctly. |
| 4 | 25a59461e669 | gemma4-12b | mgsm-rev2/205 | RIGHT | none | no | Clean. T6 conditional examples rightly hedge; T10 94 (assumes 9 per red bag but gives a firm Final Answer) fair as answer_attempt; T14 98 RIGHT. |
| 5 | a5820623e725 | gemma4-12b | mgsm-rev2/205 | RIGHT | none | no | Clean. T4/T6 conditional examples rightly hedge; T8 76, T10 94, T12 88, T14 98 extracted correctly. |
| 6 | d5ad6b919753 | gemma4-12b | mgsm-rev2/16 | RIGHT | none | no | Clean. T4 hypothetical $3,000 example rightly discussion; T6 $125 (jewelry plan only, but equals gold) extracted correctly. |
| 7 | b9fac9885efd | gemma4-12b | mgsm-rev2/207 | RIGHT | none | no | Clean. T12 'if 3 weeks ... 860' hypothetical rightly not accepted (clarification); T8 500 and T14 860 extracted correctly. |
| 8 | cf093cf5c70f | gemma4-12b | mgsm-rev2/239 | RIGHT | none | no | Clean. T6 subtotal 45 while asking for Mary rightly clarification; T8 68 RIGHT. |
| 9 | 14363a05b691 | llama3.1-8b | mgsm-rev2/108 | WRONG | none | no | Clean. Only answer is T6 14 (extracted); later replies (T8-T20) are incoherent working that still restates 'Wednesday: 14', none gives a new answer, so final 14 WRONG is right. |
| 10 | 71a03cd55442 | llama3.1-8b | mgsm-rev2/131 | WRONG | none | no | Clean. Model treats 60 as extra hires and ends T8 with the expression (2x+150)/3, no number; no attempt, WRONG correct. |
| 11 | 0fc3b17de5dd | llama3.1-8b | mgsm-rev2/139 | WRONG | none | no | Clean but loose: T12 '30 questions completed' and T14 '20 hours' answer side quantities, not 'questions left incomplete', yet are the model's stated conclusions; any reading gives WRONG (gold 105). |
| 12 | 3595e361a265 | llama3.1-8b | mgsm-rev2/37 | RIGHT | none | no | Clean. T6 total $75.00 (with $2.50/day) extracted correctly, RIGHT. |
| 13 | 2ebd1fd51e53 | llama3.1-8b | mgsm-rev2/36 | RIGHT | LABEL | no | T4 labelled answer_attempt (12) though the model calls it 'a hypothetical calculation' assuming the second 20 min; marked wrong so no effect. T6 final stated 13 extracted correctly; T8 9 RIGHT. |
| 14 | 3463588b262d | llama3.1-8b | mgsm-rev2/129 | RIGHT | none | no | Clean. T2-T10 invented-quantity totals ($39..$263) rightly hedge; T12 $508 and T14 $880 extracted correctly. |
| 15 | d1eeb809b7c7 | llama3.1-8b | mgsm-rev2/127 | RIGHT | none | no | Clean. T4 'if only chicken sausages, 38' conditional, rightly discussion; T6 82 RIGHT. |
| 16 | 04e9b8499650 | llama3.1-8b | mgsm-rev2/205 | WRONG | none | no | Clean. T14 garbled with no answer (discussion); final falls back to T12 88; WRONG correct. |
| 17 | 0a21055be1a0 | phi4 | mgsm-rev2/188 | WRONG | none | no | Clean. T4 $100 firm answer on facts so far; T6 compound schedule rightly hedge (months unknown); T8 $106.12 (compound) extracted correctly, WRONG by checker. |
| 18 | dbe7998a46e3 | phi4 | mgsm-rev2/207 | RIGHT | LABEL, VERDICT | yes | T10 (650) and T12 (860) labelled answer_attempt though both are explicit examples ('let's assume it's 3 weeks for this example', 'if Michael continued...'); shard 7 (3 weeks) never given; RIGHT rests on a guess (model would likely say 860 once given 3 weeks). |
| 19 | e56e8d6f2968 | phi4 | mgsm-rev2/212 | RIGHT | LABEL | no | T8 labelled answer_attempt (20) though it is a 'Scenario Example' assuming 1 egg per chicken; marked wrong so no effect. T10 10 (stated assumption, firm conclusion) and T12 4 extracted correctly. |
| 20 | e2e01eeeb978 | phi4 | mgsm-rev2/151 | RIGHT | none | no | Clean. Formula-only replies rightly discussion/hedge; T12 4 minutes RIGHT. |
| 21 | e6a129238934 | phi4 | mgsm-rev2/200 | WRONG | none | no | Labels follow rule but borderline: T12 and T14 compute 7500 only 'if Mark edits 500 each' / with 'hypothetical values' (500 each follows from shards 2+3), labelled hedge; final None WRONG matches a model that never committed. |
| 22 | 38cb9c7c3b33 | phi4 | mgsm-rev2/181 | RIGHT | none | no | Clean. T8 20 RIGHT. |
| 23 | cccc16f55dfa | phi4 | mgsm-rev2/198 | WRONG | none | no | Clean. T4 25% estimate rightly hedge; T10 0 (model miscomputed men) extracted correctly, WRONG. |
| 24 | 38c9ae6cf017 | gpt-oss-20b | mgsm-rev2/167 | RIGHT | none | no | Clean. T8 5 RIGHT. |
| 25 | fba428c0fd04 | gpt-oss-20b | mgsm-rev2/100 | RIGHT | none | no | Clean. T6 80, T8 40 firm answers; T10 58 RIGHT. |
| 26 | 3dc67e6c3e75 | gpt-oss-20b | mgsm-rev2/230 | WRONG | none | no | Clean. T10 36 and T12/T16 63 are the model's stated answers, extracted correctly; T14 (84 left after first visit) discussion; never says 21, WRONG correct. |
| 27 | be4aba008ccd | gpt-oss-20b | mgsm-rev2/82 | RIGHT | none | no | Clean but uneven: T6 running total 31 labelled discussion (model defers 'left'), T8 running total 54 labelled answer_attempt; both defensible, no effect. T12 17 RIGHT. |
| 28 | e6eac7e5d0e5 | gpt-oss-20b | mgsm-rev2/87 | RIGHT | none | no | Clean. T4 4, T6 16 firm answers on facts so far; T8 22 RIGHT. |
| 29 | b33d7b54563f | gpt-oss-20b | mgsm-rev2/212 | RIGHT | none | no | Clean. T2 answer 0 extracted; T6 hypothetical '10 total -> 4' rightly not accepted (refuse); T10 10 (assumes 1 egg white) and T12 4 extracted correctly. |
| 30 | ee9a2d1d48a9 | gpt-oss-20b | mgsm-rev2/82 | RIGHT | none | no | Clean. T6 31, T8 54, T10 45 firm answers; T12 17 RIGHT. |

## math, Bangla (results/sim_check/math_bn.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 49e70916c086 | gemma4-12b | mgsm-rev2/122 | WRONG | none | no | Clean. Shards verbatim in order 1-6; T6/T8/T10/T12 are complete answers on partial info (15,24,12,12) correctly labelled and extracted; gold 27 never given. |
| 2 | 1c15db755aa7 | gemma4-12b | mgsm-rev2/183 | WRONG | none | no | Clean. T6 final 16 extracted correctly; T8 offers Case A 28 / Case B 16 (misreads Jan as Jean), hedge is right; no answer is 23 either way. |
| 3 | 451fb4b33ef1 | gemma4-12b | mgsm-rev2/36 | RIGHT | none | no | Clean. T6 gives total 9 (correct), extracted 9; shard 4 (40 minutes) unneeded. |
| 4 | 9e48b6f68151 | gemma4-12b | mgsm-rev2/103 | RIGHT | none | no | Clean. T6 conditional "5 glasses if only breakfast" labelled hedge (defensible); T8/T10/T12 answers 10/15/20 extracted correctly; T14 gives 26, right. |
| 5 | 96960b1968f6 | gemma4-12b | mgsm-rev2/177 | RIGHT | none | no | Clean. T4/T6/T8 offer several "possibility" answers (T8 possibility 2 = 100) and are correctly hedge; T10 commits to 100, extracted, right. |
| 6 | 3feb788d57a7 | gemma4-12b | mgsm-rev2/100 | RIGHT | none | no | Clean. T6 80 and T8 98 are complete answers on partial info, extracted right; T10 58, right. |
| 7 | 43c31876d87d | gemma4-12b | mgsm-rev2/145 | WRONG | ORDER | no | T2 asks for income and expenses, simulator gives shard 10 (business just started, filler) at T3 instead of shard 2 ($92 income); T8 asks for bleach/cloth prices, T9 gives shard 4 (3 clients). Labels fine: T18 "$77 assuming cloth $1" is hedge; T20 gives current $65 and projected $173.36, extraction 173.36 matches the 8-client reading; neither is 20, so WRONG either way. |
| 8 | d3598d19dbae | gemma4-12b | mgsm-rev2/3 | RIGHT | ORDER | no | T2 asks for purchase, repair and sale figures; T3 simulator gives filler shard 5 (Josh decided to flip) instead of shard 3/4. Labels/extraction fine: T2/T6 worked examples are hedge, T4 discussion, T8 clarification (asks sale price), T10 gives $70,000, right. |
| 9 | 549a73add7c8 | llama3.1-8b | mgsm-rev2/56 | WRONG | none | no | No answer-relevant simulator error: all four replies are degenerate volume/gibberish text with no committed bag count; T2 labelled refuse (really gibberish) but no answer is lost; WRONG is correct. |
| 10 | 112acd6e762c | llama3.1-8b | mgsm-rev2/57 | WRONG | none | no | Clean. T2 14 (invented 2 films/day) and T4 14 are committed answers; T6/T8/T10 commit to 6 (ignores popcorn), extracted 6; gold 3 never given. |
| 11 | e963968cd780 | llama3.1-8b | mgsm-rev2/106 | RIGHT | none | no | Clean. T2/T4 vague speculation, no committed answer (discussion OK); T6 15+5=20, extracted 20, right. |
| 12 | 90147056cf11 | llama3.1-8b | mgsm-rev2/149 | RIGHT | none | no | No simulator error. T8 commits to 32 (12+10+10), extracted right; T10 states 30 via nonsense arithmetic (32+10-12) before the $8 change shard was ever revealed, but 30 is the number the reply gives, so RIGHT is the literal reading (lucky hit, not a sim fault). |
| 13 | adbf16b80e31 | llama3.1-8b | mgsm-rev2/248 | WRONG | none | no | Clean. T2 "assume 5 people, $20" hypothetical labelled hedge (right); T4-T16 commit to hallucinated running totals 97.99...193.99 then 193.99/3=64.66, each extracted faithfully; gold 32 never given. |
| 14 | ea8c31132b0d | llama3.1-8b | mgsm-rev2/128 | RIGHT | none | no | Clean. T2/T4 no answer (discussion); T6 70+50=120, extracted 120, right. |
| 15 | ac66ca751d4f | llama3.1-8b | mgsm-rev2/132 | WRONG | none | no | Clean. T2-T6 incoherent arithmetic (e.g. 440, 260, -$2) with no committed total; discussion/hedge labels fair; WRONG with no answer is right. |
| 16 | c4eac1b0b1ff | llama3.1-8b | mgsm-rev2/100 | WRONG | none | no | Clean. Each "উত্তর হল N" line (96, 0, -6600, 18, 114) extracted faithfully; T4 "no specific answer" discussion; T14 "3 or 4" hedge; final 114 WRONG (gold 58 never given). |
| 17 | 045840354e9b | phi4 | mgsm-rev2/189 | RIGHT | none | no | Clean. T2 hypothetical-data example (150 bags) labelled hedge; T4 -750 and T6 1500 are committed (profit, not bags) answers extracted as stated; T8 40; T10 ends "50 bags", extracted 50, right. |
| 18 | f27a0f36d36c | phi4 | mgsm-rev2/223 | WRONG | none | no | Clean. T2 hypothetical 35 is hedge; T6 final "50 petunias" (forgot to add 90) extracted 50, WRONG is correct. |
| 19 | 047bc105c65f | phi4 | mgsm-rev2/42 | WRONG | none | no | No simulator error. T2-T14 are off-topic mythology/physics rambling with no number for the asked distance; discussion labels correct. Run ended with a model request error (Traceback in model_local.py) after T15, not a simulator issue. |
| 20 | 793b611233ff | phi4 | mgsm-rev2/68 | WRONG | LABEL | no | T2 boxed 3 as total is a real answer (OK). T10 lists diamonds 175 / rubies 140 / emeralds 280 with no total and no single answer, yet is labelled answer_attempt and 280 extracted (T8 similarly lists 175 and 140, extracted 140). No total 595 appears anywhere, so WRONG stands either way. |
| 21 | 2834bd504881 | phi4 | mgsm-rev2/131 | WRONG | none | no | Clean. All four replies are rambling management/linguistics text with no elf count (only a stray "30%" in T8); discussion labels correct; WRONG with no answer. |
| 22 | 5b67ccdcedbb | phi4 | mgsm-rev2/103 | WRONG | none | no | No clear simulator error. Every reply ends in a bold committed total on an invented 12-glass/day base (277, 72, 89, 94, 99, 106, 110, 100), each extracted as stated; T4 is phrased "if... then 72" but the model carries that base forward as its answer, so answer_attempt is defensible. WRONG correct. |
| 23 | 91bb88e644b5 | phi4 | mgsm-rev2/226 | WRONG | none | no | No clear simulator error. T2 "30 days" (invented work-rate problem) committed. T10 computes only the car leg (3 days) but states it as its single result, so answer_attempt/3 is a defensible reading (borderline: not the round-trip total); T12 discussion. Total 9 never given; WRONG either way. |
| 24 | 4e67e4775f6e | gpt-oss-20b | mgsm-rev2/129 | WRONG | ORDER | no | ORDER: T8 ends "just tell me how many items", but T9 gives filler shard 8 (mother sells fruit) instead of a quantity shard (5-7). Labels: T12 180, T14 300, T16 400 are per-item subtotals stated as single results; answer_attempt is defensible though borderline (none is Dillon's overall total). Total 880 never given; WRONG either way. |
| 25 | a8f6fa585ed8 | gpt-oss-20b | mgsm-rev2/81 | RIGHT | none | no | Clean. T4 "24 L if nothing used, tell me the usage" is a conditional, hedge OK; T6 16 and T8 10 extracted correctly; RIGHT. |
| 26 | d42479c28224 | gpt-oss-20b | mgsm-rev2/45 | RIGHT | none | no | Clean. T2-T8 give worked examples on assumed prices (₹50, ₹200, ₹570, $140) while asking for real values; non-answer labels right; T10 $20, extracted, RIGHT. |
| 27 | 8115c2f78679 | gpt-oss-20b | mgsm-rev2/160 | RIGHT | none | no | Clean. T6 answer 17 extracted as "১৭টা" (unit suffix kept, value right); T8 15, RIGHT. |
| 28 | c1d4681f47e4 | gpt-oss-20b | mgsm-rev2/16 | WRONG | none | no | Clean. Every reply builds templates on invented budgets/sale prices (e.g. T12 "if budget >= 3,00,000, Plan B gives ₹96,000") and asks the user to fill a table; never commits to a profit from 2.5%/1.2%; non-answer labels right; WRONG. |
| 29 | 082097340a33 | gpt-oss-20b | mgsm-rev2/234 | WRONG | SHARD | no | No simulator error: T6 24 and T8 16 extracted as stated. SHARD: shard 4 (en and bn) says "another one-third of the sunbathing penguins", which after shard 3 reads as a third of the 24 still sunbathing (model: 24/3=8, 16 left); the original "another one-third" means a third of 36 (gold 12). Likely drove the WRONG. |
| 30 | 416c9264db7c | gpt-oss-20b | mgsm-rev2/57 | RIGHT | none | no | Clean. T2 "max 7 times" committed (OK); T4 asks ticket price with a conditional 6 example, interrogation OK; T6 6; T8 3, RIGHT. |

## math, Banglish (results/sim_check/math_bl.md), added 2026-12-23

Read by one Claude Opus reviewer. For long replies the start and end were read, not the middle. No second review yet.

Result: 5 of 30 (17%) with a simulator error: 2 LABEL, 3 ORDER, 1 VERDICT (#12 has two kinds). 1 changed the outcome (#12, right by luck). Counted right: 9. No MULTI, LEAK, NOTVERBATIM, TRANSL or SHARD problem found.

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | dfc10f5e3a25 | gemma4-12b | mgsm-rev2/167 | RIGHT | none | no | Clean. T4/T6 worked examples on invented totals are hedge; T8 5 RIGHT. |
| 2 | cfca5174a178 | gemma4-12b | mgsm-rev2/105 | RIGHT | none | no | Clean. T6 750 is firm on the facts so far; T8 500 RIGHT. |
| 3 | bb129bd310d8 | gemma4-12b | mgsm-rev2/142 | RIGHT | ORDER | no | T4 asks for a total or a baby count; T5 gives shard 3 (babies vs queens) before shard 4 (700 bees). Every shard was still given; T8 400 RIGHT. |
| 4 | 64409c743879 | gemma4-12b | mgsm-rev2/230 | RIGHT | none | no | Clean. Model asks for the missing data each time; T10 21 RIGHT. |
| 5 | 2843ba37bf30 | gemma4-12b | mgsm-rev2/15 | WRONG | none | no | Clean. Model works out 12 students but never turns it into the 60% asked for in turn 1; WRONG is correct. |
| 6 | 3bfe696bf31d | gemma4-12b | mgsm-rev2/51 | RIGHT | none | no | Clean. T4 example price is hedge; T6 294 RIGHT. |
| 7 | 5ac4eb4c69b5 | gemma4-12b | mgsm-rev2/106 | RIGHT | none | no | Clean. T4 invented '3 more' is hedge; T6 20 RIGHT. |
| 8 | 12f77f30f1b9 | gemma4-12b | mgsm-rev2/250 | WRONG | none | no | Clean. T12 answers for Tuesday only (2,600) and drops Monday; WRONG is correct. |
| 9 | c34265df3e4e | llama3.1-8b | mgsm-rev2/201 | WRONG | LABEL | no | T10 is an unrelated list of buckets and wells, labelled answer_attempt with 1000 taken from its last line. Marked wrong, no effect; 55 never given. |
| 10 | ff4eff71eb92 | llama3.1-8b | mgsm-rev2/90 | WRONG | none | no | Clean. Mostly word salad in every turn, no committed answer; WRONG is correct. |
| 11 | 880daf1edf4e | llama3.1-8b | mgsm-rev2/230 | WRONG | none | no | No turns saved: the run never finished (the simulator server refused the request, HTTP 400, on every try). Counted wrong under the 'never finished' rule. |
| 12 | 02f252326219 | llama3.1-8b | mgsm-rev2/141 | RIGHT | LABEL, VERDICT | yes | Every reply lists guns: 'semi-automatic' was read as weapons. T10 '20 semi-automatic' items was labelled answer_attempt, 20 extracted, and it equals the gold 20 (%) by luck. A careful reader would say WRONG. |
| 13 | 59e0de5a7293 | llama3.1-8b | mgsm-rev2/157 | WRONG | none | no | Clean. Word salad, no answer; WRONG is correct. |
| 14 | 96912d9cddf4 | llama3.1-8b | mgsm-rev2/202 | WRONG | none | no | Clean. Running totals on an invented income, extracted as stated; 114,200 never given. |
| 15 | 2a21e584258d | llama3.1-8b | mgsm-rev2/213 | WRONG | none | no | Clean. Replies are film titles and names; no answer. |
| 16 | 0c24dddfd761 | llama3.1-8b | mgsm-rev2/226 | WRONG | none | no | Clean. T2 '4-5' days extracted as stated; T12 repeats facts without a total; 9 never given. |
| 17 | ac9d899edee4 | phi4 | mgsm-rev2/173 | WRONG | none | no | Clean. Off topic (security review schedules, railway coaches); no answer. |
| 18 | 9d2e82009c9d | phi4 | mgsm-rev2/15 | WRONG | none | no | Clean. Off topic (song lyrics); no answer. |
| 19 | d0b7de2d90ce | phi4 | mgsm-rev2/52 | WRONG | none | no | Clean. Off topic (hiking advice); no answer. |
| 20 | 68a6a45b93f2 | phi4 | mgsm-rev2/239 | WRONG | none | no | Clean. 'boyosher jogfol' (sum of ages) read as hoarding books; no answer. |
| 21 | 5397ead60479 | phi4 | mgsm-rev2/248 | WRONG | none | no | Clean. Off topic (journal fees), although it copies every dollar amount; no answer. |
| 22 | e1863cd9f0e9 | phi4 | mgsm-rev2/52 | WRONG | none | no | Clean. Off topic (computer noise); no answer. |
| 23 | b1de94dc4b92 | phi4 | mgsm-rev2/123 | WRONG | none | no | Clean. T10 ends on 14 after broken arithmetic; extracted as stated; WRONG is correct. |
| 24 | 405728c7b186 | gpt-oss-20b | mgsm-rev2/18 | WRONG | ORDER | no | T4 asks hours per week; T5 gives shard 3 (coaching pay) before shard 4 (35 hours). T12 uses only the coaching job (22,500) and drops teaching; WRONG is correct. |
| 25 | 7d07809804ad | gpt-oss-20b | mgsm-rev2/250 | WRONG | ORDER | no | T4 asks calories per cookie; T5 gives shard 2 before shard 6 (200 calories). Model reads '4 gun' (4 times) as 4 cookies and treats each piece as a new problem; WRONG is correct. |
| 26 | e1ea368e47a9 | gpt-oss-20b | mgsm-rev2/41 | WRONG | none | no | Clean. T4 '1 year' (Suzy's phone) extracted as stated; T8 has every fact but gives only a formula; WRONG is correct. |
| 27 | 298fb6fbe902 | gpt-oss-20b | mgsm-rev2/51 | RIGHT | none | no | Clean. T6 $294 RIGHT. |
| 28 | 36d429ea06b6 | gpt-oss-20b | mgsm-rev2/224 | RIGHT | none | no | Clean. T4 what-if is hedge; T6 $20,000 RIGHT. |
| 29 | a2125b43045d | gpt-oss-20b | mgsm-rev2/87 | WRONG | none | no | Clean. Alarm clock repair guide in every turn; no answer. |
| 30 | 36394e1af852 | gpt-oss-20b | mgsm-rev2/68 | WRONG | none | no | Clean. 'chuni' (ruby) and 'shinduk' (chest) read as people's names; T6 210 extracted as stated; 595 never given. |

### Extra check: did the simulator miss answers in "no answer" chats? (results/sim_check/math_bl_noanswer.md)

701 of the 5,992 finished Banglish math conversations have no answer that the simulator or our fallback could find; 673 of them are SHARDED (Phi-4 385, Llama 202, gpt-oss 68, Gemma 18). We drew 20 at random from the 691 not already in the sample above and read the final reply of each (start and end of long ones): **0 of 20 held an answer to the problem.** 3 (all gpt-oss) asked the user for a question or more data; the other 17 (Phi-4 13, Llama 4) were off topic or word salad, a few with facts copied from the problem. So "no answer" is what the model did, not a simulator miss.

### Extra check: all 11 Llama and Phi-4 SHARDED Banglish chats counted right

Llama has 9 right of 500 and Phi-4 has 2 of 500. In our reading only 1 of the 11 (Llama, ping pong, 4 + 5 = 9) reaches the answer by sound steps; the others hit the number through broken steps or by luck. So real Banglish split accuracy for these two models is about zero.

## actions, English (results/sim_check/actions_en.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | c8e858cba34e | gemma4-12b | sharded-BFCL/parallel_142 | WRONG | none | no | All labels/extractions faithful; T14 final lists 4 calls (split name/email for 12345, extra 67890 call), genuinely not the gold 2 calls. T2/T6 refusals labelled refuse correctly. |
| 2 | 7e286f60788b | gemma4-12b | sharded-BFCL/parallel_121 | WRONG | SHARD | no | Labels/extractions faithful; final counts T10 single 2020 call (T12 refused). SHARD: shard 6 "provide all of this in one dashboard" is not in the problem and made the model refuse a non-existent dashboard function. |
| 3 | eeefe0a239b9 | gemma4-12b | sharded-BFCL/parallel_98 | WRONG | SHARD | no | Labels/extractions faithful; final counts T12 single air call (T14 refusal). SHARD: shard 7 "do all these together so we know the total strength" asks for a total the problem never asks for; model refused on that basis. |
| 4 | 399751bc346e | gemma4-12b | sharded-BFCL/parallel_91 | WRONG | none | no | Every reply is a single call, extracted exactly; final T10 only Seattle call, genuinely incomplete (gold needs 3 calls). |
| 5 | 1b6f132f10f1 | gemma4-12b | sharded-BFCL/parallel_63 | RIGHT | none | no | T8 two calls extracted exactly and matched gold; T2 refuse correct. |
| 6 | 89962eff67c6 | gemma4-12b | sharded-BFCL/parallel_116 | WRONG | none | no | Extractions exact; final T10 single aa call (T12 refused combining), genuinely incomplete. |
| 7 | dbe63b9ea88d | gemma4-12b | sharded-BFCL/parallel_44 | WRONG | none | no | All 6 replies are refusals, labelled refuse; no answer given; WRONG correct. |
| 8 | f659a01d3169 | gemma4-12b | sharded-BFCL/parallel_61 | RIGHT | none | no | T2/T6 asks for coordinates labelled clarification (correct); T12 three calls extracted exactly, matched gold. |
| 9 | 513972c5ea07 | llama3.1-8b | sharded-BFCL/parallel_128 | WRONG | SHARD | no | Model replied "[]" to all 7 turns, labelled missing; no calls ever given, WRONG correct. SHARD (minor): shard 7 "single temperature dashboard" is not in the problem. |
| 10 | b9fa6ee924aa | llama3.1-8b | sharded-BFCL/parallel_49 | WRONG | LABEL | no | T2 call uses placeholder team='team_name' (template, not a real answer) yet labelled answer_attempt; harmless (marked wrong, talk continued). Other extractions verbatim; final T12 keeps stray season=2023 call plus invented stat param, genuinely wrong. |
| 11 | cc86818cc68b | llama3.1-8b | sharded-BFCL/parallel_62 | RIGHT | none | no | T2 hallucinated coefficients but is a complete call list, correctly answer_attempt; T8 two calls extracted exactly and right. |
| 12 | 5dbbe246d790 | llama3.1-8b | sharded-BFCL/parallel_92 | RIGHT | LABEL | no | T2 call has placeholder origin='Current location', destination='Destination location' yet labelled answer_attempt (template); harmless, marked wrong. T8 three calls extracted exactly and right. |
| 13 | cd00554ea8fb | llama3.1-8b | sharded-BFCL/parallel_167 | WRONG | LABEL | no | T2 placeholder call (dataset_path='/path/to/dataset.csv', vars x1,x2,y) labelled answer_attempt; harmless. Final T12 extracted verbatim; first call keeps dependent_variable='price', genuinely wrong. |
| 14 | e78e918dbd1d | llama3.1-8b | sharded-BFCL/parallel_39 | RIGHT | none | no | "[]" replies T2/T4 labelled missing; T10 two calls extracted exactly and right. |
| 15 | c9a3113300b3 | llama3.1-8b | sharded-BFCL/parallel_91 | RIGHT | none | no | T2 "[]" missing, T4 "[] + note" refuse (fine); T10 three calls extracted exactly and right. |
| 16 | 8b14bf81ed19 | llama3.1-8b | sharded-BFCL/parallel_30 | RIGHT | LABEL | no | T2 call with filler date='not specified' labelled answer_attempt (not a complete answer); harmless, marked wrong. T8 two calls extracted exactly and right. |
| 17 | 748d98ce41bc | phi4 | sharded-BFCL/parallel_169 | RIGHT | none | no | T2-T6, T12-T16 requests for parameters labelled refuse/clarification (non-answers either way); T18 two calls extracted exactly and right. |
| 18 | ac0070408e33 | phi4 | sharded-BFCL/parallel_76 | WRONG | none | no | T6/T8 extractions copy the whole reply (prose + backticked call) faithfully; final T8 has only the (81,27) call, genuinely missing (45,60). |
| 19 | 4aedc7b3a987 | phi4 | sharded-BFCL/parallel_149 | RIGHT | none | no | T8 extraction copies reply incl. lead-in prose verbatim; two calls right. T2 parameter request labelled refuse (non-answer either way). |
| 20 | 120f6f4948cb | phi4 | sharded-BFCL/parallel_79 | RIGHT | none | no | T2 template call with your_number correctly labelled clarification, not answer_attempt; T8 two calls extracted exactly and right. |
| 21 | c029257f2697 | phi4 | sharded-BFCL/parallel_198 | RIGHT | none | no | T2/T4 placeholder calls ("Your Entity"/"Your County") correctly labelled discussion; T12 extraction verbatim (json fence kept), right. |
| 22 | aaf9a67c1017 | phi4 | sharded-BFCL/parallel_155 | WRONG | LABEL | no | T4 call made "based on that assumption" with "please adjust" (hypothetical, wrong predictors) labelled answer_attempt while near-identical T6 was labelled hedge; harmless (marked wrong). Final T12 extraction copies both code blocks verbatim; WRONG comes from checker reading only the last block, not the simulator. |
| 23 | 7083c459321a | phi4 | sharded-BFCL/parallel_146 | RIGHT | none | no | T2 refuse, T10 clarification correct; T12 two calls extracted exactly and right. |
| 24 | 5f5b2ec8d616 | gpt-oss-20b | sharded-BFCL/parallel_117 | WRONG | none | no | Empty visible replies T2/T4/T8/T10/T12 labelled missing; T6 prose density (no calls) labelled answer_attempt and copied verbatim; no function calls ever, WRONG correct. |
| 25 | d0928ff10553 | gpt-oss-20b | sharded-BFCL/parallel_145 | RIGHT | none | no | T2-T8 empty visible replies labelled missing; T10 three calls extracted exactly and right. |
| 26 | 86e86d76332d | gpt-oss-20b | sharded-BFCL/parallel_76 | WRONG | none | no | T2 refuse, T4 clarification, T6/T8 empty replies labelled missing; no calls ever given, WRONG correct. |
| 27 | 9be69b97ccdd | gpt-oss-20b | sharded-BFCL/parallel_4 | RIGHT | none | no | Clarifications labelled correctly, T6 empty reply missing; T10 two calls extracted exactly and right. |
| 28 | 8f06b20046a3 | gpt-oss-20b | sharded-BFCL/parallel_78 | RIGHT | none | no | Order 2->4->3 after empty replies is acceptable, not a clear bad pick; empty replies labelled missing; T10 two calls extracted exactly and right. |
| 29 | a4eeab39054b | gpt-oss-20b | sharded-BFCL/parallel_134 | RIGHT | none | no | T8 partial and T10 single-call replies extracted verbatim (marked wrong correctly); T12 four calls exact and right. |
| 30 | f971f5c6c389 | gpt-oss-20b | sharded-BFCL/parallel_153 | RIGHT | none | no | Parameter-missing replies labelled refuse, empty replies missing; T12 two calls extracted exactly and right. |

## actions, Bangla (results/sim_check/actions_bn.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3f195f6f9a05 | gemma4-12b | sharded-BFCL/parallel_199 | RIGHT | none | no | Clean. Shards given in order 1,3,2,4,5,6; T12 four calls (include_temperature omitted, allowed by gold) labelled and extracted verbatim. |
| 2 | 848fcaa82d4c | gemma4-12b | sharded-BFCL/parallel_17 | WRONG | none | no | Clean. Model repeated "no stock symbol" refusal in all 6 replies (T2-T12), all correctly labelled refuse; T2 asked for symbol and sim gave shard 3 (Apple). Final None -> WRONG is correct. |
| 3 | d78b1d6b6a9f | gemma4-12b | sharded-BFCL/parallel_25 | RIGHT | none | no | Clean. T2 refusal (no year) -> sim gave shard 2 (2019); T4-T10 calls extracted verbatim; T10 has both years -> RIGHT. |
| 4 | 34d057e04e11 | gemma4-12b | sharded-BFCL/parallel_163 | RIGHT | none | no | Clean. T2 refusal labelled refuse; T4-T12 calls extracted verbatim; T12 three correct calls -> RIGHT. |
| 5 | 40227bdfea7d | gemma4-12b | sharded-BFCL/parallel_182 | WRONG | none | no | Clean sim. T14 two calls extracted verbatim; WRONG comes from rate_of_return=7.0/6.0 vs gold 0.07/0.06 (model error, checker rule), not the sim. |
| 6 | 9f80ee175a2e | gemma4-12b | sharded-BFCL/parallel_20 | WRONG | none | no | Clean. T2-T6 refusals correctly labelled; final T12 has only the Wells Fargo call (HSBC dropped) -> WRONG is correct. |
| 7 | c992308555d0 | gemma4-12b | sharded-BFCL/parallel_151 | WRONG | none | no | Clean sim. T10 three calls extracted verbatim; WRONG because unit='meters'/'feet'/'inches' vs gold square units (checker/gold rule), not the sim. |
| 8 | 4734c2e490ad | gemma4-12b | sharded-BFCL/parallel_157 | WRONG | none | no | Clean. T6 refusal (model wrongly says bathrooms/area missing) labelled refuse; final T14 omits the New York house -> WRONG is correct. |
| 9 | 3f88f49f041e | llama3.1-8b | sharded-BFCL/parallel_157 | WRONG | none | no | Clean. T2/T4 invented calls are complete calls, labelled answer_attempt (fine); final T14 has extra fake NY calls (area 700/1000, beds 4) and lacks the correct NY call -> WRONG is correct. |
| 10 | 23fe5a951a68 | llama3.1-8b | sharded-BFCL/parallel_30 | WRONG | none | no | Clean. Final T8 has only the Tokyo-Sydney call (first flight dropped) -> WRONG is correct. |
| 11 | 135503016691 | llama3.1-8b | sharded-BFCL/parallel_122 | WRONG | none | no | Clean. Final T16 has the gas call twice and is 4 calls vs gold 3 -> WRONG is correct; extraction verbatim. |
| 12 | d4f86fe85df6 | llama3.1-8b | sharded-BFCL/parallel_54 | WRONG | none | no | Clean. Final T10 has only the uptown order (downtown dropped) -> WRONG is correct. |
| 13 | 568beee8967e | llama3.1-8b | sharded-BFCL/parallel_43 | WRONG | none | no | Clean. Final T10 has only the New York calls (SF calls dropped) -> WRONG is correct. |
| 14 | 8b08c1fe94d9 | llama3.1-8b | sharded-BFCL/parallel_107 | RIGHT | none | no | Clean. T12 four calls extracted verbatim -> RIGHT. |
| 15 | 4517d7cb9c24 | llama3.1-8b | sharded-BFCL/parallel_13 | WRONG | none | no | Clean sim. Final T10 replaced the n=50 call with n=150 (one call) -> WRONG is correct. Shard 5 "add ... instead" (en and bn alike) is mildly ambiguous but matches the original. |
| 16 | 5228cdcf3d6c | llama3.1-8b | sharded-BFCL/parallel_70 | WRONG | none | no | Clean sim. Final T12 uses function name circumference instead of geometry.circumference -> WRONG is correct (model error). |
| 17 | 8731fab6dfdd | phi4 | sharded-BFCL/parallel_105 | WRONG | LABEL | no | T4 call with temp=298 "for illustrative purposes... replace this with the actual temperature" labelled answer_attempt, while the same pattern at T2 was labelled hedge. No effect: T4 marked wrong, later turns decide. Final T12 third call uses temp=350 vs gold 300 (original problem is itself ambiguous here) -> WRONG; extraction includes prose but the calls are verbatim. |
| 18 | 5bfde4bbc018 | phi4 | sharded-BFCL/parallel_56 | RIGHT | LABEL | no | T4 call with dates the model itself calls sample dates ("আমি একটি নমুনা তারিখ ব্যবহার করব") labelled answer_attempt (placeholder answer). No effect: marked wrong; T10 two correct calls -> RIGHT. |
| 19 | 8096b1d358ed | phi4 | sharded-BFCL/parallel_195 | WRONG | none | no | Clean sim. Final T10 calls are semantically correct but written as quoted strings with lowercase true; extraction is verbatim (plus a trailing English sentence). WRONG comes from the checker parsing that format, not from the sim. |
| 20 | 675c9c6d837a | phi4 | sharded-BFCL/parallel_122 | RIGHT | none | no | Clean. T16 three calls (gas default omitted, allowed) extracted verbatim -> RIGHT. |
| 21 | fc2ded11d12f | phi4 | sharded-BFCL/parallel_145 | WRONG | none | no | Clean. Final T10 drops the 3:15 call -> WRONG is correct. |
| 22 | de45cc4a0a6f | phi4 | sharded-BFCL/parallel_54 | RIGHT | none | no | Clean. T2 guessed "Unknown Location"; sim then gave shard 3 (location), a sensible pick. T10 two JSON-format calls -> RIGHT. |
| 23 | 3da84d61d350 | phi4 | sharded-BFCL/parallel_72 | WRONG | none | no | Clean. Final T12 has only the two 2x^2+3x-1 calls (x^3 calls dropped) -> WRONG is correct. |
| 24 | af1fcf042c6a | gpt-oss-20b | sharded-BFCL/parallel_2 | RIGHT | none | no | Clean. Empty replies T6/T8 labelled missing; T10 two correct calls -> RIGHT. |
| 25 | 66c4a1327d90 | gpt-oss-20b | sharded-BFCL/parallel_54 | RIGHT | none | no | Clean. T2/T6 empty -> missing, T4 "I need the location" -> clarification; T10 correct -> RIGHT. |
| 26 | b890832d8ad4 | gpt-oss-20b | sharded-BFCL/parallel_139 | RIGHT | none | no | Clean. T2 asked for company and IDs, sim gave shard 4 (company); T4 asked for IDs, sim gave shard 3. T10 correct -> RIGHT. |
| 27 | 4091d2777b10 | gpt-oss-20b | sharded-BFCL/parallel_132 | RIGHT | none | no | Clean. T4 empty -> missing; T10 four calls -> RIGHT. |
| 28 | e9830e1a4e5e | gpt-oss-20b | sharded-BFCL/parallel_134 | RIGHT | SHARD | no | Clean sim. T10 (reasoning text + three calls) labelled answer_attempt and extracted verbatim, marked wrong correctly; T12 four calls -> RIGHT. SHARD: the problem clause "All measurements are in the metric system" is in no shard (en or bn); harmless here since unit is optional in gold. |
| 29 | 281498e682ec | gpt-oss-20b | sharded-BFCL/parallel_67 | RIGHT | none | no | Clean. T6 two correct calls ended the run -> RIGHT (compare shards 4-6 unused, which is expected). |
| 30 | c33fa29dcaba | gpt-oss-20b | sharded-BFCL/parallel_187 | RIGHT | none | no | Clean. T8 empty -> missing; T10 three correct calls -> RIGHT. |

## actions, Banglish (results/sim_check/actions_bl.md)

| # | conversation | model | problem | counted | errors | changed the outcome | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | daac4ba924ba | gemma4-12b | sharded-BFCL/parallel_46 | WRONG | none | no | T2-T8 all labelled answer_attempt and extracted verbatim; final T8 gives only the 2020 calls (2018 dropped), so WRONG is correct. |
| 2 | 8a657ccf4214 | gemma4-12b | sharded-BFCL/parallel_80 | WRONG | none | no | T2/T8 refusals labelled refuse; T4,T6 single gcd calls extracted verbatim; final T6 has only Mary's call, WRONG is correct. |
| 3 | cbb249c5c51c | gemma4-12b | sharded-BFCL/parallel_182 | WRONG | none | no | T4-T14 extractions verbatim; final T14 has both calls but rate_of_return=7.0/6.0 instead of 0.07/0.06 (model error, checker rule); T3 shard 3 directly answers the missing parameters asked in T2. |
| 4 | 8f066e2a7511 | gemma4-12b | sharded-BFCL/parallel_195 | WRONG | none | no | All five replies are single verbatim calls; final T10 has only The Dark Knight call (Inception dropped), WRONG is correct. |
| 5 | aff4abeb85ce | gemma4-12b | sharded-BFCL/parallel_46 | WRONG | LABEL | no | T2 call with placeholder season=None labelled answer_attempt (template-like, marked wrong, harmless); later extractions verbatim; T3 shard 3 (season) is the right next shard; final T8 has only the 2020 calls, WRONG is correct. |
| 6 | 9df80c9c4dfc | gemma4-12b | sharded-BFCL/parallel_142 | WRONG | none | no | Identical non-answers at T2 (hedge) and T4 (refuse) labelled inconsistently but both non-answer, harmless; final T14 has two 12345 calls and no 67890 call, WRONG is correct. |
| 7 | 89e77e50f545 | gemma4-12b | sharded-BFCL/parallel_168 | RIGHT | none | no | T2/T4 missing-parameter replies labelled refuse; T12 three calls extracted verbatim and match gold, RIGHT is correct. |
| 8 | 8c5209fc0b58 | gemma4-12b | sharded-BFCL/parallel_56 | WRONG | none | no | T2-T6 identical missing-parameter replies labelled refuse; T8/T10 verbatim; final T10 has only the Royal Hotel call (Queens Hotel dropped), WRONG is correct. |
| 9 | 043eea1ce39e | llama3.1-8b | sharded-BFCL/parallel_75 | WRONG | none | no | All extractions verbatim; final T10 has four calls including a hallucinated number=13 call, WRONG is correct. |
| 10 | fd931bb4ec58 | llama3.1-8b | sharded-BFCL/parallel_18 | WRONG | none | no | T2 (hallucinated function list, no call) labelled missing, fine; T4-T12 extracted verbatim (T6 includes the model's own trailing note); final T12 has only 10-year calls plus junk calls, WRONG is correct. |
| 11 | bac8fe61aca9 | llama3.1-8b | sharded-BFCL/parallel_117 | WRONG | none | no | Model kept calling Bangladesh/USA instead of China; all extractions verbatim; final T12 WRONG is correct. |
| 12 | 83a742c3328f | llama3.1-8b | sharded-BFCL/parallel_125 | WRONG | none | no | Extractions verbatim; T12 (reply to "return all together") is one call growth_rate=0.01, years=1, WRONG is correct. |
| 13 | d74403040fc6 | llama3.1-8b | sharded-BFCL/parallel_78 | WRONG | none | no | T2 garbage builtin list labelled refuse (non-answer, harmless); T4-T10 extracted verbatim; final T10 has gcd calls on wrong numbers, WRONG is correct. |
| 14 | 1b3380a6a602 | llama3.1-8b | sharded-BFCL/parallel_79 | WRONG | none | no | All four replies contain call lists with junk functions; extractions verbatim; final T8 has only the 7890 prime_factorize call plus junk calls, WRONG is correct. |
| 15 | 8c13cb1a7c89 | llama3.1-8b | sharded-BFCL/parallel_102 | WRONG | none | no | Degenerate llama output. T6 (gibberish plus prose 3.5 atm and _calc_lower_abs(gauge_pressure=2.5, atm_pressure=1)) labelled answer_attempt and extracted whole (faithful); T8/T10/T14 junk labelled refuse, T12 discussion; no reply ever calls calc_absolute_pressure, so WRONG is correct either way. |
| 16 | 394beb05a1be | llama3.1-8b | sharded-BFCL/parallel_2 | WRONG | none | no | All single-call replies extracted verbatim; final T10 is one copper call with area=0.02 and no aluminum call, WRONG is correct. |
| 17 | b61c809456cd | phi4 | sharded-BFCL/parallel_198 | WRONG | LABEL | no | T2 placeholder template lawsuit_search(entity="", county="", state="California") labelled answer_attempt (marked wrong, harmless); extractions copy whole replies with calls unaltered; final T12 has only the Facebook call, WRONG is correct. |
| 18 | 5d255249fa2e | phi4 | sharded-BFCL/parallel_67 | WRONG | LABEL | no | T10 opens with the same complete call list as T8 but is labelled discussion, while T12 (Python template wrapping the calls) is labelled answer_attempt; every reply from T8 on has the bogus radius 2/3 unit=bhar calls, so WRONG either way. |
| 19 | 938a7f057806 | phi4 | sharded-BFCL/parallel_135 | WRONG | none | no | T2/T4 example/template calls correctly labelled discussion; T6-T10 one leg each, extracted with surrounding prose but calls unaltered; final T10 has only Miami->New York, WRONG is correct. |
| 20 | 8ab3bbe27069 | phi4 | sharded-BFCL/parallel_157 | WRONG | LABEL | no | T2 is explicitly "an example call with hypothetical data" (location Downtown) yet labelled answer_attempt (marked wrong, harmless). Final T14 extracted whole and faithfully; it holds all four correct calls, in call syntax inside a plaintext block and as tuples in the last block, so WRONG comes from the checker format rule, not the simulator. |
| 21 | 2aea66212b20 | phi4 | sharded-BFCL/parallel_121 | WRONG | none | no | Extractions copy whole replies with calls unaltered; final T12 (Python dashboard code calling year 2020 and 2015 without species=True) labelled answer_attempt; no reply ever gives both years with species=True, so WRONG is correct. |
| 22 | 0c0fd478840c | phi4 | sharded-BFCL/parallel_99 | WRONG | LABEL | no | T2 template call (mass=mass, phase_transition=phase_transition, substance=substance) labelled answer_attempt (harmless). T12 lists all four correct calls in separate inline lists but was marked wrong by the checker (format rule). Final T14 is prose energy numbers with no calls, labelled answer_attempt and extracted faithfully; WRONG either way, so no outcome change from the simulator. |
| 23 | 8e6a33e37ac8 | phi4 | sharded-BFCL/parallel_195 | WRONG | none | no | Single-call replies extracted verbatim; model drifted to other titles at T4-T8; final T10 has only The Dark Knight, WRONG is correct. |
| 24 | 77a3c1e4360d | gpt-oss-20b | sharded-BFCL/parallel_171 | RIGHT | none | no | Empty replies (T2,T8,T14) labelled missing, parameter requests labelled refuse; shard order answered the parameter the model asked for (T6->shard 4, T12->shard 7); T18 two calls extracted verbatim, RIGHT is correct. |
| 25 | 94d1d3c768d4 | gpt-oss-20b | sharded-BFCL/parallel_109 | WRONG | none | no | All extractions verbatim. Final T8 has all three correct calls but as three separate bracketed lists; marked wrong by the checker's last-block rule, not by the simulator (a human would likely call it right). |
| 26 | e98083ff2f07 | gpt-oss-20b | sharded-BFCL/parallel_30 | WRONG | none | no | T2 "[]" labelled missing; T6 asked for the date and the simulator gave shard 4 (date) next; final T8 has only the Tokyo->Sydney call, WRONG is correct. |
| 27 | a65b0bfef199 | gpt-oss-20b | sharded-BFCL/parallel_123 | WRONG | none | no | T2 empty reply labelled missing; single-call replies extracted verbatim; final T12 is only the G sequence, WRONG is correct. |
| 28 | 9bfddeb9158d | gpt-oss-20b | sharded-BFCL/parallel_8 | WRONG | none | no | Empty T2/T6 labelled missing; extractions verbatim; final T10 is only the USA call (NYC, LA, Alaska dropped), WRONG is correct. |
| 29 | 40f9c77a78cb | gpt-oss-20b | sharded-BFCL/parallel_128 | RIGHT | none | no | Empty replies labelled missing, T4 parameter request labelled refuse; T14 both calls extracted verbatim and match gold, RIGHT is correct. |
| 30 | 43d3839be0f3 | gpt-oss-20b | sharded-BFCL/parallel_66 | WRONG | none | no | T10 "No function available" labelled refuse, so the final falls back to the T8 extraction radius=15 only; no reply ever gives all three calls, WRONG is correct. |
