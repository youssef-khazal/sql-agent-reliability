# sql-agent-reliability (private until published)

A local data-analyst agent: a question in plain English, a SQL query written and checked by a local
model (Qwen3-8B through Ollama), an answer. The project measures how often the agent returns a **wrong
result with no warning** (a silent error), and whether it can learn to say "I am not sure" at the right
moments.

Benchmark: [BIRD Mini-Dev](https://github.com/bird-bench/mini_dev) (498 distinct questions with reference
queries on 11 SQLite databases, CC BY-SA 4.0), split by database into a development half and a test half.

**Result** (5 databases never used for tuning, 231 questions): the tools raise correct answers from 39% to
48%, but 42% of answers stay wrong with no warning. With an abstention model fixed in advance, the agent
answers 28% of the questions and 12.5% of those answers are wrong, against 47% for all its answers.
Full write-up: **[REPORT.md](REPORT.md)**. Plan and predictions: [docs/plan.md](docs/plan.md),
[docs/test_plan.md](docs/test_plan.md).

```bash
python scripts/check_gold.py        # step 0: the reference queries run and are stable
python scripts/run_baseline.py      # step 1: one-shot baseline (needs Ollama with qwen3:8b)
python scripts/run_agent.py --version 2
```
