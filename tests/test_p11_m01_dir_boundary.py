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
            "专业方案冲突与导演取舍", "N2D-P11-M07",
            "事实冲突", "专业可行性冲突", "表达取舍冲突", "权限冲突",
            "导演叙事专业判断归 `director-narrative-design`",
            "realistic-combat-design", "martial-combat-design", "fantasy-combat-design",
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
        for skill, evidence in (
            ("cinematography-design", "机位、光学"),
            ("editing-and-transition-design", "组接、切点"),
            ("acting-performance-design", "对白、听戏"),
            ("scene-blocking-design", "路径、遮挡"),
        ):
            with self.subTest(skill=skill):
                rows = [line for line in self.m01.splitlines() if f"调用 `{skill}`" in line]
                self.assertTrue(any(evidence in line for line in rows))
        self.assertIn("不替专业包裁定技术可行性", self.m01)
        self.assertIn("未授权切点须交用户裁定", self.m01)
        self.assertIn("内文不得提前可见", self.m01)

    def test_dir_owns_analysis_and_vertical_t01_t05_consume_distinct_results(self):
        for mode in ("T01", "T02", "T03"):
            target = f"director-narrative-design/SKILL.md#N2D-P11-DIR-{mode}"
            self.assertIn(f"调用 `director-narrative-design`（`{target}`）", self.m01)
        self.assertIn("导演叙事专业判断由 `director-narrative-design` 提供", self.coordinator)
        self.assertIn("N2D-P11-DIR-T01", self.coordinator)
        self.assertIn("N2D-P11-DIR-T03", self.coordinator)
        entry = re.sub(r"\s+", "", self.dir_skill)
        self.assertRegex(entry, r"整场分镜协调、最终镜头取舍和主产物验收(?:交|归|仍归)`storyboard-development`")
        self.assertRegex(entry, r"局部[^|]*张力[^|]*[|]audience_tension=true")
        self.assertRegex(entry, r"(任何|所有)授权修订[^。]*cross_professional_review=true")
        self.assertRegex(entry, r"跨阶段或跨任务[^。]*upstream_recovery=true")
        self.assertNotIn("只有实际跨专业转交、跨责任源修订", entry)
        for anchor in ("CONTRACT", "EVIDENCE"):
            target = f"storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-{anchor}"
            self.assertIn(target, entry)

    def test_m07_and_m08_distinguish_dir_analysis_from_m01_integration(self):
        self.assertIn("导演叙事专业依据（读本、视角/聚焦、观众信息/悬念", self.m07)
        self.assertIn("整场导演目标、节拍组织、跨专业协调与获准切点", self.m07)
        self.assertIn("导演叙事依据与观众信息边界", self.m08)
        self.assertIn("整场导演目标、节拍组织及获准切点", self.m08)

    def test_direct_specialist_request_does_not_force_vertical_m01_or_full_p11(self):
        rule = next(line for line in self.m01.splitlines() if "单镜表演" in line)
        self.assertIn("直达相应专业", rule)
        self.assertIn("不重跑整场", rule)
        self.assertIn("不得凭", rule)
        self.assertIn("孤立词", rule)
        self.assertIn("纯诊断和独立审查只读", self.m01)
        self.assertIn("按原判据复验并恢复原任务", self.m01)


if __name__ == "__main__":
    unittest.main()
