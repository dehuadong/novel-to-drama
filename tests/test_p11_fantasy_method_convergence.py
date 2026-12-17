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

    def test_core_is_a_decision_router_and_defers_detailed_methods_to_their_owners(self):
        core = self.read("references/core.md")
        for required in (
            "戏剧任务", "机制依据", "因果关系", "可见证据", "空间与状态",
            "镜头意图与协作", "N2D-P11-FANTASY-M02",
            "N2D-P11-FANTASY-M03", "N2D-P11-FANTASY-M04",
            "N2D-P11-FANTASY-M05", "N2D-P11-FANTASY-M06",
            "N2D-P11-FANTASY-M07",
            "N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD",
            "N2D-P11-WORLD-STATE-CONTRACT",
        ):
            self.assertIn(required, core)
        for duplicated_method in (
            "十三类三层复合元素", "九类视觉签名", "八类剑气气质",
            "五级参照", "七态动作相位",
        ):
            self.assertNotIn(duplicated_method, core)
        self.assertIn("不强制补齐阶段", core)
        self.assertIn("非战斗仪式", core)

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

    def test_fantasy_skill_documents_use_fully_qualified_module_anchors(self):
        bare_module = re.compile(r"(?<![A-Za-z0-9_-])M[0-9]{2}(?![A-Za-z0-9_-])")
        violations = []
        for path in sorted(FANTASY.rglob("*.md")):
            for line_number, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), 1
            ):
                if bare_module.search(line):
                    violations.append(f"{path.relative_to(ROOT)}:{line_number}: {line}")
        self.assertEqual(violations, [])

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

    def test_specialist_resources_keep_distinct_mechanism_space_battle_asset_and_review_roles(self):
        spell = self.read("references/spell-and-energy.md")
        scale = self.read("references/scale-and-domains.md")
        battlefield = self.read("references/battlefield.md")
        arsenal = self.read("references/arsenal.md")
        presets = self.read("references/presets.md")
        review = self.read("references/templates-and-review.md")

        self.assertIn("能量四态", spell)
        self.assertIn("作用对象", spell)
        self.assertIn("附着效果必须说明载体与锚点", spell)
        self.assertIn("尺度四件套", scale)
        self.assertIn("领域规则", scale)
        self.assertIn("外部召唤与自身巨化", scale)
        self.assertIn("阵营色彩与可读性", battlefield)
        self.assertIn("超自然连续位移", battlefield)
        self.assertIn("武器形态变化", battlefield)
        self.assertIn("法宝机制设计", arsenal)
        self.assertIn("超自然剑招索引", arsenal)
        self.assertIn("九类角色动作签名", presets)
        self.assertIn("二十类场景表现参考", presets)
        self.assertIn("五类视觉风格构成", presets)
        self.assertIn("授权修订与复验", review)
        self.assertIn("N2D-P11-TPL-VFX", review)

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

    def test_review_module_keeps_conditional_resources_out_of_base_assembly(self):
        registry = index(ROOT, "resource-registry.json", "resources")
        self.assertEqual(registry["n2d-p11-fantasy-m07"].get("dependencies", []), [])
        self.assertIn("n2d-p11-tpl-vfx", registry)
        self.assertEqual(registry["n2d-p11-tpl-vfx"]["path"],
                         "fantasy-combat-design/references/templates-and-review.md")

        review = resource("n2d-p11-fantasy-m07")
        self.assertNotIn("<!-- N2D-P11-TPL-VFX -->", review["content"])
        self.assertEqual(review["resolved_dependencies"], [])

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
        self.assertEqual(plain, {
            "n2d-p11-fantasy-t01", "n2d-p11-fantasy-m01",
            "n2d-p11-fantasy-m07", "n2d-p11-m01",
            "p11-horizontal-call-contract", "production-delivery-contract",
        })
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
