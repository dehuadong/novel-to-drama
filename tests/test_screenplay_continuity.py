"""Previous episode, explicit causal order and deterministic table reads."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / ".agents/skills/screenplay-engine/scripts/screenplay.py"
PRIOR = "第一集\nSC01 夜\n川：我来还。\n川按了手印，债主锁住车轮。"
CURRENT = "第二集\nSC01 晨\n债主把锁匙按在欠条上。\n债主：我来还。\n债主把欠条翻向川。\n川解下表。\nSC02 午\n车轮转了。"


class Continuity(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.file = self.root / "合集.md"
        self.file.write_text(PRIOR + "\n第二集\n废稿", encoding="utf-8")
        self.req = dict(task="write", episode=2, mode="原创", idea="追债人引用欠条催偿",
                        previous=dict(sources=[dict(file="合集.md")],
                                      sha256=hashlib.sha256(PRIOR.encode()).hexdigest()),
                        candidate=dict(text=CURRENT))

    def call(self, command="check", code=0):
        p = subprocess.run([sys.executable, "-I", str(CLI), command, "-"], cwd=self.root,
                           input=json.dumps(self.req), capture_output=True, encoding="utf-8")
        self.assertEqual(p.returncode, code, p.stderr or p.stdout[:800])
        return json.loads(p.stdout)

    def test_full_previous_and_rebuild(self):
        clean = self.call("assemble")
        self.assertEqual(clean["previous"]["text"], PRIOR)
        self.assertEqual(clean["previous"]["origins"][0]["last"], 4)
        old = self.file.read_bytes()
        self.file.write_text(PRIOR.replace("车轮", "货箱"), encoding="utf-8")
        self.assertNotIn("previous", self.call("assemble", 2))
        self.file.write_bytes(old)
        self.req["previous"]["sources"][0]["lines"] = [1, 3]
        self.call(code=2)
        previous = self.req.pop("previous")
        self.req["done"] = True
        self.call(code=2)
        previous["sources"][0].pop("lines")
        self.req["previous"] = previous
        self.assertEqual(self.call("assemble"), clean)
        self.assertEqual(self.file.read_bytes(), old)

    def test_wrong_episode_even_when_label_and_digest_are_supplied(self):
        self.req["previous"] = dict(sources=[dict(unit="1", text=CURRENT)],
                                    sha256=hashlib.sha256(CURRENT.encode()).hexdigest())
        self.assertNotIn("previous", self.call("assemble", 2))

    def test_reprise_and_repetition_show_both_lines(self):
        # Quoted promise becomes a demand and costs a watch. Replaying last night adds nothing.
        for body in (CURRENT, "第二集\nSC01 夜\n川：我来还。\n川按了手印，债主锁住车轮。"):
            self.req["candidate"]["text"] = body
            out = self.call()
            self.assertEqual(out["mechanical"], "WARN")
            match = out["reprises"][0]
            self.assertEqual(match["previous"][0]["line"], 3)
            self.assertEqual(match["current"]["line"], 4 if body == CURRENT else 3)
            self.assertEqual(out["professional"], "NOT_EVALUATED")
        self.req["candidate"]["text"] = CURRENT.replace("我来还。", "还不还？")
        self.assertEqual(self.call()["reprises"], [])

    def test_upstream_plan_read_and_sequence(self):
        def fact(kind, text, uses, **extra):
            return dict(kind=kind, revision="v1", loc=text[:2], text=text,
                        uses={k: "v1" for k in uses}, **extra)
        facts = self.req["facts"] = {
            "设": fact("source", "债务到期", ""),
            "川": fact("character", "川要赎车", "设"),
            "欠": fact("event", "签欠条", "设川", time=1, informs=["川"]),
            "还": fact("event", "拿表还钱", "欠川", time=2, after=["欠"], knows={"川": ["欠"]}),
            "甲": fact("scene", "前集签字", "欠", show=1, primary=["欠"]),
            "乙": fact("scene", "本集交表", "还", show=2, primary=["还"]),
            "约": fact("promise", "本集赎车", "甲乙", seed="甲", payoff="乙")}
        facts["设"].update(text="未授权前段\n债务到期\n无关后文", lines=[2, 2])
        clean = self.call("assemble")
        self.assertEqual(clean["context"]["设"]["text"], "债务到期")
        self.assertEqual(clean["context"]["约"]["text"], "本集赎车")
        for row, key, bad in (("还", "time", 1), ("欠", "informs", []),
                              ("乙", "show", 1), ("川", "revision", "v2")):
            old = facts[row][key]
            facts[row][key] = bad
            self.call(code=1)
            facts[row][key] = old
            self.assertEqual(self.call("assemble"), clean)
        del facts["甲"]
        full = self.call(code=1)
        self.assertIn("欠.primary", [d["field"] for d in full["diagnostics"]])
        self.req["partial"] = True
        self.call(code=2)

    def test_reading_overlaps_pauses_and_targets(self):
        self.req["episode"] = "standalone"
        self.req.pop("previous")
        self.req["reading"] = [dict(line=n, start_ms=a, end_ms=b) for n, a, b in
                               [(3, 0, 500), (4, 0, 2000), (5, 500, 2500), (6, 2500, 4000), (8, 0, 1000)]]
        self.assertNotIn("total_ms", self.call())
        for target in ("自然", 5, [4, 5], [5, 6], 4, 6):
            self.req["duration"] = target
            out = self.call()
            self.assertEqual(out["scene_ms"], {"2": 4000, "7": 1000})
            self.assertEqual(out["total_ms"], 5000)
            self.assertEqual(out["mechanical"], "WARN" if target in (4, 6) else "PASS")
        self.req["reading"][3]["start_ms"] = 2600
        self.call(code=2)
        self.req["reading"][3]["start_ms"] = 2500
        self.assertEqual(self.call(), out)
        self.req["reading"].pop()
        self.call(code=2)
        self.req.pop("reading")
        self.call(code=2)

    def test_independent_tail_even_without_timeline_gap(self):
        self.req.update(episode="standalone", duration=6, candidate=dict(
            text="SC01 夜\n川：表归你，车归我。\n川把表推过去。\n债主盯着表，手从车锁上移开。"))
        spans = self.req["reading"] = [dict(line=n, start_ms=a, end_ms=b) for n, a, b in
                                       [(2, 0, 4000), (3, 0, 3000), (4, 4000, 6000)]]
        clean = self.call()
        self.assertEqual(clean["total_ms"], 6000)
        tail = spans.pop()
        self.assertIn("正文行 [4]", str(self.call(code=2)["diagnostics"]))
        spans.append(tail)
        self.assertEqual(self.call(), clean)
        spans[1].update(start_ms=4000, end_ms=7000)
        tail.update(start_ms=7000, end_ms=9000)
        self.assertEqual(self.call()["total_ms"], 9000)
        self.req.pop("duration")
        self.assertNotIn("total_ms", self.call())

    def test_specialist_uses_same_knowledge_and_version(self):
        self.req["facts"] = {
            "a": dict(kind="source", revision="1", loc="首段", text="契在柜里", uses={}),
            "b": dict(kind="character", revision="1", loc="掌柜", text="不直说", uses={"a": "1"}),
            "c": dict(kind="event", time=1, revision="1", loc="柜边", text="见契",
                      uses={"b": "1"}, informs=["b"]),
            "d": dict(kind="event", time=2, revision="1", loc="街口", text="收契",
                      uses={"b": "1", "c": "1"}, knows={"b": ["c"]})}
        for task in ("dialogue", "shootability"):
            self.req["task"] = task
            clean = self.call("assemble")
            self.assertEqual(clean["context"]["b"]["text"], "不直说")
            self.assertEqual(list(clean["methods"]), [task])
            for row, key, value in (("c", "informs", []), ("b", "revision", "2")):
                old = self.req["facts"][row][key]
                self.req["facts"][row][key] = value
                bad = self.call("assemble", 1)
                self.assertTrue(bad["diagnostics"])
                self.req["facts"][row][key] = old
                self.assertEqual(self.call("assemble"), clean)

    def test_middle_batch_reads_selected_scripts_and_following_card(self):
        def ref(n, text):
            file = self.root / f"随手稿{n}.md"
            file.write_text(text, encoding="utf-8")
            return dict(sources=[dict(file=file.name, unit=str(n))],
                        sha256=hashlib.sha256(text.encode()).hexdigest())
        second = ref(2, CURRENT)
        third = ref(3, "第三集｜收据\n车轮碾过水洼，债主攥着表。")
        card = ref(4, "第四集\n川来赎表，才发现表停了。")
        batch = self.req["batch"] = dict(total=4, drafts=[second, third], next_card=card)
        self.req["previous"]["summary"] = "并未锁车"
        clean = self.call("assemble")
        self.assertEqual([u["unit"] for u in clean["readthrough"]], ["1", "2", "3"])
        self.assertEqual(clean["readthrough"][0]["text"], PRIOR)
        self.assertIn("水洼", clean["readthrough"][-1]["text"])
        self.assertIn("赎表", clean["next_card"]["text"])
        for item in (second, third, card):
            path = self.root / item["sources"][0]["file"]
            raw = path.read_bytes()
            for bad in (None, b"other version"):
                path.unlink() if bad is None else path.write_bytes(bad)
                self.assertNotIn("readthrough", self.call("assemble", 2))
                path.write_bytes(raw)
                self.assertEqual(self.call("assemble"), clean)
        del batch["next_card"]
        self.assertNotIn("readthrough", self.call("assemble", 2))
        batch["total"] = 3
        self.assertNotIn("next_card", self.call("assemble"))
        self.req.update(episode=1)
        batch["drafts"].insert(0, self.req.pop("previous"))
        self.assertEqual(len(self.call("assemble")["readthrough"]), 3)

    def test_state_belongs_to_same_script_and_carry_precedes_time_jump(self):
        sha = lambda raw: hashlib.sha256(raw.encode()).hexdigest()
        draft = dict(sources=[dict(text=CURRENT)], sha256=sha(CURRENT))
        facts = dict(持表="川", 绝对时间="初三夜", 余期="两天")
        states = {}
        self.req["batch"] = dict(total=2, drafts=[draft], continuity=states)

        def save(entry, digest=sha(CURRENT)):
            for key, src, before, after in [("1", sha(PRIOR), dict(持表="川"), facts),
                                            ("2", digest, entry, dict(持表="债主", 绝对时间="初四午"))]:
                raw = json.dumps(dict(script_sha256=src, entry=before, exit=after))
                states[key] = dict(text=raw, sha256=sha(raw))
        save(facts)
        clean = self.call("assemble")
        for name, wrong in dict(持表="债主", 绝对时间="初四午", 余期="一天").items():
            save(dict(facts, **{name: wrong}))
            self.assertEqual(self.call("assemble", 1)["diagnostics"][0]["field"],
                             "batch.continuity.2.entry." + name)
            save(facts)
            self.assertEqual(self.call("assemble"), clean)
        save(dict(持表="川"))
        self.call("assemble", 2)
        save(facts, sha(PRIOR))
        self.call("assemble", 2)
        save(facts)
        self.assertEqual(self.call("assemble"), clean)

    def test_episode_title_and_scene_titles_have_distinct_scopes(self):
        raw = "# 第1集｜还债\n## EP0001-SC01｜夜\n川按手印。\n## EP0001-SC02｜晨\n债主锁车。"
        self.file.write_text(raw + "\n第2集｜还表\n欠条烧了。", encoding="utf-8")
        self.req["previous"]["sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        self.assertEqual(self.call("assemble")["previous"]["text"], raw)
        self.req["candidate"]["text"] = raw
        self.assertIn("candidate.episode", str(self.call(code=1)["diagnostics"]))
        self.req["candidate"]["text"] = raw.replace("第1集", "第2集").replace("EP0001", "EP0002")
        self.assertEqual(len(self.call()["candidate_lines"]), 0)


if __package__:
    from .test_screenplay_publication import Project, A, B, C
else:
    from test_screenplay_publication import Project, A, B, C


class SelectedContinuity(Project):
    def test_no_silent_loss_of_handover_or_invented_transfer(self):
        first = self.source("甲拾钥匙。", provides={"钥匙": "甲"})
        second = self.source("甲交乙。", requires={A: {"钥匙": "甲"}}, provides={"钥匙": "乙"})
        third = self.source("乙开门。", requires={B: {"钥匙": "乙"}})
        self.publish({A: first, B: second, C: third})
        changed = {B: self.source("甲收回。", "v002", requires=second["requires"], provides={"钥匙": "甲"}),
                   C: self.source("乙转动钥匙。", "v002")}
        self.call("impact", 1, items=changed)
        self.call("publish", 2, items=changed, expected=self.rev, decision=self.proof("缺交接", changed), apply=True)
        self.assertEqual(self.current(B, C), ["甲交乙。", "乙开门。"])
        changed[C] = self.source("甲开门。", "v002", requires={B: {"钥匙": "甲"}})
        self.publish(changed, "一起修")
        opened = self.call("resolve", rolling=True, select=[C])["units"][0]
        self.assertEqual(opened["rolling"]["requires"], {B: {"钥匙": "甲"}})
        self.assertEqual(opened["text"], "甲开门。")
        released = self.put("来源/撤销承诺.md", "门已拆掉，不再有开锁动作。")
        replacement = self.source("甲乙穿过门洞。", "v003", release=released)
        replacement["basis"].append(released)
        self.publish({C: replacement}, "许可改走门洞")
        self.assertEqual(self.current(C), ["甲乙穿过门洞。"])
