import re
import unittest
from pathlib import Path
from anchor_utils import anchor_count, has_anchor, heading_anchors

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"


class P11M01DirBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m01 = (SKILLS / "storyboard-development/references/director-decision-and-beats.md").read_text(encoding="utf-8")
        cls.m07 = (SKILLS / "storyboard-development/references/storyboard-and-state-templates.md").read_text(encoding="utf-8")
        cls.m08 = (SKILLS / "storyboard-development/references/storyboard-and-previs.md").read_text(encoding="utf-8")
        cls.coordinator = (SKILLS / "storyboard-development/SKILL.md").read_text(encoding="utf-8")
        cls.dir_skill = (SKILLS / "director-narrative-design/SKILL.md").read_text(encoding="utf-8")

    def test_existing_m01_and_beat_template_anchors_are_preserved_once(self):
        self.assertEqual(anchor_count(self.m01, "N2D-P11-M01"), 1)
        self.assertEqual(anchor_count(self.m01, "N2D-P11-TPL-BEAT"), 1)

    def test_m01_is_a_vertical_integration_module_not_a_parallel_narrative_method(self):
        for legacy_heading in (
            "### 先判断叙事任务，再选择镜头",
            "### 情境选择库",
            "### 情绪锚与反向表现",
            "### 文戏、文转武、武戏三轨",
            "### 场次目标、节拍与事实边界",
            "### DIR叙事依据与主产物映射",
            "### 情绪锚点记录",
        ):
            with self.subTest(heading=legacy_heading):
                self.assertNotIn(legacy_heading, self.m01)
        for required in (
            "纵向导演协调模块",
            "导演叙事专业方法的唯一主体",
            "N2D-P11-DIR-T01",
            "DIR-T02",
            "DIR-T03",
            "专业方案冲突与导演取舍",
            "M07",
            "ACT",
            "CAM",
            "BLOCK",
            "EDIT",
            "REAL",
            "MARTIAL",
            "FANTASY",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.m01)

    def test_m01_does_not_redefine_specialist_technical_methods(self):
        for forbidden in (
            "逆光轮廓",
            "低机位或缓推",
            "正反打或空间压迫",
            "快速摇移",
            "浅景深",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, self.m01)
        self.assertIn("CAM 判断", self.m01)
        self.assertIn("EDIT 判断", self.m01)
        self.assertIn("ACT 负责表演", self.m01)

    def test_dir_owns_analysis_and_vertical_t01_t05_consume_distinct_results(self):
        self.assertIn("导演叙事专业方法的唯一主体", self.m01)
        self.assertIn("导演叙事专业判断由 `director-narrative-design` 提供", self.coordinator)
        self.assertIn("N2D-P11-DIR-T01", self.coordinator)
        self.assertIn("N2D-P11-DIR-T03", self.coordinator)
        self.assertIn("整场分镜协调、最终镜头取舍和主产物验收仍归 storyboard-development", self.dir_skill)

    def test_m07_and_m08_distinguish_dir_analysis_from_m01_integration(self):
        self.assertIn("导演叙事专业依据（读本、视角/聚焦、观众信息/悬念", self.m07)
        self.assertIn("整场导演目标、节拍组织、跨专业协调与获准切点", self.m07)
        self.assertIn("导演叙事依据与观众信息边界", self.m08)
        self.assertIn("整场导演目标、节拍组织及获准切点", self.m08)

    def test_direct_specialist_request_does_not_force_vertical_m01_or_full_p11(self):
        self.assertIn("不要求重跑整场五项纵向任务", self.m01)
        self.assertIn("不得因为用户提及“视角、情绪、节奏”等词就自动启动 N2D-P11-M01 或整场 `storyboard-development`", self.m01)
        self.assertIn("用户只要求某镜表演、摄影、走位、动作或剪辑调整时，直接进入相应专业任务", self.m01)


if __name__ == "__main__":
    unittest.main()
