#!/usr/bin/env python3
"""Rebuild the zero-dependency, read-only SQLite precedent index from JSONL."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "projects.jsonl"
DATABASE = ROOT / "data" / "precedents.sqlite3"


def build() -> int:
    rows = (json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines() if line.strip())
    with sqlite3.connect(DATABASE) as database:
        database.execute("PRAGMA journal_mode=DELETE")
        database.executescript(
            """
            DROP TABLE IF EXISTS projects;
            CREATE TABLE projects (
              source TEXT NOT NULL,
              year INTEGER NOT NULL,
              id TEXT NOT NULL,
              title TEXT NOT NULL,
              type TEXT NOT NULL DEFAULT '',
              institution TEXT NOT NULL DEFAULT '',
              department TEXT NOT NULL DEFAULT '',
              award TEXT NOT NULL DEFAULT '',
              PRIMARY KEY (source, id)
            );
            CREATE INDEX projects_source_year ON projects(source, year);
            """
        )
        batch = []
        count = 0
        for row in rows:
            batch.append(tuple(str(row.get(key, "")) if key not in {"year"} else int(row[key]) for key in ("source", "year", "id", "title", "type", "institution", "department", "award")))
            if len(batch) == 1000:
                database.executemany("INSERT INTO projects VALUES (?, ?, ?, ?, ?, ?, ?, ?)", batch)
                count += len(batch)
                batch.clear()
        if batch:
            database.executemany("INSERT INTO projects VALUES (?, ?, ?, ?, ?, ?, ?, ?)", batch)
            count += len(batch)
        database.execute("PRAGMA user_version=1")
    return count


if __name__ == "__main__":
    total = build()
    print(f"Built {DATABASE.name}: {total:,} rows from {DATA.name}.")
