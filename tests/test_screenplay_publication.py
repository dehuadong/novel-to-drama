"""Temporary works only. All decisions and reader opinions are synthetic."""
import concurrent.futures
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PACKAGE = Path(__file__).resolve().parents[1] / ".agents/skills/screenplay-engine"
CLI = PACKAGE / "scripts/screenplay.py"
api = runpy.run_path(str(CLI))
digest, identity, encoded = (api[k] for k in ("digest", "identity", "encoded"))
A, B, C = "EP0001", "EP0002", "EP0003"


class Project(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve()
        self.root = self.project / "剧本创作"
        self.rev = identity([])
        self.cli = CLI

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        text = data if isinstance(data, str) else encoded(data)
        path.write_bytes(text.encode())
        return dict(file=name, sha256=digest(text.strip("\n")))

    def request(self, op, **args):
        return api["project_operation"](op, dict(project=".", **args), self.project)

    def call(self, op, code=0, **args):
        args.setdefault("task", "publish")
        proc = subprocess.run([sys.executable, "-I", str(self.cli), op, "-"],
                              input=json.dumps(dict(project=".", **args)), cwd=self.project,
                              encoding="utf-8", capture_output=True, timeout=30)
        self.assertEqual(proc.returncode, code, proc.stderr or proc.stdout[:700])
        out = json.loads(proc.stdout)
        if code:
            self.assertTrue(out["diagnostics"][0]["required_method"])
        return out

    def proof(self, name, items, value="确认", key="定稿", revision=None, **etc):
        data = dict(source="user", evidence="合成测试原话 " + name, decision_id=name,
                    decided_at="2026-01-02", scope=sorted(items), revision=revision or identity(items),
                    key=key, value=value, **etc)
        return self.put("来源/" + name + ".json", data)["file"]

    def source(self, text, version="v001", **etc):
        ref = self.put("来源/" + digest(text) + ".md", text)
        basis = self.put("评审/来稿/" + digest(text) + "/来稿评估.md", "可沿用，逐字保留")
        return dict(ref, version=version, route="原件", basis=[basis], **etc)

    def publish(self, items, name="选用", **choices):
        proof = self.proof(name, items, **choices)
        out = self.call("publish", decision=proof, items=items, expected=self.rev, apply=True)
        self.rev = out["revision"]
        return out

    def current(self, *keys):
        return [x["text"] for x in self.call("resolve", select=keys)["units"]]


class Publication(Project):
    def test_dry_run_stale_decision_and_idempotence(self):
        items = {B: self.source("甲交钥匙")}
        args = dict(decision=self.proof("决定", items), items=items, expected=self.rev)
        self.assertFalse(self.call("publish", **args)["applied"])
        self.assertFalse((self.root / "定稿").exists())
        self.call("publish", **args, apply=True)
        self.assertTrue(self.call("publish", **args, apply=True)["repeated"])
        self.call("publish", 2, items=items, expected=self.rev, decision=self.proof("迟", items))
        self.assertEqual(self.current(B), ["甲交钥匙"])
        self.assertFalse((self.root / "定稿/分集").exists())

    def test_conflicting_publishers_and_interrupted_switch(self):
        original = {A: self.source("初稿")}
        self.publish(original)
        variants = [{A: self.source(x, "v002")} for x in ("向东", "向西")]
        args = [dict(items=v, expected=self.rev, decision=self.proof(str(i), v), apply=True)
                for i, v in enumerate(variants)]
        real = api["replace_file"]

        def interrupt(path, *a, **kw):
            if path.name == "当前.json":
                raise OSError("中断")
            real(path, *a, **kw)

        with patch.dict(api["write_index"].__globals__, replace_file=interrupt):
            with self.assertRaises(OSError):
                self.request("publish", **args[0])
        self.assertEqual(self.current(A), ["初稿"])
        self.assertEqual(self.call("recover")["revision"], self.rev)

        def compete(arg):
            p = subprocess.run([sys.executable, "-I", str(self.cli), "publish", "-"],
                               input=json.dumps(dict(project=".", **arg)), cwd=self.project,
                               capture_output=True, encoding="utf-8")
            return p.returncode

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(compete, args))
        self.assertEqual(sorted(results), [0, 2])
        self.assertEqual(self.current(A), [["向东", "向西"][results.index(0)]])

    def test_key_handover_and_independent_partial_acceptance(self):
        old = {A: self.source("甲留钥匙"), B: self.source("甲交乙", "v002", provides={"钥匙": "乙"}),
               C: self.source("乙开门", "v002", requires={B: {"钥匙": "乙"}})}
        self.publish(old)
        proposal = {B: self.source("甲留手里", "v003", provides={"钥匙": "甲"})}
        out = self.call("impact", 1, items=proposal)
        self.assertIn(C, str(out["diagnostics"]))
        for value in ("拒绝", "试改", "确认"):
            self.call("publish", 2, apply=True, expected=self.rev, items=proposal,
                      decision=self.proof(value, proposal, value))
            self.assertEqual(self.current(B, C), ["甲交乙", "乙开门"])
        proposal[C] = self.source("甲开门", "v003", requires={B: {"钥匙": "甲"}})
        self.publish(proposal, "联改")
        self.assertEqual(self.current(A, B, C), ["甲留钥匙", "甲留手里", "甲开门"])
        independent = {A: self.source("门外风声", "v002")}
        self.publish(independent, "独立")
        self.assertEqual(self.current(B), ["甲留手里"])
        independent[A]["joint"] = [B]
        self.call("publish", 2, items=independent, decision=self.proof("同组", independent),
                  expected=self.rev, apply=True)

    def test_upstream_plan_and_script_are_distinct(self):
        key = B + "/方案"
        plan = self.put("草稿/分集/EP0002/方案/v003/分集方案.md", "交出钥匙")
        plan.update(route="上游", version="v003", basis=[self.put("来源/设定.md", "开门")])
        self.publish({B: self.source("交给乙"), key: plan})
        self.assertEqual(self.current(key, B), ["交出钥匙", "交给乙"])
        self.assertTrue((self.root / "定稿/分集/EP0002/方案/v003/分集方案.md").exists())

    def test_polished_script_requires_actual_authorization_and_signature(self):
        text = "SC01 夜\n甲：来。"
        source = self.put("来源/初稿.md", text)
        body = text.replace("来。", "过来。")
        draft = self.put("草稿/分集/EP0002/正文/v002/剧本.md", body)
        proof = [dict(key=k, value=v, scope="2", revision=digest(s), decision_id=k,
                      source="user", decided_at="2026-01-02", evidence="模拟 " + k)
                 for k, v, s in [("action", "改写", text), ("permission", "轻度润色", text),
                                 ("accept", "确认", body)]]
        auth = dict(sources=[dict(file=source["file"], unit="2")], select=["2"],
                    protect=[], decisions=proof[:2])
        draft.update(route="润色", version="v002", basis=[source])
        for value in (None, "拒绝", "确认"):
            if value:
                proof[-1]["value"] = value
                auth["decisions"] = proof
            draft["authorization"] = self.put("评审/授权.json", auth)
            if value == "确认":
                self.publish({B: draft})
            else:
                self.call("publish", 2, items={B: draft}, expected=self.rev, apply=True,
                          decision=self.proof("尚未" + str(value), {B: draft}))
        self.assertEqual(self.current(B), [body])
        self.assertEqual((self.root / source["file"]).read_text(encoding="utf-8"), text)
        (self.root / "定稿/分集/EP0002/正文/v002/剧本.md").write_text("改字", encoding="utf-8")
        self.call("resolve", 2, select=[B])

    def test_export_is_a_detached_snapshot(self):
        items = {B: self.source("原文", "v002", exportable=True)}
        self.publish(items)
        self.assertFalse((self.root / "交付").exists())
        revision = self.call("resolve", select=[B])["export_revision"]
        proof = self.proof("许可", items, "允许", "导出", revision, restrictions=["原句不动"])
        args = dict(select=[B], decision=proof, bundle="F0003", apply=True)
        self.call("export", 2, **args, combine=True)
        self.call("export", **args)
        folder = self.root / "交付/F0003"
        self.assertEqual(sorted(x.name for x in folder.iterdir()), [B+".md", "内容清单.json", "剧本目录.md"])
        self.call("export", 2, **args)
        self.publish({B: self.source("新版", "v003")}, "换版")
        self.assertEqual((folder / (B+".md")).read_text(encoding="utf-8"), "原文")
        for file in folder.iterdir():
            content = file.read_text(encoding="utf-8")
            for private in ("评审", "来源/", "草稿", str(self.project), "decision_id"):
                self.assertNotIn(private, content)
            file.unlink()
        folder.rmdir()
        self.assertEqual(self.current(B), ["新版"])
        self.call("export", 2, select=[B], bundle="F0004", apply=True,
                  decision=self.proof("新许可", items, "允许", "导出",
                                      self.call("resolve", select=[B])["export_revision"]))

    def test_interruption_after_switch_recovers_exact_decision(self):
        self.publish({A: self.source("原版")})
        new = {A: self.source("新选", "v002")}
        real = api["os"].replace

        def interrupt(source, target):
            if target.name == "选择依据.json":
                raise OSError("中断")
            return real(source, target)

        proof = self.proof("新选", new)
        with patch.object(api["os"], "replace", interrupt):
            with self.assertRaises(OSError):
                self.request("publish", items=new, expected=self.rev, decision=proof, apply=True)
        self.assertEqual(self.current(A), ["新选"])
        self.call("recover", apply=True)
        (self.root / "定稿/当前.json").unlink()
        self.call("recover", apply=True)
        self.assertEqual(self.current(A), ["新选"])

    def test_combined_export_only_when_requested(self):
        items = {A: self.source("第一集", exportable=True), B: self.source("第二集", exportable=True)}
        self.publish(items)
        rev = self.call("resolve", select=[A, B])["export_revision"]
        proof = self.proof("合稿", items, "允许", "导出", rev, combine=True)
        args = dict(bundle="F0001", decision=proof, combine=True, apply=True)
        self.call("export", 2, select=[A], expected_units=[A, B], **args)
        self.call("export", select=[B, A], **args)
        self.assertEqual((self.root / "交付/F0001/合集.md").read_text(encoding="utf-8"), "第一集\n\n第二集")
