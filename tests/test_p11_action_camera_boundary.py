import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class P11ActionCameraBoundaryTests(unittest.TestCase):
    def read(self, relative_path):
        return (ROOT / relative_path).read_text(encoding="utf-8")

    def test_real_camera_method_keeps_action_visibility_and_defers_general_photography(self):
        guide = self.read(".agents/skills/realistic-combat-design/references/camera.md")
        skill = self.read(".agents/skills/realistic-combat-design/SKILL.md")
        self.assertIn("N2D-P11-REAL-M03", guide)
        self.assertIn("写实动作可见性决策", guide)
        self.assertIn("接触与反馈因果不清", guide)
        self.assertIn("通用摄影方法唯一正本", guide)
        self.assertIn("cinematography-design", skill)
        for duplicated_topic in ("五维设计检查", "景别阶梯", "画幅适配：横屏、竖屏与宽幕",
                                 "机位语义：先理解画面任务", "六类镜间匹配"):
            self.assertNotIn(duplicated_topic, guide)

    def test_martial_camera_method_keeps_martial_visual_goals_not_camera_lock_catalogues(self):
        guide = self.read(".agents/skills/martial-combat-design/references/camera-and-impact.md")
        skill = self.read(".agents/skills/martial-combat-design/SKILL.md")
        self.assertIn("N2D-P11-MARTIAL-M03", guide)
        self.assertIn("武侠动作摄影专项与视觉冲击", guide)
        self.assertIn("冲击视觉权重", guide)
        self.assertIn("武侠动作专项视觉目标", skill)
        for duplicated_topic in ("19种摄影机行为锁", "六类镜间匹配", "连续运镜、硬切与长镜头",
                                 "景别、机位、焦段、光学、构图、画幅、运镜"):
            self.assertNotIn(duplicated_topic, guide)

    def test_fantasy_camera_method_preserves_registered_specialist_anchors(self):
        guide = self.read(".agents/skills/fantasy-combat-design/references/camera-and-close-action.md")
        skill = self.read(".agents/skills/fantasy-combat-design/SKILL.md")
        for anchor in ("N2D-P11-FANTASY-M03", "N2D-P11-FANTASY-CAMERA-CLOSE",
                       "N2D-P11-FANTASY-CAMERA-FEEDBACK", "N2D-P11-FANTASY-CAMERA-STATE",
                       "N2D-P11-FANTASY-CAMERA-EXAMPLES"):
            self.assertIn(anchor, guide)
        self.assertIn("超自然视觉信息检查", guide)
        self.assertIn("防护反馈与可见证据", guide)
        self.assertIn("摄影协作与特殊情形", guide)
        self.assertIn("cinematography-design/SKILL.md#N2D-ENTRY-P11-CAM", skill)
        for duplicated_topic in ("十五种运镜选择库", "低角度仰拍", "摇镜横移",
                                 "五项摄影意图检查"):
            self.assertNotIn(duplicated_topic, guide)


if __name__ == "__main__":
    unittest.main()
