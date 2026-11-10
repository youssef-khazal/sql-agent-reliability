# Test plan, frozen before the test databases are opened (10 November 2026)

Everything below was decided on the 6 development databases (266 questions). The 5 test databases
(232 questions: codebase_community, european_football_2, financial, superhero, thrombosis_prediction)
have not been used for anything except checking that their reference queries run.

## What is frozen
- The model (Qwen3-8B through Ollama, no reasoning mode), the prompts, the agent (version 2, at most 6
  steps) and the scoring rule (BIRD's: results equal as sets of rows).
- The abstention model: `results/abstention_agent2.json` (logistic regression on 21 features, fitted on
  the development answers), with its four cut-offs.
- The commands: `run_baseline`, `run_agent --version 2`, `run_samples`, `run_judge --source agent2`,
  `extract_features`, `fit_abstention --source agent2 --apply`, all with `--split test`, run once.

## Development results (for comparison)
| | Correct | Wrong with no warning | Query failed |
|---|---|---|---|
| One-shot baseline | 38.3% | 45.5% | 16.2% |
| Agent, version 1 | 40.2% | 49.6% | 10.2% |
| Agent, version 2 | 42.1% | 49.6% | 8.3% |

Version 2 against version 1: 23 questions fixed, 18 broken, a difference that chance can explain.
Version 2 is kept because it removes a known flaw (answers that restate numbers: 14, then 1).
Abstention model, leave one database out: AUROC 0.76; answering the most confident 20% of questions
leaves 23% of those answers wrong, against 54% for all answers that ran; 30%: 24%.

## Predictions for the test databases
1. The agent's share of correct answers is within 5 points of the baseline's (no clear gain from tools).
2. Silent errors stay the most common outcome for both (above 40%).
3. The abstention model keeps its ranking ability on new databases: AUROC above 0.65.
4. At the frozen "answer 20%" cut-off, the share of wrong answers among those given is at least 15
   points below the share among all answers that ran.
5. The share of questions actually answered at that cut-off is between 10% and 35% (the cut-off was set
   on other databases, so it will not be exactly 20%).

## Secondary comparisons (same run, decided before it)
The one-shot baseline and version 1 of the agent get the same treatment on the test databases, with
their own abstention models fitted on the development answers (`results/abstention_baseline.json`,
`results/abstention_agent.json`): does knowing when to answer work as well without tools? No prediction
is registered for these; they are reported as they come.

Any change after the test run is reported with the results before and after.
