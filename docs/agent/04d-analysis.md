# 04d. Analysis and write-up

Read `00-context.md` and `STATE.md` first. Every table and plot is made by a script in `scripts/` from the logs. No hand-typed numbers.

## Tasks

1. **Main table:** P, A90 and U per model × language × setting.

2. **Losses**, in points:
   - L_EN = CONCAT − SHARDED in English
   - L_BN = the same in Bangla
   - Δ = L_BN − L_EN

3. **95% range for Δ.** Method for the code: resample **problems** with replacement 10,000 times, with a fixed seed, keeping each problem's English and Bangla runs together. In human-facing text, call it "95% range", and explain it once as "we reshuffled the problem list 10,000 times".

4. **How to read Δ** (put this table in the summary):

   | 95% range | Meaning |
   | --- | --- |
   | Entirely above 0 | Bangla loses more |
   | Entirely below 0 | Bangla loses less |
   | Includes 0 | We can't tell |

5. **Second result:** the share of the score lost, (CONCAT − SHARDED) / CONCAT, per language, with the same kind of 95% range.

6. **SNOWBALL:** its gain over SHARDED on the same 30 problems, per language, with a 95% range.

7. **Simulator errors per language:** export 30 random conversations per language to a readable file for people to check, as in Phase 3. Report the error rate per language.

8. **Other checks to report:**
   - the cut-off rate per language
   - how often the two checkers disagree
   - the Bangla FULL − CONCAT gap, as a check on translation quality

## Why and how sure (analyses 1–4)

Same rules as above: scripts only, from the logs, per model × language. Every comparison between languages gets a 95% range made the same way as for Δ (resample problems 10,000 times with a fixed seed, keeping each problem's English and Bangla runs together). Unless stated, use SHARDED conversations only. These analyses show patterns that go together, not proof of cause; the summary must say so.

9. **Analysis 1: how the model gets lost.** From `turn_checks`, per SHARDED conversation:
   - **How early it answers:** the share of shards revealed at its first answer attempt (1.0 = it waited for everything).
   - **Early answers:** whether the first attempt came before every shard was revealed.
   - **Tries:** the number of answer attempts.
   - **Reply growth:** visible reply tokens per turn, and the last reply's length divided by the first's.
   - **Sticking to a wrong answer:** after a wrong attempt, the share of later attempts that give the same wrong number.
   - **Where the failures come from:** among SHARDED failures, the share that had an early answer.

   Report English vs. Bangla for each, with the Bangla − English difference and its 95% range. The question for the summary: is Bangla's failure the same as English's, just more often, or a different kind?

10. **Analysis 2: language drift.** For each visible tested-model reply in a Bangla conversation (thinking text excluded):
    - Count letters only (no digits or punctuation). Bangla script is Unicode U+0980–U+09FF; Latin is A–Z, a–z.
    - Label it **Bangla** if 80% or more of its letters are Bangla, **English** if 20% or less, **mixed** otherwise. Replies with fewer than 5 letters: label **no text** and leave them out.
    - Report the share of English and mixed replies per model × setting.
    - Report Bangla SHARDED accuracy for conversations with at least one drifted reply vs. none, with 95% ranges. Say plainly that this links the two and does not show drift causes failure.
    - Hand-check 20 labelled replies per model, and report how many labels were wrong.

11. **Analysis 3: token cost.**
    - Tokens per visible reply and per thinking text, per language; the Bangla / English ratio per model.
    - Context length at the last turn of each SHARDED conversation, per language.
    - **Tokens per word** for each tested model's tokeniser: run the same Bangla and English shard texts through each model's llama-server `/tokenize` endpoint.
    - Across problems: does a problem's Bangla / English token ratio go with its own Δ? Report the rank correlation with a 95% range.
    - With only 3–4 models, a link between tokens per word and a model's Δ can only be described, not tested. Say so.

12. **Analysis 4: one overall test.** A check on Δ that gives every problem its own starting difficulty.
    - Data: CONCAT and SHARDED conversations, both languages, one row per conversation. Outcome: right or wrong scored exactly as in the main table (same counting and scoring rules), so this test checks the same numbers as Δ.
    - Model, per tested model: conditional logistic regression (`statsmodels` `ConditionalLogit`), grouped by problem, with terms `bangla`, `sharded` and `bangla × sharded`. The `bangla × sharded` term is the overall test: below 0 (odds ratio below 1) means splitting hurts more in Bangla, the same direction as Δ above 0. Odds = right answers per wrong answer.
    - Also one pooled fit over all kept models, grouped by (problem, model).
    - Actions has two target languages: fit Bangla vs. English and Banglish vs. English separately, each with the same three terms.
    - Report the `bangla × sharded` term as an odds ratio, with a 95% range from resampling problems (10,000 times, fixed seed), not the model's own error bars, since runs of the same problem are not independent.
    - Problems that are all right or all wrong in every row carry no information and drop out. Report how many.
    - Plain words for the summary: "a test that compares each problem only with itself, so easy and hard problems don't blur the result." If it disagrees with Δ (for example, an odds-ratio range entirely below 1 here but Δ's range includes 0), report both and explain the difference.
    - Add `statsmodels` to `requirements.txt`, pinned.

## Outputs

13. **Outputs:**
    - plots: English vs. Bangla bars per setting, one per model
    - plots for analysis 1: how early the first answer comes, per language; reply growth over turns, per language
    - `results/summary.md` with every table, following the writing rule in `00-context.md`

## Checkpoint 4d report
The summary, the plots, the error rates, analyses 1–4 in plain words, and anything unexpected.
