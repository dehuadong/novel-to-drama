import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REAL = ROOT / ".agents" / "skills" / "realistic-combat-design"


class RealMethodBoundaryTests(unittest.TestCase):
    def read(self, relative):
        return (REAL / relative).read_text(encoding="utf-8")

    def test_core_delegates_shared_action_and_other_professional_methods(self):
        core = self.read("references/core.md")
        self.assertIn("N2D-P11-REAL-M01", core)
        self.assertIn("combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD", core)
        self.assertIn("N2D-P11-REAL-M02", core)
        self.assertIn("N2D-P11-M07", core)
        self.assertNotIn("## 5. 开场、过程与收束", core)
        self.assertNotIn("七层导演架构的职责索引", core)

    def test_motion_module_owns_body_motion_feedback_and_state_continuity(self):
        motion = self.read("references/motion-and-feedback.md")
        for required in ("运动设计的事实输入", "运动表达链", "动作前态、后态与连续性",
                         "反馈的因果要求", "四级银幕反馈分类", "N2D-P11-M07"):
            self.assertIn(required, motion)
        for owner in ("N2D-ENTRY-P11-ACT", "N2D-ENTRY-P11-BLOCK", "N2D-ENTRY-P11-CAM"):
            self.assertIn(owner, motion)
        self.assertIn("不得提供、改写或迁移", motion)

    def test_camera_specialism_only_states_action_visibility_requirements(self):
        camera = self.read("references/camera.md")
        self.assertIn("写实动作可见性决策", camera)
        self.assertIn("通用摄影方法唯一正本", camera)
        self.assertIn("N2D-ENTRY-P11-EDIT", camera)
        for duplicated in ("景别阶梯", "焦段选择表", "通用运镜库", "画幅适配"):
            self.assertNotIn(duplicated, camera)

    def test_multi_person_method_does_not_duplicate_beats_space_records_or_review_schema(self):
        multi = self.read("references/multi-person-scene-design.md")
        for required in ("复杂度判断", "动态注意力锚点", "主行动线与次行动线",
                         "多人戏剧状态轮转", "复杂场面拆分与跨段连续"):
            self.assertIn(required, multi)
        for owner in ("N2D-P11-REAL-M01", "N2D-P11-REAL-M06",
                      "N2D-ENTRY-P11-BLOCK", "N2D-P11-M07", "N2D-ENTRY-P11-EDIT"):
            self.assertIn(owner, multi)
        self.assertNotIn("## 7. 多人场面的戏剧节拍弧", multi)
        self.assertNotIn("## 9. 多人空间关系记录", multi)
        self.assertNotIn("供专业审查使用的多人场面核验接口", multi)
        for camera_method in ("通过过肩", "前中后景层次", "风格化景深", "固定焦平面"):
            self.assertNotIn(camera_method, multi)

    def test_style_index_is_role_bound_and_non_operational(self):
        styles = self.read("references/realistic-combat-style-index.md")
        for required in ("角色绑定优先", "主导身份与辅助特征", "风格详解卡：统一写作结构",
                         "风格一致性诊断", "visual-asset-prompt-design"):
            self.assertIn(required, styles)
        self.assertNotIn("### 12.1", styles)
        self.assertIn("不得提供、改写或迁移", styles)

    def test_review_reuses_shared_contract_and_keeps_authorization_and_reverification(self):
        review = self.read("references/templates-and-review.md")
        for required in ("纯诊断", "授权局部修订", "影响分析", "原任务恢复与复验",
                         "professional-review-contract.md", "N2D-P11-M07"):
            self.assertIn(required, review)
        self.assertNotIn("### 13.1", review)
        self.assertIn("不为REAL单独创建审查报告数据库", review)

    def test_entry_preserves_all_six_module_anchors_and_exact_trigger_resources(self):
        entry = (REAL / "SKILL.md").read_text(encoding="utf-8")
        for anchor in ("N2D-P11-REAL-M01", "N2D-P11-REAL-M02", "N2D-P11-REAL-M03",
                       "N2D-P11-REAL-M04", "N2D-P11-REAL-M05", "N2D-P11-REAL-M06"):
            self.assertIn(anchor, entry)
        self.assertIn("N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD", entry)
        self.assertIn("N2D-P11-PROFESSIONAL-REVIEW-CONTRACT", entry)


if __name__ == "__main__":
    unittest.main()
