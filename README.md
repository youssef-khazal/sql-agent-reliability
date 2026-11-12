# sql-agent-reliability

**When a local model answers a data question by writing SQL, how often is the answer wrong with no
warning, and can the system learn when not to answer?**

A language model that writes SQL can fail visibly (the query crashes) or silently (the query runs and
returns a wrong result). This project measures the silent errors of a small model running on a laptop
(Qwen3-8B through Ollama, 8 GB GPU, no API), builds an agent that can inspect the data and test its
query, and trains a small abstention model that decides when the agent should say "I am not sure".

Benchmark: [BIRD Mini-Dev](https://github.com/bird-bench/mini_dev) (498 distinct questions on 11 SQLite
databases, CC BY-SA 4.0), split by database into a development half and a test half. Everything was
built on the development half; the plan and five predictions were committed before the test half was
opened, and the test was run once.

## Results on the five test databases (231 questions)

| | Correct | Silent errors | Visible errors |
|---|---|---|---|
| One-shot query | 38.5% | 42.4% | 19.0% |
| Agent with tools | 47.6% | 42.0% | 10.0% |
| One-shot query, reasoning mode (extension) | 55.8% | 37.7% | 6.5% |
| Agent with tools, reasoning mode (extension) | 56.7% | 42.4% | 0.9% |

- **Tools and reasoning raise accuracy, not reliability.** Many queries that used to fail now run and
  return a wrong result. The strongest setup almost never fails visibly, and is silently wrong exactly
  as often as the weakest (42.4%).
- **Abstention works, at a price.** With a threshold fixed in advance, the agent answers 28% of the
  questions and 12.5% of those answers are wrong (8 of 64, 95% CI 5 to 22), against 47% when it answers
  everything. It costs six extra model calls per question.
- **Predictions were committed before each run:** seven of nine held. The two that failed are reported.

Full write-up, limits and what was not tried: **[REPORT.md](REPORT.md)**.

## Repository

| Path | Content |
|---|---|
| `src/sqlagent/` | Database access, scoring, model calls, the one-shot prompt and the agent loop |
| `scripts/` | One script per step: runs, features, abstention model, summaries, checks |
| `results/` | Every answer of every run, and the summary files behind each figure |
| `docs/plan.md` | The plan and its state |
| `docs/test_plan.md`, `docs/variants_plan.md` | Predictions, committed before the corresponding runs |
| `docs/benchmark_reading.md` | The confident answers scored as wrong, read one by one |

## Run it

Requires Python 3.10+, `numpy`, [Ollama](https://ollama.com) with `qwen3:8b`, and the BIRD Mini-Dev
archive unpacked under `data/raw/minidev/`.

```bash
pip install -r requirements.txt
python scripts/check_gold.py             # the reference queries run and are stable
python scripts/run_baseline.py           # one-shot baseline on the development databases
python scripts/run_agent.py --version 2  # the agent
```

The complete sequence is in [REPORT.md](REPORT.md#12-reproduce).

## Data and licence

BIRD Mini-Dev is distributed by its authors under CC BY-SA 4.0 and is not included in this repository.
