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
        self.assertEqual(self.call("recover", apply=True)["revision"], self.rev)
        self.assertFalse((self.root / "定稿/.待切换.json").exists())
        (self.root / "定稿/当前.json").unlink()
        self.assertEqual(self.call("recover", apply=True)["revision"], self.rev)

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
        self.call("resolve", 2, select=[B], purpose="continue")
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

    def test_separate_permission_bound_quotes_and_interrupted_delivery(self):
        item = self.source("第二集\nSC01 夜\n乙跪下，双手托起令牌。", exportable=True)
        facts = self.put("来源/沿革.md", "见令如见王。改称大人。乙怕牵连家人。")
        item["basis"].append(facts)
        self.publish({B: item})
        rev = self.call("resolve", select=[B])["export_revision"]
        notes = {title: [dict(unit=B, scene="SC01 夜", source=facts["sha256"], quote=q, text=line)]
                 for title, q, line in [("世界时代与禁区", "见令如见王", "令牌不得倒置"),
                                       ("关系变化及称呼", "改称大人", "由同僚转为上下级"),
                                       ("人物驱动与表演", "乙怕牵连家人", "托牌时不敢抬眼")]}
        args = dict(bundle="F0002", select=[B], apply=True, creative_basis=True)
        folder = self.root / "交付/F0002"
        for change in (dict(creative_basis=False), dict(risks=["评审/内部.md"]), dict(notes={}),
                       *[dict(notes=dict(notes, 世界时代与禁区=[dict(notes["世界时代与禁区"][0], **bad)]))
                         for bad in (dict(scene="SC02 晨"), dict(source=digest("旧")), dict(quote="假引文"))]):
            grant = dict(creative_basis=True, notes=notes)
            grant.update(change)
            args["decision"] = self.proof("附页", [B], "允许", "导出", rev, **grant)
            self.call("export", 2, **args)
            self.assertFalse(folder.exists())
        args["decision"] = self.proof("附页", [B], "允许", "导出", rev, creative_basis=True, notes=notes)
        real = api["replace_file"]

        def damaged(path, body):
            real(path, body if path.name != "创作依据.md" else "残件")

        with patch.dict(api["export_bundle"].__globals__, replace_file=damaged):
            with self.assertRaisesRegex(ValueError, "写入不完整"):
                self.request("export", **args)
        self.assertFalse(folder.exists())
        report = self.call("export", **args)["manifest"]
        for name, sha in report["files"].items():
            self.assertEqual(digest((folder / name).read_text(encoding="utf-8")), sha)
        notes_md = (folder / "创作依据.md").read_text(encoding="utf-8")
        self.assertEqual(notes_md.count("EP0002 · v001 · SC01 夜"), 3)
        self.assertIn("乙怕牵连家人", notes_md)
        self.assertNotIn("来源/", notes_md)
        self.assertFalse((folder / "合集.md").exists())
        self.publish({B: item}, "再选")
        self.call("export", 2, **dict(args, bundle="F0004"))

    def test_wrong_authorization_unit_even_with_identical_lines(self):
        body = "SC01 夜\n甲：来。"
        draft = self.put("草稿/分集/EP0002/正文/v002/剧本.md", body)
        raw = self.put("来源/原文.md", body)
        draft.update(route="润色", version="v002", basis=[self.put("来源/保护.md", "保留台词")])
        for unit in ("1", "2"):
            decisions = [dict(key=k, value=v, scope=unit, revision=digest(body), decision_id=k,
                              source="user", decided_at="2026-01-02", evidence="合成 " + k)
                         for k, v in (("action", "改写"), ("permission", "轻度润色"), ("accept", "确认"))]
            auth = dict(select=[unit], sources=[dict(file=raw["file"], unit=unit)], protect=[], decisions=decisions)
            draft["authorization"] = self.put("评审/许可.json", auth)
            if unit == "1":
                result = self.call("publish", 2, items={B: draft}, expected=self.rev,
                                   decision=self.proof("错集", {B: draft}), apply=True)
                self.assertIn("回签范围", str(result))
            else:
                self.publish({B: draft})
        self.put(raw["file"], body + "改")
        self.call("resolve", 2, select=[B])
        self.put(raw["file"], body)
        self.assertEqual(self.current(B), [body])

    def test_joint_requirement_applies_from_either_side(self):
        self.publish({A: self.source("签契。", joint=[B]), B: self.source("收契。")})
        next_b = self.source("拒收。", "v002")
        self.call("impact", 1, items={B: next_b})
        self.assertEqual(self.current(B), ["收契。"])
        self.publish({A: self.source("毁契。", "v002", joint=[B]), B: next_b}, "改约")
        self.assertEqual(self.current(A, B), ["毁契。", "拒收。"])


class SelectionBoundary(Project):
    def plan(self, version, content):
        folder = f"草稿/全剧/分集规划/{version}/"
        card_version = "v003" if version=="v001" else "v004"
        card = dict(self.put("草稿/"+api["location"](A+"/方案",card_version),content),version=card_version)
        local = self.put(folder+"事件分配.json",dict(version=version,episode_ids=[A],files={A:card},
                                                planning_contract=dict(exact_episode_count=1)))
        external = self.put("来源/规划前提.md","守住旧承诺")
        return dict(self.put(folder+"分集总表.md",content), route="上游",version=version,
                    basis=[local,external])

    def test_plan_evidence_before_switch_and_card_recheck(self):
        key = "分集规划"
        self.publish({key:self.plan("v001","等候")})
        index = self.root/"定稿/当前.json"
        before = index.read_bytes()
        row = self.plan("v002","乙接契后再答复。")
        ref = row["basis"][0]
        allocation = api["load_json"](self.root/ref["file"])
        card = allocation["files"][A]
        def reject(label, proposal, expected):
            patchset = {key:proposal}
            out = self.call("publish",2,items=patchset,expected=self.rev,apply=True,
                            decision=self.proof(label,patchset,expected=self.rev))
            self.assertIn(expected,str(out["diagnostics"]))
            self.assertEqual(index.read_bytes(),before)
            self.assertEqual(self.current(key),["等候"])
        reduced = dict(row,basis=row["basis"][1:])
        reject("只报上游",reduced,"未绑定")
        (self.root/ref["file"]).unlink()
        reject("漏附件",reduced,"事件分配.json")
        foreign = self.put("来源/事件分配.json",allocation)
        reject("错位",dict(row,basis=[foreign,*row["basis"][1:]]),"总表所在版本")
        for label,data,reason in [
            ("错版",dict(allocation,version="v001"),"错版"),
            ("漏上游",dict(allocation,story_version="v005"),"故事"),
            ("缩小",dict(allocation,planning_contract=dict(exact_episode_count=1,user_requested_episode_count=2)),"指定范围"),
            ("无详卡映射",{k:v for k,v in allocation.items() if k!="files"},"详卡绑定"),
            ("空绑定",dict(allocation,files={}),A),
            ("假覆盖",dict(allocation,episode_ids=[A,A],planning_contract=dict(exact_episode_count=2)),B),
            ("卡错位",dict(allocation,files={A:dict(card,version="v003")}),A),
        ]:
            row["basis"][0] = self.put(ref["file"],data)
            reject(label,row,reason)
        row["basis"][0] = self.put(ref["file"],allocation)
        path = self.root/card["file"]
        original = path.read_bytes()
        path.unlink()
        reject("缺详卡",row,A)
        path.write_text("换卡",encoding="utf-8")
        reject("卡被替换",row,A)
        path.write_bytes(original)
        story = self.put("草稿/全剧/故事/v005/全剧圣经.md","先接契，再答复。")
        row["basis"].append(story)
        row["basis"][0] = self.put(ref["file"],dict(allocation,story_version="v005"))
        self.publish({key:row},"完整",expected=self.rev)
        self.put(story["file"],"先答复，后接契。")
        self.call("resolve",2,select=[key])
        self.put(story["file"],"先接契，再答复。")
        self.assertEqual(self.current(key),["乙接契后再答复。"])
        path.unlink()
        self.call("resolve",2,select=[key])
        path.write_bytes(original)
        self.assertEqual(self.current(key),["乙接契后再答复。"])

    def test_shared_choice_reads_once_without_trusting_another_excerpt(self):
        from unittest.mock import Mock
        source = self.put("来源/上下场.md","甲交契。\n乙收契。")
        basis = self.put("来源/受理.md","只保留原话。")
        items = {key:dict(file=source["file"],lines=[n,n],version="手校本",route="原件",
                          sha256=digest(line),basis=[basis])
                 for n,(key,line) in enumerate([(A,"甲交契。"),(B,"乙收契。")],1)}
        self.publish(items)
        ns = api["publication"].__globals__
        for op in ("resolve","recover"):
            reads = []
            original = Path.read_text
            def observe(path,*args,**kwargs):
                reads.append(path.name)
                return original(path,*args,**kwargs)
            with patch.object(Path,"read_text",observe),patch.dict(ns,actual=Mock(wraps=api["actual"])):
                out = self.request(op,task="publish",select=[A,B])
                self.assertEqual([u["text"] for u in out["units"]],["甲交契。","乙收契。"])
                for name in ("选用.json","上下场.md","受理.md"):
                    self.assertEqual(reads.count(name),1)
                self.assertEqual(ns["actual"].call_count,3)
        self.put(source["file"],"甲交契。\n乙拒收。")
        self.assertEqual(self.current(A),["甲交契。"])
        self.call("resolve",2,select=[A,B])

    def test_one_sided_joint_withdrawal_and_release(self):
        self.publish({A:self.source("送契",joint=[B]), B:self.source("收契"), C:self.source("休市")})
        before = self.rev
        for key,line in [(A,"送契"),(B,"收契")]:
            for item in (None,self.source("不再交契","v002")):
                patchset = {key:item}
                decision = self.proof("单侧",patchset,"撤回" if item is None else "确认",previous={key:digest(line)})
                fail = self.call("publish",2,expected=before,items=patchset,decision=decision,apply=True)
                for side in (A,B):
                    self.assertIn(side,str(fail["diagnostics"]))
                self.assertEqual(self.call("recover")["revision"],before)
        self.publish({A:self.source("契已作废","v002"),B:self.source("另行结算","v002")},"双方解除")
        self.publish({B:None},"独立撤回",value="撤回",previous={B:digest("另行结算")})
        self.assertEqual(self.current(A,C),["契已作废","休市"])

    def test_version_set_and_fixed_external_reference(self):
        item = self.plan("v001","甲留下")
        key = "分集规划"
        omitted = {key:dict(item,basis=item["basis"][1:])}
        self.call("publish",2,items=omitted,decision=self.proof("缺附件",omitted),apply=True,expected=self.rev)
        self.assertFalse((self.root/"定稿").exists())
        self.publish({key:item})
        saved = self.call("recover")["items"][key]
        self.assertEqual(saved["basis"][0]["file"],"定稿/全剧/分集规划/v001/事件分配.json")
        self.assertEqual(saved["basis"][1],item["basis"][1])
        (self.root/item["basis"][0]["file"]).unlink()
        self.assertEqual(self.current(key),["甲留下"])
        path = self.root/saved["basis"][0]["file"]
        original = path.read_bytes()
        path.write_bytes(b"{}")
        self.call("resolve",2,select=[key])
        path.write_bytes(original)
        self.assertEqual(self.current(key),["甲留下"])
        self.assertFalse((path.parent/"规划前提.md").exists())

    def test_stage_readback_and_navigation_failure(self):
        key = "分集规划"
        self.publish({key:self.plan("v001","旧")})
        patchset = {key:self.plan("v002","新")}
        args = dict(items=patchset,expected=self.rev,apply=True,decision=self.proof("选新",patchset))
        real = api["replace_file"]
        def corrupt(path,body):
            real(path,"{}" if path.name=="事件分配.json" else body)
        with patch.dict(api["publication"].__globals__,replace_file=corrupt):
            with self.assertRaisesRegex(ValueError,"暂存读回"):
                self.request("publish",**args)
        self.assertEqual(self.current(key),["旧"])
        self.assertFalse((self.root/"定稿/全剧/分集规划/v002").exists())
        def stop(path,body):
            if path.name=="查阅.md":
                raise OSError("中断")
            real(path,body)
        with patch.dict(api["publication"].__globals__,replace_file=stop):
            result = self.request("publish",**args)
        self.assertEqual(result["stale_views"],["定稿/查阅.md"])
        self.assertEqual(self.current(key),["新"])
        self.assertTrue(self.call("publish",**args)["repeated"])
        (self.root/"定稿/查阅.md").unlink()
        self.call("recover",apply=True)
        self.assertIn("v002",(self.root/"定稿/查阅.md").read_text(encoding="utf-8"))

    def test_work_and_choice_switch_together_only_by_explicit_decision(self):
        self.publish({A:self.source("旧稿")})
        contract = dict(project="项目甲",scope=[A],mode="STEPWISE")
        assignment = self.proof("委托",[A],"指定单元续写","委托",identity(contract))
        work = dict(project="项目甲",groups=[dict(scope=[A],mode="STEPWISE",decision=assignment)])
        self.put("工作依据.json",work)
        new = {A:self.source("新稿","v002")}
        def choose(name,expected):
            return dict(items=new,expected=self.rev,apply=True,decision=self.proof(
                name,new,expected_work=expected,adopt={A:assignment}))
        self.call("publish",2,**choose("已过期","旧摘要"))
        self.assertEqual(self.current(A),["旧稿"])
        args = choose("共同选择",identity(work))
        real = api["replace_file"]
        for stop_at,expected in [("当前.json","旧稿"),("工作依据.json","新稿")]:
            def stop(path,body):
                if path.name==stop_at:
                    raise OSError("中断")
                real(path,body)
            with patch.dict(api["publication"].__globals__,replace_file=stop):
                with self.assertRaises(OSError):
                    self.request("publish",**args)
            self.assertEqual(self.current(A),[expected])
            before = self.call("resolve",view="work")
            row = before["scopes"][A]
            self.assertEqual(row["status"],"LOCKED" if expected=="新稿" else "NOT_STARTED")
            self.call("recover",apply=True)
            self.assertEqual(self.call("resolve",view="work"),before)
            self.assertFalse((self.root/"定稿/.待切换.json").exists())
        self.assertTrue(self.call("publish",**args)["repeated"])
        self.assertEqual(row["groups"][0]["adopted"][A]["receipt"],row["chosen"]["receipt"])
        self.rev = self.call("recover")["revision"]
        self.publish({A:self.source("另选","v003")},"只选")
        self.assertEqual(self.call("resolve",view="work")["scopes"][A]["status"],"STALE")

    def test_independent_acceptance_does_not_split_a_joint_obligation(self):
        self.publish({A:self.source("路旁"),B:self.source("交契",joint=[C]),C:self.source("接契")})
        self.publish({A:self.source("桥下","v002")},"独立变更")
        proposed = {C:self.source("拒收","v002")}
        fail = self.call("publish",2,items=proposed,decision=self.proof("只改收契",proposed),
                         expected=self.rev,apply=True)
        self.assertIn(B,str(fail["diagnostics"]))
        self.assertEqual(self.current(A,B,C),["桥下","交契","接契"])
        self.publish({B:self.source("收回契约","v002",joint=[C]),**proposed},"联动")
        self.assertEqual(self.current(B,C),["收回契约","拒收"])
        (self.root/proposed[C]["file"]).unlink()
        self.call("resolve",2,select=[B])
        self.assertEqual(self.current(A),["桥下"])

    def test_original_labels_and_detached_delivery_after_withdrawal(self):
        original = self.source("旧承诺","作者校订/第七版",exportable=True)
        self.publish({A:original})
        read = self.call("resolve",select=[A])
        self.assertEqual(read["units"][0]["version"],"作者校订/第七版")
        permit = self.proof("导出",[A],"允许","导出",read["export_revision"])
        self.call("export",select=[A],bundle="F0001",decision=permit,apply=True)
        snapshot = self.root/"交付/F0001/EP0001.md"
        saved = snapshot.read_bytes()
        self.publish({A:self.source("新承诺","作者八稿")},"选八")
        self.publish({A:None},"撤回",value="撤回",previous={A:digest("新承诺")})
        self.publish({B:self.source("无关段落")},"仅另集")
        (self.root/"定稿/当前.json").unlink()
        self.call("recover",apply=True)
        self.call("resolve",2,select=[A])
        self.assertEqual(self.current(B),["无关段落"])
        self.assertEqual(snapshot.read_bytes(),saved)
        self.assertTrue(self.call("resolve",view="work")["scopes"][A]["withdrawal"])

    def test_same_body_continuation_requires_the_bound_evidence(self):
        text = "SC01 夜\n甲：来。"
        source = self.put("来源/初稿.md",text)
        body = text.replace("来。","过来。")
        decisions = [dict(key=k,value=v,scope="2",revision=digest(s),decision_id=k,
                          source="user",decided_at="2026-01-02",evidence="模拟 "+k)
                     for k,v,s in [("action","改写",text),("permission","轻度润色",text),
                                   ("accept","确认",body)]]
        auth = self.put("评审/授权.json",dict(sources=[dict(file=source["file"],unit="2")],
                                          select=["2"],protect=[],decisions=decisions))
        folder = "草稿/分集/EP0002/正文/v002/"
        review = self.put(folder+"审读依据.md","原句加一个方向词，获准后复读。")
        continuity = self.put(folder+"连续性.json",dict(人物="甲",状态="等乙过来"))
        item = dict(self.put(folder+"剧本.md",body),route="润色",version="v002",
                    authorization=auth,basis=[source,review,continuity])
        for missing in (review,continuity):
            path = self.root/missing["file"]
            saved = path.read_bytes()
            reduced = {B:dict(item,basis=[ref for ref in item["basis"] if ref!=missing])}
            for present in (True,False):
                if not present:
                    path.unlink()
                out = self.call("publish",2,items=reduced,expected=self.rev,apply=True,
                                decision=self.proof("完整正文",reduced,expected=self.rev))
                self.assertIn(path.name,str(out["diagnostics"]))
                self.assertIn("未绑定" if present else "缺唯一",str(out["diagnostics"]))
                self.assertFalse((self.root/"定稿/当前.json").exists())
            path.write_bytes(saved)
        wrong = self.put(folder.replace("v002","v001")+"连续性.json",dict(人物="甲",状态="等乙过来"))
        path = self.root/continuity["file"]
        saved = path.read_bytes()
        path.unlink()
        bad = {B:dict(item,basis=[source,review,wrong])}
        out = self.call("publish",2,items=bad,expected=self.rev,apply=True,
                        decision=self.proof("同文旧件",bad,expected=self.rev))
        self.assertIn("错版",str(out["diagnostics"]))
        path.write_bytes(saved)
        self.publish({B:item},expected=self.rev)
        clean = self.call("resolve",select=[B],purpose="continue")
        ref = clean["units"][0]["basis"][-1]
        self.assertEqual(ref["file"],"定稿/分集/EP0002/正文/v002/连续性.json")
        path = self.root/ref["file"]
        content = path.read_bytes()
        path.unlink()
        self.call("resolve",2,select=[B],purpose="continue")
        self.put(ref["file"],dict(人物="乙",状态="已离开"))
        self.call("resolve",2,select=[B],purpose="continue")
        path.write_bytes(content)
        self.assertEqual(self.call("resolve",select=[B],purpose="continue"),clean)
