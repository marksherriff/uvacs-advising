"""Run:  python3 -m unittest _scripts/test_update_special_topics.py   (from the repo root)"""
import json, shutil, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_special_topics as u

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "sis_1272_special_topics.json"


class SpecialTopicsTests(unittest.TestCase):
    def setUp(self):
        self.classes = json.loads(FIXTURE.read_text())["classes"]
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_filters_and_counts(self):
        s = u.build_sections(self.classes, "1272")
        self.assertEqual(len(s), 30)  # no CS 1110, no cancelled section
        self.assertEqual(sum(x["career"] == "GRAD" for x in s), 14)
        self.assertEqual(s[0]["career"], "UGRD")

    def test_meeting_format_and_key(self):
        s = {x["key"]: x for x in u.build_sections(self.classes, "1272")}
        self.assertEqual(s["1272-4501-006"]["meets"], "M/W 3:30–4:45 PM")
        self.assertEqual(s["1272-1501-001"]["meets"], "W 5:00–5:50 PM")
        self.assertEqual(s["1272-4501-007"]["meets"], "M/W/F 1:00–1:50 PM")
        self.assertEqual(s["1272-6501-005"]["match"], "gr--security-of-ai-systems--hassan")

    def test_term_label(self):
        self.assertEqual(u.term_label("1272"), "Spring 2027")
        self.assertEqual(u.term_label("1268"), "Fall 2026")

    def test_idempotent_and_carry_forward(self):
        s = u.build_sections(self.classes, "1272")
        self.assertTrue(u.write_term_file("1272", s, self.tmp))
        self.assertFalse(u.write_term_file("1272", s, self.tmp))  # unchanged -> no rewrite
        details = self.tmp / "d.yml"
        added, needs = u.sync_details(s, details)
        self.assertEqual(added, 30)
        self.assertEqual(len(needs), 30)
        # hand-write one description, then a later term offers the same course
        text = details.read_text().replace(
            "description: ''", "description: Hand written", 1)
        details.write_text(text)
        later = [dict(c, strm="1278") for c in self.classes]
        s2 = u.build_sections(later, "1278")
        added2, needs2 = u.sync_details(s2, details)
        self.assertEqual(added2, 30)
        self.assertTrue(any("carried over" in why for _, why in needs2))
        # a second run adds nothing and never touches existing text
        self.assertEqual(u.sync_details(s2, details)[0], 0)
        self.assertIn("Hand written", details.read_text())

    def test_empty_response_is_refused(self):
        empty = self.tmp / "empty.json"
        empty.write_text(json.dumps({"classes": [c for c in self.classes if c["catalog_nbr"] == "1110"]}))
        rc = u.main(["--fixture", str(empty), "--data-dir", str(self.tmp)])
        self.assertEqual(rc, 1)
        self.assertFalse((self.tmp / "special_topics").exists())


if __name__ == "__main__":
    unittest.main()
