import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROLLER = ROOT / ".agents/skills/ancient-text-to-drama/SKILL.md"
SKILL_ROOT = ROOT / ".agents/skills"

VERTICAL_ROUTES = {
    0: ("ancient-text-to-drama", "N2D-ENTRY-P0"),
    1: ("original-work-research", "N2D-ENTRY-P1"),
    2: ("original-work-research", "N2D-ENTRY-P2"),
    3: ("story-mining", "N2D-ENTRY-P3"),
    4: ("story-mining", "N2D-ENTRY-P4"),
    5: ("drama-adaptation-development", "N2D-ENTRY-P5"),
    6: ("ancient-text-to-drama", "N2D-ENTRY-P6"),
    7: ("ai-screenplay-development", "N2D-ENTRY-P7"),
    8: ("ai-screenplay-development", "N2D-ENTRY-P8"),
    9: ("ai-screenplay-development", "N2D-ENTRY-P9"),
    10: ("visual-asset-prompt-design", "N2D-ENTRY-P10"),
    11: ("storyboard-development", "N2D-ENTRY-P11"),
    12: ("shot-prompt-design", "N2D-ENTRY-P12"),
    13: ("audio-editing-design", "N2D-ENTRY-P13"),
    14: ("ai-production-prompt-development", "N2D-ENTRY-P14"),
}


class SkillRoutingConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controller = CONTROLLER.read_text(encoding="utf-8")
        cls.agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")

    def test_vertical_p0_to_p14_routes_match_real_skill_entries(self):
        for phase, (slug, entry) in VERTICAL_ROUTES.items():
            with self.subTest(phase=phase):
                row = re.compile(
                    rf"\| N2D-P{phase} \|[^\n]*\| `{re.escape(slug)}`(?:（本技能）)? \| "
                    rf"`{re.escape(entry)}` \|"
                )
                self.assertRegex(self.controller, row)
                skill = (SKILL_ROOT / slug / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(f"<!-- {entry} ", skill)

    def test_all_ten_skill_descriptions_are_single_line_and_nonempty(self):
        skill_files = sorted(SKILL_ROOT.glob("*/SKILL.md"))
        self.assertEqual(len(skill_files), 10)
        for path in skill_files:
            with self.subTest(skill=path.parent.name):
                text = path.read_text(encoding="utf-8")
                match = re.search(r"^description: ([^\n]+)$", text, re.MULTILINE)
                self.assertIsNotNone(match)
                self.assertTrue(match.group(1).strip())

    def test_every_module_anchor_in_horizontal_index_resolves(self):
        section = self.controller.split("### P10—P14任务与模块定位", 1)[1].split("### 路由执行规则", 1)[0]
        anchors = set(re.findall(r"N2D-P(1[0-4])-M\d{2}", section))
        self.assertTrue(anchors)
        for anchor in sorted(anchors):
            phase = re.match(r"N2D-(P1[0-4])-M", anchor).group(1)
            slug = {
                "P10": "visual-asset-prompt-design",
                "P11": "storyboard-development",
                "P12": "shot-prompt-design",
                "P13": "audio-editing-design",
                "P14": "ai-production-prompt-development",
            }[phase]
            refs = SKILL_ROOT / slug / "references"
            found = [
                path for path in refs.rglob("*.md")
                if f"<!-- {anchor} -->" in path.read_text(encoding="utf-8")
            ]
            with self.subTest(anchor=anchor):
                self.assertEqual(len(found), 1, f"{anchor} must resolve to exactly one resource anchor")

    def test_controller_and_p14_have_one_clear_routing_hierarchy(self):
        p14 = (SKILL_ROOT / "ai-production-prompt-development/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("横向任务路由（任何阶段均适用）", self.controller)
        self.assertIn("本技能不另建第二套路由表", p14)
        self.assertIn("先修专业来源", p14)
        self.assertNotIn("N2D-ENTRY-Px", self.controller)

    def test_agents_remains_short_and_contains_only_the_generic_source_guard(self):
        self.assertLess(len(self.agents), 1600)
        self.assertIn("按任务对象定位专业事实源", self.agents)
        self.assertIn("跨阶段修改先修事实源", self.agents)
        self.assertNotIn("P10—P14任务与模块定位", self.agents)

    def test_confirmed_p10_motherboard_rules_are_preserved(self):
        p10 = (SKILL_ROOT / "visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("N2D-P10-M10", p10)
        self.assertIn("人物身份母版默认四格", p10)
        self.assertIn("八格仅作为按需增加", p10)
        self.assertIn("完整差异正文", p10)
        self.assertIn("不重述母版已有", p10)


if __name__ == "__main__":
    unittest.main()
