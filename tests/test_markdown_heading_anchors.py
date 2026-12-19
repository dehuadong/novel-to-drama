import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
from production_resources import extract
from production_state import Error as ConfigError


class HeadingAnchorExtractionTests(unittest.TestCase):
    def test_heading_id_extracts_until_next_same_level_heading(self):
        text = "## N2D-X-Y｜标题，含中文标点\nbody\n### child\nmore\n## 下一节\nout\n"
        self.assertEqual(extract(text, "N2D-X-Y"), "## N2D-X-Y｜标题，含中文标点\nbody\n### child\nmore\n")

    def test_heading_id_must_start_heading(self):
        text = "## notes about N2D-X-Y\nnope\n## N2D-X-Y｜real\nbody\n## next\n"
        self.assertEqual(extract(text, "N2D-X-Y"), "## N2D-X-Y｜real\nbody\n")

    def test_duplicate_heading_and_legacy_comment_is_ambiguous(self):
        text = "<!-- N2D-X-Y -->\n## N2D-X-Y｜real\nbody\n"
        with self.assertRaises(ConfigError):
            extract(text, "N2D-X-Y")

    def test_heading_in_fence_is_not_an_anchor(self):
        text = "```md\n## N2D-X-Y｜example\n```\n## N2D-X-Y｜real\nbody\n## next\n"
        self.assertEqual(extract(text, "N2D-X-Y"), "## N2D-X-Y｜real\nbody\n")

    def test_legacy_comment_remains_readable_in_parser(self):
        text = "<!-- N2D-X-Y -->\n## real\nbody\n## next\n"
        self.assertEqual(extract(text, "N2D-X-Y"), "<!-- N2D-X-Y -->\n## real\nbody\n")


if __name__ == "__main__":
    unittest.main()