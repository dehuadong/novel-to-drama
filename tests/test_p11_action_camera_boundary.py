import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class P11ActionCameraBoundaryTests(unittest.TestCase):
    def read(self, relative_path):
        return (ROOT / relative_path).read_text(encoding="utf-8")

    def test_real_camera_method_keeps_action_visibility_and_defers_general_photography(self):
        guide = self.read(".agents/skills/realistic-combat-design/references/camera.md")
        skill = self.read(".agents/skills/realistic-combat-design/SKILL.md")
        route = next(line for line in skill.splitlines() if "`references/camera.md`" in line)
        self.assertIn("`references/motion-and-feedback.md`", route)
        self.assertRegex(route, "摄影|可见性")
        for evidence in ("方向", "接触", "反馈", "遮挡", "切点", "前后态"):
            self.assertIn(evidence, guide)
        self.assertRegex(guide, "不.*(自行|擅自).*(切镜|增加镜头)")
        for duplicated_topic in ("五维设计检查", "景别阶梯", "画幅适配：横屏、竖屏与宽幕",
                                 "机位语义：先理解画面任务", "六类镜间匹配"):
            self.assertNotIn(duplicated_topic, guide)

    def test_martial_camera_method_keeps_martial_visual_goals_not_camera_lock_catalogues(self):
        guide = self.read(".agents/skills/martial-combat-design/references/camera-and-impact.md")
        skill = self.read(".agents/skills/martial-combat-design/SKILL.md")
        route, = [line for line in skill.splitlines() if "`references/camera-and-impact.md`" in line]
        self.assertRegex(route, "可见性|遮挡")
        self.assertNotIn("movement-and-weapon-choreography.md", route)
        for concept in ("轮廓", "关系变化", "兵器", "事件强调", "环境尺度",
                        "常规", "显著", "高潮", "切点", "遮挡", "胜负"):
            self.assertIn(concept, guide)
        for duplicated_topic in ("19种摄影机行为锁", "六类镜间匹配", "连续运镜、硬切与长镜头"):
            self.assertNotIn(duplicated_topic, guide)

    def test_fantasy_camera_keeps_visibility_and_conditional_feedback(self):
        entry = self.read(".agents/skills/fantasy-combat-design/SKILL.md")
        route, = [line for line in entry.splitlines()
                  if "`references/camera-and-close-action.md`" in line]
        self.assertRegex(route, "镜头|可见性")
        self.assertRegex(route, "仅.*近身.*防护")
        guide = self.read(".agents/skills/fantasy-combat-design/references/camera-and-close-action.md")
        sections = guide.split("\n## ")
        close, = [s for s in sections if "近身" in s.partition("\n")[0]]
        for term in ("兵器", "身体", "反馈", "遮挡", "表演"):
            self.assertIn(term, close)
        feedback, = [s for s in sections if "防护" in s.partition("\n")[0]]
        for state in ("完整", "不稳定", "失效", "余效"):
            self.assertRegex(feedback, rf"(?m)^\| [^|]*{state}[^|]*\| [^|]+\| [^|]+\|")
        for evidence in ("来源", "作用对象", "传播", "范围", "可见变化", "反馈", "后态",
                         "空间", "切点", "方向", "路径", "感知"):
            self.assertIn(evidence, guide)
        for duplicated_topic in ("景别阶梯", "焦段选择表", "通用运镜库", "摄影机行为锁库",
                                 "十五种运镜选择库", "低角度仰拍", "摇镜横移",
                                 "五项摄影意图检查"):
            self.assertNotIn(duplicated_topic, guide)


if __name__ == "__main__":
    unittest.main()
