"""Exercise professional resource selection and explicit story evidence in isolation."""
import hashlib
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


class CharacterEvidence(Installed):
    """Synthetic material only. A mechanical match does not decide dramatic intent."""

    def setUp(self):
        super().setUp()
        self.lines = ["修表的阿青拆下发条。", "值夜的阿青拒绝开柜。",
                      "修表人旧名阿岚。阿岚把发条交给小童。", "小童目送她离开。"]
        self.book = self.root / "两卷.md"
        self.book.write_text("\n".join(self.lines), encoding="utf-8")
        self.facts = {
            "修": fact("character", "小传一", "阿青，旧名阿岚。先拆开故障表，后向小童托付。", "初", "旧"),
            "值": fact("character", "小传二", "同名值夜人，先核领条。", "夜"),
            "童": fact("character", "证人", "无声见证，未见开柜。", "证"),
        }
        for n, (key, person, alias) in enumerate(
                [("初", "修", "阿青"), ("夜", "值", "阿青"), ("旧", "修", "阿岚"), ("证", "童", None)], 1):
            row = dict(kind="source", revision="1", file=self.book.name, lines=[n, n],
                       loc=f"卷{1 if n < 3 else 2}第{n}行", character_id=person, quote=self.lines[n-1])
            if alias:
                row["alias"] = alias
            self.facts[key] = row

    def test_aliases_identical_names_and_silent_witness_use_real_ranges(self):
        req = dict(facts=self.facts)
        clean = self.call("character", command="assemble", **req)
        self.assertEqual(clean["identities"], self.call("character", **req)["identities"])
        ids = clean["identities"]
        self.assertEqual(set(ids["修"]), {"初", "旧"})
        self.assertEqual([ids[x][k]["alias"] for x, k in (("修", "初"), ("值", "夜"))], ["阿青"] * 2)
        self.assertEqual(ids["修"]["旧"]["quote"], self.lines[2])
        self.assertIsNone(ids["童"]["证"]["alias"])
        self.assertEqual(clean["context"]["夜"]["text"], self.lines[1])
        self.assertEqual(clean["professional"], "NOT_EVALUATED")
        self.assertNotIn("pipeline", clean)
        (self.root / "无关稿.md").write_text("阿青开柜。", encoding="utf-8")
        self.assertEqual(clean, self.call("character", command="assemble", **req))
        self.assertEqual(self.book.read_text(encoding="utf-8").splitlines(), self.lines)

    def test_one_broken_link_at_a_time_repair_and_recheck(self):
        clean = self.call("character", facts=self.facts)
        cases = [
            ("旧", "character_id", None, 2, "旧.character_id"),
            ("旧", "character_id", "值", 2, "值.uses"),
            ("旧", "character_id", "夜", 1, "旧.character_id"),
            ("旧", "alias", "阿兰", 1, "旧.alias"),
            ("旧", "quote", "阿岚偷走发条。", 1, "旧.quote"),
            ("旧", "quote", None, 2, "旧.quote"),
            ("旧", "revision", "2", 1, "修.uses.旧"),
            ("旧", "lines", [2, 2], 1, "旧.quote"),
            ("修", "uses", {"初": "1"}, 2, "修.uses"),
        ]
        for key, field, value, code, target in cases:
            with self.subTest(field=field, value=value):
                changed = {**self.facts, key: {**self.facts[key], field: value}}
                for command in ("check", "assemble"):
                    bad = self.call("character", code, command, facts=changed)
                    self.assertIn(target, [d["field"] for d in bad["diagnostics"]])
                    self.assertNotIn("旧", bad["identities"].get("修", {}))
                    self.assertEqual(bad["identities"]["童"], clean["identities"]["童"])
                    self.assertEqual(self.call("character", command=command, facts=self.facts)["identities"],
                                     clean["identities"])
        for key in ("证", "童"):
            reduced = {k: v for k, v in self.facts.items() if k != key}
            self.call("character", 2, facts=reduced)
            self.assertEqual(clean, self.call("character", facts=self.facts))
        self.assertEqual(self.call("character", 2, partial=True, facts=self.facts)["mechanical"], "UNKNOWN")

    def test_repeated_line_and_changed_identity_affect_references_only(self):
        self.book.write_text("\n".join(self.lines + [self.lines[-1]]), encoding="utf-8")
        clean = self.call("character", facts=self.facts)
        self.facts["证"]["lines"] = [4, 5]
        result = self.call("character", 2, facts=self.facts)
        self.assertIn("证.quote", [d["field"] for d in result["diagnostics"]])
        self.facts["证"]["lines"] = [4, 4]
        self.assertEqual(self.call("character", facts=self.facts), clean)
        self.facts["质问"] = fact("event", "第三卷", "小童指认交接人。", "童", actors=["童"])
        changed = {**self.facts, "证": dict(self.facts["证"], character_id=None)}
        report = self.call("character", 2, "impact", before=self.facts, facts=changed)
        self.assertEqual(report["changed"], ["证"])
        self.assertEqual(set(report["affected"]), {"童", "质问"})
        self.assertEqual(self.call("character", command="impact", before=self.facts,
                                   facts=self.facts)["affected"], [])

    def test_full_development_reads_scan_and_local_work_remains_independent(self):
        req = dict(idea="按前提开发人物", facts=self.facts, pipeline=True)
        result = self.call("character", command="assemble", **req)
        scan = self.refs / "source-development.md"
        method = self.refs / "character-development.md"
        self.assertEqual(result["methods"], {"character": method.read_text(encoding="utf-8"),
                                             "source": scan.read_text(encoding="utf-8")})
        scan.unlink()
        self.assertIn(scan.name, str(self.call("character", 2, "assemble", **req)["diagnostics"]))
        local = self.call("character", command="assemble", facts=self.facts)
        self.assertEqual(set(local["methods"]), {"character"})
        self.assertEqual(local["identities"], result["identities"])
        shutil.copyfile(PACKAGE / "references" / scan.name, scan)
        self.assertEqual(self.call("character", command="assemble", **req), result)

    def test_character_handoff_to_story_and_writer_without_other_packages(self):
        folder = self.root / "草稿/全剧/角色/v001"
        folder.mkdir(parents=True)
        sections = {
            "人物小传": "想保住铺子却拒绝求援，误拆唯一发条，赔掉工钱。再次停表先请徒弟复核。",
            "视觉身份": "修表人俯身护表，值夜人挺背拢钥匙。雨披只改外层。",
            "风格选择": "横幅实拍，动漫化程度0。两人隔柜对立，拒绝强逆光遮住手。",
            "用户展示": "她肯赔钱却不肯认错。下一回她会把表交给谁？",
            "交接": "修与值同名。旧称阿岚只有徒弟知道。误拆前禁止她独力认出仿件。",
        }
        text = "\n".join(sections.values())
        index = json.dumps(self.facts, ensure_ascii=False)
        refs = []
        for name, content in (("人物设定.md", text), ("人物索引.json", index)):
            path = folder / name
            path.write_text(content, encoding="utf-8")
            refs.append(dict(unit=name, file=str(path), revision="v001",
                             sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        for task in ("story", "write"):
            req = dict(sources=refs, episode=1, expected=[r["unit"] for r in refs])
            clean = self.call(task, command="assemble", **req)
            settings, facts = clean["units"]
            self.assertEqual(settings["text"].splitlines(), list(sections.values()))
            checked = self.call("character", facts=json.loads(facts["text"]))
            self.assertEqual(checked["identities"]["修"]["旧"]["alias"], "阿岚")
            for fragment in [*sections.values(), index]:
                with self.subTest(task=task, fragment=fragment[:10]):
                    path = Path(refs[int(fragment == index)]["file"])
                    data = path.read_text(encoding="utf-8")
                    path.write_text(data.replace(fragment, ""), encoding="utf-8")
                    bad = self.call(task, 2, "assemble", **req)
                    self.assertNotIn(path.name, [u["unit"] for u in bad["units"]])
                    path.write_text(data, encoding="utf-8")
                    self.assertEqual(self.call(task, command="assemble", **req), clean)

    def test_facts_do_not_replace_required_originals(self):
        req = dict(facts=self.facts, expected=["上卷", "下卷"])
        for originals in ([], [dict(text="授权上卷", unit="上卷")]):
            bad = self.call("character", 2, "assemble", **req,
                            **(dict(sources=originals) if originals else {}))
            self.assertIn("下卷", [d["field"] for d in bad["diagnostics"]])
            self.assertEqual(bad["identities"]["童"]["证"]["quote"], self.lines[-1])
        restored = self.call("character", command="assemble", **req,
                             sources=[dict(text="授权" + k, unit=k) for k in req["expected"]])
        self.assertEqual([u["unit"] for u in restored["units"]], req["expected"])
