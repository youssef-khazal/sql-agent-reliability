# Step 12: checks requested by the independent audit (decided before the runs, 16 November 2026)

The audit (`docs/audit_2026-11.md`) found that run-to-run reproducibility was shown for one setup only
(the one-shot query without reasoning: 231 of 231 identical queries) but claimed for all, and that the
context window was never checked. It also found one counter-example: with reasoning mode, development
question 1507 (whose hint is empty, so two runs sent identical input) got two different queries.

## What is run (test databases, original answer key, once each)
- `SQLAGENT_THINK=1 SQLAGENT_TAG=_think_rerun run_baseline.py --split test`: the reasoning one-shot run again.
- `SQLAGENT_TAG=_rerun run_agent.py --version 2 --split test`: the main agent again.
- `scripts/check_context.py`: prompt length in tokens for every database, with and without the dictionary.

## Predictions
26. The agent's second run gives the same outcome as its first on at least 95% of the test questions.
27. The reasoning one-shot second run gives the same outcome on at least 85% of the test questions, and
    its share of correct answers is within 4 points of the first run (55.8%).
28. Every agent system prompt without the dictionary is under 6,000 tokens (so it fits the 8,192-token
    window at the start of a run, before reasoning or trial results are added).

Whatever the result, the report states reproducibility only for the setups actually repeated.
