# Every run of the report: variables and result files

Every run script writes `results/<name><tag>_<split>.jsonl` (one line per question, resumable) and a
`_scores.json`. The tag comes from `SQLAGENT_TAG`; `SQLAGENT_DATA=fixed` adds `_fix` after it. Unset
variables mean: Qwen3-8B, reasoning off, hint given, no dictionary, original answer key.

| Report | Variables | Commands (each with `--split dev` and `--split test` unless noted) | Result files |
|---|---|---|---|
| One-shot query | (none) | `run_baseline.py` | `baseline_*.jsonl` |
| Agent v1 / v2 | (none) | `run_agent.py --version 1` / `--version 2` | `agent_*`, `agent2_*` |
| Abstention, main | (none) | `run_samples.py`; `run_judge.py --source baseline/agent/agent2`; `extract_features.py`; `fit_abstention.py --source X [--apply]` | `samples_*`, `judge_<source>_*`, `features_*.json`, `abstention_<source>*.json` |
| Code model | `SQLAGENT_MODEL=qwen2.5-coder:7b SQLAGENT_TAG=_coder` | `run_baseline.py`; `run_agent.py --version 2` | `baseline_coder_*`, `agent2_coder_*` |
| Reasoning | `SQLAGENT_THINK=1 SQLAGENT_TAG=_think` | `run_baseline.py`; `run_agent.py --version 2`; `run_samples.py`; `run_judge.py --source agent2_think` | `baseline_think_*`, `agent2_think_*`, `samples_think_*`, `judge_agent2_think_think_*` |
| Reasoning agent, inexpensive checker | (none) | `run_judge.py --source agent2_think --split test`; `extract_features.py --split test --sources agent2_think`; `fit_abstention.py --source agent2_think --model agent2 --apply` | `judge_agent2_think_test`, `abstention_agent2_think_with_agent2_test.json` |
| Reasoning agent, checker with reasoning signals | `SQLAGENT_TAG=_think` | `extract_features.py --sources baseline_think agent2_think`; `fit_abstention.py --source agent2_think [--apply]` | `features_think_*`, `abstention_agent2_think_think*.json` |
| No hint | `SQLAGENT_NOHINT=1 SQLAGENT_TAG=_nohint` (reasoning: also `SQLAGENT_THINK=1`, tag `_think_nohint`) | `run_baseline.py`; `run_agent.py --version 2` | `baseline_nohint_*`, `agent2_nohint_*`, `baseline_think_nohint_*` |
| Dictionary | `SQLAGENT_DESCRIBE=1` with tag `_desc`, `_desc_nohint` (+`SQLAGENT_NOHINT=1`), `_think_desc_nohint` (+`SQLAGENT_THINK=1 SQLAGENT_NOHINT=1`) | `run_baseline.py`; `run_agent.py --version 2` (not for reasoning) | `*_desc*` |
| Abstention without hint | `SQLAGENT_NOHINT=1 SQLAGENT_TAG=_nohint` (dictionary judge: also `SQLAGENT_DESCRIBE=1`) | `run_samples.py`; `run_judge.py --source agent2_nohint` and `--source baseline_think_desc_nohint`; `extract_features.py --sources baseline_nohint agent2_nohint baseline_think_desc_nohint`; `fit_abstention.py --source agent2_nohint` / `baseline_think_desc_nohint` [`--apply`]; `fit_abstention.py --source agent2_nohint --model agent2 --apply` | `samples_nohint_*`, `judge_*_nohint_*`, `features_nohint_*`, `abstention_*_nohint*` |
| Corrected key | (none) | `prepare_fixed.py` (carries stored answers over), then every run above with `SQLAGENT_DATA=fixed` | `*_fix_*` |
| Repeated runs | `SQLAGENT_TAG=_rerun`; reasoning `SQLAGENT_THINK=1 SQLAGENT_TAG=_think_rerun` | `run_baseline.py --split test`; `run_agent.py --version 2 --split test` | `*_rerun_test.jsonl` |
| Voting | (none) / `SQLAGENT_TAG=_think` | `voting.py` | `voting.json`, `voting_think.json` |
| Summaries | | `test_summary.py`, `variants_summary.py`, `fixed_summary.py`, `audit_analyses.py`, `check_memorization.py`, `check_context.py` | `summary_*.json`, `audit_analyses.json`, `memorization_*.json`, `context_check.json` |

Notes
- `results/stale_partial_voting_think.json` is an early run of `voting.py` made before the reasoning attempts
  on the test databases were finished; it is not used anywhere and is kept only because files in this
  folder were never deleted during the project.
- Several commits share the message "Step 8 results; plans for step 9 ..." because the same command block,
  which begins with a commit, was pasted again after interruptions; the last of them also contains the
  results of steps 9 and 10.
