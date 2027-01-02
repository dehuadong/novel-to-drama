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
    def check(self, req, code=0, cwd=None):
        p = subprocess.run([sys.executable, "-I", str(CLI), "check", "-"],
                           cwd=cwd, input=json.dumps(req), capture_output=True, encoding="utf-8", timeout=10)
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

    def test_performance_example_preserves_every_original_line(self):
        method = (CLI.parents[1] / "references" / "external-script.md").read_text(encoding="utf-8")
        blocks = [block.partition("\n")[2].strip() for block in method.split("```")[1::2]]
        example = next(block for block in blocks if "李明" in block and "桌沿" in block)
        original = "第一场 夜\n李明：我不签。"
        for candidate, code in ((example, 0), (example.replace("李明：", "李明（压抑）："), 1), (example, 0)):
            req = request(candidate, "只补", "原文锁定")
            req["sources"][0]["text"] = original
            for row in req["decisions"]:
                if row["key"] != "accept":
                    row["revision"] = sha(original)
            self.check(req, code)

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

    def test_reuse_does_not_require_copy_or_imply_rewrite(self):
        req = dict(select=["2"], sources=[dict(unit="2", text=ORIGINAL)],
                   decisions=[decision("action", "沿用")])
        out = self.check(req)
        self.assertTrue(out["reuse_original"])
        self.assertFalse(out["signed"])
        for value in ("暂缓", "退回", "拒绝", "继续", "只补", "改写"):
            req["decisions"][0]["value"] = value
            self.assertNotIn("reuse_original", self.check(req, 2))
        req["decisions"][0]["value"] = "沿用"
        self.assertEqual(self.check(req), out)

    def test_scene_and_line_override_only_their_own_dimension(self):
        req = request(LIGHT)
        scene = "第一场 夜"
        req["decisions"][0].update(value="沿用")
        change = decision("action", "改写", scene=scene, line=2)
        change.update(decision_id="one-line")
        req["decisions"].extend([decision("duration", [95, 115], "*"), change,
                                 decision("duration", 12, scene=scene)])
        clean = self.check(req)
        selected = clean["ranges"][1]
        self.assertEqual(selected["original"], [2, 2])
        self.assertEqual(selected["policy"]["duration"], 12)
        self.assertEqual(selected["policy"]["permission"], "轻度润色")
        self.assertEqual(clean["ranges"][-1]["policy"]["duration"], [95, 115])
        for edit in (LIGHT.replace("天亮了", "天亮啦"), LIGHT.replace("船工", "云")):
            req["candidate"]["text"] = edit
            req["decisions"][2]["revision"] = sha(edit)
            self.assertFalse(self.check(req, 1)["signed"])
        req["candidate"]["text"] = LIGHT
        req["decisions"][2]["revision"] = sha(LIGHT)
        change["line"] = 5
        self.assertIn("原场", str(self.check(req, 2)["diagnostics"]))
        change["line"] = 2
        self.assertEqual(self.check(req), clean)

    def test_two_noncontiguous_lines_protect_intervening_action(self):
        text = ORIGINAL.replace("船工：", "云把缆绳绕在桩上。\n船工：")
        edit = text.replace("我等他。", "我等着他。").replace("天亮了。", "天亮啦。")
        req = request(edit, mode="自定义", limits=dict(allow="云两句", forbid="其余", lines=[2, 6]))
        req["sources"][0]["text"] = text
        for choice in req["decisions"][:2]:
            choice["revision"] = sha(text)
        clean = self.check(req)
        for bad in (edit.replace("桩上", "手上"), edit.replace("过河", "上船"),
                    edit.replace("云把", "她取走钥匙。\n云把")):
            req["candidate"]["text"] = bad
            req["decisions"][-1]["revision"] = sha(bad)
            self.assertFalse(self.check(req, 1)["signed"])
        req["candidate"]["text"] = edit
        req["decisions"][-1]["revision"] = sha(edit)
        self.assertEqual(self.check(req), clean)

    def test_local_confirmation_is_not_a_whole_signature(self):
        other = LIGHT.replace("天亮了。", "天亮啦。")
        req = request(other)
        sig = req["decisions"].pop()
        yes = decision("accept", "确认", revision=sha(other.splitlines()[1]), line=2)
        no = decision("accept", "拒绝", revision=sha(other.splitlines()[4]), line=5)
        no["decision_id"] = "reject-last"
        req["decisions"].extend([yes, no])
        pending = self.check(req, 2)
        self.assertFalse(pending["signed"])
        self.assertEqual([x["original"] for x in pending["ranges"]
                          if x["policy"].get("accept") == "确认"], [[2, 2]])
        sig["decision_id"] = "full"
        req["decisions"].append(sig)
        self.assertFalse(self.check(req, 2)["signed"])
        req["decisions"].remove(sig)
        req["decisions"].remove(no)
        req["candidate"]["text"] = LIGHT
        self.assertEqual(self.check(req, 2)["ranges"][1]["policy"]["accept"], "确认")
        req["candidate"]["text"] = ORIGINAL
        self.assertIn("accept", str(self.check(req, 2)["diagnostics"]))
        req["candidate"]["text"] = LIGHT
        sig["revision"] = sha(LIGHT)
        req["decisions"].append(sig)
        self.assertTrue(self.check(req)["signed"])
        yes["revoked"] = True
        self.assertFalse(self.check(req, 2)["signed"])

    def test_silent_original_and_local_addition(self):
        text = "SC01 日\n她把信递过去。\n他从她手中接过信。"
        edit = text.replace("递过去。", "递过去。\n她的手停在半空。")
        req = dict(select=["2"], sources=[dict(text=text, unit="2")], silent=True,
                   candidate=dict(text=edit), protect=[], line_counts={"2": 2},
                   decisions=[decision("action", "只补", revision=sha(text), line=2),
                              decision("accept", "确认", revision=sha(edit))])
        clean = self.check(req)
        self.assertEqual(clean["ranges"][1]["candidate"], [2, 3])
        self.assertEqual(clean["candidate_lines"], [])
        req["line_counts"] = {}
        self.assertIn("line_counts", str(self.check(req, 2)["diagnostics"]))
        req["line_counts"] = {"2": 2}
        for bad in (edit.replace("信递过去", "信撕毁"), edit.replace("他从", "她从"),
                    edit.replace("她的手停在半空。", "她：给你。")):
            req["candidate"]["text"] = bad
            req["decisions"][-1]["revision"] = sha(bad)
            self.check(req, 1)
        req["candidate"]["text"] = edit
        req["decisions"][-1]["revision"] = sha(edit)
        self.assertEqual(self.check(req), clean)

    def test_specific_lock_cannot_be_cleared_by_a_wider_rewrite(self):
        req = request(LIGHT, mode="深度改编", boundary="结局不变")
        req["decisions"].append(decision("permission", "原文锁定", scene="第二场 晨"))
        clean = self.check(req)
        self.assertEqual(clean["ranges"][-1]["policy"]["permission"], "原文锁定")
        req["candidate"]["text"] = LIGHT.replace("天亮了。", "天亮了！")
        req["decisions"][2]["revision"] = sha(req["candidate"]["text"])
        self.assertFalse(self.check(req, 1)["signed"])
        req["candidate"]["text"] = LIGHT
        req["decisions"][2]["revision"] = sha(LIGHT)
        self.assertEqual(self.check(req), clean)

    def test_assessment_only_reopens_findings_without_creating_a_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            name = "评审/来稿/EP0002/原二/来稿评估.md"
            path = root/name
            path.parent.mkdir(parents=True)
            report = "原二 第一场第2行说等他，第二场只报天亮，未交代等到谁。向作者核实，禁补相认。"
            req = dict(task="external",select=["2"],sources=[dict(unit="2",text=ORIGINAL)],
                       decisions=[decision("action","仅评估")])
            self.assertTrue(self.check(req)["assessment_only"])
            self.check(request(LIGHT,"仅评估"),1)
            self.check(request(ORIGINAL+"\n她上船。","沿用"),1)
            for text,code in ((report,0),("# 来稿评估",2),(report,0)):
                path.write_bytes(text.encode())
                req["assessment"] = dict(file=name,sha256=sha(text),revision=sha(ORIGINAL))
                result = subprocess.run([sys.executable,"-I",str(CLI),"assemble","-"],cwd=root,
                                        input=json.dumps(req),capture_output=True,encoding="utf-8",timeout=10)
                self.assertEqual(result.returncode,code,result.stdout[:400])
                out = json.loads(result.stdout)
                if not code:
                    self.assertEqual(out["assessment"],report)
                self.assertNotIn("candidate",out)
                self.assertFalse((root/"草稿").exists())

    def test_scene_signature_after_expansion_and_rejected_bridge(self):
        first = "她抬眼望向对岸。"
        bridge = "她把灯举向对岸。"
        edit = ORIGINAL.replace("云：我",first+"\n云：我").replace("第二场",bridge+"\n第二场")
        req = request(edit,"只补","原文锁定")
        req["line_counts"] = {"2":2,"3":2}
        req["decisions"] += [
            decision("accept","确认",revision=sha(edit.partition("\n第二场")[0]),scene="第一场 夜"),
            decision("accept","拒绝",revision=sha("船工：别过河！\n"+bridge),line=3,decision_note="原场无灯")]
        req["decisions"][-1]["decision_id"] = "拒灯"
        pending = self.check(req,2)
        self.assertFalse(pending["signed"])
        before,refused = pending["ranges"][1:3]
        self.assertEqual(before["candidate"],[2,3])
        self.assertEqual(before["policy"]["accept"],"确认")
        self.assertEqual(refused["decisions"]["accept"],"拒灯")
        self.assertEqual(refused["retain_original"],"船工：别过河！")
        self.assertEqual(refused["compare"],[2,4])
        self.assertEqual(ORIGINAL.splitlines()[refused["compare"][1]-1],"第二场 晨")
        req["decisions"][-2]["revision"] = sha("\n".join(edit.splitlines()[:3]))
        self.assertIn("版本",str(self.check(req,2)["diagnostics"]))
        revised = edit.replace(bridge+"\n","")
        fresh = request(revised,"只补","原文锁定")
        self.assertTrue(self.check(fresh)["signed"])
        fresh["decisions"].append(decision("action","沿用",line=0))
        self.assertFalse(self.check(fresh,2)["signed"])

    def test_reading_must_travel_with_exact_draft_and_local_reaction_cannot_add_speech(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/"草稿/分集/EP0002/正文/v002"
            folder.mkdir(parents=True)
            reading = ("夜场第2句重音在等，云抬眼、定住、收回，双手空，等人未走。船工劝阻后硬切晨场，"
                       "留出一夜空白。夜场约六秒含停顿，晨场约两秒，未实测。原话不变，保留等谁的悬念。")
            path = folder/"审读依据.md"
            path.write_bytes(reading.encode())
            script = folder/"剧本.md"
            edit = ORIGINAL.replace("云：我","云抬眼。\n云：我")
            req = request(edit,"沿用","原文锁定")
            req.update(candidate=dict(file=str(script)),reading_basis=dict(file=str(path),sha256=sha(reading)),
                       line_counts={"2":2})
            req["decisions"].append(decision("action","只补",line=2))
            for extra,code in (("云抬眼。",0),("船工：快走。",1),("第三场 午",1),("云抬眼。",0)):
                body = edit.replace("云抬眼。",extra)
                script.write_bytes(body.encode())
                req["decisions"][2]["revision"] = sha(body)
                req["reading_basis"]["revision"] = sha(body)
                self.assertEqual(self.check(req,code,tmp)["reading_basis"],reading)
            path.write_bytes(b"# title")
            self.check(req,2,tmp)
            req["reading_basis"]["sha256"] = sha("# title")
            self.check(req,2,tmp)
            path.write_bytes(reading.encode())
            req["reading_basis"]["sha256"] = sha(reading)
            self.assertTrue(self.check(req,cwd=tmp)["signed"])
            req["reading_basis"]["file"] = str(folder.parent/"v001"/path.name)
            self.assertIn("错版",str(self.check(req,2,tmp)["diagnostics"]))
