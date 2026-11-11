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
