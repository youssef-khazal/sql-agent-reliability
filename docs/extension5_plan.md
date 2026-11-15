# Step 11: knowing when to answer, without the hint (decided before the runs, 16 November 2026)

## Why
The abstention model was only ever tested on questions that come with the benchmark's hint. Without the
hint, the realistic setting, the agent is silently wrong far more often (REPORT.md), so this is where
knowing when not to answer matters most, and where it was not measured.

## What is run (normal mode, no reasoning, hint withheld, original benchmark)
- Five independent attempts per question without the hint (temperature 0.7), both halves:
  `SQLAGENT_NOHINT=1 SQLAGENT_TAG=_nohint run_samples.py`.
- The self-judgement without the hint (the judge's prompt now uses the same hint switch as the other
  prompts), for the agent without hint and for the best realistic setup found (one-shot with reasoning
  mode and the data dictionary, without hint), both halves.
- The feature "share of the hint's terms used by the query" carries no information without the hint
  (it is constant): nothing else changes in the features.
- Two abstention models: (a) refitted on the development answers of each setup, cut-offs chosen there
  by leaving one database out, then applied once to the test databases; (b) for the agent, the frozen
  model of the main agent (fitted with hints), applied unchanged.

Known when this is written: every result in REPORT.md and docs/extension2-4. Not known: anything below.

## Predictions (test databases, original benchmark)
22. Agent without hint, refitted model: AUROC above 0.65.
23. Same model, at its "20%" cut-off: the share of wrong answers among those given is at least 15 points
    below the share among all answers that ran.
24. Agent without hint, frozen model of the main agent: AUROC above 0.65.
25. Best realistic setup (one-shot, reasoning mode, data dictionary, no hint), refitted model: at its
    "20%" cut-off, fewer than 25% of the answers given are wrong.

## Cost
About 3 hours of GPU (the attempts) and under 1 hour for the self-judgements.
