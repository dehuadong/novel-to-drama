import json
import subprocess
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
            source = chapters / "第一回.txt"
            original = "正文?"
            source.write_text(original, encoding="utf-8")
            report = scan_project(root, "edition")
            self.assertEqual(report["chapter_files"], 1)
            self.assertEqual(report["occurrence_count"], 1)
            self.assertEqual(report["status"], "review_required")
            self.assertEqual(source.read_text(encoding="utf-8"), original)

    def test_missing_chapters_directory_is_not_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = scan_project(Path(tmp), "edition")
            self.assertEqual(report["status"], "not_scanned")
            self.assertEqual(report["reason"], "chapters_directory_missing")
            self.assertEqual(report["chapter_files"], 0)
            self.assertEqual(report["occurrence_count"], 0)
            self.assertEqual(report["chapters"], [])

    def test_chapters_path_that_is_a_file_is_not_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "edition").mkdir()
            (root / "edition/chapters").write_text("not a directory", encoding="utf-8")
            report = scan_project(root, "edition")
            self.assertEqual(report["status"], "not_scanned")
            self.assertEqual(report["reason"], "chapters_path_not_directory")
            self.assertEqual(report["chapter_files"], 0)
            self.assertEqual(report["occurrence_count"], 0)

    def test_empty_chapters_directory_is_not_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "edition/chapters").mkdir(parents=True)
            report = scan_project(Path(tmp), "edition")
            self.assertEqual(report["status"], "not_scanned")
            self.assertEqual(report["reason"], "no_txt_chapters")
            self.assertEqual(report["chapter_files"], 0)
            self.assertEqual(report["occurrence_count"], 0)
            self.assertEqual(report["chapters"], [])

    def test_non_txt_only_chapters_directory_is_not_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            chapters = Path(tmp) / "edition/chapters"
            chapters.mkdir(parents=True)
            (chapters / "第一回.md").write_text("正文?", encoding="utf-8")
            (chapters / "notes.json").write_text('{"text": "?"}', encoding="utf-8")
            report = scan_project(Path(tmp), "edition")
            self.assertEqual(report["status"], "not_scanned")
            self.assertEqual(report["reason"], "no_txt_chapters")
            self.assertEqual(report["chapter_files"], 0)
            self.assertEqual(report["occurrence_count"], 0)
            self.assertEqual(report["chapters"], [])

    def test_scanned_txt_without_hits_is_no_hits(self):
        with tempfile.TemporaryDirectory() as tmp:
            chapters = Path(tmp) / "edition/chapters"
            chapters.mkdir(parents=True)
            (chapters / "第一回.txt").write_text("只有正常正文。", encoding="utf-8")
            report = scan_project(Path(tmp), "edition")
            self.assertEqual(report["status"], "no_hits")
            self.assertEqual(report["chapter_files"], 1)
            self.assertEqual(report["occurrence_count"], 0)
            self.assertEqual(len(report["chapters"]), 1)

    def test_cli_not_scanned_state_has_reason_report_and_exit_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report_path = root / "reports/scan.json"
            run = subprocess.run(
                [sys.executable, str(ROOT / "scripts/scan_suspect_glyphs.py"),
                 "--project", str(root), "--edition-dir", "missing-edition",
                 "--report", str(report_path), "--strict"],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
            self.assertEqual(run.stderr, "")
            summary = json.loads(run.stdout)
            saved = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(summary["status"], "not_scanned")
            self.assertEqual(summary["reason"], "chapters_directory_missing")
            self.assertEqual(saved["status"], "not_scanned")
            self.assertEqual(saved["reason"], "chapters_directory_missing")
            self.assertEqual(saved["chapters"], [])

            (root / "empty-edition/chapters").mkdir(parents=True)
            empty_run = subprocess.run(
                [sys.executable, str(ROOT / "scripts/scan_suspect_glyphs.py"),
                 "--project", str(root), "--edition-dir", "empty-edition", "--strict"],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(empty_run.returncode, 2, empty_run.stdout + empty_run.stderr)
            self.assertEqual(json.loads(empty_run.stdout)["reason"], "no_txt_chapters")

    def test_cli_exit_codes_distinguish_completed_scan_and_strict_hits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            chapters = root / "edition/chapters"
            chapters.mkdir(parents=True)
            (chapters / "clean.txt").write_text("正常正文。", encoding="utf-8")
            command = [sys.executable, str(ROOT / "scripts/scan_suspect_glyphs.py"),
                       "--project", str(root), "--edition-dir", "edition"]
            clean = subprocess.run(command + ["--strict"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            self.assertEqual(json.loads(clean.stdout)["status"], "no_hits")

            (chapters / "hit.txt").write_text("正文?", encoding="utf-8")
            ordinary = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            strict = subprocess.run(command + ["--strict"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(ordinary.returncode, 0, ordinary.stdout + ordinary.stderr)
            self.assertEqual(strict.returncode, 1, strict.stdout + strict.stderr)
            self.assertEqual(json.loads(strict.stdout)["status"], "review_required")
            self.assertEqual(json.loads(strict.stdout)["occurrence_count"], 1)


if __name__ == "__main__":
    unittest.main()
