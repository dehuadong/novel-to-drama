"""Dialogue permissions, attributed quotations and editorial exceptions."""
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / ".agents/skills/screenplay-engine/scripts/screenplay.py"
TEXT = """SC01 调解室 日
林禾把印泥推过去。
林禾：周主任，请签收。
周岚：依规，原件须当面启封。
SC02 楼梯间 连续
门合上。周岚伸手，林禾把袋子背到身后。
林禾：姐，你先告诉我，谁拆过？
周岚：把袋口给我看看。"""


def decision(key, value):
    return dict(key=key, value=value, scope="2", source="user", decision_id=key,
                revision=hashlib.sha256(TEXT.encode()).hexdigest(),
                evidence="合成授权 " + str(value), decided_at="2026-01-01")


class Dialogue(unittest.TestCase):
    def setUp(self):
        self.rule = dict(unit="2", line=4, speaker="周岚", scene="SC01 调解室 日",
                         quote="依规，原件须当面启封。")
        self.req = dict(task="write", mode="改编", episode="standalone",
                        sources=[dict(text=TEXT, unit="2")], candidate=dict(text=TEXT),
                        key_lines=[self.rule])

    def check(self, text=TEXT, code=0):
        self.req["candidate"]["text"] = text
        p = subprocess.run([sys.executable, "-I", str(CLI), "check", "-"],
                           input=json.dumps(self.req), capture_output=True, encoding="utf-8")
        self.assertEqual(p.returncode, code, p.stderr or p.stdout[:500])
        return json.loads(p.stdout)

    def test_protected_line_and_echo(self):
        clean = self.check()
        self.assertEqual(clean["correspondence"][0]["matches"][0]["line"], 4)
        for change in ("启封！", "开封。"):
            self.check(TEXT.replace("启封。", change), 1)
        self.check(TEXT.replace("周岚：依规", "林禾：依规"), 1)
        self.check(TEXT.replace("SC01", "SC03"), 1)
        echo = TEXT + "\n林禾：" + self.rule["quote"]
        self.check(echo, 1)
        self.rule["echoes"] = [dict(scene="SC02 楼梯间 连续", speaker="林禾")]
        self.assertEqual(len(self.check(echo)["correspondence"][0]["matches"]), 2)
        self.rule.pop("echoes")
        self.rule["line"] = 3
        self.check(code=2)
        self.rule["line"] = 4
        self.assertEqual(self.check(), clean)

    def test_formal_register_is_intentional_but_private_voice_and_knowledge_need_reading(self):
        # Public rule forces inspection. In private one seeks reassurance, one seeks evidence.
        # The equal-voice variant loses those strategies. No witness identified the clerk.
        for variant in (TEXT, TEXT.replace("谁拆过？", "谁动过封口？"),
                        TEXT.replace("姐，你先告诉我，谁拆过？", "依规，请当面启封。"),
                        TEXT.replace("谁拆过？", "小郭昨夜拆的，对吧？")):
            out = self.check(variant)
            self.assertEqual(out["professional"], "NOT_EVALUATED")
            self.assertEqual(out["candidate_lines"][2]["words"], variant.splitlines()[6][3:])

    def test_external_permission_and_duration_have_separate_authority(self):
        self.req.update(mode="外稿", select=["2"], decisions=[decision("action", "只补"),
                        decision("duration", 2)], protect=[dict(self.rule, kind="逐字")],
                        reading=[dict(line=2, start_ms=0, end_ms=500),
                                 dict(line=3, start_ms=0, end_ms=1000),
                                 dict(line=4, start_ms=1000, end_ms=3000),
                                 dict(line=6, start_ms=0, end_ms=500),
                                 dict(line=8, start_ms=1000, end_ms=2000),
                                 dict(line=7, start_ms=0, end_ms=1000)])
        self.req.pop("key_lines")
        out = self.check(code=2)
        self.assertFalse(out["signed"])
        self.assertEqual(out["total_ms"], 5000)
        self.check(TEXT.replace("启封。", "启封！"), 1)
        self.check(TEXT.replace("周岚：依规", "周岚:依规"), 1)
        self.req["decisions"][0]["revoked"] = True
        self.assertNotIn("policy", self.check(code=2))
        self.req["decisions"][0]["revoked"] = False
        self.assertEqual(self.check(code=2), out)
        self.req["duration"] = 5
        self.assertIn("外稿时长", str(self.check(code=2)["diagnostics"]))

    def test_primary_precedes_echo_and_cannot_become_an_aside(self):
        self.rule["echoes"] = [dict(scene="SC01 调解室 日", speaker="林禾")]
        echo = "\n林禾：" + self.rule["quote"]
        clean = TEXT.replace("\nSC02", echo + "\nSC02")
        expected = self.check(clean)
        self.assertIn("先主用", str(self.check(TEXT.replace("\n周岚：依规", echo + "\n周岚：依规"), 1)))
        self.check(clean.replace("周岚：依规", "周岚（内心）：依规"), 1)
        self.assertEqual(self.check(clean), expected)

    def test_source_of_sound_and_punctuation(self):
        body = TEXT + "\n△ 墙上写着：停办\n周岚（O.S.·内心）：别拆。\n林禾（门外）：姐！\n旁白（VO）：十年前。\n屏显：停办"
        out = self.check(body)
        self.assertEqual([r["channel"] for r in out["candidate_lines"]],
                         ["开口"] * 4 + ["内心", "场外实声", "旁白", "屏显"])
        self.assertEqual(out["candidate_lines"][-1]["breaths"], [])
        self.assertIn("channel", str(self.check(body.replace("·内心", ""), 2)["diagnostics"]))
        self.assertEqual(self.check(body), out)
        for n in (24, 25, 26):
            line = "（低语）" + "问" * n + "，再问。"
            read = self.check(TEXT + "\n林禾：" + line)
            self.assertEqual(read["candidate_lines"][-1]["breaths"], [n, 2])
            self.assertEqual(read["candidate_lines"][-1]["words"], line)
            self.assertEqual(read["mechanical"], "WARN" if n > 25 else "PASS")
            self.assertEqual(self.check(TEXT + "\n旁白：" + line)["mechanical"], "PASS")

    def test_external_duration_for_scene_and_sentence_with_overlap(self):
        scene = decision("duration", 3)
        scene.update(scene="SC01 调解室 日", decision_id="scene")
        line = decision("duration", 1)
        line.update(line=4, decision_id="line")
        self.req.pop("key_lines")
        self.req.update(mode="外稿", select=["2"], protect=[],
                        decisions=[decision("action", "只补"), decision("accept", "确认"),
                                   decision("duration", 5), scene, line],
                        reading=[dict(line=n, start_ms=a, end_ms=b) for n, a, b in
                                 [(2, 0, 1500), (3, 0, 2000), (4, 2000, 3000),
                                  (6, 0, 500), (7, 0, 1000), (8, 1000, 2000)]])
        clean = self.check()
        self.assertEqual(clean["total_ms"], 5000)
        self.assertEqual([x["total_ms"] for x in clean["local_timing"]], [3000, 1000])
        line["value"] = 2
        out = self.check()
        self.assertEqual([d["field"] for d in out["diagnostics"]], ["reading:4-4"])
        self.assertEqual(out["candidate_sha256"], clean["candidate_sha256"])
        line["value"] = 1
        self.assertEqual(self.check(), clean)

    def test_three_protections_survive_wide_permission(self):
        self.req.pop("key_lines")
        mode = decision("permission", "深度改编")
        mode["boundary"] = "人物、关系和结局不动"
        accept = decision("accept", "确认")
        self.req.update(mode="外稿", select=["2"], decisions=[decision("action", "改写"), mode, accept])
        rule = dict(self.rule, kind="逐字")
        self.req["protect"] = [rule]
        clean = self.check()
        for kind, constraint in (("语义", "原件必须当面启封"), ("揭示时点", "楼梯间才揭示亲缘")):
            self.req["protect"].append(dict(rule, kind=kind, constraint=constraint))
            self.assertFalse(self.check(code=2)["signed"])
            self.req["protect"].pop()
        for changed in (TEXT.replace("启封。", "启封！"), TEXT.replace("周岚：依规", "周岚（内心）：依规")):
            accept["revision"] = hashlib.sha256(changed.encode()).hexdigest()
            self.assertFalse(self.check(changed, 1)["signed"])
        accept["revision"] = hashlib.sha256(TEXT.encode()).hexdigest()
        self.assertEqual(self.check(), clean)

    def test_cast_and_effects_are_not_speakers_in_an_episode(self):
        page = """第2集｜原件
## EP0002-SC01｜调解室
出场：林禾、周岚
▲ 门牌：调解室
【音效】：门锁落下
周岚：依规，原件须当面启封。
林禾（门外）：等等。
旁白（VO）：三小时前。"""
        self.rule.update(scene="EP0002-SC01｜调解室")
        result = self.check(page)
        self.assertEqual([row["line"] for row in result["candidate_lines"]], [6, 7, 8])
        self.assertEqual([row["channel"] for row in result["candidate_lines"]], ["开口", "场外实声", "旁白"])
        for label in ("主角", "林禾 OS", "VO"):
            bad = self.check(page.replace("林禾（门外）", label), 2)
            self.assertIn("candidate:7.speaker", str(bad["diagnostics"]))
            self.assertEqual(self.check(page), result)
        self.check(page.replace("周岚：", "林禾："), 1)
        self.check(page + "\n周岚：" + self.rule["quote"], 1)
