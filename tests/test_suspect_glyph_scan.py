import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from scan_suspect_glyphs import scan_text, scan_project


class SuspectGlyphScanTests(unittest.TestCase):
    def test_finds_ascii_question_mark_and_private_use_glyph(self):
        hits = scan_text("正常文字?以及私用字")
        self.assertEqual([item["kind"] for item in hits], ["ASCII_QUESTION_MARK", "PRIVATE_USE_AREA"])
        self.assertEqual([item["codepoint"] for item in hits], ["U+003F", "U+E128"])

    def test_scanner_does_not_rewrite_text(self):
        original = "缺字?与私用字"
        self.assertEqual(len(scan_text(original)), 2)
        self.assertEqual(original, "缺字?与私用字")

    def test_project_inventory_is_review_required_not_auto_corrected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            chapters = root / "edition/chapters"
            chapters.mkdir(parents=True)
            (chapters / "第一回.txt").write_text("正文?", encoding="utf-8")
            report = scan_project(root, "edition")
            self.assertEqual(report["chapter_files"], 1)
            self.assertEqual(report["occurrence_count"], 1)
            self.assertEqual(report["status"], "review_required")


if __name__ == "__main__":
    unittest.main()
