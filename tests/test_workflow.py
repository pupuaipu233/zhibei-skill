import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path

from scripts.create_brief import render
from scripts.rebuild_collection import build_records
from scripts.search_cases import DATABASE, DATA, SOURCE_URLS, get_phrases, load_candidates, rank

ROOT = Path(__file__).resolve().parents[1]


class ConsultationTests(unittest.TestCase):
    def test_all_three_layers_match_row_for_row(self):
        rows = build_records()
        self.assertEqual(rows, [json.loads(line) for line in DATA.read_text(encoding="utf8").splitlines()])
        self.assertEqual(set(SOURCE_URLS), {r["source"] for r in rows})
        self.assertEqual(Counter(r["year"] for r in rows if r["award"] == "入围总决赛"),
                         {2024: 410, 2025: 180})
        with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            self.assertEqual(rows, [dict(r) for r in db.execute("SELECT * FROM projects ORDER BY rowid")])

    def test_direct_and_related_hits_are_distinct(self):
        for phrase, direct in [("智能药箱", True), ("用药提醒", False), ("药盒", False)]:
            rows = load_candidates(get_phrases(phrase), "bupt_2025")
            results = rank(rows, phrase)
            self.assertEqual([r["id"] for r in results], ["202513015"])
            self.assertEqual(results[0]["direct_phrase_match"], direct)
            self.assertEqual(results[0]["matched_terms"], ["智能药箱"])
            self.assertIn("jwbs.bupt.edu.cn", results[0]["source_url"])

    def test_caption_lookup_avoids_generic_classroom_hits(self):
        phrase = "课堂字幕"
        results = rank(load_candidates(get_phrases(phrase), None), phrase)
        self.assertTrue(any("听障学生" in r["title"] for r in results[:4]))
        self.assertFalse(any(r["matched_terms"] == ["课堂"] for r in results))

    def test_example_can_be_rendered_by_stdin_in_a_new_workspace(self):
        example = ROOT / "examples/medication-reminder.json"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "出 单" / "药箱.html"
            subprocess.run([sys.executable, str(ROOT / "scripts/create_brief.py"),
                            "--input", "-", "--output", str(output)],
                           input=example.read_bytes(), cwd=directory, capture_output=True, check=True)
            self.assertEqual(output.read_text(encoding="utf8"),
                             (ROOT / "examples/medication-reminder-brief.html").read_text(encoding="utf8"))
            self.assertEqual(list(Path(directory).rglob("*.json")), [])

    def test_unresolved_choice_and_untrusted_input(self):
        page = render({"project": "<模拟>", "evidence": [{"label": "未核验", "url": "javascript:alert(1)"}]})
        self.assertIn("待与学生确认", page)
        self.assertIn("&lt;模拟&gt;", page)
        self.assertNotIn("javascript:", page)


if __name__ == "__main__":
    unittest.main()
