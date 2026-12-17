import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"
FANTASY = SKILLS / "fantasy-combat-design"
sys_path = SKILLS / "storyboard-director" / "scripts"
import sys
sys.path.insert(0, str(sys_path))
from production_resources import index, resource, task


class FantasyMethodConvergenceTests(unittest.TestCase):
    def read(self, relative):
        return (FANTASY / relative).read_text(encoding="utf-8")

    def test_camera_specialism_keeps_supernatural_visibility_and_defers_camera_grammar(self):
        camera = self.read("references/camera-and-close-action.md")
        for required in (
            "来源与作用对象", "传播与范围", "可见变化", "反馈与结果",
            "后态与连续", "近身法武的专项可见性", "防护反馈与可见证据",
            "通用摄影方法唯一归",
        ):
            self.assertIn(required, camera)
        for forbidden in (
            "N2D-P11-FANTASY-N2D-P11-FANTASY-",
            "景别阶梯", "焦段选择表", "通用运镜库", "摄影机行为锁库",
        ):
            self.assertNotIn(forbidden, camera)
        self.assertIn("N2D-ENTRY-P11-CAM", camera)
        self.assertIn("N2D-ENTRY-P11-BLOCK", camera)
        self.assertIn("N2D-ENTRY-P11-ACT", camera)
        self.assertIn("N2D-ENTRY-P11-EDIT", camera)

    def test_fantasy_module_references_are_well_formed_and_declared_once(self):
        malformed = []
        for path in sorted(FANTASY.rglob("*.md")):
            body = path.read_text(encoding="utf-8")
            for line_number, line in enumerate(body.splitlines(), 1):
                if "N2D-P11-FANTASY-N2D-P11-FANTASY-" in line:
                    malformed.append(f"{path.relative_to(ROOT)}:{line_number}")
        self.assertEqual(malformed, [])

        registry = index(ROOT, "resource-registry.json", "resources")
        expected = {
            "n2d-p11-fantasy-m01": ("fantasy-combat-design/references/core.md", "N2D-P11-FANTASY-M01"),
            "n2d-p11-fantasy-m02": ("fantasy-combat-design/references/spell-and-energy.md", "N2D-P11-FANTASY-M02"),
            "n2d-p11-fantasy-m03": ("fantasy-combat-design/references/camera-and-close-action.md", "N2D-P11-FANTASY-M03"),
            "n2d-p11-fantasy-m04": ("fantasy-combat-design/references/scale-and-domains.md", "N2D-P11-FANTASY-M04"),
            "n2d-p11-fantasy-m05": ("fantasy-combat-design/references/battlefield.md", "N2D-P11-FANTASY-M05"),
            "n2d-p11-fantasy-m06": ("fantasy-combat-design/references/arsenal.md", "N2D-P11-FANTASY-M06"),
            "n2d-p11-fantasy-m07": ("fantasy-combat-design/references/templates-and-review.md", "N2D-P11-FANTASY-M07"),
        }
        for resource_id, (relative_path, anchor) in expected.items():
            with self.subTest(resource=resource_id):
                self.assertEqual(registry[resource_id]["path"], relative_path)
                self.assertEqual(registry[resource_id]["anchor"], anchor)
                source = (SKILLS / relative_path).read_text(encoding="utf-8")
                self.assertEqual(len(re.findall(
                    rf"(?m)^<!--\s*{re.escape(anchor)}\s*-->$", source
                )), 1)

    def test_review_module_points_to_the_shared_action_method_not_its_template_anchor(self):
        review = self.read("references/templates-and-review.md")
        self.assertIn(
            "combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD",
            review,
        )
        self.assertIn("N2D-P11-TPL-ACTION", review)
        self.assertNotIn(
            "combat-construction-and-load.md#N2D-P11-TPL-ACTION",
            review,
        )

    def test_review_module_dependencies_load_shared_contracts_but_not_conditional_vfx(self):
        registry = index(ROOT, "resource-registry.json", "resources")
        dependencies = set(registry["n2d-p11-fantasy-m07"].get("dependencies", []))
        required = {
            "n2d-p11-fantasy-m01",
            "n2d-p11-world-state-contract",
            "n2d-p11-professional-review-contract",
            "n2d-p11-tpl-beat",
            "n2d-p11-tpl-action",
            "n2d-p11-tpl-shot",
            "n2d-p11-tpl-space",
            "n2d-p11-tpl-state",
            "n2d-p11-tpl-panel",
            "n2d-p11-m08",
            "n2d-p11-m09",
        }
        self.assertTrue(required <= dependencies)
        self.assertNotIn("n2d-p11-tpl-vfx", dependencies)
        self.assertIn("n2d-p11-tpl-vfx", registry)
        self.assertEqual(registry["n2d-p11-tpl-vfx"]["path"],
                         "fantasy-combat-design/references/templates-and-review.md")

        review = resource("n2d-p11-fantasy-m07")
        resolved = {item["id"] for item in review["resolved_dependencies"]}
        self.assertTrue(required <= resolved)
        self.assertNotIn("n2d-p11-tpl-vfx", resolved)

    def test_fantasy_task_assembly_keeps_base_and_conditional_resources_separate(self):
        plain = {item["id"] for item in task("N2D-P11-FANTASY-T01", context={
            "spell_energy": False, "persistent_effect": False,
            "dynamic_state": False, "dynamic_cast": False,
            "complex_action": False, "beat_design": False,
            "action_camera": False, "close_action": False,
            "protective_feedback": False, "scale_domain": False,
            "formations": False, "ultimate_arrays": False,
            "ink_vfx": False, "battlefield": False,
            "continuous_motion": False, "form_change": False,
            "long_take_battle": False, "artifact_design": False,
            "character_signature": False, "scene_preset": False,
            "visual_style": False, "director_review": False,
            "storyboard_previsualization": False, "camera_geometry": False,
            "camera_optics": False, "camera_movement": False,
            "camera_framing": False, "acting_reaction": False,
            "acting_dialogue": False, "spatial_layout": False,
            "shot_assembly": False, "transition_design": False,
            "cross_professional_review": False, "upstream_recovery": False,
        })["resources"]}
        self.assertTrue({
            "n2d-p11-fantasy-t01", "n2d-p11-fantasy-m01",
            "n2d-p11-fantasy-m07", "n2d-p11-world-state-contract",
            "n2d-p11-professional-review-contract",
        } <= plain)
        self.assertNotIn("n2d-p11-tpl-vfx", plain)

        vfx = {item["id"] for item in task("N2D-P11-FANTASY-T01", context={
            "spell_energy": True, **{
                key: False for key in (
                    "persistent_effect", "dynamic_state", "dynamic_cast",
                    "complex_action", "beat_design", "action_camera",
                    "close_action", "protective_feedback", "scale_domain",
                    "formations", "ultimate_arrays", "ink_vfx", "battlefield",
                    "continuous_motion", "form_change", "long_take_battle",
                    "artifact_design", "character_signature", "scene_preset",
                    "visual_style", "director_review", "storyboard_previsualization",
                    "camera_geometry", "camera_optics", "camera_movement",
                    "camera_framing", "acting_reaction", "acting_dialogue",
                    "spatial_layout", "shot_assembly", "transition_design",
                    "cross_professional_review", "upstream_recovery",
                )
            }
        })["resources"]}
        self.assertIn("n2d-p11-tpl-vfx", vfx)
        self.assertIn("n2d-p11-fantasy-m02", vfx)


if __name__ == "__main__":
    unittest.main()
