"""Exercise the installed package as a caller with no other skills available."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PACKAGE = Path(__file__).resolve().parents[1] / ".agents/skills/screenplay-engine"


class Source(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.package = self.root / "安装路径/独立编剧"
        shutil.copytree(PACKAGE, self.package)
        self.cli = self.package / "scripts/screenplay.py"
        self.source = self.root / "授权材料"
        self.source.mkdir()

    def run_cli(self, request, code=0, command="resolve"):
        file = self.source / "input.json"
        file.write_text(json.dumps(request, ensure_ascii=False), encoding="utf-8")
        result = subprocess.run([sys.executable, "-I", str(self.cli), command, str(file)],
                                cwd=self.root, capture_output=True, encoding="utf-8", timeout=10)
        self.assertEqual(result.returncode, code, result.stderr or result.stdout[:600])
        return json.loads(result.stdout)

    def save(self, name, text):
        (self.source / name).write_text(text, encoding="utf-8")

    def test_same_story_compilation_files_messages_and_fragments(self):
        a, b = "第一集 送别\n她藏起信。", "第2集\n站台\n老邓：不等了。"
        self.save("合集.md", a + "\n" + b)
        self.save("先收到.md", b)
        self.save("后收到.md", a)
        for sources in [
            [{"file": "合集.md"}],
            [{"file": "先收到.md"}, {"file": "后收到.md"}],
            [{"name": "消息二", "text": b}, {"name": "消息一", "text": a}],
            [{"file": "先收到.md", "lines": [3, 3], "part": 2, "parts": 2, "unit": "2"},
             {"file": "合集.md", "lines": [1, 2]},
             {"file": "先收到.md", "lines": [1, 2], "part": 1, "parts": 2, "unit": "2"}]
        ]:
            out = self.run_cli({"sources": sources, "expected": ["1", "2"]})
            self.assertEqual([(u["unit"], u["text"]) for u in out["units"]], [("1", a), ("2", b)])
            self.assertEqual(out["units"][1]["sha256"], hashlib.sha256(b.encode()).hexdigest())
        self.assertEqual([o["part"] for o in out["units"][1]["origins"]], [1, 2])
        self.assertEqual(set(p.name for p in self.source.iterdir()),
                         {"合集.md", "先收到.md", "后收到.md", "input.json"})

    def test_formal_name_alias_gap_and_conflicting_revision(self):
        names = ["EP001_SCRIPT.md", "EP01.md", "第1集.md", "EP03.md"]
        for name in names:
            self.save(name, "相遇" if name != names[-1] else "再会")
        req = {"sources": [{"file": n} for n in names], "expected": ["1", "2", "3"]}
        out = self.run_cli(req, 2)
        self.assertEqual([x["unit"] for x in out["units"]], ["1", "3"])
        self.assertEqual(len(out["units"][0]["origins"]), 3)
        self.assertIn("2", [i["field"] for i in out["diagnostics"]])
        self.save(names[1], "另一个结局")
        out = self.run_cli(req, 2)
        self.assertEqual([x["unit"] for x in out["units"]], ["3"])
        self.assertIn("1", [i["field"] for i in out["diagnostics"]])
        self.assertEqual(self.run_cli({"sources": [req["sources"][0]]})["units"][0]["text"], "相遇")

    def test_missing_parts_and_unreadable_media_do_not_destroy_other_units(self):
        (self.source / "采访.wav").write_bytes(b"\x00\xff")
        req = {"sources": [{"text": "", "unit": "空"}, {"file": "采访.wav"}, {"file": "缺页"},
                           {"text": "雨停了", "unit": "甲", "part": 1, "parts": 2},
                           {"text": "她说昨晚有雨", "unit": "受访者一"},
                           {"text": "他说昨晚无雨", "unit": "受访者二"}]}
        out = self.run_cli(req, 2)
        self.assertEqual([r["text"] for r in out["units"]], ["她说昨晚有雨", "他说昨晚无雨"])
        self.assertEqual(len(out["diagnostics"]), 4)
        for row in out["diagnostics"]:
            self.assertTrue({"field", "reason", "evidence", "actual", "limit", "required_method",
                             "gate_id", "responsible_owner", "requirement_source"} <= row.keys())

    def test_movie_and_attachment_no_invented_episode(self):
        self.save("剧本.txt", "目录\n第十集\n海边 外 夜\n浪打上礁石。\n附录：演员表")
        out = self.run_cli({"sources": [{"file": "剧本.txt", "lines": [3, 4], "unit": "海边"}]})
        unit, = out["units"]
        self.assertEqual(unit["text"], "海边 外 夜\n浪打上礁石。")
        self.assertEqual(unit["origins"][0]["first"], 3)
        self.assertEqual(unit["unit"], "海边")
        req = {"sources": [{"file": "剧本.txt", "sha256": unit["origins"][0]["sha256"]}]}
        self.save("剧本.txt", "已变更")
        self.assertFalse(self.run_cli(req, 2)["units"])

    def test_local_read_and_repeated_process(self):
        text = "\n".join(f"## EP{i:03}\n原句{i}。" for i in range(1, 61))
        req = {"sources": [{"text": text}], "select": ["3"]}
        out = self.run_cli(req)
        self.assertEqual(out, self.run_cli(req))
        self.assertEqual(out["scanned_bytes"], len(text.encode()))
        self.assertEqual(out["returned_chars"], len("## EP003\n原句3。"))
        self.assertNotIn("原句4。", json.dumps(out, ensure_ascii=False))

    def test_independent_assembly_only_requested_resources(self):
        for task, resources in [("source", ["source-development"]), ("external", ["external-script"]),
                                ("dialogue", ["external-script", "dialogue"])]:
            expected = [(self.package / f"references/{n}.md").read_text(encoding="utf-8") for n in resources]
            out = self.run_cli({"task": task, "sources": [{"text": "她走了。"}]}, command="assemble")
            self.assertEqual(list(out["methods"].values()), expected)
        (self.package / "references/dialogue.md").unlink()
        for idea in ("写一个新故事", "太空邮差只能送昨天的信", "当代访谈改编", "参考所给热点的冲突"):
            req = {"idea": idea, "task": "source"}
            out = self.run_cli(req, command="assemble")
            self.assertEqual(out["idea"], idea)
        req = {"sources": [{"text": "甲：等。"}], "task": "dialogue"}
        self.assertEqual(self.run_cli(req, 2, "assemble")["mechanical"], "UNKNOWN")

    def test_blank_input_bounds_and_conflicting_parts(self):
        for sources in ([], [{"text": "一句", "lines": [0, 1]}],
                        [{"text": "一句", "unit": "甲", "part": 3, "parts": 2}],
                        [{"text": "一句", "unit": "甲"}, {"text": "二句", "unit": "甲"}]):
            self.assertFalse(self.run_cli({"sources": sources}, 2)["units"])
