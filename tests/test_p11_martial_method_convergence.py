"""Follow the standalone entry, including its local section selectors."""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / ".agents/skills"
sys.path.insert(0, str(SKILLS / "storyboard-director/scripts"))
from production_runtime import resolve_skill_resource

NAME = "martial-combat-design"


def section(text, title):
    lines = text.splitlines(keepends=True)
    start, = (i for i, line in enumerate(lines) if line.strip() == "## " + title)
    stop = next((i for i in range(start + 1, len(lines))
                 if re.match(r"^#{1,2} ", lines[i])), len(lines))
    return "".join(lines[start:stop])


def tables(text):
    return [[row.split("|")[1].strip() for row in table.splitlines()[2:]]
            for table in re.findall(r"(?:^\|.*\n){3,}", text, re.M)]


class MartialMethodConvergenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(SKILLS / NAME, self.root / NAME)
        self.entry = self.read("SKILL.md")
        self.paths = set(re.findall(r"`(references/[\w-]+\.md)`", self.entry))

    def read(self, path):
        file = resolve_skill_resource(f"{NAME}/{path}", collection=self.root)
        return file.read_text(encoding="utf-8")

    def method(self, trigger):
        line, = [s for s in self.entry.splitlines() if trigger in s and "references/" in s]
        path = re.findall(r"`(references/[\w-]+\.md)`", line)[0]
        return self.read(path)

    def candidates(self, trigger):
        index = self.method("招式类别")
        block, = [s for s in re.split("^## ", index, flags=re.M) if trigger in s]
        path = "references/" + re.search(r"`([\w-]+\.md)`", block)[1]
        self.assertIn(path, self.paths)
        row, = [s for s in block.splitlines() if s.startswith("- ") and trigger in s]
        title = re.findall("「([^」]+)」", row.split(trigger, 1)[1])[0]
        return section(self.read(path), title)

    def test_independent_entry_and_core(self):
        self.assertIn(f"name: {NAME}\n", self.entry)
        self.assertIn("明确点名", self.entry)
        self.assertEqual(self.entry.count("N2D-ENTRY-P11-MARTIAL"), 1)
        self.assertEqual(self.paths, {p.relative_to(SKILLS / NAME).as_posix()
                                     for p in (SKILLS / NAME / "references").glob("*.md")})
        for path in self.paths:
            self.assertNotRegex(self.read(path), r"N2D-P11-MARTIAL|\bM\d\d\b|production\.py|\.\./")
        core = self.method("先读")
        self.assertEqual([len(t) for t in tables(core)], [4, 5, 5, 6, 6])
        for term in ("能力", "风险", "环境", "省略", "过载", "强度", "超自然"):
            self.assertIn(term, core)

    def test_choreography_and_group_continuity(self):
        movement = self.method("支点")
        for term in ("支点", "落点", "高差", "承重", "余势", "未接触", "未完成",
                     "交接", "持有", "遮挡", "左右手", "收纳", "不提供现实"):
            self.assertIn(term, movement)
        self.assertEqual([len(t) for t in tables(movement)], [6, 6])
        group = self.method("多线")
        for term in ("主行动", "焦点", "多轴", "未完", "同步", "等待", "兵器", "重复"):
            self.assertIn(term, group)
        self.assertNotRegex(group, "过肩|景深分层|Eye-Trace")

    def test_select_categories_without_signature_or_choreography(self):
        moves = self.candidates("查询招式")
        labels, = tables(moves)
        self.assertEqual(len(set(labels)), 7)
        for name in ("剑", "刀", "长兵器", "徒手", "伞", "居合", "复合"):
            self.assertTrue(any(name in label for label in labels))
        self.assertNotIn("借势化解型", moves)
        self.assertNotIn("动作短语", self.method("招式类别"))
        self.assertNotIn("movement-and-weapon-choreography.md", self.method("招式类别"))

    def test_character_and_scene_inventory(self):
        for trigger, count in (("建立或调整", 9), ("比较类型", 9), ("查询门类", 12),
                               ("寻找地点", 20), ("确认支点", 6)):
            rows, = tables(self.candidates(trigger))
            self.assertEqual(len(set(rows)), count)
        self.assertIn("借势化解型", self.candidates("比较类型"))
        self.assertIn("能力边界", self.candidates("建立或调整"))
        self.assertIn("承载力", self.candidates("确认支点"))
        self.assertIn("漂移", self.candidates("角色趋同"))
        styles = self.candidates("选择视觉媒介")
        self.assertEqual(len(re.findall("^### ", styles, re.M)), 5)
        self.assertFalse(tables(styles))

    def test_delivery_modes_recovery_and_media(self):
        path, = [p for p in self.paths if "templates" in p]
        text = self.read(path)
        for mode, checks in [("设计", ("目标",)), ("诊断", ("原稿", "授权", "相邻")),
                             ("审查", ("媒体",)), ("复查", ("残余",))]:
            line, = [s for s in self.entry.splitlines() if s.startswith("- " + mode)]
            blocks = [section(text, key) for key in re.findall("「([^」]+)」", line)]
            self.assertEqual(len(blocks), len(checks))
            for block, term in zip(blocks, checks):
                self.assertIn(term, block)
            if mode in ("设计", "审查"):
                rows, = tables(blocks[0])
                self.assertEqual(len(rows), 7 if mode == "设计" else 10)
        self.assertNotIn("视频制作建立生成段", text)

    def test_wrong_section_and_ambiguous_heading(self):
        name = "martial-combat-index.md"
        file = self.root / NAME / "references" / name
        original = file.read_text(encoding="utf-8")
        def target(trigger):
            row, = [s for s in original.splitlines() if trigger in s]
            return re.findall("「[^」]+」", row.split(trigger, 1)[1])[0]

        misplaced = original.replace(target("查询招式"), target("比较类型"))
        file.write_text(misplaced, encoding="utf-8")
        self.assertNotIn("居合", self.candidates("查询招式"))
        file.write_text(original, encoding="utf-8")
        self.assertIn("居合", self.candidates("查询招式"))
        with self.assertRaises(ValueError):
            section("## 方法\n正文\n## 方法\n", "方法")
        with self.assertRaises(ValueError):
            section("示例 ## 方法\n", "方法")

    def test_missing_files_wrong_owner_and_restore(self):
        for path in sorted(self.paths):
            file = self.root / NAME / path
            file.unlink()
            with self.assertRaisesRegex(RuntimeError, "SKILL_RESOURCE_NOT_FOUND"):
                self.read(path)
            shutil.copyfile(SKILLS / NAME / path, file)
            self.assertEqual(self.read(path), (SKILLS / NAME / path).read_text(encoding="utf-8"))
        entry = self.root / NAME / "SKILL.md"
        entry.write_text(self.entry.replace(NAME, "wrong-owner"), encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "SKILL_ID_MISMATCH"):
            self.read("references/core.md")
        entry.write_text(self.entry, encoding="utf-8")
        self.assertIn("居合", self.candidates("查询招式"))
