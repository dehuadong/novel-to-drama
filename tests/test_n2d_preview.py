import copy
import json
import subprocess
import sys
import unittest
from test_n2d_p12_integration import ROOT, storyboard_payload
from n2d_preview import compile_preview
from n2d_core import ConfigError


def payload():
    board = storyboard_payload()
    board["panels"] = [{"id": f"PANEL-{i}", "source_refs": [{"kind": "shot", "id": "SHOT-001"}],
                        "selection_kind": "action_previs"} for i in (1, 2, 3)]
    return {"schema_version": 1, "storyboard": board, "source_versions": {"storyboard": "story-r2"},
            "page_header": {"rows": 1, "columns": 3, "reading_order": "从左到右",
                            "page_aspect": "3:1", "panel_aspect": "1:1"},
            "shared_constraints": "保持人物身份，参考[REF:room]。",
            "ordered_panels": [{"panel_id": f"PANEL-{i}", "cell": i, "text": t}
                               for i, t in enumerate(("甲持杯", "甲放杯", "甲松手"), 1)],
            "continuity_constraints": "同一瓷杯与木桌。",
            "negative_constraints": "不复制瓷杯。",
            "references": [{"asset": "room", "role": "geometry", "status": "planned"}]}


class PreviewTests(unittest.TestCase):
    def test_three_panels_one_shot(self):
        data = payload()
        result = compile_preview(data)
        self.assertEqual(result["coverage"]["panels"], 3)
        self.assertEqual({p["source_refs"][0]["id"] for p in result["panel_mapping"]}, {"SHOT-001"})
        self.assertNotIn("PANEL-1", result["prompt"])
        self.assertIn("[REF:room]", result["prompt"])
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
        run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "preview", "--input", "-"],
                             input=json.dumps(data), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(json.loads(run.stdout)["result"]["prompt"], result["prompt"])

    def test_reject_invalid_layout_mapping_and_reference(self):
        for mutation in ("capacity", "cell", "source", "reference", "cut", "version"):
            data = payload()
            if mutation == "capacity":
                data["page_header"]["columns"] = 2
            elif mutation == "cell":
                data["ordered_panels"][1]["cell"] = 1
            elif mutation == "source":
                data["storyboard"]["panels"][0]["source_refs"][0]["id"] = "UNKNOWN"
            elif mutation == "reference":
                data["references"] = []
            elif mutation == "cut":
                data["storyboard"]["panels"][0]["creates_cut"] = True
            else:
                data["source_versions"] = {}
            with self.subTest(mutation=mutation), self.assertRaises(ConfigError):
                compile_preview(data)
