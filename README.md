# sql-agent-reliability (work in progress, private)

A local data-analyst agent: a question in plain English, a SQL query written and checked by a local
model (Qwen3-8B through Ollama), an answer. The project measures how often the agent returns a **wrong
result with no warning** (a silent error), and whether it can learn to say "I am not sure" at the right
moments.

Benchmark: [BIRD Mini-Dev](https://github.com/bird-bench/mini_dev) (498 distinct questions with reference
queries on 11 SQLite databases, CC BY-SA 4.0), split by database into a development half and a test half.

Plan and state of the work: [docs/plan.md](docs/plan.md).

```bash
python scripts/check_gold.py        # step 0: the reference queries run and are stable
python scripts/run_baseline.py      # step 1: one-shot baseline (needs Ollama with qwen3:8b)
```
