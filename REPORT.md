# Silent errors in a local text-to-SQL agent: how often, and can the agent tell?

## Summary

A language model that answers data questions by writing SQL can fail in two ways. The query can crash,
which the user sees. Or the query can run and return a wrong result, which nobody sees. This project
measures the second kind, the **silent error**, for a small model running on a laptop, and tests whether
the system can learn when not to answer.

On five databases that were never used for development (231 questions from BIRD Mini-Dev):

1. **Silent errors are the main failure.** A one-shot query from Qwen3-8B is correct 38.5% of the time,
   silently wrong 42.4% and fails visibly 19.0%.
2. **Tools raise accuracy but not reliability.** An agent that can look at the data and test its query
   reaches 47.6% correct (+9.1 points, 95% CI 3.9 to 14.3). Its silent errors stay at 42.0%: the agent
   repairs some wrong answers, but most of the failed queries it gets to run return a wrong result.
3. **Abstention works, at a price.** A small model built on 21 inexpensive signals ranks the agent's
   answers by how likely they are to be right (AUROC 0.83 on the unseen databases). At a threshold fixed
   in advance, the agent answers 27.7% of the questions and 12.5% of those answers are wrong (8 of 64,
   CI 5 to 22), against 46.9% when it answers everything. It costs six extra model calls per question.
4. **Stronger setups show the same pattern.** The strongest setup tested, the agent with the model's
   reasoning mode, reaches 56.7% correct and almost never fails visibly (0.9%), but its silent errors
   are exactly those of the plain one-shot query: 42.4%. Compared with that query it has 42 more correct
   answers, 42 fewer failed queries, and the same 98 silent errors.

The plan, the agent, the abstention model, its thresholds and five predictions were committed to git
before the test databases were opened. Four predictions held and one failed. Both are reported.

This is a measurement on one benchmark with one family of small models. It is not a new method, and
section 9 places it within existing work.

## 1. Terms

- **Text-to-SQL:** turning a question in plain language into a SQL query.
- **Execution accuracy:** an answer counts as correct when running the generated query gives the same
  result as running the benchmark's reference query.
- **Silent error:** the query runs and its result differs from the reference. **Visible error:** the
  query fails to run.
- **Abstention** (also called selective prediction): the system is allowed to say "I am not sure" instead
  of answering. **Coverage** is the share of questions it does answer.
- **AUROC:** how well a score separates right answers from wrong ones. 0.5 is chance, 1.0 is perfect.

## 2. Setup

- **Benchmark:** [BIRD Mini-Dev](https://github.com/bird-bench/mini_dev) (CC BY-SA 4.0). Each item has a
  question in English, a short hint, a reference SQL query and a SQLite database. The file contains 498
  distinct questions on 11 databases (two questions are listed twice).
- **Split by database, fixed before any result:** 6 development databases (266 questions) and 5 test
  databases (232 questions, 231 scorable: one reference query does not run in this environment). No
  database is on both sides, so the test measures behaviour on schemas the system was not built on.
- **Scoring:** BIRD's rule, results compared as sets of rows. Each answer is **correct**, a **silent
  error** or a **visible error**. The agent may also fail to give a final query within its step limit
  (1 question in 231).
- **Model and hardware:** Qwen3-8B served by Ollama on a laptop GPU with 8 GB of memory, temperature 0,
  reasoning mode off for the main experiment.
- **Protocol:** everything was developed on the development databases. The code, prompts, abstention
  model and thresholds were committed (`2f24e80`) together with five predictions
  ([docs/test_plan.md](docs/test_plan.md)). The test databases were then run once.
- **Intervals:** 95% bootstrap intervals over questions (2,000 resamples). Paired comparisons use an
  exact sign test.

## 3. Methods compared

| Method | What it does |
|---|---|
| One-shot baseline | The model receives the schema, the question and the hint, and writes one query. |
| Agent, version 1 | Up to 6 steps. At each step the model can look up the real values of a column, run a trial query and see its first rows or its error message, or give its final query. |
| Agent, version 2 | Version 1 plus three rules derived from its failures on the development databases: values used in a filter must be checked against the data; a final query that only restates constants is refused; a final query that fails or returns nothing is sent back once. |

## 4. Results on the test databases

| | Correct | Silent errors | Visible errors |
|---|---|---|---|
| One-shot baseline | 38.5% (33-45) | 42.4% (36-49) | 19.0% (14-24) |
| Agent, version 1 | 44.2% (38-51) | 45.5% (39-52) | 10.4% (7-15) |
| Agent, version 2 | **47.6%** (41-54) | **42.0%** (36-48) | 10.0% (6-14) |

- **The tools help accuracy.** Version 2 answers correctly 32 questions the baseline got wrong and loses
  11 it got right: +9.1 points (CI 3.9 to 14.3, sign test p = 0.002).
- **They do not reduce silent errors.** Question by question, the agent corrects 24 of the baseline's
  silent errors. But of the 44 queries that failed for the baseline, 18 now run and return a wrong
  result, and only 8 become correct. Another 10 answers that were correct become silently wrong. The
  total barely moves: 98 silent errors, then 97.
- **The size of the gain depends on the databases.** On the development databases the same agent gained
  3.8 points (35 fixed, 25 broken, CI -1.9 to 9.8), which chance could explain. The prediction for the
  test side was therefore "no clear gain", and it failed.

## 5. Knowing when to answer

For every answer that ran, 21 features are computed without access to the reference:

- **Agreement.** The question is answered five more times, independently, at temperature 0.7. Features:
  how many of these attempts return the same result as the answer, how many distinct results they give,
  how many fail, and whether the one-shot answer agrees.
- **Self-judgement.** The model is shown the question, the query and the first rows of the result, and
  states whether the query is correct.
- **Shape of the result and of the query.** Empty result, single value, number of rows and columns,
  NULLs, duplicates, joins, subqueries, LIMIT, length, and how much of the hint's wording the query uses.
- **Trace of the agent.** Steps taken, failed trial queries, value look-ups.

A logistic regression fitted on the development answers turns the features into a probability of being
correct. The largest weights go to agreement with the five attempts, an empty result (negative), the
model's own verdict and use of the hint's terms. Four thresholds were set on the development side, to
answer about 20%, 30%, 40% and 50% of the questions, and frozen.

| Agent version 2, frozen threshold | Questions answered (test) | Wrong among answers given (test) | Same, development databases |
|---|---|---|---|
| Answers everything that runs | 90% | 46.9% | 54.1% |
| "20%" threshold | 27.7% | **12.5%** (8 of 64; CI 5-22) | 22.6% |
| "30%" threshold | 38.5% | 16.9% (15 of 89; CI 10-25) | 23.8% |
| "40%" threshold | 45.9% | 22.6% (24 of 106; CI 14-31) | 34.0% |
| "50%" threshold | 55.0% | 26.8% (34 of 127; CI 19-35) | 36.1% |

(Development figures are computed leaving one database out at a time.)

- **The ranking transfers to unseen databases:** AUROC 0.83 (CI 0.78 to 0.89), against 0.76 on the
  development side.
- **In counts:** at the "20%" threshold the agent keeps 56 of its 110 correct answers and lets through 8
  of its 97 silent errors.
- **No single signal is sufficient** (development databases): agreement alone reaches AUROC 0.74,
  self-judgement 0.64. The model approves three correct answers in four but rejects only half of the
  wrong ones, almost always with a stated confidence of 100.
- **The result does not depend on the tools.** The same recipe, fitted separately for the one-shot
  baseline and for version 1, gives AUROC 0.84 and 0.84 on the test databases. At their "20%"
  thresholds, 19% and 18% of the answers given are wrong.
- **Cost.** Six further model calls per question (five attempts and one judgement), and most questions
  receive no answer. In this mode the system handles the questions it is confident about and passes the
  rest to a person.

## 6. Predictions registered before the test run

| # | Prediction | Result | Held? |
|---|---|---|---|
| 1 | The agent is within 5 points of the baseline | +9.1 points | **No** |
| 2 | Silent errors above 40% for both | 42.4% and 42.0% | Yes |
| 3 | The abstention model keeps its ranking ability: AUROC above 0.65 | 0.83 | Yes |
| 4 | At the "20%" threshold, wrong answers at least 15 points below the rate for all answers | 12.5% against 46.9% | Yes |
| 5 | That threshold answers between 10% and 35% of the questions | 27.7% | Yes |

## 7. Extension: stronger setups

After the main test, one further question was asked, with its own plan and two predictions committed
before the runs ([docs/variants_plan.md](docs/variants_plan.md), `6e29322`, with an addendum for the
agent with reasoning mode in `e9c3dfb`): **does a stronger setup reduce the silent errors, or only the
visible ones?** Prompts, agent and scoring are unchanged and nothing was tuned on these runs, so both
halves of the benchmark are reported where they were run. Each setup was run once.

- **Reasoning mode:** the same Qwen3-8B, allowed to reason before it writes the query (one-shot, and as
  agent version 2 on the test databases only, because of its running time).
- **Code model:** Qwen2.5-Coder 7B, a model of similar size trained for code (one-shot, and as agent
  version 2).

| Setup | Correct (test) | Silent errors (test) | Visible errors (test) | Correct / silent / visible (development) | Median time per question |
|---|---|---|---|---|---|
| Qwen3-8B one-shot (main baseline) | 38.5% | 42.4% | 19.0% | 38.3 / 45.5 / 16.2 | 4 s |
| Qwen3-8B agent version 2 (main) | 47.6% | 42.0% | 10.0% | 42.1 / 49.6 / 8.3 | 13 s |
| Qwen3-8B one-shot, reasoning mode | 55.8% (49-62) | 37.7% (32-44) | 6.5% (4-10) | 54.1 / 39.1 / 6.8 | 25 s |
| Qwen3-8B agent version 2, reasoning mode | **56.7%** (50-64) | 42.4% (36-49) | 0.9% (0-2) | not run | 49 s |
| Qwen2.5-Coder 7B one-shot | 53.2% (47-59) | 28.1% (22-34) | 18.6% (14-24) | 48.5 / 39.1 / 12.4 | 3 s |
| Qwen2.5-Coder 7B agent version 2 | 51.1% (45-58) | 39.4% (33-46) | 8.2% (5-12) | 37.6 / 51.1 / 10.2 | 14 s |

**Reasoning mode, in one shot, gives the largest and most consistent gain:** +17.3 points on the test databases (CI
11.7 to 22.9; 49 questions fixed, 9 broken) and +15.8 on the development databases. It corrects many
silent errors (33 on the test side), but 21 of the 44 queries that used to fail now run and return a
wrong result. Net change in silent errors: -4.8 points (CI -12.1 to +2.2). They remain at 38-39% on
both halves.

**Adding the tools to reasoning mode changes almost nothing in accuracy, and moves errors from visible to
silent.** The agent with reasoning mode is correct on 56.7% of the test questions, 0.9 points above the
reasoning one-shot run (19 fixed, 17 broken, CI -4.3 to +6.1). Its visible errors almost disappear (2
questions in 231), but of the 15 queries that failed in the one-shot run, 8 now return a wrong result
and 7 a correct one, and 16 correct answers become silently wrong. Its silent-error rate, 42.4%, is the
same as the plain one-shot baseline's. This is the clearest instance of the pattern below. It took 4.8
hours of GPU time, with a median of 49 s per question.

**The code model's one-shot result is less consistent, and should be read with care.** It gains 14.7
points on the test side and 10.2 on the development side. Its silent errors fall to 28.1% on the test
databases but stay at 39.1% on the development databases. Section 7.1 gives a reason for caution.

**The agent loop did not help the code model.** Compared with its own one-shot run, it lost 10.9 points
on the development databases (CI -16.5 to -5.6) and 2.2 on the test databases (CI -7.4 to +3.0), and its
silent errors rose by 12 and 11 points. The agent's prompts and rules were written for Qwen3; this run
shows that they do not transfer unchanged to another model.

**One pattern is common to every setup.** Whenever a change makes a failing query run, the new answer is
wrong at least as often as it is right (18 wrong against 8 right for the Qwen3 agent, 21 against 16 for
reasoning mode, 16 against 13 for the code-model agent, 8 against 7 for the agent added to reasoning
mode, on the test databases). Removing visible errors is therefore not the same as removing errors:
part of them become invisible.

| # | Prediction for the extension | Result (test) | Held? |
|---|---|---|---|
| 1 | Both variants give more correct answers than the main baseline (38.5%) | 55.8% and 53.2% | Yes |
| 2 | Silent errors stay above 30% for every variant | 37.7%, 39.4%, and 28.1% for the code model one-shot | **No** (fails for one of three) |
| 3 | The agent with reasoning mode is within 5 points of the reasoning one-shot run (50.8% to 60.8%) | 56.7% | Yes |
| 4 | Its silent errors stay above 35% | 42.4% | Yes |

Predictions 3 and 4 were added, and committed, after the other variants were known and before this run.

### 7.1 Has the code model seen this benchmark?

BIRD is public and widely used for training and evaluating code models, so a model may have seen its
reference queries. A direct test is not possible from outside, but an indirect one is: the reference
queries have a recognisable style (tables renamed `T1`, `T2` in 84% of them).
`scripts/check_memorization.py` compares each generated query with its reference.

| Test databases | Uses the `T1` style | Similarity to the reference above 0.9 | Identical to the reference |
|---|---|---|---|
| Reference queries | 84% | | |
| Qwen3-8B one-shot | 0% | 6.5% | 2.2% |
| Qwen3-8B one-shot, reasoning mode | 0% | 5.4% | 2.7% |
| Qwen3-8B agent version 2, reasoning mode | 0% | 4.8% | 2.2% |
| Qwen3-8B agent version 2 | 0.4% | 4.8% | 2.2% |
| Qwen2.5-Coder 7B one-shot | **39%** | **19%** | 5.6% |

On the development databases the code model uses the `T1` style in 62% of its queries. This shows that
the code model has learned the conventions of this family of benchmarks. It does not show that it
memorised these particular questions, and it does not explain its whole gain. It is the reason its
figures are reported as an upper bound and kept out of the headline. The reasoning-mode results show no
such sign.

## 8. How reliable is the benchmark's "wrong"?

Execution accuracy trusts the reference query. The answers the abstention model was most confident
about and that were scored wrong were read one by one. The reading was done by a language model (Claude), not by a domain expert, and by a single reader.

- **Development databases, 9 most confident "wrong" answers:** about 5 real mistakes, 3 cases where the
  reference is debatable, 1 caused by a misspelled value in the hint.
- **Test databases, the 8 "wrong" answers kept at the "20%" threshold**
  ([docs/benchmark_reading.md](docs/benchmark_reading.md)): 2 clear mistakes by the agent (an integer
  division; a filter value written with the wrong capital letter), 1 answer that is numerically right but
  rounded to two decimals, 1 ambiguous question where the agent departed from the hint, and 4 cases
  where the reference is debatable (for example it counts rows where the question asks for users, or
  adds a join the question does not call for).

Two consequences. The true error rate among confident answers is probably below the measured 12.5%, and
the measured silent-error rates in general are somewhat overstated. And the measured rates cannot be
pushed to zero on this benchmark by any method, which published work also reports (arXiv 2609.25938).
A reading of a larger sample is listed as future work; no figure in this report is adjusted for it.

## 9. Related work, and what this project adds

- **TrustSQL** (arXiv 2403.15879) scores text-to-SQL systems with a penalty for wrong answers, so that
  abstaining is better than guessing.
- **A selective-prediction study** (arXiv 2607.06799) compares confidence signals and finds inexpensive
  ones weak on their own (AUROC 0.61 to 0.68) and a large model used as judge stronger (0.72 to 0.78).
- **"Certified Against Which Oracle?"** (arXiv 2609.25938) documents errors in the benchmarks' reference
  answers.
- **An on-premise study** (arXiv 2606.29733) reports about 39% execution accuracy on BIRD for an open
  model of this size, and little gain from voting between attempts.

The question is therefore not new. This project contributes a complete local system (no API, 8 GB GPU)
measured on held-out databases with predictions registered in advance; the observation that tools and
reasoning convert visible errors into silent ones, to the point where the strongest setup has no fewer
silent errors than the weakest; and the result that inexpensive signals, weak one by
one, reach a useful ranking when combined, without a large judge model.

## 10. What was not tried, and why

| Not tried | Reason | Consequence for the conclusions |
|---|---|---|
| The agent with reasoning mode on the development databases | About 5 hours of GPU time; nothing was to be tuned on it | Its result rests on the test databases only (231 questions). |
| The abstention model on the stronger setups | It needs five extra attempts and one judgement per answer, for each setup (with reasoning mode, about 20 hours for all questions) | Abstention is demonstrated for Qwen3 without reasoning only. Whether it ranks the answers of a stronger setup equally well is untested. |
| Using the five attempts to choose the answer (voting) | The attempts were used only as a signal, to keep the answer and its confidence separate | A voted answer might be more accurate. Published results suggest a small gain. |
| Examples in the prompt; sending only the relevant tables | Standard accuracy techniques, outside the question asked here | Accuracy figures are those of a plain prompt, not the best obtainable. |
| Fine-tuning | The project measures an off-the-shelf local model | Same as above. |
| Larger models; other benchmarks; questions without hints | 8 GB of GPU memory; scope | All figures are specific to this model size, to BIRD and to questions that come with a hint. |
| Repeated runs | Time | Each setup was run once. Run-to-run variation is not measured; the intervals cover the sampling of questions only. |

## 11. Limits

- **Small samples.** 231 test questions on 5 databases. The 12.5% rests on 64 answers and its interval
  runs from 5% to 22%. Questions from the same database are not independent, which the intervals ignore.
- **One benchmark, one scoring rule, imperfect references** (section 8).
- **The hint.** Each question comes with a hint written by the benchmark's authors. A real user would
  not provide one, so real accuracy would be lower.
- **12.5% is still too high** for decisions that matter, and it is obtained by declining most questions.
- **The abstention features were designed on the development databases.** They transferred to the test
  databases here; other schemas or other models may behave differently.
- **Code-model figures** may be inflated by prior exposure to the benchmark (section 7.1).

## 12. Reproduce

```bash
pip install -r requirements.txt                    # numpy; the models run through Ollama (qwen3:8b)
python scripts/check_gold.py                       # the reference queries run and are stable
python scripts/run_baseline.py                     # one-shot baseline, development databases
python scripts/run_agent.py --version 2
python scripts/run_samples.py
python scripts/run_judge.py --source agent2
python scripts/extract_features.py
python scripts/fit_abstention.py --source agent2   # fits the abstention model and its thresholds
# the same commands with --split test, then:
python scripts/fit_abstention.py --source agent2 --apply
python scripts/test_summary.py                     # results/summary_test.json
python scripts/variants_summary.py                 # results/summary_variants.json (section 7)
python scripts/check_memorization.py               # results/memorization_test.json (section 7.1)
```

The variants are run with environment variables, for example `SQLAGENT_THINK=1 SQLAGENT_TAG=_think` or
`SQLAGENT_MODEL=qwen2.5-coder:7b SQLAGENT_TAG=_coder` before `run_baseline.py`.

Every figure in this report is in `results/summary_test.json`, `results/summary_variants.json`,
`results/abstention_*.json` or `results/memorization_*.json`.
