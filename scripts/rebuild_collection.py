#!/usr/bin/env python3
"""Deterministically rebuild the 10,083-row JSONL corpus and SQLite index."""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "source"
JSONL = ROOT / "data" / "projects.jsonl"
EXPECTED_CONTEST_ROWS = {2024: 4640, 2025: 4909}
CATEGORIES = {
    "产业命题赛道": "产业赛道",
    "产业赛道": "产业赛道",
    "高教主赛道": "高教主赛道",
    "红旅赛道": "红旅赛道",
    "萌芽赛道": "萌芽赛道",
    "职教赛道": "职教赛道",
}
EXPECTED_FILE_ROWS = {
    "创新大赛2024_产业命题赛道.csv": 449,
    "创新大赛2024_高教主赛道.csv": 2531,
    "创新大赛2024_红旅赛道.csv": 721,
    "创新大赛2024_萌芽赛道.csv": 200,
    "创新大赛2024_职教赛道.csv": 739,
    "创新大赛2025_产业赛道.csv": 660,
    "创新大赛2025_高教主赛道.csv": 2706,
    "创新大赛2025_红旅赛道.csv": 662,
    "创新大赛2025_萌芽赛道.csv": 200,
    "创新大赛2025_职教赛道.csv": 681,
}


def json_line(record: dict) -> str:
    return json.dumps(record, ensure_ascii=False, separators=(",", ":"))


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def build_records() -> list[dict]:
    campus_path = SOURCES / "bupt_2025_projects_redacted.csv"
    campus = read_csv(campus_path)
    campus_fields = {"项目编号", "项目名称", "项目类型", "项目所属学院"}
    if not campus or any(set(row) != campus_fields for row in campus):
        raise ValueError(f"Campus CSV must contain exactly these four redacted columns: {', '.join(sorted(campus_fields))}")
    if len(campus) != 534:
        raise ValueError(f"Expected 534 campus records, got {len(campus)}. Reconcile the source before rebuilding.")
    records: list[dict] = []
    for row in campus:
        records.append({
            "source": "bupt_2025", "year": 2025, "id": row["项目编号"].strip(),
            "title": row["项目名称"].strip(), "type": row["项目类型"].strip(),
            "institution": "北京邮电大学", "department": row["项目所属学院"].strip(), "award": "",
        })
    for name, expected_rows in sorted(EXPECTED_FILE_ROWS.items()):
        path = SOURCES / name
        if not path.is_file():
            raise FileNotFoundError(f"Missing published source file: {path}")
        match = re.fullmatch(r"创新大赛(2024|2025)_(.+)\.csv", name)
        if not match or match[2] not in CATEGORIES:
            raise ValueError(f"No known source mapping for {name}")
        year = int(match[1])
        source_rows = read_csv(path)
        if len(source_rows) != expected_rows:
            raise ValueError(f"{name}: expected {expected_rows} rows, got {len(source_rows)}")
        required = {"项目名称", "学校", "奖级", "地区"}
        if not source_rows or any(set(row) != required for row in source_rows):
            raise ValueError(f"Unexpected public competition CSV columns in {name}")
        for number, row in enumerate(source_rows, start=1):
            title = (row.get("项目名称") or "").strip()
            if not title:
                raise ValueError(f"Blank award-list title in {name}, row {number + 1}")
            records.append({
                "source": f"cx_{year}", "year": year, "id": f"{path.stem}-{number}",
                "title": title, "type": CATEGORIES[match[2]],
                "institution": (row.get("学校") or "").strip(), "department": "",
                "award": (row.get("奖级") or "").strip(),
            })
    for year, expected in EXPECTED_CONTEST_ROWS.items():
        count = sum(row["source"] == f"cx_{year}" for row in records)
        if count != expected:
            raise ValueError(f"{year} contest source reconciliation failed: {count} vs {expected}")
    return records


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        records = build_records()
        if len(records) != 10083:
            raise ValueError(f"Unexpected collection size: {len(records)}")
        temporary = JSONL.with_suffix(".jsonl.tmp")
        temporary.write_text("\n".join(map(json_line, records)) + "\n", encoding="utf-8", newline="\n")
        temporary.replace(JSONL)
        from build_index import build
        indexed = build()
        if indexed != len(records):
            raise ValueError(f"SQLite index row count mismatch: {indexed} vs {len(records)}")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Could not rebuild the public collection: {exc}", file=sys.stderr)
        return 2
    print(f"Rebuilt {len(records):,} title-level records, checked CSV totals for both years, and recreated the SQLite index.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
