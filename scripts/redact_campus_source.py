#!/usr/bin/env python3
"""Extract a strictly allowlisted campus project table from a local BUPT workbook."""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ALLOWED_COLUMNS = ("项目编号", "项目名称", "项目类型", "项目所属学院")


def extract(input_path: Path, output_path: Path) -> int:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError("This one-off source extraction step needs openpyxl. Install it with py -3 -m pip install openpyxl.") from exc
    book = load_workbook(input_path, read_only=True, data_only=True)
    sheet = book.active
    header = tuple(cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1)))
    missing = set(ALLOWED_COLUMNS) - set(header)
    if missing:
        book.close()
        raise ValueError(f"Expected campus source columns were not found: {', '.join(sorted(missing))}")
    positions = {name: header.index(name) for name in ALLOWED_COLUMNS}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(ALLOWED_COLUMNS)
        for row in sheet.iter_rows(min_row=2, values_only=True):
            values = [row[positions[name]] for name in ALLOWED_COLUMNS]
            if values[1] is None or not str(values[1]).strip():
                continue
            identifier = values[0]
            if isinstance(identifier, float) and identifier.is_integer():
                identifier = int(identifier)
            if identifier is None:
                raise ValueError("Found a campus project without its public project ID")
            writer.writerow([str(identifier).strip(), str(values[1]).strip(), str(values[2] or "").strip(), str(values[3] or "").strip()])
            count += 1
    book.close()
    return count


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Official campus XLSX. Keep the source local because it includes student names.")
    parser.add_argument("--output", required=True, type=Path, help="An allowlisted CSV containing only IDs, titles, types, and colleges.")
    args = parser.parse_args()
    try:
        count = extract(args.input, args.output)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Could not create the redacted campus source: {exc}", file=sys.stderr)
        return 2
    print(f"Extracted {count} project rows. Only the four explicitly allowlisted fields were retained.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
