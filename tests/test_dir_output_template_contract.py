import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / ".agents/skills/director-narrative-design"
sys.path.insert(0, str(SKILL_ROOT.parent / "storyboard-director/scripts"))
from production_resources import ConfigError, authority_method, index, resource, task


class DirOutputTemplateContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = index(ROOT, "task-definitions.json", "tasks")
        cls.registry = index(ROOT, "resource-registry.json", "resources")
        cls.design = "N2D-P11-DIR-T01"
        cls.off = dict.fromkeys(cls.tasks[cls.design]["context_choices"], False)

    def test_output_keeps_formal_identity_without_heading_id(self):
        key = "n2d-p11-dir-output-templates"
        entry = resource(key)
        path = SKILL_ROOT / "references/output-templates-and-artifact-mapping.md"
        self.assertEqual(entry["content"], path.read_text())
        self.assertNotIn("anchor", entry)
        for mode in ("01", "02", "03"):
            result = authority_method(self.tasks, self.registry, SKILL_ROOT.name,
                                      "N2D-P11-DIR-T" + mode, entry["path"], key.upper(), root=ROOT)
            self.assertEqual(result["resource"], key)
            self.assertEqual(result["size"], len(entry["content"]))

    def test_method_origin_depends_on_actual_request(self):
        key = "n2d-p11-dir-m03"
        path = self.registry[key]["path"]

        def resolve(owner=SKILL_ROOT.name, source=path, anchor=key.upper(), **flags):
            return authority_method(self.tasks, self.registry, owner, self.design, source, anchor,
                                    root=ROOT, contexts=[dict(self.off, **flags)])

        self.assertEqual(resolve(audience_information=True)["resource"], key)
        for params, expected in (
            ({"perspective": True}, "CONDITION_NOT_MET"),
            ({"source": self.registry["n2d-p11-dir-m02"]["path"]}, "METHOD_LOCATION_MISMATCH"),
            ({"owner": "storyboard-development"}, "TASK_OWNER_MISMATCH"),
            ({"source": self.registry["n2d-p11-dir-m10"]["path"],
              "anchor": "N2D-P11-DIR-M10"}, "TASK_RESOURCE_MISMATCH"),
        ):
            with self.subTest(params=params), self.assertRaises(ConfigError) as error:
                resolve(**params)
            self.assertEqual(error.exception.code, expected)

    def test_reveal_uses_observer_evidence_and_an_adoptable_shot(self):
        parts = {r["id"]: r["content"] for r in task(
            self.design, context=dict(self.off, audience_information=True))["resources"]}
        self.assertIn("感知渠道", parts["n2d-p11-dir-m02"])
        self.assertIn("最早可推知", parts["n2d-p11-dir-m03"])
        output = parts["n2d-p11-dir-output-templates"]
        # Check what each observer can perceive and when a reaction is justified.
        self.assertRegex(output, r"观众[^。]*(?:辨认|看清|读清|识别)")
        self.assertRegex(output, r"(?:站位|遮挡|光线|视野)[^。]*(?:人物|角色)[^。]*(?:能否|是否|可见|看不见)")
        self.assertRegex(output, r"(?:辨认|看清|读清|识别)[^。]*(?:再|才|随后)[^。]*(?:反应|回应)")
        self.assertIn("出口状态", output)
        self.assertNotIn("n2d-p11-dir-m10", parts)
        self.assertNotIn("production-delivery-contract", parts)

    def test_stage_takes_decisions_and_keeps_final_authority(self):
        entry = resource("n2d-p11-t01")["content"]
        self.assertIn("director-narrative-design/SKILL.md#N2D-P11-DIR-T01", entry)
        self.assertIn("揭示顺序", entry)
        self.assertIn("导演叙事结论引用与版本", resource("n2d-p11-tpl-beat")["content"])
        self.assertIn("冻结", resource("n2d-p11-m01")["content"])
        for mode in ("02", "03"):
            self.assertIn("director-narrative-design/SKILL.md#N2D-P11-DIR-T" + mode,
                          resource("n2d-p11-t05")["content"])

    def test_modes_and_evidence_locations(self):
        for number in (2, 3):
            parts = {r["id"]: r["content"] for r in task(
                f"N2D-P11-DIR-T{number:02d}", context=self.off)["resources"]}
            evidence = parts["n2d-p11-professional-review-evidence"]
            for marker in ("reviews/<SC>.md", "配对 JSON", "scene_unit_map", "instance_id",
                           "task_id", "definition_version", "mode", "range", "script_revision",
                           "script_sha256", "source_refs", "findings", "conclusion",
                           "locator（审查章节）", "data.target_locator", "被审位置", "问题位置",
                           "origin_locator", "不作独审登记", "project query --kind professional_review"):
                self.assertIn(marker, evidence)
            self.assertIn("获准修订", parts["n2d-p11-dir-m10"])

    def test_official_shot_fields_cannot_be_replaced_by_validation_fields(self):
        from test_p11_panel_delivery_files import board_record
        from production_records import validate_data
        from production_state import Error

        validate_data("storyboard", board_record()["data"])
        for key, wrong in (("ordered_shots", "shots"), ("shot_id", "id"),
                           ("duration_budget_ms", "planned_duration")):
            with self.subTest(key=key):
                data = board_record()["data"]
                row = data if key == "ordered_shots" else data["ordered_shots"][0]
                row[wrong] = row.pop(key)
                with self.assertRaises(Error) as caught:
                    validate_data("storyboard", data)
                self.assertEqual(caught.exception.code, "INVALID_RECORD_STRUCTURE")

    def test_existing_artifact_and_readonly_evidence_contracts_remain(self):
        for mode in ("01", "05"):
            stage = task("N2D-P11-T" + mode, context={})["resources"]
            self.assertEqual(sum(r["id"] == "production-delivery-contract" for r in stage), 1)
        for flag in ("upstream_recovery", "cross_professional_review"):
            rows = task("N2D-P11-DIR-T02", context=dict(self.off, **{flag: True}))["resources"]
            evidence = resource("n2d-p11-professional-review-evidence")["content"]
            self.assertEqual(sum(r["content"].count(evidence) for r in rows), 1)
            self.assertIn("project affected", next(r["content"] for r in rows
                                                   if r["id"] == "n2d-p11-professional-review-contract"))


if __name__ == "__main__":
    unittest.main()
