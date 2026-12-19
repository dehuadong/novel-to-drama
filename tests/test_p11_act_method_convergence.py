import json
import unittest
from pathlib import Path
from anchor_utils import has_anchor

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/acting-performance-design"
REGISTRY = ROOT / ".agents/skills/storyboard-director/references/resource-registry.json"
TASKS = ROOT / ".agents/skills/storyboard-director/references/task-definitions.json"


class P11ActMethodConvergenceTests(unittest.TestCase):
    def test_third_party_source_and_license_sections_are_removed(self):
        au = (SKILL / "references/facs-au-dictionary.md").read_text(encoding="utf-8")
        recipes = (SKILL / "references/facs-emotion-recipes.md").read_text(encoding="utf-8")
        for text in (au, recipes):
            self.assertNotIn("来源与许可记录", text)
            self.assertNotIn("MIT License", text)
            self.assertNotIn("Copyright (c)", text)
        self.assertNotIn("来源", au)
        self.assertTrue(has_anchor(au, "N2D-P11-ACT-AU-DICTIONARY"))
        self.assertTrue(has_anchor(recipes, "N2D-P11-ACT-EMOTION-RECIPES"))

    def test_delivery_review_module_is_a_compact_contract_not_a_second_method_library(self):
        text = (SKILL / "references/templates-and-review.md").read_text(encoding="utf-8")
        self.assertTrue(has_anchor(text, "N2D-P11-ACT-M06"))
        self.assertLessEqual(len(text.splitlines()), 110)
        for heading in ("## 1. 职责与调用", "## 2. 事实与输入", "## 3. 交付方式",
                        "## 4. 诊断与修订", "## 5. 审查判据", "## 6. 最小协作路由",
                        "## 7. 验证与结论"):
            self.assertIn(heading, text)
        self.assertNotIn("案例10", text)
        self.assertNotIn("AU编号和形态是否来自正式字典条目", text)
        self.assertNotIn("沿实际镜头顺序逐项核对", text)

    def test_act_method_anchors_and_resource_registry_contract_are_preserved(self):
        expected = {
            "n2d-p11-act-m01": ("N2D-P11-ACT-M01", "acting-performance-design/references/core.md"),
            "n2d-p11-act-m02": ("N2D-P11-ACT-M02", "acting-performance-design/references/character-performance.md"),
            "n2d-p11-act-m03": ("N2D-P11-ACT-M03", "acting-performance-design/references/dialogue-and-reaction.md"),
            "n2d-p11-act-m04": ("N2D-P11-ACT-M04", "acting-performance-design/references/emotion-and-choreography.md"),
            "n2d-p11-act-m05": ("N2D-P11-ACT-M05", "acting-performance-design/references/facs-and-micro-expression.md"),
            "n2d-p11-act-m06": ("N2D-P11-ACT-M06", "acting-performance-design/references/templates-and-review.md"),
            "n2d-p11-act-au-dictionary": ("N2D-P11-ACT-AU-DICTIONARY", "acting-performance-design/references/facs-au-dictionary.md"),
            "n2d-p11-act-emotion-recipes": ("N2D-P11-ACT-EMOTION-RECIPES", "acting-performance-design/references/facs-emotion-recipes.md"),
        }
        registry = {item["id"]: item for item in json.loads(REGISTRY.read_text(encoding="utf-8"))["resources"]}
        for resource_id, (anchor, path) in expected.items():
            with self.subTest(resource=resource_id):
                self.assertIn(resource_id, registry)
                self.assertEqual(registry[resource_id]["anchor"], anchor)
                self.assertEqual(registry[resource_id]["path"], path)
                body = (ROOT / ".agents/skills" / path).read_text(encoding="utf-8")
                if resource_id.startswith("n2d-p11-act-m0"):
                    self.assertTrue(has_anchor(body, anchor))
                self.assertTrue(body.strip())

    def test_act_task_resource_assembly_includes_shared_call_and_review_evidence(self):
        tasks = {item["id"]: item for item in json.loads(TASKS.read_text(encoding="utf-8"))["tasks"]}
        for task_id in ("N2D-P11-ACT-T01", "N2D-P11-ACT-T02", "N2D-P11-ACT-T03"):
            with self.subTest(task=task_id):
                task = tasks[task_id]
                expected = [task_id.lower(), "n2d-p11-act-m01", "n2d-p11-act-m06"]
                if task_id != "N2D-P11-ACT-T01":
                    expected.append("n2d-p11-professional-review-evidence")
                expected.append("p11-horizontal-call-contract")
                self.assertEqual(task["required_resources"], expected)
                conditional_ids = {item["resource_id"] for item in task["conditional_resources"]}
                self.assertTrue({
                    "n2d-p11-act-m02", "n2d-p11-act-m03", "n2d-p11-act-m04",
                    "n2d-p11-act-m05", "n2d-p11-act-au-dictionary",
                    "n2d-p11-act-emotion-recipes", "n2d-p11-world-state-contract",
                    "n2d-p11-professional-review-contract", "n2d-p11-block-m04",
                } <= conditional_ids)


if __name__ == "__main__":
    unittest.main()
