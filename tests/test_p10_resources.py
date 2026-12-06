import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from n2d_resources import index, resource, task
from n2d_core import ConfigError


class P10Resources(unittest.TestCase):
    def test_registered_resources(self):
        for key in index(ROOT, "resource-registry.json", "resources"):
            with self.subTest(key=key):
                self.assertTrue(resource(key)["content"].strip())

    def test_board_selection(self):
        for board in ("char-4", "char-8", "none"):
            result = task("N2D-P10-T03", context={"character_board": board, "group_board": False})
            ids = {r["id"] for r in result["resources"]}
            self.assertEqual("n2d-p10-tpl-char-4" in ids, board == "char-4")
            self.assertEqual("n2d-p10-tpl-char-8" in ids, board == "char-8")
            self.assertFalse(any("P9" in x for x in result["dependency_order"]))
        for context in ({}, {"character_board": "both", "group_board": False}):
            with self.assertRaises(ConfigError):
                task("N2D-P10-T03", context=context)

    def test_scene_selection(self):
        result = task("N2D-P10-T04", context={"scene_master": True, "scene_five": True,
            "prop_single": False, "prop_four": False, "empty_white": False})
        ids = {r["id"] for r in result["resources"]}
        self.assertIn("n2d-p10-tpl-scene-5", ids)
        self.assertIn("n2d-p10-m08", ids)
        self.assertNotIn("n2d-p10-tpl-prop-4", ids)

    def test_style_cli(self):
        run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "style",
            "extract", "--id", "09", "--phase", "P10"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["status"], "OK")
        self.assertNotIn("performance", result["result"]["parameters"])
