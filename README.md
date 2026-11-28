# sql-agent-reliability

**When a small local model answers a data question by writing SQL, how often is the answer wrong with no
warning, and can the system learn when not to answer?**

A language model that writes SQL can fail visibly (the query does not run) or silently (the query runs
and returns a wrong result). This project measures the silent errors of small open models running on a
laptop (Qwen3-8B and Qwen2.5-Coder 7B through Ollama, 8 GB GPU, no API), builds an agent that can inspect
the data and test its query, and trains a small abstention model that decides when to say "I am not
sure".

![The live demo: the agent answers two questions on databases it was never tuned on. The first answer is kept (90% estimated chance of being right); the second is held back as "not sure" (15%).](docs/images/demo.gif)

<sub>Two real runs from the live demo (`scripts/demo.py`), replayed with shorter waiting times. First question: the answer is kept; it is right on the corrected answer key but scored wrong on the original one. Second question, typed without a hint: the checker holds the answer back.</sub>

Benchmark: [BIRD Mini-Dev](https://github.com/bird-bench/mini_dev) (498 questions on 11 SQLite databases),
split by database: everything was built and tuned on 6 databases, and nothing was tuned on the 5 others.
Results are reported against the original answer key and against the corrected one published in 2026
(Arcwise-Plat-SQL). Each round of experiments had its plan and predictions committed before it ran.
Before publication the whole project was audited; what was found and fixed is in
[docs/audit_2026-11.md](docs/audit_2026-11.md).

**Browse every answer online:** [results explorer](https://huggingface.co/spaces/youssef-khazal/sql-agent-explorer)
(no installation).

**Follow-up:** [sql-label-noise](https://github.com/youssef-khazal/sql-label-noise) fine-tunes a small model on
the benchmark's original vs expert-corrected training answers and measures the same silent errors.

## Results on the five test databases (231 questions, corrected answer key)

| | Correct | Silent errors | Visible errors |
|---|---|---|---|
| One-shot query | 41.1% | 39.4% | 19.5% |
| Agent with tools | 53.7% | 36.4% | 10.0% |
| Reasoning mode, one-shot | 68.0% | 27.3% | 4.8% |
| Reasoning mode, agent | 70.6% | 28.6% | 0.9% |
| One-shot query, **without the hint** | 25.5% | 61.5% | 13.0% |
| Reasoning mode, without the hint, with data dictionary | 55.0% | 38.5% | 6.5% |

![Share of correct answers, silent errors and visible errors for six setups, on the original and the corrected answer key](docs/images/outcomes.png)

- **Tools raise accuracy, not reliability.** The queries the agent repairs from failing are more often
  wrong than right; its silent errors do not fall measurably on either answer key.
- **Reasoning mode reduces silent errors**, by 8 to 14 points on the questions whose text is the same in
  both answer keys. On the original key as a whole the effect was hidden by the benchmark's errors.
- **Without the hint each question comes with, silent errors dominate** (38-62% depending on the setup).
- **Abstention works everywhere it was tested, but is not safety.** At a threshold fixed in advance, the
  agent answers 28% of the questions and 12.5% of those answers are wrong, against 47% when it answers
  everything (original key); the same threshold gave 22.6% on the development databases. Without the
  hint: 30% wrong among the answers it gives, against 63%. A simple rule (all attempts agree and the model
  approves) does almost as well.
- **Strict scoring.** About a quarter of the silent errors return the right information in another shape
  (extra columns, rounding); the report gives both counts.
- **Deterministic runs.** Three setups run a second time gave the same query on all 231 test questions
  (same machine and software; temperature 0, fixed seed).

![Wrong answers among those given, against the share of questions answered, as the checker becomes stricter (agent with tools, original answer key)](docs/images/abstention.png)

Full write-up, with both answer keys, every prediction, related work and limits:
**[REPORT.md](REPORT.md)**.

## Demo

- **Live, on your machine** (needs Ollama with `qwen3:8b`): `python scripts/demo.py`, then open
  http://localhost:8765. Pick a database, ask a question, watch the agent look up values and test queries,
  then see the checker's verdict ("answer" or "not sure") with the signals behind it. For the benchmark's
  example questions it also shows the verdict of both answer keys.
- **Results explorer, online:** [huggingface.co/spaces/youssef-khazal/sql-agent-explorer](https://huggingface.co/spaces/youssef-khazal/sql-agent-explorer),
  or open `demo/explorer.html` in a browser. Every test answer of the
  main setups, on both answer keys, with the checker's decision and filters such as "silent errors the
  checker let through" (rebuilt with `python scripts/build_explorer.py`).

![The results explorer, filtered on the silent errors the checker let through](docs/images/explorer.png)

The figures are rebuilt with `python scripts/make_figures.py` (needs matplotlib).

## Repository

| Path | Content |
|---|---|
| `src/sqlagent/` | Database access, scoring, model calls, the one-shot prompt and the agent loop |
| `scripts/` | One script per step: runs, features, abstention model, summaries, checks |
| `results/` | Every answer of every run, and the summary files behind each figure |
| `docs/plan.md` | The plan and its state |
| `docs/test_plan.md`, `docs/variants_plan.md`, `docs/extension2_plan.md` ... `docs/extension6_plan.md` | Plans and predictions, each committed before the corresponding runs |
| `docs/runs.md` | Every run, its environment variables and its result files |
| `docs/audit_2026-11.md` | The audit before publication: findings and fixes |
| `docs/benchmark_reading.md` | The confident answers scored as wrong, read one by one |
| `demo/` | The live demo page and the results explorer |

## Run it

Requires Python 3.10+, `numpy`, [Ollama](https://ollama.com) with `qwen3:8b`, and the data described in
[docs/data_sources.md](docs/data_sources.md). Versions used: `results/environment.txt`.

```bash
pip install -r requirements.txt
python scripts/check_gold.py                          # the reference queries run and are stable
python scripts/run_baseline.py --split dev            # one-shot query
python scripts/run_agent.py --version 2 --split dev   # the agent
```

The complete sequence is in [REPORT.md](REPORT.md#17-reproduce) and every variant in [docs/runs.md](docs/runs.md).

## Data and licences

Code: MIT ([LICENSE](LICENSE)). The datasets, BIRD Mini-Dev (Li et al.) and Arcwise-Plat-SQL (Jin et al.,
PVLDB 2026), both CC BY-SA 4.0, are not included, but `demo/explorer.html`, `demo/explorer_data.json` and
`docs/benchmark_reading.md` contain questions, hints, reference queries and rows derived from them and are
shared under CC BY-SA 4.0 with credit to their authors ([DATA_LICENSE.md](DATA_LICENSE.md)).
