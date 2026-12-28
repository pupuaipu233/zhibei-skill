#!/usr/bin/env python3
"""Explainable offline title search over the small, bundled precedent collection."""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import unicodedata
from contextlib import closing
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "projects.jsonl"
DATABASE = DATA.with_name("precedents.sqlite3")
SOURCE_URLS = {
    "bupt_2025": "https://jwbs.bupt.edu.cn/info/1012/1271.htm",
    "cx_2024": "https://www.moe.gov.cn/srcsite/A08/s7056/202504/t20250418_1187857.html",
    "cx_2025": "https://www.moe.gov.cn/srcsite/A08/s7056/202602/t20260227_1429516.html",
}
MEDICATION = ("智能药箱", "药箱", "药盒", "用药提醒", "服药提醒", "服药记录", "药品管理", "老人用药")
EXPANSIONS: dict[str, tuple[str, ...]] = {
    **dict.fromkeys(MEDICATION, MEDICATION),
    "双创": ("创新创业", "大学生创业", "创新训练", "创业训练", "双创助手", "高校双创", "选题"),
    "选题": ("课题", "项目申报", "立项", "创新创业", "创新训练", "双创"),
    "字幕": ("课堂记录", "课堂笔记", "语音转写", "语音识别", "听障学生", "听障儿童", "听觉信息可视"),
    "笔记": ("课堂记录", "课堂笔记", "学习辅助", "语音转写", "听障"),
    "仓储": ("货架", "仓库", "找货", "库存管理", "物流"),
    "老人": ("老年人", "适老", "助老", "养老"),
}
GENERIC_CJK_BIGRAMS = {"智能", "高校", "平台", "服务", "系统", "大学", "学生", "项目", "研究", "创新", "创意", "技术", "发展", "应用", "基于", "校园", "宿舍", "训练", "学习", "计划", "工具", "设计", "助手", "新手", "用户", "小程序", "软件", "教学", "课堂"}
BROAD_TERMS = GENERIC_CJK_BIGRAMS | {"ai", "app"}
VOCABULARY = BROAD_TERMS | set(EXPANSIONS) | {word for values in EXPANSIONS.values() for word in values} | {
    "智能助手", "提醒", "用药", "独居", "字幕", "笔记", "文玩", "手工串珠",
    "自行车", "骑行", "夜跑", "篮球", "足球", "排球", "羽毛球", "机器人",
    "烘焙", "摄影", "手串", "游戏", "语言交换", "播客", "剪辑", "环保", "外卖",
    "收纳", "宠物", "志愿服务", "无障碍", "背单词", "药箱", "药盒", "发球",
}
TOKEN = re.compile("|".join(sorted(VOCABULARY, key=lambda word: (-len(word), word))))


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
            phrases.append(trigger)
            phrases.extend(additions)
    for token in TOKEN.findall(cleaned):
        if token not in BROAD_TERMS:
            phrases.append(token)
    # Unknown concepts remain intact for a direct title check. Never manufacture
    # evidence by matching arbitrary two-character fragments from a Chinese phrase.
    if len(cleaned) >= 3:
        phrases.append(cleaned)
    return list(dict.fromkeys(normalize(term) for term in phrases if term.strip()))


def rank(records: list[dict], query: str) -> list[dict]:
    phrases = get_phrases(query)
    query_norm = normalize(query)
    out = []
    for row in records:
        title = normalize(row.get("title", ""))
        if not title:
            continue
        all_matches = [term for term in phrases if len(term) >= 2 and term in title]
        exact = query_norm and query_norm not in BROAD_TERMS and query_norm in title
        matches = [term for term in all_matches if term not in BROAD_TERMS]
        if not exact and not matches:
            continue
        # Count overlapping snippets only once. Keep a short explanation for the student.
        matches = [t for t in matches if not any(t != other and t in other for other in matches)]
        score = sum(min(12, len(term)) * (2 if term in query_norm else 1) for term in matches)
        if row.get("source") == "bupt_2025":
            score += 1
        out.append({**row, "source_url": SOURCE_URLS.get(row["source"]), "score": score, "matched_terms": matches, "direct_phrase_match": bool(exact)})
    out.sort(key=lambda item: (not item["direct_phrase_match"], -item["score"], -int(item.get("year", 0)), item.get("title", "")))
    return out


def load_candidates(phrases: list[str], source: str | None) -> list[dict]:
    if not DATABASE.is_file():
        raise FileNotFoundError(f"SQLite index missing: {DATABASE}. Rebuild it with python scripts/build_index.py")
    terms = [term for term in phrases if len(term) >= 2]
    if not terms:
        return []
    # Normalize each title once. Raw SQL LIKE misses spaces, full-width forms and mixed case.
    statement = "SELECT source, year, id, title, type, institution, department, award FROM projects"
    parameters = ()
    if source:
        statement += " WHERE source = ?"
        parameters = (source,)
    connection = sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        candidates = []
        for row in connection.execute(statement, parameters):
            title = normalize(row["title"])
            if any(term in title for term in terms):
                candidates.append(dict(row))
        return candidates
    finally:
        connection.close()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="A task, project, or problem phrase")
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--source", choices=tuple(SOURCE_URLS), help="Optional exact source, such as bupt_2025 or cx_2024")
    parser.add_argument("--json", action="store_true", help="Write machine-readable JSON")
    args = parser.parse_args()
    if not DATABASE.is_file():
        parser.error("SQLite 索引缺失，请运行 scripts/build_index.py 后重试。")
    if not args.query.strip():
        parser.error("Enter a title or task phrase.")
    with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as database:
        total_records = database.execute("SELECT COUNT(*) FROM projects" + (" WHERE source = ?" if args.source else ""), (args.source,) if args.source else ()).fetchone()[0]
    records = load_candidates(get_phrases(args.query), args.source)
    results = rank(records, args.query)
    if args.json:
        print(json.dumps({"query": args.query, "collection_records": total_records, "candidate_records": len(results), "expansion_terms": get_phrases(args.query)[1:], "results": results[:max(0, args.limit)]}, ensure_ascii=False, indent=2))
    else:
        print(f"Usable title leads: {len(results)} of {total_records:,} collection records scanned. No result means this collection found no usable title lead, not that no precedent exists.")
        print("Search terms:", ", ".join(get_phrases(args.query)))
        for result in results[:max(0, args.limit)]:
            label = "原词命中" if result["direct_phrase_match"] else "具体主题线索"
            print(f"\n[{label}] {result['year']} | {result['source']} | {result.get('type','')} | {result.get('institution','')} | {result.get('id','')}")
            print(f"  {result['title']}")
            print("  Source:", result["source_url"])
            print("  Matched:", ", ".join(result["matched_terms"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
