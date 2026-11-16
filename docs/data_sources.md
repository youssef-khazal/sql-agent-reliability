# Data sources (not included in the repository)

1. **BIRD Mini-Dev**, 2024 SQLite release: download the Mini-Dev archive from
   https://github.com/bird-bench/mini_dev (link in its README) and unpack it so that
   `data/raw/minidev/MINIDEV/mini_dev_sqlite.json` and `data/raw/minidev/MINIDEV/dev_databases/<db>/` exist.
   The file used has 500 entries (498 distinct questions; ids 137 and 138 are listed twice) and is dated
   19 June 2024. The BIRD team later published a different set of questions on Hugging Face under the same
   name (2025); it is not the one used here.
2. **Arcwise-Plat-SQL**: `data/arcwise_plat_sql_only_with_diff.json` from
   https://github.com/uiuc-kang-lab/text_to_sql_benchmarks at commit
   `fe766045c55b6875a43b30e9ac7683df5582f8cf` (27 August 2026), saved as
   `data/raw/arcwise/arcwise_plat_sql_only_with_diff.json`.

Both are CC BY-SA 4.0 (see `DATA_LICENSE.md`).
