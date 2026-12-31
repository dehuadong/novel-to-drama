import shutil
if __package__:
    from .test_screenplay_publication import Project, PACKAGE, B
else:
    from test_screenplay_publication import Project, PACKAGE, B


class Independent(Project):
    def test_eight_entry_points_without_siblings(self):
        package = self.project / "独立安装" / "screenplay-engine"
        shutil.copytree(PACKAGE, package)
        self.cli = package / "scripts/screenplay.py"
        entry = (package / "SKILL.md").read_text(encoding="utf-8")
        for task in ("source", "external", "character", "story", "plan", "write", "review", "publish"):
            self.assertIn("N2D-ENTRY-SCREENPLAY-" + task.upper(), entry)
            result = self.call("assemble", task=task, idea="守门人从不收钱", episode="standalone")
            self.assertIn(task, result["methods"])
        self.assertEqual(set(self.call("assemble", task="revision", idea="修复交钥匙")["methods"]),
                         {"revision", "write", "dialogue", "shootability"})
        for task, file in (("review", "roundtable"), ("revision", "revision"), ("publish", "delivery")):
            path = package / "references" / (file + ".md")
            clean = self.call("assemble", task=task, idea="独立委托")
            self.assertEqual(clean["methods"][task], path.read_text(encoding="utf-8"))
            path.unlink()
            self.call("assemble", 2, task=task, idea="独立委托")
            self.call("assemble", task="source", idea="可继续")
            shutil.copyfile(PACKAGE / "references" / path.name, path)
            self.assertEqual(self.call("assemble", task=task, idea="独立委托"), clean)
        self.publish({B: self.source("第二集\n守门人放行。")})
        picked = self.call("resolve", select=[B])["units"][0]
        (self.root / "定稿/当前.json").unlink()
        self.call("recover", apply=True)
        after = self.call("resolve", select=[B])["units"][0]
        self.assertEqual(after, picked)
        data = self.call("assemble", task="write", episode=3, idea="回收承诺",
                         previous=dict(sources=[dict(text=after["text"])], sha256=after["sha256"]))
        self.assertEqual(data["previous"]["text"], picked["text"])
