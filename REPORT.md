# When a local data agent is wrong without warning, can it tell?

**In short:** a local model (Qwen3-8B on a laptop GPU) that answers data questions by writing SQL is right
less than half the time, and most of its failures are silent: the query runs and returns a wrong result.
Giving the model tools raised the share of correct answers from 39% to 48% on databases it had never
seen, but left the silent errors at 42%. A small model that combines 21 cheap signals lets the agent
choose when to answer: at a cut-off fixed in advance, it answers 28% of the questions and 12.5% of those
answers are wrong (95% CI 5-22%), against 47% for all its answers. Five predictions were written and
committed before the test databases were opened; four held and one failed.

All numbers below are from the **5 test databases** (231 scorable questions) unless stated. Everything was
built and chosen on 6 other databases (266 questions).

## Setup

- **Benchmark:** [BIRD Mini-Dev](https://github.com/bird-bench/mini_dev) (CC BY-SA 4.0): questions in English
  with a hint and a reference query, on 11 SQLite databases. The file lists two questions twice: 498
  distinct questions. One test question is left out because its reference query does not run here.
- **Split by database**, before any result: 6 development databases, 5 test databases. A database is never
  on both sides, so the test measures behaviour on a schema the agent was not tuned on.
- **Scoring:** BIRD's rule. An answer is correct when its result equals the reference result as a set of
  rows. Every answer falls in one of three groups: **correct**, **silent error** (the query runs, the
  result is wrong: nothing warns the user) or **visible error** (the query fails).
- **Model:** Qwen3-8B through Ollama, on an 8 GB laptop GPU, reasoning mode off, temperature 0.
- **Discipline:** the agent, the prompts, the abstention model and its cut-offs were committed to git
  (`2f24e80`) with five predictions ([docs/test_plan.md](docs/test_plan.md)) before the test run, which
  was done once.

## The three methods

| Method | What it does |
|---|---|
| One-shot baseline | The model sees the schema, the question and the hint, and writes one query. |
| Agent, version 1 | Up to 6 steps: look up real values of a column, run a trial query and see its first rows or its error, then give the final query. |
| Agent, version 2 | Same, plus three rules found on the development databases. Values must be checked against the data; a final query that only restates numbers is refused; a final query that fails or returns nothing is sent back once. |

## Results on the test databases

| | Correct | Silent errors | Visible errors |
|---|---|---|---|
| One-shot baseline | 38.5% (33-45) | 42.4% (36-49) | 19.0% (14-24) |
| Agent, version 1 | 44.2% (38-51) | 45.5% (39-52) | 10.4% (7-15) |
| Agent, version 2 | **47.6%** (41-54) | **42.0%** (36-48) | 10.0% (6-14) |

(95% bootstrap intervals in brackets.)

- **The tools help.** Version 2 fixes 32 questions the baseline got wrong and breaks 11 it got right:
  +9.1 points (CI 3.9-14.3, sign test p = 0.002).
- **They do not reduce the silent errors.** The gain comes from queries that used to fail. Four answers in
  ten are still wrong with no warning, with or without tools.
- **The gain depends on the databases.** On the development databases the same agent gained 3.8 points
  (35 fixed, 25 broken), a difference chance could explain. We had predicted the same on the test side,
  and that prediction failed.

## Knowing when to answer

For every answer that ran, 21 features are computed without knowing the truth:

- **Agreement:** the same question is answered five more times, independently (temperature 0.7); how many
  attempts return the same result as the answer; whether the one-shot answer returns it too.
- **Self-judgement:** the model is shown the question, the query and the first rows, and says whether the
  query is correct.
- **Shape of the result and of the query:** empty result, a single value, number of columns, NULLs,
  duplicates, joins, LIMIT, length, how much of the hint's wording the query uses.
- **What the agent did:** steps, failed trial queries, value look-ups.

A logistic regression fitted on the development answers turns them into a probability of being right.
The heaviest features are agreement with the five attempts, an empty result (against), the model's own
verdict and the use of the hint's terms. Cut-offs were fixed on the development side to answer about 20%,
30%, 40% and 50% of the questions.

| Agent version 2, frozen cut-off | Questions answered | Wrong among the answers given |
|---|---|---|
| Answers everything that runs | 90% | 46.9% |
| "20%" cut-off | 27.7% | **12.5%** (8 of 64; CI 5-22) |
| "30%" cut-off | 38.5% | 16.9% (15 of 89; CI 10-25) |
| "40%" cut-off | 45.9% | 22.6% (24 of 106; CI 14-31) |
| "50%" cut-off | 55.0% | 26.8% (34 of 127; CI 19-35) |

- **The ranking holds on new databases:** AUROC 0.83 (CI 0.78-0.89), against 0.76 on the development side
  (leave one database out).
- **Alone, no signal is enough** (development databases): agreement 0.74, self-judgement 0.64. The model
  accepts three right answers in four but catches only half of the wrong ones, almost always with a
  confidence of 100.
- **It is not specific to the agent.** The same recipe gives AUROC 0.84 for the one-shot baseline and 0.84
  for version 1 (their own models, also frozen): at the "20%" cut-off, 19% and 18% of the answers given
  are wrong.
- **The price:** six more model calls per question (five attempts, one judgement), and most questions go
  unanswered. The agent becomes a tool that handles the questions it is sure of and hands the rest to a
  person.

## Predictions

| # | Prediction (before the test run) | Result | Held? |
|---|---|---|---|
| 1 | Agent within 5 points of the baseline | +9.1 points | **No** |
| 2 | Silent errors above 40% for both | 42.4% and 42.0% | Yes |
| 3 | Abstention model keeps its ranking: AUROC above 0.65 | 0.83 | Yes |
| 4 | At the "20%" cut-off, wrong answers at least 15 points below all answers | 12.5% against 46.9% | Yes |
| 5 | That cut-off answers between 10% and 35% of the questions | 27.7% | Yes |

## Limits

- **The benchmark's reference answers are not always right.** Of the agent's 9 most confident "wrong"
  answers on the development databases, read one by one (by Claude), about 5 are real mistakes, 3 are
  cases where the reference query is debatable (for example it counts rows where the question asks for
  customers) and 1 comes from a misspelled value in the hint. The true error rate among confident answers
  is therefore somewhat lower than measured; published work reports the same problem (arXiv 2609.25938).
- **Small numbers.** 231 test questions on 5 databases; the 12.5% rests on 64 answers.
- **One model, one benchmark, one scoring rule.** Reasoning mode, a model trained for code, examples in
  the prompt and fine-tuning were not tried here; they would likely raise the share of correct answers.
  Whether they change the silent errors is the open question.
- **12.5% wrong is still too many** for decisions that matter, and the hint that comes with each question
  is help a real user would not give.
- **Not a new question.** TrustSQL (arXiv 2403.15879) scores abstention; a 2026 study (arXiv 2607.06799)
  compares confidence signals and finds cheap ones weak on their own, as here; an on-premise study (arXiv
  2606.29733) reports about 39% for a model of this size, as here. What this project adds is a complete
  local system measured on held-out databases, and the result that cheap signals combined reach a useful
  ranking without a large judge model.

## Reproduce

```bash
python scripts/check_gold.py                       # the reference queries run
python scripts/run_baseline.py                     # then run_agent.py --version 2, run_samples.py, run_judge.py --source agent2
python scripts/extract_features.py
python scripts/fit_abstention.py --source agent2   # development side
# the same commands with --split test, then:
python scripts/fit_abstention.py --source agent2 --apply
python scripts/test_summary.py
```

Every number above is in `results/summary_test.json`, `results/*_scores.json` and `results/abstention_*.json`.
