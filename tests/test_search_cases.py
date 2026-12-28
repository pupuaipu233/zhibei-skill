import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

from scripts.build_index import DATABASE
from scripts.search_cases import DATA, get_phrases, load_candidates, rank


class SearchCasesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines() if line]

    def test_collection_has_expected_source_counts_and_no_names(self):
        self.assertEqual(len(self.rows), 10083)
        self.assertEqual(sum(row["source"] == "bupt_2025" for row in self.rows), 534)
        self.assertEqual(sum(row["source"].startswith("cx_") for row in self.rows), 9549)
        allowed = {"source", "year", "id", "title", "type", "institution", "department", "award"}
        self.assertTrue(all(set(row) == allowed for row in self.rows))

    def test_finds_campus_precedents_and_explains_expansions(self):
        results = rank([row for row in self.rows if row["source"] == "bupt_2025"], "智能药箱")
        self.assertTrue(any(row["id"] == "202513015" for row in results))
        self.assertIn("服药提醒", get_phrases("智能药箱"))

    def test_direct_double_creation_titles_rank_high_and_show_reason(self):
        results = rank([row for row in self.rows if row["source"] == "bupt_2025"], "高校双创智能助手")
        ids = {row["id"] for row in results}
        self.assertTrue({"202515013", "202515018"}.issubset(ids))
        self.assertTrue(all(row["matched_terms"] for row in results))
        self.assertEqual(results[0]["id"], "202515013")
        self.assertFalse(results[0]["direct_phrase_match"])

    def test_unrelated_query_returns_no_claim_of_exhaustiveness(self):
        results = rank(self.rows, "a completely unrelated word zzqqvv")
        self.assertEqual(results, [])

    def test_sqlite_index_matches_source_rows_without_requiring_writes(self):
        self.assertTrue(DATABASE.exists())
        with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as connection:
            total = connection.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        self.assertEqual(total, len(self.rows))
        candidates = load_candidates(get_phrases("智能药箱"), "bupt_2025")
        self.assertTrue(any(row["id"] == "202513015" for row in candidates))

    def test_json_output_remains_unicode_and_truthful_about_title_only_scope(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "search_cases.py"
        completed = __import__("subprocess").run(
            [__import__("sys").executable, str(script), "智能药箱", "--source", "bupt_2025", "--json"],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["collection_records"], 534)
        self.assertTrue(any(row["id"] == "202513015" for row in payload["results"]))
        self.assertEqual(payload["results"][0]["title"], "面向老年人的智能药箱产品设计")


if __name__ == "__main__":
    unittest.main()
