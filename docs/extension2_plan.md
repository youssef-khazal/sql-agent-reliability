# Step 8: completing the extension, decided before the runs (12 November 2026)

Known when this is written: all results in REPORT.md, including the agent with reasoning mode on the
test databases (56.7% correct, 42.4% silent errors, 0.9% visible errors). Not yet seen: anything below.
Prompts, agent (version 2) and scoring are unchanged. Each run is done once.

## A. The abstention model built for the strongest setup

Addendum 2 of [variants_plan.md](variants_plan.md) tests the abstention model **unchanged** on the agent
with reasoning mode, with inexpensive signals. This part does the full version, as for the main agent:

- the agent with reasoning mode is also run on the development databases;
- five independent attempts per question, **with reasoning mode** (temperature 0.7), on both halves;
- the self-judgement **with reasoning mode**;
- the abstention model is refitted on the development answers of this setup, with the same 21 features
  (the "other answer" feature uses the reasoning one-shot answer), and its four cut-offs are chosen there
  by leaving one database out, then applied once to the test databases.

Predictions (test databases):
8. AUROC above 0.65.
9. At the "20%" cut-off, the share of wrong answers among those given is at least 15 points below the
   share among all answers that ran.
10. That cut-off answers between 10% and 35% of the questions.

Reported without prediction: how this compares with the unchanged model of Addendum 2, and what the
expensive signals add for their cost.

## B. Voting

The five attempts can also be used to choose the answer: the result returned most often among the five
attempts and the answer itself wins (ties go to the answer). Computed without further model calls.

11. Without reasoning mode, voting changes the share of correct answers by less than 5 points compared
    with the one-shot answer (test databases).
12. With reasoning mode, the same.

## C. Questions without the hint

Every BIRD question comes with a hint written by the benchmark's authors (a formula, a value, a column).
A real user does not give one. The hint is withheld (`SQLAGENT_NOHINT=1`) for three setups, on both
halves: the one-shot query, the agent version 2, and the one-shot query with reasoning mode.

13. Without the hint, the share of correct answers is lower than with it for each of the three setups
    (test databases).
14. Without the hint, silent errors are more frequent than visible errors for each of the three setups
    (test databases).

## Order and cost (estimated GPU time on the laptop)

| Run | Estimate |
|---|---|
| Self-judgement, inexpensive version (Addendum 2) | under 1 hour |
| Agent with reasoning mode, development databases | about 5.5 hours |
| Five attempts with reasoning mode, both halves | about 25 hours |
| Self-judgement with reasoning mode, both halves | about 5 hours |
| One-shot and agent without hint, both halves | about 2.5 hours |
| Reasoning one-shot without hint, both halves | about 5 hours |

The analysis (features, abstention model, voting, summaries) needs no GPU and is done after every run
has been checked complete.
