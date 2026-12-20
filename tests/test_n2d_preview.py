import copy
import json
import subprocess
import sys
import unittest
from test_n2d_p12_integration import ROOT, storyboard_payload, ref
from production_preview import compile_preview
from production_state import ConfigError


def payload():
    board = storyboard_payload()
    board["panels"] = [{"id": f"PANEL-{i}", "source_refs": [{"kind": "shot", "id": "SC000001-SH0001"}],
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
        self.assertEqual({p["source_refs"][0]["id"] for p in result["panel_mapping"]}, {"SC000001-SH0001"})
        self.assertTrue(all("projection_ref" in p for p in result["panel_mapping"]))
        self.assertNotIn("PANEL-1", result["prompt"])
        self.assertIn("[REF:room]", result["prompt"])
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
        run = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "compile", "preview", "--input", "-"],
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
        from test_production_layout_v2 import pair,rec
        data=payload()
        prompt=compile_preview(data)["prompt"]
        board=fixture.artifacts[2]
        source=fixture.root/board["path"]
        original=source.read_bytes()
        state_path=fixture.root/"production-state.json"
        state=json.loads(state_path.read_text())
        def register(revision="story-r2"):
            shot={"kind":"shot","id":"SC000001-SH0001"}
            board_ref=ref("p11-storyboard",revision,"BOARD-001")
            r=rec("PANEL-1","panel",{"panel_id":"PANEL-1","shot_ref":"SC000001-SH0001",
                    "phase_refs":[],"purpose":"动作预演","shot_size":"中景",
                    "selection_kind":"action_previs","source_refs":[shot]})
            r["uses"]=[board_ref,ref("p10-assets","asset-r1","CHAR-001")]
            coverage=rec("COVERAGE","panel_coverage",{"selection_kind":"action_previs",
                "scope_refs":[shot],"basis":"测试确认范围","decision_ref":"测试用户确认"})
            panel=pair(fixture.root,"P11","storyboard_panels","panels",
                       "panels/SC000001/action_previs.md",[r,coverage],
                       prompt_text={"PANEL-1":prompt})
            state["artifacts"]=[a for a in state["artifacts"] if a["artifact_id"]!="panels"]+[panel]
            state_path.write_text(json.dumps(state))
        register()
        def invoke(*extra):
            return fixture.invoke_cli("compile","preview","--config",fixture.config,"--workline","line-a","--artifact","panels","--record","PANEL-1",*extra)
        run=invoke()
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        self.assertEqual(json.loads(run.stdout)["result"]["prompt"],prompt)
        self.assertTrue({"BOARD-001","CHAR-001"}<={r["record_id"] for r in json.loads(run.stdout)["input_versions"]["resolved"]})
        self.assertNotEqual(invoke("--output",str(source)).returncode,0)
        self.assertEqual(source.read_bytes(),original)
        register("old")
        self.assertNotEqual(invoke().returncode,0)
