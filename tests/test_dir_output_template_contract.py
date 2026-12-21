import json
import re
import unittest
from pathlib import Path
from anchor_utils import anchor_count


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / ".agents/skills/director-narrative-design"
TEMPLATE = SKILL_ROOT / "references/output-templates-and-artifact-mapping.md"
REGISTRY = ROOT / ".agents/skills/storyboard-director/references/resource-registry.json"


class DirOutputTemplateContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = TEMPLATE.read_text(encoding="utf-8")
        cls.registry = json.loads(REGISTRY.read_text(encoding="utf-8"))["resources"]

    def test_template_anchor_and_registration_are_preserved(self):
        anchor = "N2D-P11-DIR-OUTPUT-TEMPLATES"
        self.assertEqual(anchor_count(self.template, anchor), 1)
        matches = [item for item in self.registry if item["id"] == "n2d-p11-dir-output-templates"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["anchor"], anchor)
        self.assertEqual(matches[0]["path"], "director-narrative-design/references/output-templates-and-artifact-mapping.md")
        self.assertFalse(matches[0].get("include_nested_anchors", False))

    def test_template_points_to_all_method_sources_without_republishing_their_procedures(self):
        for number in range(1, 11):
            with self.subTest(module=number):
                self.assertIn(f"N2D-P11-DIR-M{number:02d}", self.template)
        self.assertNotIn("### 执行步骤", self.template)
        self.assertNotIn("### 判断标准", self.template)

    def test_sections_and_conditional_outputs_are_independently_usable(self):
        sections = re.split(r"(?m)^## (\d+)\. ", self.template)
        self.assertEqual(sections[1::2], list(map(str, range(1, 13))))
        by_number = dict(zip(sections[1::2], sections[2::2]))
        self.assertNotIn(r"\n", self.template)
        self.assertNotRegex(
            self.template,
            r"(?<![A-Za-z0-9_-])(?:DIR|ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|T0[123])(?![A-Za-z0-9_-])",
        )
        expected = {
            "3": ("剧本消费", "关键解释", "未覆盖范围"),
            "4": ("感知渠道", "聚焦转换", "不得提前暴露"),
            "5": ("最早可推知位置", "正式证实位置", "人物获知位置"),
            "6": ("观众已知", "人物情绪与观众体验", "未验证"),
            "7": ("载体", "变奏", "可能误读"),
            "8": ("授权状态", "原判据复验", "原任务恢复定位与条件"),
        }
        for number, markers in expected.items():
            with self.subTest(section=number):
                blocks = re.findall(r"(?ms)^```text\n(.*?)^```$", by_number[number])
                self.assertEqual(len(blocks), 1)
                for marker in markers:
                    self.assertIn(marker, blocks[0])
        self.assertRegex(by_number["6"], r"必读.*N2D-P11-DIR-M04")
        self.assertIn("N2D-P11-DIR-M03", by_number["6"])

    def test_cross_skill_targets_belong_to_their_sources(self):
        for path, anchor in (
            ("references/director-decision-and-beats.md", "N2D-P11-TPL-BEAT"),
            ("references/storyboard-and-state-templates.md", "N2D-P11-M07"),
            ("references/professional-review-contract.md", "N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE"),
            ("SKILL.md", "N2D-P11-T01"),
            ("SKILL.md", "N2D-P11-T05"),
        ):
            with self.subTest(anchor=anchor):
                target = f"storyboard-development/{path}#{anchor}"
                self.assertIn(target, self.template)
                self.assertNotIn(anchor, self.template.replace(target, ""))
                source = (SKILL_ROOT.parent / "storyboard-development" / path).read_text(encoding="utf-8")
                self.assertEqual(anchor_count(source, anchor), 1)

    def test_modes_paths_and_evidence_locations(self):
        permissions, rest = self.template.split("## 2.", 1)
        for mode in ("diagnosis", "review", "revision", "design"):
            rows = [line for line in permissions.splitlines()
                    if line.startswith("|") and f"`{mode}`" in line]
            self.assertEqual(len(rows), 1, mode)
            row = rows[0]
            if mode in ("diagnosis", "review"):
                self.assertRegex(row, r"只读.*(?:不得|禁止|不)(?:修改|写回)被审")
                self.assertIn("professional_review", row)
            elif mode == "revision":
                self.assertRegex(row, r"授权.*原场稿.*不登记")
        layout = rest.split("## 3.", 1)[0]
        for path in ("P11-storyboards/<WL>/", "records/<WL>/P11/", "reviews/<SC>.md",
                     "panels/<SC>/<selection_kind>.md", "scene_unit_map", "<UNIT>/"):
            self.assertIn(path, layout)
        self.assertNotRegex(self.template, r"SC\d{6}")
        evidence = self.template.split("## 12.", 1)[1]
        for position, purpose in (("locator", "审查章节"), ("data.target_locator", "被审位置"),
                                  ("findings[].locator", "问题位置"), ("origin_locator", "返回")):
            self.assertRegex(evidence, re.escape(f"`{position}`") + ".*" + purpose)
        for key in ("instance_id", "task_id", "definition_version", "mode", "range",
                    "script_revision", "script_sha256", "source_refs", "findings", "conclusion"):
            self.assertIn(key, evidence)
        self.assertRegex(evidence, r"uses.*空数组")
        self.assertIn("不得重复", evidence)

    def test_official_shot_fields_cannot_be_replaced_by_validation_fields(self):
        from test_p11_panel_delivery_files import board_record
        from production_records import validate_data
        from production_state import Error

        layout = self.template.partition("## 2.")[2].partition("## 3.")[0]
        official, heading, independent = layout.partition("### 独立结构校验")
        self.assertTrue(heading)
        self.assertNotIn("planned_duration", official)
        self.assertNotIn("shots[].id", official)
        for key in ("scene_id", "ordered_shots", "shot_id", "duration_budget_ms", "phase_ids"):
            self.assertIn(key, official)
        for key in ("scenes[].id", "shots[].id", "planned_duration"):
            self.assertIn(key, independent)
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
        for marker in (
            "独立 JSON 对",
            "storyboard artifact",
            "professional_review",
            "TASK_READONLY_EVIDENCE_REQUIRED",
            "project query --kind professional_review",
            "N2D-P11-TPL-BEAT",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.template)


if __name__ == "__main__":
    unittest.main()
