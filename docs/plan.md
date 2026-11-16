# Plan (written 10 November 2026; state updated 16 November)

## The question
When a local model answers a data question by writing SQL, how often is the answer wrong **without any
warning**, and which cheap checks let the agent notice and abstain?

## What already exists (read before claiming anything)
This question is an active research topic, so the project does **not** claim a new finding. Closest work:

- **TrustSQL** (2024, arXiv 2403.15879): scores text-to-SQL systems with a penalty for wrong answers,
  so that abstaining beats guessing.
- **"What Predicts Correctness in Text-to-SQL? A Selective-Prediction Study"** (July 2026, arXiv
  2607.06799): compares confidence signals. Cheap signals (agreement between several attempts, token
  probabilities) rank right and wrong answers poorly (AUROC 0.61-0.68); a large LLM used as a judge does
  better (0.72-0.78; 0.82 with two judges). Agreement between attempts gave no usable low-risk subset.
- **"Certified Against Which Oracle?"** (September 2026, arXiv 2609.25938): the reference answers of the
  benchmarks are themselves sometimes wrong, which changes the measured risk.
- **"How Far Do On-Prem Open LLMs Get on Text-to-SQL?"** (June 2026, arXiv 2606.29733): on BIRD dev,
  Qwen2.5-Coder 7B reaches 39% execution accuracy; self-correction helps, voting between attempts hardly.
- **PV-SQL**, **SQLens**: agents that probe the database and verify their query with rules.

## What this project adds (modest, and checkable)
1. A complete, working local agent (8 GB laptop GPU, no API), with the code and a demo.
2. A measurement on **held-out databases**: every prompt, check and threshold is chosen on 6 development
   databases (266 questions) and judged once on 5 test databases (232 questions).
3. A focus on the error that matters to a user: the silent one. Results are reported as
   correct / silent error / visible error / no answer, not as one accuracy number.
4. A test of whether **active checks** (the agent runs extra queries to test its own answer: row counts,
   value look-ups, a second formulation) help a small model where passive signals are known to be weak.
5. An audit of the benchmark's own reference answers on the questions where the agent "fails".

## Steps
| # | Step | Needs the GPU | State |
|---|---|---|---|
| 0 | Benchmark unpacked, harness, scoring, check of the 498 reference queries (all run, all stable; the file lists two questions twice) | no | done |
| 1 | One-shot baseline on the development databases | yes | done |
| 2 | Agent loop with tools: look at values, run a query, fix errors, then answer (6 steps at most) | yes (about 45 min) | done (versions 1 and 2) |
| 3 | Confidence signals (5 attempts, self-judge, model-free features) and the abstention model | partly | done for the baseline and both versions |
| 4 | Freeze, then one run on the test databases | yes | done (11 November): see REPORT.md |
| 5 | Report, walkthrough, small demo | no | report written (REPORT.md); walkthrough and demo to do |
| 6 | Extension, reported apart: reasoning mode, and a model trained for code | yes | done (11-12 November): REPORT.md section 5, including the agent with reasoning mode |
| 7 | Fuller reading of the benchmark's reference answers; independent audit | no | done: reading in docs/benchmark_reading.md, audit in docs/audit_2026-11.md (16 November) |
| 8 | Abstention on the strongest setup, voting, questions without hint (extension2_plan.md) | yes | done (12-14 November) |
| 9 | BIRD's data dictionary (extension3_plan.md) | yes | done (14 November) |
| 10 | Corrected answer key (Arcwise-Plat-SQL) and reproducibility (extension4_plan.md) | yes | done (15 November) |
| 11 | Abstention without the hint (extension5_plan.md) | yes | done (16 November) |
| 12 | Report rewritten with every result; walkthrough, demo, independent audit | no | done (16 November) |
| 12b | Audit fixes; reproducibility of reasoning one-shot and agent, context-window check (extension6_plan.md) | yes | done (16 November): both reruns identical on 231 of 231 questions; prediction 28 failed (largest prompt 6,316 tokens) |

## Rules kept from the A/B project
- Development and test data are separated before any result is seen (here: by database).
- Any surprising result is attacked first: is the measure measuring what we think it measures?
- Before publication, an independent audit of the whole project.
- Wording stays honest about who did what and about what is new.

## Results at the time of writing (development databases only, 266 questions, 10 November)
Kept as written, before the test run. Final results are in REPORT.md.

| | Correct | Wrong with no warning | Query failed |
|---|---|---|---|
| One-shot baseline | 38.3% | 45.5% | 16.2% |
| Agent with tools, version 1 | 40.2% | 49.6% | 10.2% |

- The tools fixed 22 questions and broke 17: a small gain, not a clear one. They mostly turned visible
  errors into silent ones.
- **No single signal is enough.** AUROC for telling right from wrong answers of the agent: agreement with
  five independent attempts 0.74; the model judging the answer 0.64 (it accepts 3 right answers in 4 but
  catches only half of the wrong ones, almost always with "100" confidence); steps taken 0.61.
- **Together they help.** A logistic regression on 21 cheap features, scored on databases it did not see
  (leave one database out): AUROC 0.81. If the agent answers only its most confident 20% of questions,
  21% of those answers are wrong instead of 55%; at 30%, 25%.
- **The benchmark is part of the noise.** Of the agent's 9 most confident "wrong" answers, read one by
  one (by Claude), about 5 are real mistakes, 3 are cases where the reference query is debatable (for
  example it counts rows where the question asks for customers), and 1 comes from a misspelled value in
  the hint. A fuller reading is planned before any conclusion on the remaining error rate.
- Version 2 of the agent addresses what version 1 showed: values checked against the data, no answer
  that only restates numbers (14 answers in version 1), no extra columns; a final query that fails or
  returns nothing is sent back once.

