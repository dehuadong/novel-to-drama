"""Read the standalone entry and its actual resources, outside the project."""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / ".agents/skills"
sys.path.insert(0, str(SKILLS / "storyboard-director/scripts"))
from production_runtime import resolve_skill_resource

NAME = "realistic-combat-design"


def sections(body):
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    titles = parts[1::2]
    if len(titles) != len(set(titles)):
        raise ValueError("ambiguous heading")
    return dict(zip(titles, parts[2::2]))


class RealMethodBoundaryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(SKILLS / NAME, self.root / NAME)
        self.entry = self.read("SKILL.md")
        self.paths = set(re.findall(r"`(references/[^\n`]+\.md)`", self.entry))

    def read(self, relative):
        path = resolve_skill_resource(f"{NAME}/{relative}", collection=self.root)
        return path.read_text(encoding="utf-8")

    def route(self, trigger):
        rows = [line for line in self.entry.splitlines()
                if line.startswith("- ") and trigger in line and "references/" in line]
        self.assertEqual(len(rows), 1)
        return re.findall(r"`(references/[^\n`]+\.md)`", rows[0])

    def test_independent_entry_and_conditional_closure(self):
        self.assertIn(f"name: {NAME}\n", self.entry)
        self.assertIn("明确点名", self.entry)
        self.assertEqual(self.entry.count("N2D-ENTRY-P11-REAL"), 1)
        self.assertNotRegex(self.entry, r"production\.py|\.\./|\.agents/skills")
        self.assertEqual(self.paths, {p.relative_to(SKILLS / NAME).as_posix()
                                     for p in (SKILLS / NAME / "references").glob("*.md")})
        self.assertIn("references/core.md", self.paths)
        core = self.read("references/core.md")
        for concept in ("目标", "阻力", "跳过", "节奏", "情绪", "收尾", "未决"):
            self.assertIn(concept, core)
        for trigger, expected in [
            ("落空", ["motion-and-feedback"]),
            ("可见性", ["motion-and-feedback", "camera"]),
            ("漂移", ["realistic-combat-style-index"]),
            ("身份混淆", ["multi-person-scene-design"]),
        ]:
            self.assertEqual(self.route(trigger), [f"references/{p}.md" for p in expected])

    def test_motion_and_group_evidence(self):
        self.check_action_evidence()

    def check_action_evidence(self):
        for trigger, concepts in [
            ("落空", ("支撑", "惯性", "失衡", "恢复", "持有", "未完", "遮挡",
                    "轻微反馈", "明显反馈", "较强反馈", "环境连锁反馈", "现实格斗")),
            ("身份混淆", ("焦点", "主行动线", "次行动线", "轴", "观察", "等待",
                       "遮挡", "跨段", "持物", "切点")),
        ]:
            body = self.read(self.route(trigger)[0])
            for concept in concepts:
                self.assertIn(concept, body)
            self.assertNotRegex(body, r"角色完整ID|完整角色ID|N2D-P11-REAL")

    def test_style_rows_and_held_object_are_distinct_from_expansion(self):
        body = self.read(self.route("漂移")[0])
        tables = []
        for section in sections(body).values():
            rows = [line.split("|")[1].strip() for line in section.splitlines()
                    if line.startswith("|")][2:]
            if rows and "问题类别" not in section:
                tables.append(rows)
        self.assertEqual(list(map(len, tables)), [9, 14, 9, 10])
        self.assertEqual(len(set(sum(tables[:3], []))), 32)
        for concept in ("轮廓", "气质", "辅助", "漂移", "兵器", "持有", "交接", "不得"):
            self.assertIn(concept, body)

    def test_entry_selects_unique_delivery_sections(self):
        path, = [p for p in self.paths if "templates" in p]
        body = self.read(path)
        blocks = sections(body)
        modes = re.findall("「([^」]+)」", self.entry)
        self.assertEqual(len(set(modes)), 5)
        self.assertEqual(set(modes), set(blocks))
        for task, checks in [("设计", ("前态",)), ("诊断", ("原稿", "授权", "相邻")),
                             ("审查", ("证据",)), ("复查", ("相邻",))]:
            line, = [row for row in self.entry.splitlines() if row.startswith("- " + task)]
            names = re.findall("「([^」]+)」", line)
            self.assertEqual(len(names), len(checks))
            for name, evidence in zip(names, checks):
                self.assertIn(evidence, blocks[name])
            if task == "审查":
                self.assertIn("不写回", blocks[names[0]])
            if task == "复查":
                self.assertIn("媒体", blocks[names[0]])
        self.assertEqual(set(sections(body + "\n示例 ## 干扰")), set(blocks))
        with self.assertRaises(ValueError):
            sections(body + "\n## " + modes[0] + "\n")

    def test_missing_resource_and_wrong_owner_then_restore(self):
        for path in self.paths:
            target = self.root / NAME / path
            original = self.read(path)
            target.unlink()
            with self.assertRaisesRegex(RuntimeError, "SKILL_RESOURCE_NOT_FOUND"):
                self.read(path)
            shutil.copyfile(SKILLS / NAME / path, target)
            self.assertEqual(self.read(path), original)
        entry = self.root / NAME / "SKILL.md"
        entry.write_text(self.entry.replace(NAME, "wrong-owner"), encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "SKILL_ID_MISMATCH"):
            self.read("references/core.md")
        entry.write_text(self.entry, encoding="utf-8")
        self.assertEqual(self.read("SKILL.md"), self.entry)

    def test_swapped_method_fails_same_evidence_check_until_restored(self):
        motion = self.root / NAME / self.route("落空")[0]
        style = self.root / NAME / self.route("漂移")[0]
        shutil.copyfile(style, motion)
        with self.assertRaises(AssertionError):
            self.check_action_evidence()
        shutil.copyfile(SKILLS / NAME / self.route("落空")[0], motion)
        self.check_action_evidence()
