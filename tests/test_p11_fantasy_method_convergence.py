import re
import unittest
from pathlib import Path
from anchor_utils import has_anchor

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"
FANTASY = ROOT / "standalone-skills" / "fantasy-combat-design"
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
            "镜头", "N2D-P11-FANTASY-M02",
            "N2D-P11-FANTASY-M03", "N2D-P11-FANTASY-M04",
            "N2D-P11-FANTASY-M05", "N2D-P11-FANTASY-M06",
            "N2D-P11-FANTASY-M07",
            "触发条件",
            "作用对象",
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
            "遮挡",
        ):
            self.assertIn(required, camera)
        for forbidden in (
            "N2D-P11-FANTASY-N2D-P11-FANTASY-",
            "景别阶梯", "焦段选择表", "通用运镜库", "摄影机行为锁库",
        ):
            self.assertNotIn(forbidden, camera)
        self.assertIn("摄影", camera)
        self.assertIn("空间", camera)
        self.assertIn("表演", camera)
        self.assertIn("剪辑", camera)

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
                self.assertNotIn(resource_id, registry)
                source = (ROOT / "standalone-skills" / relative_path).read_text(encoding="utf-8")
                self.assertTrue(has_anchor(source, anchor))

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

    def test_effect_review_stays_local(self):
        review = self.read("references/templates-and-review.md")
        self.assertIn("N2D-P11-TPL-VFX", review)
        self.assertNotIn("combat-construction-and-load.md", review)
        entry = self.read("SKILL.md")
        for file in FANTASY.glob("references/*.md"):
            self.assertIn(file.name, entry)
        self.assertNotIn("production.py", entry)
