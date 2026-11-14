# Step 10: the corrected benchmark and run-to-run reproducibility, decided before the runs (14 November 2026)

## Why
A study published at VLDB 2026 (Jin et al., "Pervasive Annotation Errors Break Text-to-SQL Benchmarks
and Leaderboards", arXiv 2601.08778) found problems in 263 of the 498 Mini-Dev questions and released
corrected versions. This project should have taken it into account from the start; it is added now.
Its file **Arcwise-Plat-SQL** corrects the reference queries; it also changes the wording of 81
questions and the hint of 68 (125 questions in all).

The original benchmark stays the main reference: it is what published work reports, and every
prediction so far was judged on it. The corrected benchmark is reported next to it, for every setup.

## Method
- Questions whose text is identical in both files (373): the model saw exactly the same input, so the
  stored answers are kept and scored again against the corrected reference
  (`scripts/prepare_fixed.py`). For runs without the hint, only the wording of the question counts.
- Questions whose text changed: answered again by every setup with `SQLAGENT_DATA=fixed`, which takes
  question, hint and reference from the corrected file and adds `_fix` to every result file. The five
  attempts and both self-judgements are redone for the test databases, so that the frozen abstention
  models can be scored on the corrected benchmark. Nothing is refitted.
- Reproducibility: the one-shot baseline is run a second time on the test databases, unchanged
  (`_rerun`). Temperature 0 and a fixed seed should give the same answers; GPU arithmetic may not.

Known when this is written: everything in REPORT.md and docs/extension2_plan.md, and one check of
`prepare_fixed.py` on the one-shot baseline (test databases, the 180 questions with unchanged text):
against the corrected references, 9 of its answers go from correct to wrong and 5 from wrong to correct.

## Predictions
18. The second run of the one-shot baseline gives the same outcome as the first on at least 95% of the
    test questions.
19. On the corrected benchmark (test databases), the agent version 2 has more correct answers than the
    one-shot query, and its silent-error rate is within 5 points of the one-shot query's.
20. On the corrected benchmark, the silent-error rate of the strongest setup (agent with reasoning mode)
    stays above 30%.
21. On the corrected benchmark, the frozen abstention model of the main agent keeps an AUROC above 0.65,
    and at its "20%" cut-off the share of wrong answers is at least 15 points below the share among all
    answers that ran.

## Cost
About 10 hours of GPU time (the changed questions in every setup, the reasoning attempts being the
longest part) and 20 minutes for the second baseline run.
