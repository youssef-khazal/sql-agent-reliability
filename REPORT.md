# Silent errors in a local text-to-SQL agent: how often, and can the agent tell?

## Summary

A language model that answers questions about a database by writing SQL can fail in two ways. The
query can fail to run, which the user sees. Or it can run and return a wrong result, which nobody sees.
This project measures the second kind, the **silent error**, for small open models running on a laptop
(8 GB GPU, no external API), and tests whether the system can learn when not to answer.

The measurements use BIRD Mini-Dev, split by database: every design choice was made on 6 databases and
judged on 5 others (231 questions). Results are reported against two answer keys: the **original**
benchmark, which published work uses, and a **corrected** version released in 2026 after errors were
found in about half of its questions. Thirty predictions were committed to git before the runs they
concern; 27 held and 3 failed.

1. **Silent errors are the main failure.** Qwen3-8B writing one query per question is correct 38.5% of
   the time and silently wrong 42.4% (corrected answer key: 41.1% and 39.4%).
2. **Tools raise accuracy, not reliability.** An agent that can inspect the data and test its query
   gains 9 to 13 points of accuracy, but its silent-error rate does not fall measurably on either answer
   key. Most of the queries it repairs from failing return a wrong result rather than a correct one.
3. **Reasoning mode does reduce silent errors, but this was hidden by the benchmark's own errors.** On
   the corrected answer key, letting the model reason before answering lowers silent errors from 39% to
   27-29% (both halves of the benchmark). On the original answer key the reduction was small and not
   significant, and the strongest setup appeared to be silently wrong exactly as often as the weakest;
   that headline, reported in an earlier version of this report, was largely an artefact of the
   benchmark's errors.
4. **Without the benchmark's hint, silent errors dominate.** Each BIRD question comes with a hint
   written by its authors; a real user does not give one. Without it, silent errors reach 38-62%
   depending on the setup (corrected answer key). A data dictionary does not compensate reliably.
5. **Abstention works everywhere it was tested, at a price.** A logistic regression on 21 inexpensive
   signals ranks answers by their chance of being right (AUROC 0.73-0.84 on unseen databases). At a
   threshold fixed in advance, the main agent answers 28% of the questions and 12.5% of those answers are
   wrong, against 47% when it answers everything. In the realistic setting without hint, the same method
   brings the error among answers given from 63% to 30%: a large reduction, not a safe level.
6. **A small model's self-judgement gets worse with reasoning.** With reasoning on, Qwen3-8B flags 23% of
   its wrong answers, against 53% without reasoning, usually approving the wrong ones with a stated
   confidence of 100.

This is a careful measurement with one benchmark and one family of small models, not a new method.
Section 13 places it within existing work, and section 16 lists its limits.

## 1. Terms

- **Text-to-SQL:** turning a question in plain language into a SQL query.
- **Execution accuracy:** an answer is correct when running the generated query gives the same result as
  running the benchmark's reference query (BIRD's rule: results compared as sets of rows).
- **Silent error:** the query runs and its result differs from the reference. **Visible error:** the query
  fails to run, or no query is produced. Every answer is exactly one of correct, silent error or visible
  error.
- **Hint:** BIRD attaches to each question a short text written by its authors, for example
  "Ig G higher than normal refers to IGG >= 2000". Most experiments use it, as published work does;
  section 7 removes it.
- **Abstention** (selective prediction): the system may decline to answer. **Coverage** is the share of
  questions it answers; the **error among answers given** is the share of those answers that are wrong.
- **AUROC:** how well a score separates right answers from wrong ones; 0.5 is chance, 1.0 is perfect.
- **Development / test databases:** the 6 databases used to build everything, and the 5 used only to
  judge it.

## 2. Setup

- **Benchmark:** [BIRD Mini-Dev](https://github.com/bird-bench/mini_dev) (CC BY-SA 4.0), the 2024 SQLite
  release used by published work: 498 distinct questions (two are listed twice) on 11 databases, each
  with a hint and a reference query. (The BIRD team published a different set of questions under the same
  name in 2025; it is not used here.)
- **Corrected answer key:** Arcwise-Plat-SQL (Jin et al., VLDB 2026, CC BY-SA 4.0), which corrects the
  reference query of 180 questions and changes the wording of 81 questions and the hint of 68 (125 in
  all). See section 6.
- **Split by database, fixed before any result:** development databases california_schools, card_games,
  debit_card_specializing, formula_1, student_club, toxicology (266 questions); test databases
  codebase_community, european_football_2, financial, superhero, thrombosis_prediction (232 questions,
  231 scorable: one reference query does not run in this environment).
- **Models:** Qwen3-8B (with its reasoning mode off or on) and Qwen2.5-Coder 7B, served by Ollama on a
  laptop GPU with 8 GB of memory, temperature 0 and a fixed seed.
- **Protocol:** for each step, the code, prompts, thresholds and predictions were committed to git before
  the corresponding runs (`docs/test_plan.md`, `docs/variants_plan.md`, `docs/extension2_plan.md` to
  `docs/extension5_plan.md`). Each setup was run once.
- **Intervals:** 95% bootstrap intervals over questions (2,000 resamples). Paired comparisons use an exact
  sign test.
- **Reproducibility:** the one-shot baseline was run a second time on the test databases; it produced the
  same query for all 231 questions (section 10).

## 3. Methods compared

| Method | What it does |
|---|---|
| One-shot query | The model receives the schema (tables, columns, types, keys, three example values per column), the question and the hint, and writes one query. |
| Agent, version 1 | Up to 6 steps. At each step the model can look up the real values of a column, run a trial query and see its first rows or its error message, or give its final query. |
| Agent, version 2 | Version 1 plus three rules derived from its failures on the development databases: values used in a filter must be checked against the data; a final query that only restates constants is refused; a final query that fails or returns nothing is sent back once. Used in every later experiment. |
| Reasoning mode | Qwen3-8B is allowed to reason before it writes its answer (one-shot or agent). |
| Code model | Qwen2.5-Coder 7B, a model of similar size trained for code (one-shot or agent). |
| No hint | The hint is withheld (`SQLAGENT_NOHINT=1`). |
| Data dictionary | Each column in the schema carries its meaning from BIRD's data dictionary, for example `A3 -- region` (`SQLAGENT_DESCRIBE=1`). |
| Voting | Among the one-shot answer and five further attempts, the most frequent result wins. |

## 4. Main result (original answer key, registered in advance)

| Test databases | Correct | Silent errors | Visible errors |
|---|---|---|---|
| One-shot query | 38.5% (32-45) | 42.4% (36-49) | 19.0% (14-24) |
| Agent, version 1 | 44.2% (38-51) | 45.5% (39-52) | 10.4% (7-15) |
| Agent, version 2 | **47.6%** (41-54) | **42.0%** (36-49) | 10.4% (7-15) |

- The agent (version 2) answers correctly 32 questions the one-shot query got wrong and loses 11:
  +9.1 points (CI 3.9 to 14.3, sign test p = 0.002). On the development databases the gain was 3.8 points
  (CI -1.9 to 9.8); the registered prediction of "no clear gain" therefore failed.
- Its silent errors do not move: 98, then 97. Question by question, it corrects 24 of the one-shot
  query's silent errors, but of the 44 queries that failed, 18 now run and return a wrong result and
  only 8 become correct, and 10 correct answers become silently wrong.

## 5. Stronger setups

| Test databases | Correct, original | Correct, corrected | Silent, original | Silent, corrected | Visible, corrected | Median time per question |
|---|---|---|---|---|---|---|
| One-shot query | 38.5% | 41.1% | 42.4% | 39.4% (33-46) | 19.5% | 4 s |
| Agent | 47.6% | 53.7% | 42.0% | 36.4% (30-42) | 10.0% | 13 s |
| Code model, one-shot | 53.2% | 52.4% | 28.1% | 26.8% (21-33) | 20.8% | 3 s |
| Code model, agent | 51.1% | 55.8% | 39.4% | 35.1% (29-41) | 9.1% | 14 s |
| Reasoning mode, one-shot | 55.8% | 68.0% | 37.7% | 27.3% (22-33) | 4.8% | 25 s |
| Reasoning mode, agent | 56.7% | **70.6%** | 42.4% | **28.6%** (23-34) | 0.9% | 49 s |

Development databases, corrected answer key: one-shot 42.9 / 42.1 / 15.0 (correct / silent / visible),
agent 47.4 / 43.6 / 9.0, reasoning one-shot 62.4 / 32.0 / 5.6, reasoning agent 67.7 / 30.1 / 2.3.

- **Tools do not reduce silent errors**, with or without reasoning, on either answer key. Agent against
  one-shot on the corrected key: -3.0 points of silent errors (CI -9.1 to +3.5) on the test databases,
  +1.5 (CI -5.6 to +8.3) on the development databases.
- **Reasoning mode does, on the corrected answer key**: one-shot with reasoning against one-shot without,
  -12.1 points (CI -18.6 to -5.6) on the test databases and -10.2 (CI -17.3 to -3.0) on the development
  databases; the agent with reasoning, -10.8 and -12.0. On the original key the same comparisons give
  -4.8 (CI -11.7 to +2.2) and -6.4 (CI -13.5 to +0.8), and the agent with reasoning 0.0: the effect was
  masked (section 6).
- **One pattern holds for every change that removes visible errors**: when a query that used to fail now
  runs, its new result is wrong at least as often as it is right (original key, test databases: 18 wrong
  against 8 right for the agent, 21 against 16 for reasoning mode, 16 against 13 for the code-model
  agent).
- **The agent loop did not help the code model** (development databases: -10.9 points against its own
  one-shot run); the agent's prompts and rules were written for Qwen3 and do not transfer unchanged.
- **The code model's figures are reported as an upper bound.** BIRD is public, and the code model writes
  its queries in the benchmark's own style far more often than Qwen3 (tables renamed `T1`, `T2`: 39% of
  its queries on the test databases and 62% on the development ones, against 0% for Qwen3 and 84% for the
  reference queries; 19% of its queries are more than 90% similar to the reference, against 5-7% for
  Qwen3). This shows familiarity with the benchmark's conventions, not memorisation of these questions,
  but it is a reason for caution. The reasoning-mode results show no such sign.

## 6. The corrected answer key

**Why.** Jin et al. ("Pervasive Annotation Errors Break Text-to-SQL Benchmarks and Leaderboards", VLDB
2026, arXiv 2601.08778) found problems in 263 of the 498 Mini-Dev questions (wrong reference query,
ambiguous question, wrong hint) and showed that correcting them reorders published leaderboards. This
project should have used their work from the start; it was found on 14 November, after the main runs,
and added then, with its own plan and predictions (`docs/extension4_plan.md`).

**How.** The corrected file keeps the ids and databases. For the 373 questions whose wording and hint are
identical, the model saw exactly the same input, so its stored answers are scored again against the
corrected reference (`scripts/prepare_fixed.py`; runs without hint only require identical wording). The
125 questions whose wording or hint changed were answered again by every setup. The original answer key
remains the reference for every prediction registered before.

**What changed.**
- Every setup gains accuracy on the corrected key, but unevenly: +2.6 points for the one-shot query,
  +6.1 for the agent, +12.2 for reasoning one-shot, +13.9 for the reasoning agent (test databases).
- Most of the difference comes from the 52 test questions that were reworded: reasoning one-shot answers
  38 of them correctly, against 18 for the one-shot query without reasoning. On questions that were
  ambiguous or had a wrong hint, the careful answer was often the one scored wrong.
- **The conclusion about reasoning mode changes** (section 5). The conclusion about tools does not.
- Of the 8 answers the abstention model was most confident about and that were scored wrong on the test
  databases (section 11), 4 are correct under the corrected key: three of the four read here as debatable
  references or questions, and the ambiguous question on which the agent had departed from the hint.

## 7. Without the hint, and with a data dictionary

| Test databases, corrected key | Correct | Silent errors | Visible errors |
|---|---|---|---|
| One-shot, with hint | 41.1% | 39.4% | 19.5% |
| One-shot, no hint | 25.5% | 61.5% | 13.0% |
| One-shot, no hint, dictionary | 28.1% | 54.5% | 17.3% |
| Agent, no hint | 34.6% | 57.1% | 8.2% |
| Agent, no hint, dictionary | 38.5% | 49.4% | 12.1% |
| Reasoning one-shot, no hint | 45.5% | 46.8% | 7.8% |
| Reasoning one-shot, no hint, dictionary | **55.0%** | **38.5%** | 6.5% |

- **Removing the hint** costs about 14 points of accuracy for each setup on the original key and raises
  silent errors to 50-65%; visible errors fall or barely change. The model does not fail more loudly without the
  information it needs; it fails more quietly.
- **The data dictionary** (BIRD's description of every column, which this project had not used until
  13 November; `docs/extension3_plan.md`) has small effects that do not replicate across the two halves
  of the benchmark. Without hint and on the original key, it moved silent errors to visible ones on the
  test databases (one-shot: silent 64.5% to 57.1%, CI of the change -13.0 to -2.2) but not on the
  development databases. For reasoning one-shot without hint, it raised accuracy on the corrected key
  from 45.5% to 55.0% on the test databases, but only from 53.4% to 54.1% on the development databases.
  It is reported as a possible effect, not an established one.
- The best realistic setup found, reasoning mode with the dictionary and no hint, is still silently wrong
  on 38.5% of the test questions (41.7% on the development databases).

## 8. Knowing when to answer

**Signals.** For every answer that ran, 21 features are computed without access to the reference:
- agreement with five further attempts at temperature 0.7 (how many return the same result, how many
  distinct results, how many fail) and with the one-shot answer;
- the model's own verdict: it is shown the question, the query and the first rows of the result, and
  states whether the query is correct;
- the shape of the result and of the query (empty result, single value, rows, columns, NULLs,
  duplicates, joins, subqueries, LIMIT, length, use of the hint's terms);
- for the agent, its trace (steps, failed trial queries, value look-ups).

A logistic regression fitted on the development answers turns them into a probability of being right.
Four thresholds, chosen on the development databases (leaving one database out at a time) to answer
about 20%, 30%, 40% and 50% of the questions, are frozen and applied once to the test databases. The
heaviest features are agreement with the five attempts, an empty result (against), the model's verdict
and use of the hint's terms.

**Main result** (agent version 2, original key, test databases): AUROC 0.83 (CI 0.78 to 0.89).

| Frozen threshold | Questions answered | Wrong among answers given |
|---|---|---|
| Answers everything that runs | 90% | 46.9% |
| "20%" | 27.7% | **12.5%** (8 of 64; CI 5-22) |
| "30%" | 38.5% | 16.9% (15 of 89; CI 10-25) |
| "40%" | 45.9% | 22.6% (24 of 106; CI 14-31) |
| "50%" | 55.0% | 26.8% (34 of 127; CI 19-35) |

At the "20%" threshold the agent keeps 56 of its 110 correct answers and lets through 8 of its 97 silent
errors. The same recipe gives AUROC 0.84 for the one-shot query and for agent version 1.

**Everywhere else it was tested** (test databases, "20%" threshold unless stated):

| Answers checked | Abstention model | AUROC | Answered | Wrong among answers given (all answers that ran) |
|---|---|---|---|---|
| Agent, corrected key | frozen main model | 0.83 (0.77-0.89) | 29.9% | 11.6% (40.4%) |
| Reasoning agent, original key | frozen main model, inexpensive signals | 0.80 (0.74-0.86) | 27.6% | 9.4%, 6 of 64 (42.8%) |
| Reasoning agent, original key | refitted with reasoning signals | 0.79 (0.73-0.85) | 11.7% | 18.5%, 5 of 27 (42.8%) |
| Reasoning agent, corrected key | frozen main model, inexpensive signals | 0.73 (0.66-0.80) | 30.7% | 11.3% (28.8%) |
| Reasoning agent, corrected key | refitted with reasoning signals | 0.80 (0.73-0.86) | 13.0% | 6.7%, 2 of 30 (28.8%) |
| Agent, no hint, original key | refitted without hint | 0.81 (0.75-0.87) | 19.0% | 29.5%, 13 of 44 (62.7%) |
| Agent, no hint, original key | frozen main model (fitted with hints) | 0.79 (0.73-0.85) | 24.2% | 32.1% (62.7%) |
| Reasoning one-shot, no hint, dictionary | refitted | 0.81 (0.75-0.87) | 18.6% | 23.3%, 10 of 43 (52.6%) |

- **The ranking transfers**: to unseen databases, to the corrected key, to a stronger model it was not
  fitted on, and to questions without hint.
- **Expensive signals did not pay.** For the reasoning agent, five attempts and a self-judgement with
  reasoning (several hours of GPU time) gave no better ranking than the inexpensive signals.
- **Without the hint the reduction is large but the level is not safe**: about 30% of the answers given
  are still wrong.
- **Cost:** six further model calls per question, and most questions go unanswered. In this mode the
  system handles the questions it is confident about and passes the rest to a person.

**No single signal is sufficient.** On the development databases, agreement with the five attempts alone
reaches AUROC 0.66-0.73 depending on the setup, and the model's own verdict 0.59-0.70.

**Reasoning makes the self-judgement more lenient.** On the same 229 answers of the reasoning agent (test
databases), the verdict given without reasoning flags 53% of the wrong answers and approves 85% of the
right ones; the verdict given with reasoning flags 23% of the wrong answers and approves 84% of the right
ones (development databases: 28% and 90%). Wrong answers are typically approved with a stated confidence
of 100. When it does object, its reasons are specific (for example, "counts examination records instead
of distinct patients"), so this is not a parsing failure. This is the opposite of the trend reported for
large models judging another model's queries (section 13).

## 9. Voting

| Test databases, original key | Correct | Silent errors | Visible errors |
|---|---|---|---|
| One-shot | 38.5% | 42.4% | 19.0% |
| Vote of six | 40.3% | 45.9% | 13.9% |
| Reasoning one-shot | 55.8% | 37.7% | 6.5% |
| Reasoning, vote of six | 60.6% | 39.4% | 0.0% |

Voting gains 1.7 points without reasoning (4 questions fixed, none broken) and 4.8 with reasoning
(CI 1.3 to 8.2), in line with published results. Silent errors do not fall: voting mostly replaces a
failing answer with one that runs.

## 10. Reproducibility

The one-shot baseline was run a second time on the test databases, unchanged. It produced the same
query, and therefore the same outcome, for all 231 questions. Run-to-run variation does not contribute to
the uncertainty of the results; the intervals reflect the sampling of questions only.

## 11. How reliable is a "wrong" answer?

Execution accuracy trusts the reference query. The confident answers scored wrong were read one by one
by a language model (Claude): a single reader, not a domain expert
([docs/benchmark_reading.md](docs/benchmark_reading.md)).

- Development databases, 9 most confident "wrong" answers: about 5 real mistakes, 3 debatable references,
  1 misspelled hint.
- Test databases, the 8 "wrong" answers kept at the "20%" threshold: 2 clear agent mistakes, 1 answer
  correct but rounded, 1 ambiguous question where the agent departed from the hint, 4 debatable
  references or questions. Under the corrected key, 4 of the 8 are scored correct (section 6).

The corrected key confirms the reading on the cases it covers, and is now the second answer key of this
report. Neither key is perfect: the corrected one keeps the original's ambiguities in the wording of
most questions.

## 12. Predictions registered before the runs

| Step (plan) | # | Prediction | Result | Held? |
|---|---|---|---|---|
| Main test (`test_plan.md`) | T1 | Agent within 5 points of the one-shot query | +9.1 points | **No** |
| | T2 | Silent errors above 40% for both | 42.4%, 42.0% | Yes |
| | T3 | Abstention AUROC above 0.65 | 0.83 | Yes |
| | T4 | At "20%", error among answers given at least 15 points below all | 12.5% vs 46.9% | Yes |
| | T5 | That threshold answers 10-35% of questions | 27.7% | Yes |
| Stronger setups (`variants_plan.md`) | 1 | Reasoning and code model beat 38.5% | 55.8%, 53.2% | Yes |
| | 2 | Silent errors above 30% for every variant | 28.1% for code one-shot | **No** |
| | 3 | Reasoning agent within 5 points of reasoning one-shot | 56.7% vs 55.8% | Yes |
| | 4 | Its silent errors above 35% | 42.4% | Yes |
| | 5 | Frozen abstention model on reasoning agent: AUROC above 0.65 | 0.80 | Yes |
| | 6 | At "20%", error among answers given at most 27.8% | 9.4% | Yes |
| | 7 | That threshold answers 10-50% | 27.6% | Yes |
| Step 8 (`extension2_plan.md`) | 8 | Refitted model with reasoning signals: AUROC above 0.65 | 0.79 | Yes |
| | 9 | At "20%", at least 15 points below all | 18.5% vs 42.8% | Yes |
| | 10 | That threshold answers 10-35% | 11.7% | Yes |
| | 11 | Voting without reasoning changes accuracy by less than 5 points | +1.7 | Yes |
| | 12 | Same with reasoning | +4.8 | Yes |
| | 13 | No hint lowers accuracy for all three setups | yes, all three | Yes |
| | 14 | No hint: silent errors above visible errors for all three | yes, all three | Yes |
| Dictionary (`extension3_plan.md`) | 15 | Without hint, the dictionary raises accuracy (one-shot, agent) | +0.4, +2.1 points | Yes (marginally) |
| | 16 | It recovers less than half of the hint's value (one-shot below 31.2%) | 24.2% | Yes |
| | 17 | Silent errors above 35% in every dictionary setup | 39.0-57.1% | Yes |
| Corrected key (`extension4_plan.md`) | 18 | Rerun gives the same outcome on at least 95% of questions | 100% | Yes |
| | 19 | Corrected key: agent beats one-shot, silent errors within 5 points | +12.6; -3.0 | Yes |
| | 20 | Corrected key: reasoning agent's silent errors above 30% | 28.6% | **No** |
| | 21 | Corrected key: frozen model AUROC above 0.65, at "20%" 15 points below all | 0.83; 11.6% vs 40.4% | Yes |
| No hint (`extension5_plan.md`) | 22 | Refitted model without hint: AUROC above 0.65 | 0.81 | Yes |
| | 23 | At "20%", at least 15 points below all | 29.5% vs 62.7% | Yes |
| | 24 | Frozen main model on no-hint answers: AUROC above 0.65 | 0.79 | Yes |
| | 25 | Best realistic setup, at "20%": fewer than 25% wrong | 23.3% | Yes |

27 of 30 held. The three failures are informative: tools helped more than expected (T1), the code model
had fewer silent errors than expected (2, with the caution of section 5), and reasoning reduced silent
errors more than expected once the answer key was corrected (20).

## 13. Related work, and what this project adds

- **Accuracy on Mini-Dev.** The benchmark's own table reports 38.0% for GPT-3.5-turbo, 47.8% for GPT-4
  and 58.0-63.0% for GPT-4-class models inside a specialised pipeline (TA-SQL). The local 8B model here
  reaches 38.5% in one shot, 47.6% as an agent and 60.6% with reasoning and voting (original key). Small
  models fine-tuned for SQL report 57-67% on the larger, easier BIRD development set (SLM-SQL, arXiv
  2507.22478); this project uses no fine-tuning.
- **Selective prediction.** "What Predicts Correctness in Text-to-SQL?" (arXiv 2607.06799) finds
  inexpensive signals weak on their own (AUROC 0.61-0.68), large LLM judges stronger (0.72-0.78), and two
  judges from different providers best (0.82; 27% coverage at 24% selective risk). Here, inexpensive
  signals are equally weak alone, but combined they reach 0.79-0.84 on unseen databases without any large
  model. The setups differ (benchmarks, generators, answer keys), so this is a comparable result, not a
  better one. That study also concludes that correctness signal lives in reasoning-based judges; for a
  small model judging itself, reasoning made the judgement worse.
- **Benchmark errors.** Jin et al. (VLDB 2026) and "Certified Against Which Oracle?" (arXiv 2609.25938)
  show that reference answers are often wrong. This project reports both answer keys and shows that a
  conclusion can reverse between them.
- **Abstention as a metric.** TrustSQL (arXiv 2403.15879) scores systems with a penalty for wrong
  answers, so that abstaining beats guessing.

What this project adds: a complete local system (8 GB GPU, no API) measured on held-out databases with 30
predictions registered in advance; the decomposition of every result into correct, silent and visible
errors, which shows that tools convert visible errors into silent ones while reasoning (on a corrected
key) reduces them; the evidence that inexpensive signals, combined, give a useful abstention model that
transfers to new databases, a stronger model, a corrected key and questions without hint; and the
observation that reasoning makes a small model's self-judgement more lenient.

## 14. What was not tried, and why

| Not tried | Reason | Consequence |
|---|---|---|
| Fine-tuning on BIRD's training questions | A separate project (planned) | Accuracy figures are those of off-the-shelf models. |
| Examples in the prompt; selecting the relevant tables; many candidates with selection | Accuracy techniques outside the question asked | Accuracy is not the best obtainable with these models. |
| Larger models | 8 GB of GPU memory | All figures are specific to models of 7-8B parameters. |
| Other benchmarks (for example Spider) | Scope | All figures are specific to BIRD Mini-Dev. |
| Abstention with reasoning signals without the hint | About 25 hours of GPU time; the inexpensive signals already matched the expensive ones | Untested. |
| The fully rewritten benchmark (Arcwise-Plat, which also rewrites ambiguous questions and fixes schemas) | It changes the inputs of most questions and breaks comparability with published work | The corrected key used here keeps most original ambiguities. |
| Repeated runs of every setup | One repetition gave identical queries (section 10) | None expected. |

## 15. Costs

Median GPU time per question on the test databases: one-shot 4 s, agent 13 s, reasoning one-shot 25 s,
reasoning agent 49 s. The abstention model adds five attempts and one self-judgement per question (about
6 model calls; with reasoning, about 3 minutes per question). Everything runs on one laptop GPU with
8 GB of memory.

## 16. Limits

- **Small samples.** 231 test questions on 5 databases; the threshold results rest on 27 to 71 answers,
  with wide intervals. Questions from the same database are not independent, which the intervals ignore.
- **Answer keys.** Both are imperfect. The original has errors in about half of its questions; the
  corrected one fixes the reference queries but keeps most ambiguities in the questions.
- **Late additions.** The data dictionary and the corrected answer key were added after the main
  experiments, when listing what the benchmark provides and what published work uses. Both were run
  with their own plans and predictions, and the earlier conclusions they change are stated as changed.
- **One benchmark, small models,** and, for most experiments, a hint a real user would not give.
- **Abstention is not safety.** Even at its strictest threshold, 7-30% of the answers given are wrong
  depending on the setting, and most questions are declined.
- **The code model** may have seen the benchmark's conventions in training (section 5).
- **The agreement signal is strict about format.** Two results agree only if they are identical, so an
  attempt that returns the same information with one column more or fewer counts as disagreeing. On the
  development databases, 10 of the agent's 118 answers with low agreement were such format mismatches,
  and 7 of them were correct answers that the checker would hold back. Comparing only the columns two
  results share is left for future work: the problem was noticed in the live demo, after all results
  were known, and changing a signal now would mean refitting every abstention model.

## 17. Reproduce

Requirements: Python 3.10+, `numpy`, Ollama with `qwen3:8b` (and `qwen2.5-coder:7b` for section 5), the
BIRD Mini-Dev archive unpacked under `data/raw/minidev/`, and the Arcwise-Plat-SQL file under
`data/raw/arcwise/`.

```bash
python scripts/check_gold.py                          # the reference queries run and are stable
python scripts/run_baseline.py --split dev            # one-shot query
python scripts/run_agent.py --version 2 --split dev   # the agent
python scripts/run_samples.py --split dev             # five attempts per question
python scripts/run_judge.py --source agent2 --split dev
python scripts/extract_features.py --split dev
python scripts/fit_abstention.py --source agent2      # model and thresholds, development databases
# the same commands with --split test, then:
python scripts/fit_abstention.py --source agent2 --apply
python scripts/test_summary.py                        # section 4 and 8
python scripts/variants_summary.py                    # sections 5 and 7
python scripts/prepare_fixed.py                       # section 6, carry-over to the corrected key
python scripts/fixed_summary.py                       # sections 5-8, both answer keys
python scripts/voting.py                              # section 9
python scripts/check_memorization.py                  # section 5
```

Variants are selected with environment variables, combined as needed: `SQLAGENT_THINK=1` (reasoning
mode), `SQLAGENT_MODEL=qwen2.5-coder:7b`, `SQLAGENT_NOHINT=1`, `SQLAGENT_DESCRIBE=1` (data dictionary),
`SQLAGENT_DATA=fixed` (corrected key) and `SQLAGENT_TAG=<name>` (keeps result files apart).

Every figure in this report is in `results/summary_test.json`, `results/summary_variants.json`,
`results/summary_fixed.json`, `results/voting*.json`, `results/abstention_*.json` or
`results/memorization_*.json`.
