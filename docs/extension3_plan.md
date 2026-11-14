# Step 9: the benchmark's data dictionary, decided before the runs (13 November 2026)

## Why
BIRD ships a data dictionary with every database (`database_description/*.csv`): what each column
means and what its coded values stand for (for example `A3` = region, `'POPLATEK PO OBRATU'` = issuance
after transaction). It was not given to the model in any run so far: the model saw table and column
names, types, keys and three example values per column. This was an omission in the setup, found on
13 November when listing everything the benchmark provides; it is reported as such.

A data dictionary is something a real organisation often has, unlike the hand-written hint attached to
each question. "No hint, with the dictionary" is therefore the most realistic setting of the project.

## What is run
Nothing else changes: prompts, agent (version 2), scoring. `SQLAGENT_DESCRIBE=1` adds the meaning of each
column to the schema (only text that adds to the column name, at most 300 characters per column) and
raises the context window from 8,192 to 12,288 tokens (the longest described schema is about 5,000
tokens). Both halves of the benchmark, each run once:

| Tag | Hint | Dictionary | Reasoning | Methods |
|---|---|---|---|---|
| `_desc` | yes | yes | no | one-shot, agent |
| `_desc_nohint` | no | yes | no | one-shot, agent |
| `_think_desc_nohint` | no | yes | yes | one-shot |

Known when this is written: every result in REPORT.md and docs/extension2_plan.md parts A (development
side) and C. Not known: anything with the dictionary.

## Predictions (test databases)
15. Without the hint, the dictionary raises the share of correct answers, for the one-shot query and for
    the agent (compared with no hint and no dictionary: 23.8% and 33.8%).
16. It recovers less than half of what the hint is worth: for the one-shot query, the share of correct
    answers without hint but with the dictionary stays below 31.2% (halfway between 23.8% and 38.5%).
17. In every setup with the dictionary, silent errors stay above 35%.

## Cost
About 5 hours of GPU time without reasoning (both halves, one-shot and agent, with and without hint) and
about 6 hours for the reasoning one-shot run.
