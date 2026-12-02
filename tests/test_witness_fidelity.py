import json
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

    def test_exact_author_approved_edit_passes_and_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "01-original-research/digital-witnesses/wuguo"
            edited = root / "01-original-research/authoritative-text/edition/chapters"
            source.mkdir(parents=True)
            edited.mkdir(parents=True)
            for chapter in __import__("validate_witness_fidelity").CHAPTERS:
                source_text = f"## {chapter}回\n正文"
                edited_text = source_text
                if chapter == "第二十六":
                    source_text = "## 第二十六回\n判词误落入井。"
                    edited_text = "## 第二十六回\n判词误足入井。"
                (source / f"{chapter}回全文WUGUO.txt").write_text(source_text, encoding="utf-8")
                (edited / f"{chapter}回.txt").write_text(edited_text, encoding="utf-8")
            registry = root / "00-project/approved-text-edits.json"
            registry.parent.mkdir(parents=True)
            registry.write_text(json.dumps({
                "schema_version": "1.0",
                "approved_edits": [{
                    "decision_id": "AUTHOR-TEST-001",
                    "chapter": "第二十六",
                    "source_text": "误落入井",
                    "edited_text": "误足入井",
                    "occurrences": 1
                }]
            }, ensure_ascii=False), encoding="utf-8")
            report = validate(root, "01-original-research/digital-witnesses/wuguo",
                              "01-original-research/authoritative-text/edition")
            self.assertEqual(report["status"], "passed")
            self.assertEqual(report["passed_chapters"], 40)
            ch26 = next(item for item in report["chapters"] if item["chapter"] == "第二十六")
            self.assertEqual(ch26["approved_edits_applied"], ["AUTHOR-TEST-001"])
            self.assertFalse(ch26["source_identical"])

    def test_unapproved_extra_change_still_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "01-original-research/digital-witnesses/wuguo"
            edited = root / "01-original-research/authoritative-text/edition/chapters"
            source.mkdir(parents=True)
            edited.mkdir(parents=True)
            for chapter in __import__("validate_witness_fidelity").CHAPTERS:
                body = "正文"
                if chapter == "第二十六":
                    (source / f"{chapter}回全文WUGUO.txt").write_text("## 第二十六回\n误落入井。", encoding="utf-8")
                    (edited / f"{chapter}回.txt").write_text("## 第二十六回\n误足入井。另有未批准改动。", encoding="utf-8")
                else:
                    (source / f"{chapter}回全文WUGUO.txt").write_text(f"## {chapter}回\n{body}", encoding="utf-8")
                    (edited / f"{chapter}回.txt").write_text(f"## {chapter}回\n{body}", encoding="utf-8")
            registry = root / "00-project/approved-text-edits.json"
            registry.parent.mkdir(parents=True)
            registry.write_text(json.dumps({
                "schema_version": "1.0",
                "approved_edits": [{
                    "decision_id": "AUTHOR-TEST-001",
                    "chapter": "第二十六",
                    "source_text": "误落入井",
                    "edited_text": "误足入井",
                    "occurrences": 1
                }]
            }, ensure_ascii=False), encoding="utf-8")
            report = validate(root, "01-original-research/digital-witnesses/wuguo",
                              "01-original-research/authoritative-text/edition")
            self.assertEqual(report["status"], "failed")
            ch26 = next(item for item in report["chapters"] if item["chapter"] == "第二十六")
            self.assertFalse(ch26["identical"])


if __name__ == "__main__":
    unittest.main()
