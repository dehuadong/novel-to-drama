"""Standalone fantasy methods, resource ownership and delivery boundaries."""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
NAME = "fantasy-combat-design"
PACKAGE = SKILLS / NAME
sys.path.insert(0, str(SKILLS / "storyboard-director/scripts"))
from production_resources import index
from production_runtime import resolve_skill_resource


def read(relative, root=SKILLS):
    return resolve_skill_resource(f"{NAME}/{relative}", collection=root).read_text(encoding="utf-8")


def tables(text):
    return [block.splitlines()[2:] for block in re.findall(r"(?:^\|.*\n){3,}", text, re.M)]


class FantasyMethodConvergenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entry = read("SKILL.md")
        cls.paths = re.findall(r"`(references/[a-z-]+\.md)`", cls.entry)
        cls.guides = {Path(p).stem: read(p) for p in cls.paths}

    def test_entry_reaches_each_local_method_once_and_conditions_are_visible(self):
        self.assertCountEqual(self.paths, [f"references/{p.name}" for p in
                                          (PACKAGE / "references").glob("*.md")])
        self.assertRegex(self.entry, rf"(?m)^description: .*明确点名 {NAME}")
        for name, terms in {
            "spell-and-energy": ("附着", "分层", "剑气"),
            "scale-and-domains": ("法阵", "领域", "巨物"),
            "sword-swarms-and-formations": ("大规模群剑", "多层阵"),
            "ultimate-arrays": ("多阵", "法相"),
            "ink-vfx": ("水墨", "尺度"),
            "battlefield": ("单人", "位移", "群战", "变形"),
            "arsenal": ("持有", "身份", "神通"),
            "presets": ("动作签名", "场景", "视觉风格"),
        }.items():
            route, = [line for line in self.entry.splitlines() if f"/{name}.md" in line]
            for term in terms:
                self.assertIn(term, route)
        for body in self.guides.values():
            for section in re.split(r"(?m)^## ", body)[1:]:
                self.assertTrue(section.partition("\n")[2].strip(), section)
            self.assertNotRegex(body, r"必读.*\.md|N2D-P11-|第\d+节|虚构.*案例\s*\n")
        for body in [self.entry, *self.guides.values()]:
            self.assertNotRegex(body, r"(?<![A-Za-z0-9_-])[MT]\d\d(?![A-Za-z0-9_-])|production\.py")
            self.assertNotIn("FANTASY", body.replace("N2D-ENTRY-P11-FANTASY", ""))
            self.assertNotIn("combat-construction-and-load.md", body)

    def test_isolated_missing_repaired_and_wrong_owner(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            copy = root / NAME
            shutil.copytree(PACKAGE, copy)
            for path in self.paths + ["SKILL.md"]:
                with self.subTest(path=path):
                    target = copy / path
                    target.unlink()
                    with self.assertRaises(RuntimeError):
                        read(path, root)
                    shutil.copyfile(PACKAGE / path, target)
                    self.assertEqual(read(path, root), read(path))
            (copy / "SKILL.md").write_text(self.entry.replace(NAME, "other-design"), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "SKILL_ID_MISMATCH"):
                read(self.paths[0], root)

    def test_method_coverage_and_candidate_inventory(self):
        for name, terms in {
            "core": ("戏剧任务", "触发", "因果", "可见证据", "空间", "镜头", "未知",
                     "非战斗", "感知", "持续", "解除", "跨镜", "跨段"),
            "spell-and-energy": ("载体", "锚点", "脱体", "独立", "残留", "气场", "色彩"),
            "scale-and-domains": ("阵眼", "节点", "边界", "变焦", "领域", "召唤", "巨化", "投影"),
            "battlefield": ("通路", "瞬移", "残影", "分身", "持有", "数量", "撤离", "长镜头"),
            "arsenal": ("持有", "名称", "归属", "神通", "法阵"),
            "presets": ("重心", "节奏", "路径", "风格"),
        }.items():
            for term in terms:
                self.assertIn(term, self.guides[name], (name, term))
        self.assertNotRegex(self.guides["core"], "三层复合元素|视觉签名|剑气气质|五级参照|七态动作相位")
        for name, sizes in {
            "spell-and-energy": [4, 13, 13, 9, 8, 4], "scale-and-domains": [4],
            "sword-swarms-and-formations": [5], "ultimate-arrays": [5, 5],
            "ink-vfx": [8], "presets": [9, 20, 5], "arsenal": [14, 5],
            "templates-and-review": [7, 12, 6],
        }.items():
            with self.subTest(name=name):
                groups = tables(self.guides[name])
                self.assertCountEqual([len(rows) for rows in groups], sizes)
                for rows in groups:
                    self.assertEqual(len({row.split("|")[1].strip() for row in rows}), len(rows))
                    self.assertTrue(all(cell.strip() for row in rows for cell in row.split("|")[1:-1]))

    def test_local_delivery_is_reachable_and_production_owner_is_unchanged(self):
        review = self.guides["templates-and-review"]
        sections = review.split("\n## ")[1:]

        delivery = self.entry.partition("## 按问题选读")[0]
        links = re.findall("「([^」]+)」", delivery)
        self.assertEqual(len(links), 5)
        for heading in links:
            self.assertEqual(sum(s.splitlines()[0] == heading for s in sections), 1, heading)
        for line in self.entry.splitlines():
            for name in re.findall(r"`references/([a-z-]+)\.md`", line):
                for heading in re.findall("「([^」]+)」", line):
                    self.assertEqual(self.guides[name].splitlines().count("## " + heading), 1)
        record, = [s for s in sections if "媒介" in s and "轨迹" in s and "残留" in s]
        heading = record.splitlines()[0]
        self.assertIn(heading, links)
        self.assertIn(f"「{heading}」", review)
        for term in ("触发", "尺度", "遮挡", "结构", "反馈", "声音", "解除", "后态"):
            self.assertIn(term, record)
        for term in ("证据", "未验证", "授权", "复验", "不写回"):
            self.assertIn(term, review)
        registry = index(ROOT, "resource-registry.json", "resources")
        self.assertFalse(any(k.startswith("n2d-p11-fantasy-") or v.get("path", "").startswith(NAME + "/")
                             for k, v in registry.items()))
        owners = [v["path"] for v in registry.values() if v.get("anchor") == "N2D-P11-TPL-VFX"]
        self.assertEqual(owners, ["visual-effects-design/SKILL.md"])
