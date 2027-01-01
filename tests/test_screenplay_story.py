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
    def test_same_cards_and_stage_specific_methods(self):
        people = self.call("character", command="assemble", idea="骑手送票")
        story_req = dict(command="assemble", idea="旧票为何能通关")
        result = self.call("story", **story_req)
        self.assertIn(result["anchors"], people["methods"]["character"])
        for detail in ("技术", "反漂移", "职业标识物"):
            self.assertIn(detail, result["anchors"])
        self.assertIn("战力天花板", people["gates"])
        self.assertNotIn("单集三幕", people["gates"])
        self.assertIn("单集三幕", result["gates"])
        path = self.refs / "character-development.md"
        raw = path.read_text(encoding="utf-8")
        path.write_text(raw.replace("### ★ WORLD_ANCHOR_CARD", ""), encoding="utf-8")
        self.assertIn("WORLD_ANCHOR_CARD", str(self.call("story", 2, **story_req)))
        path.write_text(raw, encoding="utf-8")
        self.assertEqual(self.call("story", **story_req), result)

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
        self.call("story", 2, "assemble", idea="重排")
        shutil.copyfile(PACKAGE / "references/character-development.md", self.refs / "character-development.md")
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


def bible():
    facts = story()
    del facts["官"]
    facts["卷"]["text"] += "暗记不合，船工须拒签，代价是停航。"
    facts["规"] = fact("rule", "世界锚·行会", "船工拒签即停航。", "卷")
    facts["交"].update(show=2, outgoing={"账": "妹持有"})
    facts["认"]["uses"]["规"] = "1"
    facts["认"].update(show=1, rules=["规"], carry={"账": "交"}, incoming={"账": "妹持有"})
    facts["疑"] = fact("promise", "钩子候选", "拒签疑问由交本兑现。", "认", "交", seed="认", payoff="交")
    facts["量"] = fact("capacity", "改编与容量·试排", "交本不可删，拒签后停航。", "认", "交",
                      episode_range_min=1, recommended_episode_count=2,
                      episode_range_max=2, exact_count_locked=False)
    return facts


class StoryHandoff(Installed):
    def test_only_adopted_fragments_and_two_action_sets(self):
        src = self.root / "人物设定.md"
        src.write_text("展示提案\n船工守约\n无关人物", encoding="utf-8")
        facts = bible()
        del facts["妹"]["text"]
        facts["妹"].update(file=src.name, lines=[2, 2])
        data = self.call("story", command="assemble", facts=facts, pipeline=True)
        self.assertEqual(data["context"]["妹"]["text"], "船工守约")
        for key, name in [("story", "story-bible.md"), ("source", "source-development.md")]:
            self.assertEqual(data["methods"][key], (self.refs / name).read_text(encoding="utf-8"))
        self.assertNotIn("REORDER_AUTHORIZED", str(data["context"]))
        self.assertEqual(data["professional"], "NOT_EVALUATED")
        self.call("story", 2, facts=facts, partial=True)
        self.assertEqual(src.read_text(encoding="utf-8"), "展示提案\n船工守约\n无关人物")

    def test_rule_handoff_and_actual_time(self):
        for key, change, field in [
                ("规", dict(revision="2"), "认.uses.规"),
                ("认", dict(rules=["妹"]), "认.rules"),
                ("交", dict(time=3), "认.time"),
                ("认", dict(incoming={"账": "官持有"}), "认.incoming.账"),
                ("交", dict(show=0), "疑.show")]:
            with self.subTest(field=field):
                facts = bible()
                facts[key].update(change)
                result = self.call("story", 1, facts=facts)
                self.assertIn(field, [d["field"] for d in result["diagnostics"]])
                facts[key] = bible()[key]
                self.assertFalse(self.call("story", facts=facts)["diagnostics"])

    def test_removed_evidence_and_rebuilt_dependencies(self):
        facts = bible()
        del facts["交"]
        result = self.call("story", 2, "impact", facts=facts, before=bible())
        self.assertCountEqual(result["affected"], ["认", "量", "疑"])
        self.assertIn("规", result["outside"])
        facts["交"] = bible()["交"]
        self.assertFalse(self.call("story", command="impact", facts=facts, before=bible())["changed"])
        facts["规"]["text"] = "拒签仍可出航。"
        result = self.call("story", command="impact", facts=facts, before=bible())
        self.assertCountEqual(result["affected"], ["认", "量", "疑"])

    def test_event_load_interval_is_not_a_selection(self):
        for change, code in [(dict(episode_range_min=3), 1), (dict(recommended_episode_count=True), 1),
                             (dict(episode_range_max=None), 2), (dict(exact_count_locked=True), 1),
                             (dict(uses={"卷": "1"}), 2)]:
            facts = bible()
            facts["量"].update(change)
            result = self.call("story", code, facts=facts)
            self.assertTrue(result["diagnostics"][0]["field"].startswith("量."))
            facts["量"] = bible()["量"]
            facts["量"]["recommended_episode_count"] = 1
            self.assertEqual(self.call("story", command="impact", facts=facts, before=bible())["changed"], ["量"])

    def test_equal_length_new_choice_revises_capacity_basis(self):
        before = bible()
        now = bible()
        for group, evidence in [(before, "她再看暗记。"), (now, "她抵船救姐。")]:
            group["卷"]["text"] += evidence
        self.assertEqual(len(before["卷"]["text"]), len(now["卷"]["text"]))
        now["押"] = fact("event", "续段", "抵船换姐姐脱身，失去生计。", "认", "妹",
                        actors=["妹"], after=["认"], time=3, show=3)
        stale = self.call("story", command="impact", before=before, facts=now)
        self.assertIn("量", stale["affected"])
        self.assertIn("押", stale["unlinked"])
        now["量"]["uses"]["押"] = "1"
        now["量"].update(text="抵船需独立保留选择与失船后果。", episode_range_min=2,
                        recommended_episode_count=3, episode_range_max=3)
        data = self.call("plan", command="assemble", facts=now)
        self.assertIn("押", data["context"]["量"]["uses"])
        self.assertEqual(data["context"]["量"]["recommended_episode_count"], 3)
        self.assertFalse(data["context"]["量"]["exact_count_locked"])

    def test_plan_keeps_story_order_and_capacity_evidence(self):
        rows = bible()
        rows["认"]["text"] += "用户只批准先见拒签。"
        result = self.call("plan", command="assemble", facts=rows, reply="智能推荐")
        self.assertEqual(result["planning"]["exact_episode_count"], rows["量"]["recommended_episode_count"])
        self.assertEqual(result["context"]["认"]["text"], rows["认"]["text"])
        self.assertEqual((result["context"]["认"]["time"], result["context"]["认"]["show"]), (2, 1))
        rows["认"]["time"] = 0
        self.assertNotIn("planning", self.call("plan", 1, "assemble", facts=rows, reply="智能推荐"))
        rows["认"]["time"] = 2
        self.assertEqual(self.call("plan", command="assemble", facts=rows, reply="智能推荐"), result)
