import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROLLER = ROOT / ".agents/skills/ancient-text-to-drama/SKILL.md"
WORKFLOW = ROOT / ".agents/skills/ancient-text-to-drama/references/workflow-anchors.md"
VALIDATION = ROOT / ".agents/skills/ancient-text-to-drama/references/phase-validation-spec.md"
SKILL_ROOT = ROOT / ".agents/skills"


class SkillRoutingConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controller = CONTROLLER.read_text(encoding="utf-8")
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")
        cls.validation = VALIDATION.read_text(encoding="utf-8")
        cls.agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")

    def _phase_rows(self):
        rows = []
        for line in self.workflow.splitlines():
            match = re.match(
                r"^\| P(\d+) \| ([a-z0-9-]+) \| (N2D-ENTRY-P\d+) \| "
                r"(N2D-P\d+-T\d+)—(N2D-P\d+-T\d+) \|$",
                line,
            )
            if match:
                rows.append(match.groups())
        return rows

    def test_workflow_anchors_is_the_single_p0_to_p14_mapping_source(self):
        rows = self._phase_rows()
        self.assertEqual([int(row[0]) for row in rows], list(range(15)))
        self.assertEqual(len({row[0] for row in rows}), 15)
        self.assertIn("workflow-anchors.md", self.controller)
        self.assertNotIn("| 阶段锚点 | 阶段 | 必须调用的技能 |", self.controller)
        self.assertNotIn("| 锚点 | 阶段 | 核心成果 | 通过条件 |", self.controller)
        for phase, slug, entry, _, _ in rows:
            with self.subTest(phase=phase):
                skill = SKILL_ROOT / slug / "SKILL.md"
                self.assertTrue(skill.is_file(), f"missing skill for P{phase}: {slug}")
                content = skill.read_text(encoding="utf-8")
                self.assertEqual(content.count(f"<!-- {entry} "), 1)

    def test_every_declared_task_anchor_exists_once_in_its_skill(self):
        rows = self._phase_rows()
        for phase, slug, _, first, last in rows:
            start = int(first.rsplit("T", 1)[1])
            end = int(last.rsplit("T", 1)[1])
            skill = SKILL_ROOT / slug / "SKILL.md"
            content = skill.read_text(encoding="utf-8")
            for number in range(start, end + 1):
                anchor = f"N2D-P{phase}-T{number:02d}"
                with self.subTest(anchor=anchor):
                    self.assertEqual(
                        content.count(f"<!-- {anchor} -->"),
                        1,
                        f"{anchor} must be a unique, real task anchor in {skill}",
                    )

    def test_controller_workflow_and_validation_have_one_way_responsibilities(self):
        self.assertIn("唯一事实源", self.workflow)
        self.assertIn("workflow-anchors.md", self.validation)
        self.assertIn("不重复阶段映射", self.validation)
        self.assertIn("不复制第二份纵向阶段映射表", self.controller)
        self.assertNotIn("P10—P14由 ai-production-prompt-development 统筹", self.controller)
        self.assertIn("P14只负责制作域全量审查", self.controller)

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
        anchors = set(re.findall(r"N2D-P1[0-4]-M\d{2}", section))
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

    def test_agents_keeps_generic_source_guard_without_fixed_length_limit(self):
        self.assertIn("按任务对象定位专业事实源", self.agents)
        self.assertIn("跨阶段修改先修事实源", self.agents)
        self.assertNotIn("P10—P14任务与模块定位", self.agents)
        self.assertNotIn("N2D-P10-T03", self.agents)

    def test_confirmed_p10_motherboard_rules_are_preserved(self):
        p10 = (SKILL_ROOT / "visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("N2D-P10-M10", p10)
        self.assertIn("人物身份母版默认四格", p10)
        self.assertIn("八格仅作为按需增加", p10)
        self.assertIn("完整差异正文", p10)
        self.assertIn("不重述母版已有", p10)


if __name__ == "__main__":
    unittest.main()
