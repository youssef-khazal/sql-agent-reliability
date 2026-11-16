# Data used in this repository, and its licence

The code of this repository is under the MIT licence (`LICENSE`). Some files also contain material from two
datasets released under the **Creative Commons Attribution-ShareAlike 4.0** licence
(https://creativecommons.org/licenses/by-sa/4.0/).

## Sources

- **BIRD Mini-Dev** (SQLite release of 2024): Jinyang Li et al., BIRD benchmark,
  https://github.com/bird-bench/mini_dev. Questions, hints ("evidence"), reference queries and the 11
  SQLite databases. CC BY-SA 4.0.
- **Arcwise-Plat-SQL**: Jin et al., "Pervasive Annotation Errors Break Text-to-SQL Benchmarks and
  Leaderboards", PVLDB 19(5), 2026 (arXiv 2601.08778), file `data/arcwise_plat_sql_only_with_diff.json` of
  https://github.com/uiuc-kang-lab/text_to_sql_benchmarks at commit
  `fe766045c55b6875a43b30e9ac7683df5582f8cf`. Corrected reference queries, questions and hints for Mini-Dev.
  CC BY-SA 4.0.

The datasets themselves are not included: download them as described in `docs/data_sources.md`.

## Files of this repository that contain material derived from them

| File | What it contains | Changes made |
|---|---|---|
| `demo/explorer.html`, `demo/explorer_data.json` | The 231 test questions, their hints, both reference queries, and up to six rows of each reference result | Selected and reformatted; results of the project's own queries added |
| `docs/benchmark_reading.md` | A few questions, hints and reference queries, quoted to discuss them | Quoted and commented |
| `results/*.jsonl` | Question ids, database names and the project's own generated queries (no benchmark text, apart from occasional values copied by the model) | None |

These files are shared under **CC BY-SA 4.0**, with credit to the authors above. The rest of the repository
(code, report, the project's own results) is the project's own work; the code is MIT-licensed.
