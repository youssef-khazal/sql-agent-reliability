"""Access to the BIRD Mini-Dev databases (SQLite): questions, schema text, safe read-only execution."""

from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIRD = ROOT / "data" / "raw" / "minidev" / "MINIDEV"

# Databases are split once, by database, so that every choice (prompts, thresholds) is made on the
# development half and judged on databases the agent was never tuned on.
DEV_DBS = ["california_schools", "card_games", "debit_card_specializing", "formula_1", "student_club", "toxicology"]
TEST_DBS = ["codebase_community", "european_football_2", "financial", "superhero", "thrombosis_prediction"]


def questions(split: str | None = None) -> list[dict]:
    """The 498 distinct Mini-Dev questions (id, db_id, question, evidence, gold SQL, difficulty)."""
    qs = json.loads((BIRD / "mini_dev_sqlite.json").read_text(encoding="utf-8"))
    seen = set()   # the file lists two questions twice (ids 137 and 138): 498 distinct questions
    qs = [q for q in qs if not (q["question_id"] in seen or seen.add(q["question_id"]))]
    if split == "dev":
        return [q for q in qs if q["db_id"] in DEV_DBS]
    if split == "test":
        return [q for q in qs if q["db_id"] in TEST_DBS]
    return qs


def db_path(db_id: str) -> Path:
    return BIRD / "dev_databases" / db_id / f"{db_id}.sqlite"


def connect(db_id: str) -> sqlite3.Connection:
    """Read-only connection: the agent can never change a database."""
    return sqlite3.connect(f"file:{db_path(db_id).as_posix()}?mode=ro", uri=True, check_same_thread=False)


def execute(db_id: str, sql: str, timeout: float = 30.0, max_rows: int = 100_000) -> dict:
    """Run one query. Returns {"ok": True, "rows": [...], "columns": [...]} or {"ok": False, "error": "..."}.
    The query is interrupted after `timeout` seconds."""
    con = connect(db_id)
    timer = threading.Timer(timeout, con.interrupt)
    timer.start()
    deadline = time.time() + timeout   # second guard, checked by SQLite itself every 100,000 steps
    con.set_progress_handler(lambda: 1 if time.time() > deadline else 0, 100_000)
    try:
        cur = con.execute(sql)
        rows = cur.fetchmany(max_rows + 1)
        cols = [d[0] for d in cur.description] if cur.description else []
        return {"ok": True, "rows": rows[:max_rows], "columns": cols, "truncated": len(rows) > max_rows}
    except sqlite3.Error as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}
    finally:
        timer.cancel()
        con.close()


def schema_text(db_id: str, samples: int = 3) -> str:
    """The database described for the model: one CREATE-like block per table, with column types,
    keys and a few example values per column."""
    con = connect(db_id)
    out = []
    tables = [r[0] for r in con.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name")]
    for t in tables:
        cols = con.execute(f'pragma table_info("{t}")').fetchall()
        fks = {r[3]: (r[2], r[4]) for r in con.execute(f'pragma foreign_key_list("{t}")')}
        lines = []
        for _, name, typ, _, _, pk in cols:
            ex = [r[0] for r in con.execute(f'select distinct "{name}" from "{t}" where "{name}" is not null limit {samples}')]
            ex = ", ".join(repr(x)[:40] for x in ex)
            extra = " primary key" if pk else ""
            if name in fks:
                extra += f' references "{fks[name][0]}"("{fks[name][1]}")'
            lines.append(f'  "{name}" {typ or "TEXT"}{extra},  -- e.g. {ex}')
        out.append(f'CREATE TABLE "{t}" (\n' + "\n".join(lines) + "\n);")
    con.close()
    return "\n\n".join(out)
