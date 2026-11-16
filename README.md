# sql-agent-reliability

**When a small local model answers a data question by writing SQL, how often is the answer wrong with no
warning, and can the system learn when not to answer?**

A language model that writes SQL can fail visibly (the query does not run) or silently (the query runs
and returns a wrong result). This project measures the silent errors of small open models running on a
laptop (Qwen3-8B and Qwen2.5-Coder 7B through Ollama, 8 GB GPU, no API), builds an agent that can inspect
the data and test its query, and trains a small abstention model that decides when to say "I am not
sure".

Benchmark: [BIRD Mini-Dev](https://github.com/bird-bench/mini_dev) (498 questions on 11 SQLite databases),
split by database: everything was built on 6 databases and judged on the 5 others. Results are reported
against the original answer key and against the corrected one published in 2026 (Arcwise-Plat-SQL).
Thirty predictions were committed before the runs they concern; 27 held.

## Results on the five test databases (231 questions, corrected answer key)

| | Correct | Silent errors | Visible errors |
|---|---|---|---|
| One-shot query | 41.1% | 39.4% | 19.5% |
| Agent with tools | 53.7% | 36.4% | 10.0% |
| Reasoning mode, one-shot | 68.0% | 27.3% | 4.8% |
| Reasoning mode, agent | 70.6% | 28.6% | 0.9% |
| One-shot query, **without the hint** | 25.5% | 61.5% | 13.0% |
| Reasoning mode, without the hint, with data dictionary | 55.0% | 38.5% | 6.5% |

- **Tools raise accuracy, not reliability.** The queries the agent repairs from failing are wrong about
  as often as right; its silent errors do not fall measurably on either answer key.
- **Reasoning mode reduces silent errors, but only the corrected answer key shows it.** On the original
  key the strongest setup appeared to be silently wrong as often as the weakest.
- **Without the hint each question comes with, silent errors dominate** (38-62% depending on the setup).
- **Abstention works everywhere it was tested.** At a threshold fixed in advance, the agent answers 28%
  of the questions and 12.5% of those answers are wrong, against 47% when it answers everything
  (original key). Without the hint: 30% wrong among the answers it gives, against 63%. It costs six extra
  model calls per question.

Full write-up, with both answer keys, every prediction, related work and limits:
**[REPORT.md](REPORT.md)**.

## Demo

- **Live, on your machine** (needs Ollama with `qwen3:8b`): `python scripts/demo.py`, then open
  http://localhost:8765. Pick a database, ask a question, watch the agent look up values and test queries,
  then see the checker's verdict ("answer" or "not sure") with the signals behind it. For the benchmark's
  example questions it also shows the verdict of both answer keys.
- **Results explorer, no GPU needed:** open `demo/explorer.html` in a browser. Every test answer of the
  main setups, on both answer keys, with the checker's decision and filters such as "silent errors the
  checker let through" (rebuilt with `python scripts/build_explorer.py`).

## Repository

| Path | Content |
|---|---|
| `src/sqlagent/` | Database access, scoring, model calls, the one-shot prompt and the agent loop |
| `scripts/` | One script per step: runs, features, abstention model, summaries, checks |
| `results/` | Every answer of every run, and the summary files behind each figure |
| `docs/plan.md` | The plan and its state |
| `docs/test_plan.md`, `docs/variants_plan.md`, `docs/extension2_plan.md` ... `docs/extension5_plan.md` | Predictions, each committed before the corresponding runs |
| `docs/benchmark_reading.md` | The confident answers scored as wrong, read one by one |
| `demo/` | The live demo page and the results explorer |

## Run it

Requires Python 3.10+, `numpy`, [Ollama](https://ollama.com) with `qwen3:8b`, and the BIRD Mini-Dev
archive unpacked under `data/raw/minidev/` (the corrected answer key goes under `data/raw/arcwise/`).

```bash
pip install -r requirements.txt
python scripts/check_gold.py                          # the reference queries run and are stable
python scripts/run_baseline.py --split dev            # one-shot query
python scripts/run_agent.py --version 2 --split dev   # the agent
```

The complete sequence, and the environment variables that select each variant, are in
[REPORT.md](REPORT.md#17-reproduce).

## Data and licences

BIRD Mini-Dev (CC BY-SA 4.0) and Arcwise-Plat-SQL (Jin et al., VLDB 2026, CC BY-SA 4.0) are distributed by
their authors and are not included in this repository.
