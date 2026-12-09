import copy
import json
import subprocess
import sys
import unittest
from test_n2d_p12_integration import ROOT, storyboard_payload, ref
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

    def test_explicit_reading_order(self):
        data = payload()
        data["ordered_panels"].reverse()
        with self.assertRaises(ConfigError):
            compile_preview(data)
        data["page_header"]["cell_order"] = [3, 2, 1]
        data["page_header"]["reading_order"] = "从右到左"
        result = compile_preview(data)
        self.assertEqual([p["cell"] for p in result["panel_mapping"]], [3, 2, 1])

    def test_project_preview_cli(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        fixture = P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        data = payload()
        board = data.pop("storyboard")
        source = fixture.root / "storyboard.md"
        source.write_text("<!-- N2D-RECORD: BOARD-001 -->\n\n```json\n" +
                          json.dumps(board) + "\n```\n", encoding="utf-8")
        data["scope"] = {"project": "demo", "workline": "line-a", "range": "range-01"}
        data["storyboard_ref"] = ref("A-P11-STORYBOARD", "story-r2", "BOARD-001")
        data["storyboard_ref"]["scope"]["range"] = "range-01"
        data["references"][0].update({"asset": "CHAR-001", "role": "identity",
                                      "ref": ref("A-P10-ASSETS", "asset-r1", "CHAR-001")})
        data["shared_constraints"] = "参考[REF:CHAR-001]保持身份。"
        def invoke(*extra):
            return subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "preview",
                                   "--input", "-", "--config", str(fixture.config), "--workline", "line-a", "--range", "range-01", *extra],
                                  input=json.dumps(data), capture_output=True, text=True, encoding="utf-8")
        original = source.read_bytes()
        run = invoke()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertEqual(len(json.loads(run.stdout)["input_versions"]["resolved"]), 2)
        self.assertNotEqual(invoke("--output", str(source)).returncode, 0)
        self.assertEqual(source.read_bytes(), original)
        data["storyboard"] = copy.deepcopy(board)
        data["storyboard"]["panels"].reverse()
        self.assertNotEqual(invoke().returncode, 0)
        del data["storyboard"]
        data["storyboard_ref"]["revision"] = "old"
        self.assertNotEqual(invoke().returncode, 0)
