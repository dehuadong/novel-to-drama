"""Synthetic decisions exercise version binding. No fixture represents a real user decision."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / ".agents/skills/screenplay-engine/scripts/screenplay.py"
ORIGINAL = "第一场 夜\n云：我等他。\n船工：别过河！\n第二场 晨\n云：天亮了。"
LIGHT = ORIGINAL.replace("我等他。", "我在这儿等他。")


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def decision(key, value, scope="2", revision=None, **extra):
    return dict(source="user", decision_id=f"test-{key}-{scope}", key=key, value=value,
                scope=scope, evidence=f"合成样本 {value}", decided_at="2026-01-01T00:00:00Z",
                revision=revision or sha(ORIGINAL), **extra)


def request(text, action="改写", mode="轻度润色", **options):
    return {"sources": [{"text": ORIGINAL, "unit": "2"}], "select": ["2"],
            "candidate": {"text": text}, "protect": [],
            "decisions": [decision("action", action), decision("permission", mode, "*", **options),
                          decision("accept", "确认", revision=sha(text))]}


class External(unittest.TestCase):
    def check(self, req, code=0):
        p = subprocess.run([sys.executable, "-I", str(CLI), "check", "-"],
                           input=json.dumps(req), capture_output=True, encoding="utf-8", timeout=10)
        self.assertEqual(p.returncode, code, p.stderr or p.stdout[:700])
        out = json.loads(p.stdout)
        self.assertEqual(out["mechanical"], {0: "PASS", 1: "FAIL", 2: "UNKNOWN"}[code])
        return out

    def test_no_answer_refusal_or_hold_never_grants_edit(self):
        for action in ("暂缓", "退回", "拒绝", None):
            req = request(LIGHT, action)
            if action is None:
                req["decisions"].pop(0)
            self.check(req, 2)
        self.check(request(ORIGINAL, "沿用"))
        self.check(request(LIGHT, "沿用"), 1)
        self.check(request(ORIGINAL.replace("云：", "她抬头。\n云："), "只补", "原文锁定"))
        self.check(request(LIGHT, "只补", "深度改编"), 1)

    def test_punctuation_order_role_and_meaning_boundary(self):
        self.check(request(ORIGINAL.replace("他。", "他！"), "只补", "原文锁定"), 1)
        self.check(request(LIGHT))
        for edit in (LIGHT.replace("船工", "云"), LIGHT.replace("第一场", "第三场"),
                     LIGHT.replace("船工：别过河！", "")):
            self.check(request(edit), 1)
        # Semantically invalid denial must still be reviewed; no keyword-based verdict.
        result = self.check(request(ORIGINAL.replace("我等他。", "我从没见过他。")))
        self.assertEqual(result["professional"], "NOT_EVALUATED")

    def test_global_and_local_are_independent(self):
        for duration in ("自然", 90, [90, 110]):
            for mode in ("原文锁定", "轻度润色", "导演式影视化改编", "深度改编", "自定义"):
                with self.subTest(mode=mode, duration=duration):
                    req = request(ORIGINAL, "只补" if mode == "原文锁定" else "改写", mode,
                                  boundary="不换身份与结局",
                                  limits={"allow": "开场云的第一句", "forbid": "其他台词", "lines": [2]})
                    req["decisions"] += [decision("duration", 120, "*"), decision("duration", duration)]
                    out = self.check(req)
                    self.assertEqual(out["policy"]["duration"], duration)
                    self.assertEqual(out["policy"]["permission"], mode)
        req = request(LIGHT)
        req["decisions"] += [decision("duration", 90, "*"), decision("permission", "原文锁定")]
        self.assertEqual(self.check(req, 2)["policy"]["duration"], 90)
        for invalid in (0, -2, [100, 80], True):
            self.check(dict(req, decisions=req["decisions"][:3] + [decision("duration", invalid)]), 1)

    def test_protection_precedes_wide_permission(self):
        rule = dict(kind="逐字", scene="第一场 夜", speaker="船工", quote="别过河！")
        for change in ("删去", "别过河！\n船工：别过河！", "别过河。"):
            req = request(ORIGINAL.replace("别过河！", change), mode="深度改编", boundary="保留渡口")
            req["protect"] = [rule]
            self.check(req, 1)
        req = request(LIGHT, mode="深度改编", boundary="保留渡口")
        req["protect"] = [rule]
        self.check(req)
        req["protect"] = [dict(rule, kind=k, constraint="第二场才知原因") for k in ("语义", "揭示时点")]
        result = self.check(req, 2)
        self.assertEqual(len(result["diagnostics"]), 2)
        self.check(request(LIGHT, mode="深度改编"), 2)
        self.assertEqual(self.check(request("第一场 夜\n云攥住缆绳。", mode="导演式影视化改编"))
                         ["professional"], "NOT_EVALUATED")

    def test_custom_scope_and_conflicting_decisions(self):
        limits = {"allow": "云的第一句", "forbid": "其他句", "lines": [2]}
        req = request(LIGHT, mode="自定义", limits=limits)
        self.check(req)
        for edit in (LIGHT.replace("过河", "上船"), LIGHT.replace("天亮了", "下雨了")):
            self.check(request(edit, mode="自定义", limits=limits), 1)
        req["decisions"].append(decision("permission", "深度改编", "*"))
        self.check(req, 2)

    def test_user_evidence_scope_and_signature(self):
        for key, val in [("source", "agent"), ("evidence", " "), ("decided_at", ""),
                         ("revision", sha("另一稿")), ("scope", "1")]:
            req = request(LIGHT)
            req["decisions"][0][key] = val
            self.check(req, 2)
        req = request(LIGHT)
        req["decisions"].pop()
        pending = self.check(req, 2)
        self.assertFalse(pending["signed"])
        for answer, unit in [("拒绝", "2"), ("确认", "1"), ("确认", "*")]:
            self.check(dict(req, decisions=req["decisions"] + [decision("accept", answer, unit,
                            pending["candidate_sha256"])]), 2)
        req["decisions"].append(decision("accept", "确认", revision=pending["candidate_sha256"]))
        self.assertTrue(self.check(req)["signed"])
        req["candidate"]["text"] += "\n她登船。"
        self.assertFalse(self.check(req, 2)["signed"])

    def test_original_read_only_and_stale_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "original.txt"
            p.write_bytes(ORIGINAL.replace("\n", "\r\n").encode("utf-8-sig"))
            before = p.read_bytes()
            req = request(LIGHT)
            req["sources"] = [{"unit": "2", "file": str(p)}]
            self.check(req)
            self.assertEqual(p.read_bytes(), before)
            p.write_bytes(before + b"!")
            self.check(req, 2)

    def test_revocation_does_not_fall_back_or_reopen(self):
        req = request(LIGHT)
        req["decisions"].append(decision("permission", None))
        self.check(req, 2)
        req["decisions"].pop()
        req["decisions"][2]["revoked"] = True
        self.assertFalse(self.check(req, 2)["signed"])
        req["decisions"][2]["revoked"] = False
        self.assertTrue(self.check(req)["signed"])

    def test_quote_moved_and_same_speaker_reorder(self):
        swapped = ORIGINAL.replace("我等他。", "天亮了。").replace("晨\n云：天亮了。", "晨\n云：我等他。")
        self.check(request(swapped), 2)
        req = request(swapped, mode="导演式影视化改编")
        req["protect"] = [dict(kind="逐字", scene="第一场 夜", speaker="云", quote="我等他。")]
        self.check(req, 1)
        req["candidate"]["text"] = ORIGINAL
        req["decisions"][-1]["revision"] = sha(ORIGINAL)
        self.check(req)
