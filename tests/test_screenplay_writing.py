"""Professional reading pairs. Assertions verify delivery, never dramatic merit."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / ".agents/skills/screenplay-engine"
SOURCE = """v1 渡口。小满怕水，左腕固定，母亲在对岸医院等她送药，须由随船护工送达。末班船只余一个客位，船上有随船护工。
弟弟阿禾管渡口，夜里可经桥换班，姐弟私下以名字相称，公事按规矩。承诺本集让药离岸，船票作废。
先前阿禾答应替她照看病母，偷药人身份未定。上集收尾落闸夹住药袋。
小满曾在渡口险些落水，被母亲抱回。母亲当年说过这句话，本集小满须在栈桥原样说一次。
人不上，药得走。"""
PREVIOUS = """第一集
SC01 外 渡口 黄昏
阿禾：晚上我替你去医院守妈。
小满伸手递药。铁闸落下，夹住药袋。"""
SCRIPT = """第二集  末班船
SC01 外 渡口 黄昏
铁闸咬住药袋。小满右手拽袋，夹板托着左腕。
小满：站长，给我妈送药！对岸等着呢。
阿禾把最后一块登船牌扣在闸里。
阿禾：按限载令，只余一个客位。
小满递票。阿禾指着她身后的担架，拴紧闸链。
小满把票交给担架上的病人。阿禾剪断她的票，开闸推担架上船。
小满右手提起松脱的药袋，递给回来的阿禾。阿禾接过袋子，奔向栈桥。
SC02 外 栈桥 连续
阿禾把药袋递给船上的护工。小满沿栏杆追来。
汽笛响。阿禾退回栏边。小满攥住栏杆，脚尖缩回岸上。
童年，渡口。小满的脚悬在水面，母亲一把将她抱回岸上。
又一声汽笛。小满松开栏杆，掌里一道红印。
小满：人不上，药得走。
阿禾解开缆绳，船载着药袋离岸。
阿禾把值班章交给副手，退到无人处。
小满：阿禾，妈那边呢？
阿禾：答应你的，没忘。我骑车过桥，今晚我守。
护工隔着船舷举起药袋，袋底破了个洞。"""
# Stable v1 line, one adverse replacement, editorial finding. Restore that line to repair.
PAIRS = [
    (3, "铁闸咬住药袋。小满挥着医院的免检令。", "来源没有免检特权，恢复右手拽袋和夹板"),
    (9, "小满转身离开。", "删交接后阿禾手中药袋失去来路，恢复闸口推递"),
    (16, "阿禾把药留下，船空着开走。", "答应送药离岸却留药，恢复载药开船"),
    (20, "阿禾举起偷药人的认罪书，凶手正是副手。", "越过未知身份，停在破洞"),
    (6, "阿禾：人人都能上，随时能开。", "取消末班限员压力，恢复单人限制"),
    (11, "同一秒，阿禾已在对岸把药交给母亲。", "渡河没有时间，回栈桥递袋"),
    (11, "小满从病人手里抢回票，照旧登船。", "让票决定无因复位，沿栏追来"),
    (16, "阿禾望着缆绳，等着。", "全段未离岸，恢复解缆产生结果"),
    (10, "SC02 内 远城旅店 同时", "奔栈桥却无因到旅店，恢复连续空间"),
    (7, "阿禾给她让开路，任她先走。", "对方未把有限名额变成取舍，恢复拴链"),
    (8, "小满让病人先走，自己的船票照样有效。", "失票代价消失，恢复剪票"),
    (17, "他们之间的信任加深了。", "泛评替掉交班行动，恢复为守夜换班"),
    (15, "阿禾：人不上，药得走。", "保护句错人，归还小满"),
    (18, "小满：按限载令，请汇报母亲照护安排。", "私下仍照搬站长公腔，恢复试探短问"),
    (12, "小满熟练地跳进水里游了个来回。", "畏水没有挣扎或克服过程，恢复退脚"),
    (8, "小满决定放弃自己的机会。", "静音看不到如何让票，恢复递票和剪票"),
    (6, "阿禾：照那个办。", "观众不知只剩一人能上，补规则"),
    (20, "小满又问了一遍能不能让药先上船。", "已兑现的问题重问，改为破洞引新疑问"),
    (3, "渡口风景如画，空岸静了半分钟。", "快开目标下首十秒无事件，恢复夹袋"),
    (4, "小满：站长，你知道的。", "陌生观众不知为何急着送药，恢复人和目的地"),
    (3, "铁闸大开。小满在岸边悠闲散步。", "上集夹袋后果消失，恢复拉扯"),
    (14, "她还站在母亲身边。", "回到当下缺锚点，恢复汽笛和掌印"),
    (7, "【简报】此处应有病人与小满争抢名额。", "抽去说明失去触发，写出指担架和拴链"),
    (14, "又一声汽笛。小满立刻接话，不给松手反应。", "指定留反应的试读漏拍，恢复动作并重算"),
    (19, "阿禾：我从没答应照看谁。", "上批照护承诺无故抹除，恢复换班守夜"),
]


class Writing(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skill = self.root / "安装" / "screenplay-engine"
        shutil.copytree(PACKAGE, self.skill)
        self.request = dict(task="write", mode="改编", episode="standalone",
                            sources=[dict(unit="原文", text=SOURCE)], candidate=dict(text=SCRIPT))

    def call(self, command, code=0):
        proc = subprocess.run([sys.executable, "-I", str(self.skill / "scripts/screenplay.py"),
                               command, "-"], cwd=self.root, input=json.dumps(self.request),
                              capture_output=True, encoding="utf-8", timeout=15)
        self.assertEqual(proc.returncode, code, proc.stderr or proc.stdout[:800])
        return json.loads(proc.stdout)

    def test_isolated_assembly_and_recovery(self):
        clean = self.call("assemble")
        methods = clean["methods"]
        for key, name in (("write", "script-writing"), ("dialogue", "dialogue"),
                          ("shootability", "shootability")):
            path = self.skill / "references" / (name + ".md")
            self.assertEqual(methods[key], path.read_text(encoding="utf-8"))
            path.unlink()
            self.assertIn(name, str(self.call("assemble", 2)["diagnostics"]))
            shutil.copyfile(PACKAGE / "references" / path.name, path)
            self.assertEqual(self.call("assemble"), clean)
        self.assertEqual(set(methods), {"write", "dialogue", "shootability", "source"})
        self.assertEqual(methods["source"], (self.skill / "references" / "source-development.md").read_text(encoding="utf-8"))
        self.request["mode"] = "原创"
        self.assertEqual(set(self.call("assemble")["methods"]), {"write", "dialogue", "shootability"})
        self.request["task"] = "shootability"
        self.assertEqual(self.call("assemble")["methods"], {"shootability": methods["shootability"]})

    def test_editorial_pairs_reach_reader_intact(self):
        # The human-readable verdicts above are not production rules.
        self.assertEqual(len(PAIRS), 25)
        baseline = SCRIPT.splitlines()
        self.request.update(episode=2, previous=dict(sources=[dict(text=PREVIOUS)],
                            sha256=hashlib.sha256(PREVIOUS.encode()).hexdigest()))
        self.request.pop("candidate")
        clean = self.call("assemble")
        for i, (line, adverse, finding) in enumerate(PAIRS, 1):
            with self.subTest(case=i, finding=finding):
                rows = baseline.copy()
                for value in (baseline[line-1], adverse, baseline[line-1]):
                    rows[line-1] = value
                    self.request["sources"] = [dict(unit="原文", text=SOURCE),
                                               dict(unit="试读", text="\n".join(rows))]
                    out = self.call("assemble")
                    self.assertEqual(out["previous"]["text"], PREVIOUS)
                    self.assertEqual(out["units"][0], clean["units"][0])
                    self.assertEqual(out["units"][1]["text"].splitlines(), rows)
                    self.assertEqual(out["professional"], "NOT_EVALUATED")
                self.assertEqual(rows, baseline)

    def test_ferry_script_key_line_and_reading(self):
        # Synthetic table read. Scene 2 line 14 has a two-second release before speech.
        self.request.update(duration=48, key_lines=[dict(unit="原文", line=5, speaker="小满",
                            scene="SC02 外 栈桥 连续", quote="人不上，药得走。")])
        spans = []
        for first, seconds in [(3, [2, 3, 2, 3, 3, 5, 4]), (11, [3, 2, 3, 2, 2, 3, 2, 2, 4, 3])]:
            start = 0
            for line, length in enumerate(seconds, first):
                spans.append(dict(line=line, start_ms=start, end_ms=start + length * 1000))
                start += length * 1000
        self.request["reading"] = spans
        clean = self.call("check")
        self.assertEqual(clean["total_ms"], 48000)
        self.assertEqual(clean["correspondence"][0]["matches"][0]["line"], 15)
        pause = spans.pop(10)
        self.assertEqual(self.call("check", 2)["diagnostics"][0]["field"], "reading")
        spans.insert(10, pause)
        self.assertEqual(self.call("check"), clean)
        self.request["candidate"]["text"] = SCRIPT.replace("小满：人不上", "阿禾：人不上")
        self.call("check", 1)
        self.request["candidate"]["text"] = SCRIPT
        self.assertEqual(self.call("check"), clean)

    def test_unbound_rewrite_not_accepted_as_adaptation(self):
        self.request["decisions"] = [{"key": "action", "value": "改写"}]
        self.call("check", 2)
        self.request.pop("decisions")
        self.request["sources"] = []
        self.request["idea"] = "试写"
        self.call("check", 2)
        self.request["mode"] = "原创"
        self.assertEqual(self.call("check")["professional"], "NOT_EVALUATED")

    def test_reading_speed_is_an_estimate_not_an_edit(self):
        span = dict(line=1, start_ms=0, end_ms=4000, pause_ms=300, stress_ms=200, tail_ms=100)
        self.request.update(duration="自然", reading=[span], candidate=dict(text="甲：别动，这张契还没签。"))
        for rate, ms in [(2.5, 3800), (3.49, 2893), (3.5, 2886), (3.51, 2880),
                         (4.99, 2204), (5, 2200), (5.01, 2197), (5.49, 2058),
                         (5.5, 2055), (5.51, 2052), (6.99, 1745), (7, 1743)]:
            span["rate"] = rate
            out = self.call("check")
            self.assertEqual(out["estimates"]["1"]["estimate_ms"], ms, rate)
            self.assertEqual(out["total_ms"], 4000)
        span["rate"] = 7.01
        self.assertIn("特定短句", str(self.call("check", 2)["diagnostics"]))
        span.update(rate=2.5, end_ms=3799)
        self.assertEqual(self.call("check")["mechanical"], "WARN")
        span["end_ms"] = 3800
        clean = self.call("check")
        self.assertEqual(clean["mechanical"], "PASS")
        span["pause_ms"] = -1
        self.call("check", 2)
        span["pause_ms"] = 300
        self.assertEqual(self.call("check"), clean)

    def test_design_before_draft_and_evidence_after_it(self):
        text = self.call("assemble")["methods"]["write"]
        order = ["5. **建立场次因果脊柱", "第6道前逐集交", "6. **连续写出干净初稿", "【D1~D5 落位核销】"]
        offsets = [text.index(key) for key in order]
        self.assertEqual(offsets, sorted(offsets))
        self.request["evidence"] = {
            "D1": [{"line": 3, "quote": "铁闸咬住药袋"}],
            "D2": [{"line": 5, "quote": "扣在闸里"}, {"line": 8, "quote": "阿禾剪断她的票"}],
            "D3": [{"line": 12, "quote": "脚尖缩回岸上"}],
            "D4": [{"line": 9, "quote": "奔向栈桥"}],
            "D5": [{"line": 20, "quote": "袋底破了个洞"}]}
        clean = self.call("check")
        for label, refs in self.request["evidence"].items():
            for ref in refs:
                self.request["candidate"]["text"] = SCRIPT.replace(ref["quote"], "两人互看")
                bad = self.call("check", 1)
                self.assertEqual(bad["diagnostics"][0]["field"], f"evidence.{label}:{ref['line']}")
                self.request["candidate"]["text"] = SCRIPT
                self.assertEqual(self.call("check"), clean)
        self.request["candidate"]["text"] = SCRIPT.replace("阿禾剪断她的票", "阿禾把她的票剪断")
        self.request["evidence"]["D2"][1]["quote"] = "阿禾把她的票剪断"
        self.assertEqual(self.call("check")["professional"], "NOT_EVALUATED")

    def test_page_is_not_a_review_or_camera_sheet(self):
        for extra in ("【D1~D5 落位核销】齐全", "SOURCE_TRACE: 来源", "机位：柜后", "【创作笔记】反转"):
            self.request["candidate"]["text"] = SCRIPT + "\n" + extra
            self.assertEqual(self.call("check", 1)["diagnostics"][0]["field"], "candidate:21")
        self.request["candidate"]["text"] = "SC01 内 剧场 夜\n舞监：机位在哪里？"
        self.assertEqual(self.call("check")["mechanical"], "PASS")

    def test_annotated_format_is_an_observation_only(self):
        def probe(body):
            self.request["candidate"]["text"] = body
            result = self.call("check")
            self.assertEqual(result["professional"], "NOT_EVALUATED")
            return result["reference"]
        self.request["reference_market"] = "domestic"
        self.assertEqual(probe("内景 车站 夜\n她将车票撕成两半。车门关上。")["net"], 0)
        for title, band in [("", [480, 850]), ("漫剧", [330, 620]),
                            ("长档", [820, 1400]), ("长档漫剧", [660, 1150])]:
            self.assertEqual(probe(title + "\n△锁门")["band"], band)
        for mode, band, floor in [("行动型", [350, 550], 4), ("混合", [420, 650], 6),
                                  ("对话型", [500, 760], 8)]:
            page = f"长档\n【本集时长】：100秒\n【冲突形态】：{mode}\n【质疑者配角】：无\n△锁门"
            out = probe(page)
            self.assertEqual((out["band"], out["minimum"]), (band, floor))
            self.assertEqual("E23" in out["observations"], mode == "行动型")
        for n in (39, 40, 41):
            obs = probe("△" + "走" * n)["observations"]
            self.assertEqual("E20" in obs, n > 40)
        for n in (4, 5, 6):
            self.assertEqual("N12" in probe("甲：快退！\n" * n)["observations"], n >= 5)
        for n in (11, 12, 13):
            self.assertEqual("N13" in probe("▲关窗。\n" * n)["observations"], n >= 12)
        for n in (19, 20, 21):
            self.assertEqual("N14" in probe("【本集断章卡点】" + "响" * n)["observations"], n < 20)
        page = "霸总\n△起床。\n△九龙令。\n△校园暴力。\n△断肢。"
        self.assertTrue({"E4", "E5", "E10", "E41", "E42", "E43"} <= probe(page)["observations"].keys())
        self.request["reference_market"] = "overseas"
        notes = probe(page)["observations"]
        self.assertEqual((notes["E42"], notes["E10"]), ([4], [5]))
        self.assertFalse({"E41", "E43"} & notes.keys())
        del self.request["reference_market"]
        unspecified = probe(page)["observations"]
        self.assertFalse({"E41", "E43"} & unspecified.keys())
        self.assertEqual(unspecified["E42"], [4])

    def test_original_annotations_are_observations_not_edit_rights(self):
        self.request["reference_market"] = "domestic"

        def codes(text):
            self.request["candidate"]["text"] = text
            result = self.call("check")
            self.assertEqual(result["professional"], "NOT_EVALUATED")
            return result["reference"]["observations"]

        for code, original, changed in (
            ("E11", "长档\n【本集中段小钩】：有人敲门", "长档\n△有人敲门"),
            ("E18a", "甲（压低声音）：停。", "甲（愤怒）：停。"),
            ("E18b", "甲（低声）：停。", "甲：停。"),
            ("E18c", "甲（低声）：停。", "甲（眼神微冷）：停。"),
            ("E22", "甲：竟然。", "甲：竞然。"),
            ("E24", "甲：停。\n" * 6, "甲：停。\n" * 7),
            ("E25", "甲：看票。", "甲：气运锚点。"),
            ("E26", "△把票撕成两半。", "△眼神微动。"),
            ("E27", "△【慢镜头】门开。", "△【慢镜头】门开。\n△【慢镜头】门关。"),
            ("E27", "△【特写】手。\n" * 5, "△【特写】手。\n" * 6),
        ):
            with self.subTest(code=code):
                clean = codes(original)
                self.assertNotIn(code, clean)
                self.assertIn(code, codes(changed))
                self.assertEqual(clean, codes(original))

        for size in (104, 105, 106):
            body = ("甲：" + "走" * 17 + "\n") * 5 + "乙：" + "来" * (size - 85)
            self.assertEqual("E19" in codes(body), size > 105)
            self.assertNotIn("E19", codes(body.replace("乙：", "△门开。\n乙：")))
        for mode, minimum in (("行动型", 10), ("混合", 15), ("对话型", 25)):
            for count in (minimum - 1, minimum, 70, 71):
                body = f"【冲突形态】：{mode}\n甲：" + "来" * count + "\n△" + "走" * (100 - count)
                self.assertEqual("E21" in codes(body), count < minimum or count > 70)
