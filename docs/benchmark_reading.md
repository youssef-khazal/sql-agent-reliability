# Reading the confident answers that the benchmark scores as wrong

Execution accuracy trusts the benchmark's reference query. This note looks at the cases where the
abstention model was confident and the answer was still scored wrong, to see how many are real mistakes.

**Who read them:** a language model (Claude), one reader, no second opinion,
no domain expert. The classification is a judgement, given with its reason so that it can be checked.
No figure in the report is adjusted for it.

## Test databases: the 8 "wrong" answers kept at the frozen "20%" threshold (agent version 2)

| Question | Database | What differs | Reading |
|---|---|---|---|
| 1039 | european_football_2 | The agent divides two integers (result 61); the reference converts to a decimal first (61.57). | **Agent mistake.** |
| 89 | financial | The agent filters on `'East Bohemia'`; the data contains `'east Bohemia'`. It also joins through the client table. Result 0. | **Agent mistake** (the rule "check values against the data" was not followed). |
| 775 | superhero | Same value, but the agent rounds it to two decimals (2.46 against 2.4630...). The question does not ask for rounding. | Numerically right, scored wrong. Unrequested formatting. |
| 1133 | european_football_2 | "Born after the 1990s". The hint says `birthday > '1990'` (9 players); the agent uses `> '1990-12-31'` (6). | Ambiguous question. The agent departed from the hint. |
| 1251 | thrombosis_prediction | "How many patients with an IgG higher than normal?" The reference also requires the patient to appear in the Examination table (9); the agent does not (136). | Reference debatable: the question does not mention examinations. |
| 672 | codebase_community | "How many users...". The reference counts rows, so a user with two matching posts counts twice (19); the agent counts distinct users (14). | Reference debatable: the agent's count matches the wording. |
| 533 | codebase_community | "Last accessed after 2014/9/1". The reference compares the date only (4,941); the agent compares the full timestamp, which includes the rest of 1 September (5,146). The hint is written the agent's way. | Reference debatable. |
| 584 | codebase_community | "Comments left by users who edited the post". The reference returns the edit comments from the history table; the agent returns the comments posted under the post. | Ambiguous question; neither query fully matches the wording. |

Count: 2 clear agent mistakes, 1 formatting difference, 1 departure from the hint on an ambiguous
question, 4 cases where the reference or the question is debatable.

## Development databases: the 9 most confident "wrong" answers (agent version 1, 10 November)

Read the same way before the test run: about 5 real mistakes, 3 cases where the reference is debatable
(for example it counts rows where the question asks for customers), 1 caused by a misspelled value in
the hint. The question ids and queries are in `results/confident_wrong.json`.

## What this does and does not show

It shows that part of the measured error among confident answers comes from the benchmark, not from the
agent. It does not give a corrected error rate: the sample is 17 answers, read by one reader. A reading
of a larger, random sample (including answers scored as correct, which can also be wrong) is future work.

## Added 16 November: the corrected answer key

The corrected reference queries of Jin et al. (VLDB 2026, Arcwise-Plat-SQL) were added to the project on
14 November (REPORT.md section 6). Of the 8 test answers above, 4 are scored correct under the corrected
key: 1251 and 672 (reference corrected, the stored answer is now right), and 533 and 1133 (question or hint
rewritten, answered again, now right). The other four (1039, 89, 775, 584) remain wrong.
