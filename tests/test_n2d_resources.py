import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from n2d_core import ConfigError
from n2d_resources import condition, extract, task


class ResourceTests(unittest.TestCase):
    def test_heading_before_anchor(self):
        text = "## Title\n<!-- A -->\nbody\n### Child\nmore\n## Next\nend\n"
        self.assertEqual(extract(text, "A"), text.split("## Next")[0])

    def test_fenced_anchor(self):
        text = "```md\n<!-- A -->\n```\n<!-- A -->\n## Real\nbody\n## Next\n"
        self.assertEqual(extract(text, "A"), "<!-- A -->\n## Real\nbody\n")

    def test_missing_and_duplicate(self):
        for text in ("none", "<!-- A -->\n<!-- A -->"):
            with self.assertRaises(ConfigError):
                extract(text, "A")

    def test_conditions(self):
        self.assertTrue(condition({"op": "eq", "key": "mode", "value": "r2v"}, {"mode": "r2v"}))
        self.assertFalse(condition({"op": "exists", "key": "mode"}, {}))
        self.assertTrue(condition({"op": "in", "key": "mode", "values": ["r2v"]}, {"mode": "r2v"}))
        with self.assertRaises(ConfigError):
            condition({"op": "eq", "key": "mode", "value": "r2v"}, {})

    def test_registered_p0(self):
        for i in range(1, 6):
            result = task(f"N2D-P0-T{i:02d}")
            self.assertIn(f"N2D-P0-T{i:02d}", result["resources"][0]["content"])
