import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MARTIAL = ROOT / ".agents" / "skills" / "martial-combat-design"
BARE_MODULE = re.compile(r"(?<![A-Za-z0-9_-])M[0-9]{2}(?![A-Za-z0-9_-])")


class MartialMethodConvergenceTests(unittest.TestCase):
    def read(self, relative):
        return (MARTIAL / relative).read_text(encoding="utf-8")

    def test_core_keeps_martial_decision_method_and_consumes_shared_method(self):
        core = self.read("references/core.md")
        for required in (
            "战斗构思四件套", "五段式起承危破收", "五类节奏曲线",
            "六种节奏零件", "激烈度不足诊断", "渲染过载诊断",
            "N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD",
            "N2D-P11-MARTIAL-M02", "N2D-P11-MARTIAL-M03",
        ):
            self.assertIn(required, core)
        self.assertNotIn("来源编号 | 主题 | 本项目处置", core)
        self.assertNotIn("### 12.2", core)
        self.assertNotIn("每击爆点/爆炸", core)

    def test_movement_method_keeps_weapon_identity_continuity_and_non_operational_boundary(self):
        movement = self.read("references/movement-and-weapon-choreography.md")
        for required in (
            "身体运动的非操作性视觉语汇", "兵器类别索引", "兵器画面连续性",
            "身体—肢体—兵器的视觉协调", "动作运动与物件反馈",
            "N2D-P11-M07", "N2D-P11-TPL-STATE",
            "N2D-ENTRY-P11-BLOCK", "N2D-ENTRY-P11-CAM",
        ):
            self.assertIn(required, movement)
        self.assertNotIn("来源库全量覆盖与分流裁决", movement)
        self.assertNotIn("基础库50项与大型法阵10种", movement)
        self.assertIn("不提供现实武术训练", movement)

    def test_martial_camera_keeps_specialist_visual_intent_not_general_camera_method(self):
        camera = self.read("references/camera-and-impact.md")
        for required in (
            "专项视觉目标", "视觉高潮与事件阶段", "冲击视觉权重",
            "R2不等于默认高燃", "N2D-ENTRY-P11-CAM",
            "N2D-ENTRY-P11-EDIT",
        ):
            self.assertIn(required, camera)
        self.assertNotIn("通用运镜库", camera)
        self.assertNotIn("焦段选择表", camera)
        self.assertIn("不新建摄影机行为锁库", camera)

    def test_group_action_consumes_m01_beats_and_cam_owns_shot_techniques(self):
        group = self.read("references/group-action.md")
        for required in (
            "复杂度判断与组织策略", "主行动线与观众注意力",
            "重要人物状态与群体节奏", "多人场面的节拍消费",
            "群像信息需求与摄影交接", "N2D-ENTRY-P11-BLOCK",
            "N2D-ENTRY-P11-CAM", "N2D-ENTRY-P11-EDIT",
        ):
            self.assertIn(required, group)
        self.assertNotIn("多人戏剧节拍弧", group)
        for camera_method in ("过肩", "景深分层", "Eye-Trace"):
            self.assertNotIn(camera_method, group)
        self.assertIn("均由N2D-ENTRY-P11-CAM决定", group)

    def test_style_and_scene_resources_remain_available_through_m04_index(self):
        index = self.read("references/martial-combat-index.md")
        styles = self.read("references/character-martial-styles.md")
        presets = self.read("references/scene-and-visual-style-presets.md")
        for required in ("R1", "R2", "R3", "角色武学风格", "招式资源选择入口"):
            self.assertIn(required, index)
        for required in ("角色动作签名", "招式类别选择索引", "九类角色动作签名候选"):
            self.assertIn(required, styles)
        for required in ("场景候选选择步骤", "二十类场景氛围候选索引",
                         "五类视觉风格候选", "visual-asset-prompt-design"):
            self.assertIn(required, presets)

    def test_review_template_keeps_authorization_recovery_and_media_limits(self):
        review = self.read("references/templates-and-review.md")
        for required in (
            "N2D-P11-MARTIAL-T01", "N2D-P11-MARTIAL-T02",
            "N2D-P11-MARTIAL-T03", "授权修订", "恢复与复验",
            "文本与媒体验收边界", "N2D-P11-TPL-VFX",
        ):
            self.assertIn(required, review)
        self.assertNotIn("N2D-P11-TPL-VFX#N2D-P11-TPL-VFX", review)
        self.assertIn("纯诊断/审查只输出", review)

    def test_all_martial_skill_documents_use_phase_qualified_module_anchors(self):
        violations = []
        for path in sorted(MARTIAL.rglob("*.md")):
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if BARE_MODULE.search(line):
                    violations.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
        self.assertEqual(violations, [])


if __name__ == "__main__":
    unittest.main()
