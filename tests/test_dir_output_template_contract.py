import json
import unittest
from pathlib import Path
from anchor_utils import anchor_count, has_anchor, heading_anchors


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
