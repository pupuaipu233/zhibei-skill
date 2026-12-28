#!/usr/bin/env python3
"""Explainable offline title search over the small, bundled precedent collection."""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "projects.jsonl"
DATABASE = DATA.with_name("precedents.sqlite3")
EXPANSIONS: dict[str, tuple[str, ...]] = {
    "药箱": ("智能药箱", "药盒", "用药提醒", "服药提醒", "服药记录", "药品管理", "老人用药", "老年人"),
    "药盒": ("智能药箱", "用药提醒", "服药提醒", "服药记录", "老人用药", "老年人"),
    "双创": ("创新创业", "大学生创业", "创新训练", "创业训练", "双创助手", "高校双创", "选题"),
    "选题": ("课题", "项目申报", "立项", "创新创业", "创新训练", "双创"),
    "字幕": ("课堂记录", "课堂笔记", "语音转写", "语音识别", "听障", "笔记"),
    "笔记": ("课堂记录", "课堂笔记", "学习辅助", "语音转写", "听障"),
    "仓储": ("货架", "仓库", "找货", "库存管理", "物流"),
    "老人": ("老年人", "适老", "助老", "养老"),
}
GENERIC_CJK_BIGRAMS = {"智能", "高校", "平台", "服务", "系统", "大学", "学生", "项目", "研究", "创新", "创意", "技术", "发展", "应用", "基于"}


def normalize(value: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", value).casefold())


def get_phrases(query: str) -> list[str]:
    original = query.strip()
    if not original:
        raise ValueError("Search phrase cannot be empty.")
    phrases = [original]
    cleaned = normalize(original)
    for trigger, additions in EXPANSIONS.items():
        if trigger in cleaned:
            phrases.extend(additions)
    for quoted in re.findall(r"[\u3400-\u9fff]{2,}|[a-z0-9][a-z0-9+._-]*", cleaned):
        if len(quoted) >= 2:
            phrases.append(quoted)
            if re.fullmatch(r"[\u3400-\u9fff]+", quoted):
                phrases.extend(
                    quoted[index:index + width]
                    for width in range(2, min(4, len(quoted)) + 1)
                    for index in range(len(quoted) - width + 1)
                    if width > 2 or quoted[index:index + width] not in GENERIC_CJK_BIGRAMS
                )
    return list(dict.fromkeys(normalize(term) for term in phrases if term.strip()))


def rank(records: list[dict], query: str) -> list[dict]:
    phrases = get_phrases(query)
    query_norm = normalize(query)
    out = []
    for row in records:
        title = normalize(row.get("title", ""))
        if not title:
            continue
        matches = [term for term in phrases if len(term) >= 2 and term in title]
        if not matches:
            continue
        exact = query_norm and query_norm in title
        # A direct phrase match outranks a broad related-word hit.
        score = (100 if exact else 0) + sum(min(12, len(term)) for term in matches)
        if row.get("source") == "bupt_2025":
            score += 1
        out.append({**row, "score": score, "matched_terms": matches, "direct_phrase_match": bool(exact)})
    out.sort(key=lambda item: (-item["score"], -int(item.get("year", 0)), item.get("title", "")))
    return out


def load_candidates(phrases: list[str], source: str | None) -> list[dict]:
    if not DATABASE.is_file():
        raise FileNotFoundError(f"SQLite index missing: {DATABASE}. Rebuild it with python scripts/build_index.py")
    terms = [term for term in phrases if len(term) >= 2]
    if not terms:
        return []
    clauses = ["title LIKE ? ESCAPE '\\'"] * len(terms)
    statement = "SELECT source, year, id, title, type, institution, department, award FROM projects WHERE "
    parameters: list[str] = []
    if source:
        statement += "source = ? AND "
        parameters.append(source)
    statement += "(" + " OR ".join(clauses) + ") ORDER BY year DESC, title"
    parameters.extend("%" + term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%" for term in terms)
    connection = sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in connection.execute(statement, parameters)]
    finally:
        connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="A task, project, or problem phrase")
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--source", help="Optional exact source, such as bupt_2025 or cx_2024")
    parser.add_argument("--json", action="store_true", help="Write machine-readable JSON")
    args = parser.parse_args()
    with sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True) as database:
        total_records = database.execute("SELECT COUNT(*) FROM projects" + (" WHERE source = ?" if args.source else ""), (args.source,) if args.source else ()).fetchone()[0]
    records = load_candidates(get_phrases(args.query), args.source)
    results = rank(records, args.query)
    if args.json:
        print(json.dumps({"query": args.query, "collection_records": total_records, "candidate_records": len(records), "expansion_terms": get_phrases(args.query)[1:], "results": results[:max(0, args.limit)]}, ensure_ascii=False, indent=2))
    else:
        print(f"Found {len(results)} title-level matches among {total_records} collection records ({len(records)} candidate rows). This is not an exhaustive search.")
        print("Search terms:", ", ".join(get_phrases(args.query)))
        for result in results[:max(0, args.limit)]:
            label = "DIRECT" if result["direct_phrase_match"] else "RELATED"
            print(f"\n[{label}] {result['year']} | {result['source']} | {result.get('type','')} | {result.get('institution','')} | {result.get('id','')}")
            print(f"  {result['title']}")
            print("  Matched:", ", ".join(result["matched_terms"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
