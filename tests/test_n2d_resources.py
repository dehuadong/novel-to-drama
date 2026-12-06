import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from n2d_core import ConfigError
from n2d_resources import condition, extract, task, dependency_order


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

    def test_recursive_dependencies(self):
        entries = {"a": {"dependencies": ["b", "c"]}, "b": {"dependencies": ["c"]}, "c": {}}
        self.assertEqual(dependency_order(["a"], entries, "MISSING", "CYCLE"), ["c", "b", "a"])
        entries["c"]["dependencies"] = ["a"]
        with self.assertRaises(ConfigError):
            dependency_order(["a"], entries, "MISSING", "CYCLE")
        with self.assertRaises(ConfigError):
            dependency_order(["unknown"], entries, "MISSING", "CYCLE")

    def test_p0_exact_task_section(self):
        for i in range(1, 6):
            key = f"N2D-P0-T{i:02d}"
            result = task(key)
            content = result["resources"][0]["content"]
            self.assertIn(key, content)
            self.assertEqual(content.count("### N2D-P0-T"), 1)
            self.assertEqual(len(result["dependency_order"]), i - 1)
