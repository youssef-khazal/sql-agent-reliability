# Step 6: stronger setups, decided before they are run (11 November 2026)

The main test is finished and frozen (REPORT.md). This extension asks one question: **does a stronger setup
reduce the silent errors, or only the visible ones?** It is reported apart from the main result.

## Variants
Nothing is tuned on these runs: prompts, agent (version 2) and scoring are exactly those of the main test.
That is why development and test databases can be run together.

| Tag | Model | Reasoning mode | Method |
|---|---|---|---|
| `_coder` | Qwen2.5-Coder 7B (trained for code) | not available | one-shot and agent version 2 |
| `_think` | Qwen3-8B (same as the main runs) | on | one-shot only |

The agent with reasoning mode is not run: at one to two minutes per step and about four steps per
question, the 498 questions would take more than a day of GPU time. The one-shot run is enough to see
whether thinking before answering changes the kind of error.

The abstention model is not refitted for the variants (it needs five extra attempts and a judgement per
answer). The variants are compared on correct / silent errors / visible errors only.

## Predictions (test databases)
1. Both variants give more correct answers than the main one-shot baseline (38.5%).
2. Silent errors stay above 30% for every variant: a stronger setup fixes mainly the queries that used to fail.

Anything changed after these runs are seen is reported with the results before and after.

## Addendum (11 November 2026, written before the run): the agent with reasoning mode

The first estimate above (more than a day) was made before the reasoning runs were timed. Measured:
25 s (median) to 38 s (mean) per call, so the agent (three to four calls per question) needs an estimated
9 to 12 hours for the 231 test questions. It is run on the **test databases only**, once, with the same
prompts, agent (version 2) and scoring: `SQLAGENT_THINK=1 SQLAGENT_TAG=_think run_agent.py --version 2 --split test`.

Results known when this is written (test databases): reasoning one-shot 55.8% correct, 37.7% silent
errors, 6.5% visible errors; the tools added 9.1 points to Qwen3 without reasoning and did not help the
code model.

Predictions:
3. The agent with reasoning is within 5 points of the reasoning one-shot run (between 50.8% and 60.8%
   correct): with only 6.5% of queries failing, the tools have little left to repair.
4. Its silent errors stay above 35%.

## Addendum 2 (12 November 2026, written before the run): the frozen abstention model on the strongest setup

Result known when this is written: the agent with reasoning mode (test databases) is correct 56.7%,
silently wrong 42.4%, failed 0.9%; 229 of its answers ran, 42.8% of them wrong.

Question: does the abstention model, **unchanged**, still separate right from wrong answers of the
strongest setup? Nothing is refitted and the four cut-offs are those frozen in `results/abstention_agent2.json`.
The signals are computed exactly as for the main agent, with the same inexpensive calls:
- the five independent attempts are the ones already collected (Qwen3-8B, no reasoning, temperature 0.7);
- the self-judgement is made by Qwen3-8B without reasoning, with the same prompt;
- the other features are read from the answer and its trace.

So the expensive model answers, and the checker stays cheap. This is a stricter test than refitting:
the strongest setup takes fewer steps and fails less often, so some features shift.

Commands (test databases only, once): `run_judge.py --source agent2_think --split test`,
`extract_features.py --split test --sources agent2_think`,
`fit_abstention.py --source agent2_think --model agent2 --apply`.

Predictions:
5. AUROC above 0.65.
6. At the frozen "20%" cut-off, the share of wrong answers among those given is at least 15 points below
   the share among all answers that ran (that is, at most 27.8%).
7. That cut-off answers between 10% and 50% of the questions (wider than before: the answers are better,
   so more of them may pass a cut-off set on weaker ones).
