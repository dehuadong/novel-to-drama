"""Exercise professional resource selection and explicit story evidence in isolation."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PACKAGE = Path(__file__).resolve().parents[1] / ".agents/skills/screenplay-engine"


def fact(kind, location, text, *uses, **fields):
    return dict(kind=kind, revision="1", loc=location, text=text,
                uses={key: "1" for key in uses}, **fields)


def story():
    return {
        "卷": fact("source", "原文第4段", "船工阿满曾用名小宁。姐将账本塞给她。另有同名巡官。"),
        "妹": fact("character", "小传1", "船工阿满，旧名小宁，替姐姐保管账本。", "卷"),
        "官": fact("character", "小传2", "巡官阿满，从未登船。", "卷"),
        "交": fact("event", "第4段", "妹接到姐姐的账本，看见暗记。", "妹",
                  actors=["妹"], informs=["妹"], time=1),
        "认": fact("event", "第9段", "妹认出伪造的暗记，拒绝签字。", "交", "妹",
                  actors=["妹"], knows={"妹": ["交"]}, after=["交"], time=2),
    }


class Installed(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "异地安装"
        shutil.copytree(PACKAGE, self.skill)
        self.refs = self.skill / "references"

    def call(self, task, code=0, command="check", **request):
        proc = subprocess.run([sys.executable, "-I", str(self.skill / "scripts/screenplay.py"),
                               command, "-"], cwd=self.root, capture_output=True, encoding="utf-8",
                              input=json.dumps(dict(request, task=task)))
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout[:700])
        result = json.loads(proc.stdout)
        if code:
            self.assertTrue(result["diagnostics"])
        return result


class Story(Installed):
    def test_six_origins_return_only_selected_material(self):
        for name, content in (("原创", "迟到就会失忆的钟表匠"), ("小说", "阿满把船推开。"),
                              ("大纲", "拒签后遭封船"), ("续集", "上回借了账本未还"),
                              ("对标", "仅参考倒叙的结构"), ("热点", "停航原因尚未证实")):
            with self.subTest(name=name):
                data = self.call("character", command="assemble", sources=[
                    dict(text="前言\n" + content + "\n附录", name=name, revision="1", lines=[2, 2])])
                self.assertEqual([x["text"] for x in data["units"]], [content])
                self.assertEqual(data["units"][0]["origins"][0]["first"], 2)
                self.assertEqual(data["methods"], {"character": (self.refs / "character-development.md")
                                                  .read_text(encoding="utf-8")})

    def test_independent_story_and_missing_method(self):
        (self.refs / "character-development.md").unlink()
        self.call("character", 2, "assemble", idea="人物对读")
        data = self.call("story", command="assemble", idea="重排")
        self.assertEqual(data["methods"], {"story": (self.refs / "story-bible.md").read_text(encoding="utf-8")})

    def test_alias_and_namesake_do_not_transfer_knowledge(self):
        facts = story()
        good = self.call("story", facts=facts)
        self.assertEqual(good["professional"], "NOT_EVALUATED")
        facts["认"].update(actors=["官"], knows={"官": ["交"]})
        facts["认"]["uses"]["官"] = "1"
        bad = self.call("story", 1, facts=facts)
        self.assertIn("认.knows.官", [x["field"] for x in bad["diagnostics"]])
        self.assertEqual(good, self.call("story", facts=story(), log="重启后不采信"))

    def test_identity_type_missing_and_wrong_revision(self):
        facts = story()
        facts["妹"].update(actors=["卷"])
        self.call("character", 1, facts=facts)
        facts["妹"]["actors"] = ["旧名"]
        self.call("character", 2, facts=facts)
        facts["妹"].update(actors=[], revision="2")
        self.call("story", 1, facts=facts)
        facts["妹"]["revision"] = "1"
        self.call("story", facts=facts)

    def test_unknown_is_not_false_and_time_is_not_screen_order(self):
        facts = story()
        del facts["交"]["informs"]
        self.call("story", 2, facts=facts)
        facts["交"].update(informs=["妹"], time=3)
        self.call("story", 1, facts=facts)
        facts["交"]["time"] = 1
        self.call("story", facts=facts)

    def test_read_only_real_excerpt(self):
        source = self.root / "原件.md"
        source.write_text("第一行\n交本", encoding="utf-8")
        facts = story()
        del facts["卷"]["text"]
        facts["卷"].update(file=source.name, lines=[2, 2])
        self.call("story", facts=facts)
        self.assertEqual(source.read_text(encoding="utf-8"), "第一行\n交本")
        source.unlink()
        self.call("story", 2, facts=facts, log="通过")
