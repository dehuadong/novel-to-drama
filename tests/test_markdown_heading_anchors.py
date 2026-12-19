import re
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


P10_P14_SKILLS = {
    "visual-asset-prompt-design", "storyboard-director", "storyboard-development",
    "acting-performance-design", "cinematography-design", "scene-blocking-design",
    "editing-and-transition-design", "realistic-combat-design", "martial-combat-design",
    "fantasy-combat-design", "director-narrative-design", "shot-prompt-design",
    "audio-editing-design", "ai-production-prompt-development",
}
NON_ANCHOR_N2D_TOKENS = {"N2D-P11", "N2D-RECORD", "N2D-SKILL-REF", "N2D-P10-Txx", "N2D-P10-TPL-"}


class P10To14AnchorReviewTests(unittest.TestCase):
    def test_every_stable_id_mentioned_in_p10_p14_has_a_heading_anchor(self):
        files = []
        for skill in P10_P14_SKILLS:
            files.extend((ROOT / ".agents/skills" / skill).rglob("*.md"))
        texts = {path: path.read_text(encoding="utf-8") for path in files}
        anchors = set()
        for text in texts.values():
            fence = False
            for line in text.splitlines():
                if line.lstrip().startswith(("```", "~~~")):
                    fence = not fence
                    continue
                if fence:
                    continue
                match = re.match(r"^#{1,6}\s+(N2D-[A-Za-z0-9-]+)(?=$|[｜|:：\s])", line)
                if match:
                    anchors.add(match.group(1))
        unresolved = sorted({
            token
            for text in texts.values()
            for token in re.findall(r"N2D-[A-Za-z0-9-]+", text)
            if token not in anchors and token not in NON_ANCHOR_N2D_TOKENS
        })
        self.assertEqual(unresolved, [])

if __name__ == "__main__":
    unittest.main()