import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_witness_fidelity import compare_chapter, normalize_witness_body, validate


class WitnessFidelityTests(unittest.TestCase):
    def test_removes_only_acquisition_metadata_and_generated_heading(self):
        source = "来源：WUGUO\n获取日期：2026-12-01\n## 第一回 标题\n\n正文甲。\n\n原文疑字说明：缺字待核"
        edited = "## 第一回 标题\n\n正文甲。"
        self.assertEqual(normalize_witness_body(source), normalize_witness_body(edited))
        self.assertTrue(compare_chapter(source, edited)["identical"])

    def test_does_not_silently_normalize_body_characters(self):
        result = compare_chapter("## 第一回\n正文甲。", "## 第一回\n正文乙。")
        self.assertFalse(result["identical"])
        self.assertEqual(result["first_difference"]["offset"], 2)

    def test_project_validation_requires_all_forty_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "01-original-research/digital-witnesses/wuguo"
            edited = root / "01-original-research/authoritative-text/edition/chapters"
            source.mkdir(parents=True)
            edited.mkdir(parents=True)
            (source / "第一回全文WUGUO.txt").write_text("来源：WUGUO\n## 第一回\n正文", encoding="utf-8")
            (edited / "第一回.txt").write_text("## 第一回\n正文", encoding="utf-8")
            report = validate(root, "01-original-research/digital-witnesses/wuguo",
                              "01-original-research/authoritative-text/edition")
            self.assertEqual(report["expected_chapters"], 40)
            self.assertEqual(report["passed_chapters"], 1)
            self.assertEqual(report["failed_chapters"], 39)
            self.assertEqual(report["status"], "failed")


if __name__ == "__main__":
    unittest.main()
