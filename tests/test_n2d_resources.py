import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from n2d_core import ConfigError
from n2d_resources import condition, extract, task, dependency_order, resource, index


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

    def test_p10_actual_resource_selection(self):
        def selected(number, context=None):
            result = task(f"N2D-P10-T{number:02d}", context=context)
            return {r["id"] for r in result["resources"]}
        self.assertNotIn("n2d-p10-m06", selected(1))
        self.assertIn("n2d-p10-m06", selected(1, {"continuity_review": True}))
        self.assertTrue({"n2d-p10-m09", "n2d-p10-m03", "style-fit", "style-translation"} <= selected(2))
        for board in ("char-4", "char-8"):
            ids = selected(3, {"character_board": board, "group_board": False})
            self.assertIn("n2d-p10-tpl-" + board, ids)
            self.assertNotIn("n2d-p10-tpl-" + ("char-8" if board == "char-4" else "char-4"), ids)
            self.assertNotIn("n2d-p10-tpl-group-3", ids)
        base = dict(scene_master=False, scene_five=False, prop_single=False, prop_four=False, empty_white=False)
        ids = selected(4, base)
        self.assertFalse(any("-tpl-" in x for x in ids))
        self.assertNotIn("n2d-p10-m08", ids)
        ids = selected(4, {**base, "scene_five": True})
        self.assertTrue({"n2d-p10-m08", "n2d-p10-tpl-scene-5"} <= ids)
        for context, expected in (
            ({"character_board": "char-4"}, {"m02", "m09", "tpl-char-4"}),
            ({"group_board": True}, {"m02", "m09", "m06", "tpl-group-3"}),
            ({"scene_master": True}, {"m04", "tpl-scene-master"}),
            ({"scene_five": True}, {"m04", "m08", "tpl-scene-5"}),
            ({"empty_white": True}, {"m04", "m08", "tpl-white-empty"}),
            ({"prop_single": True}, {"m05", "tpl-prop-1"}),
            ({"prop_four": True}, {"m05", "tpl-prop-4"}),
            ({"static_vfx": True}, {"m05", "m06"}),
        ):
            with self.subTest(context=context):
                ids = selected(5, context)
                self.assertTrue({"n2d-p10-" + x for x in expected} <= ids)
                self.assertNotIn("n2d-p10-tpl-white-block", ids)
                self.assertEqual({x for x in ids if "-tpl-" in x},
                                 {"n2d-p10-" + x for x in expected if x.startswith("tpl-")})
        with self.assertRaises(ConfigError):
            selected(5, {"static_vfx": "true"})
