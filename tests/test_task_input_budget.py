"""Actual delivery strings and independent replay, including failure recovery."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from test_task_contract import fixture, pc, st, audit, WL
import slice_context as sc


class TaskReadings(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.args = fixture(self.root)
        self.job = dict(context=dict(continuity_review=True), review="动作同向｜复核😀",
                        budget=dict(limit=50000, output=100, reserve=100))
        self.tid = "N2D-P10-T01"

    def task(self, job, **kwargs):
        return pc.execute(*self.args, self.tid, "P10", job, **kwargs)

    def test_contained_methods_and_readback(self):
        child = "😀正文\nmethod-ref [0,-1,2]\n" * 3
        middle = "前" + child + "末"
        parent = "总" + middle + child + "尾"
        bodies = [child, middle, parent, parent, child, child, child, "总"]
        methods = [dict(id=str(i), path="b" if i == 5 else "a", anchor=str(i), version=str(i+1),
                        size=len(t), revision=st._snapshot(t)) for i,t in enumerate(bodies)]
        starts = [2, 1, 0, 0, 1+len(middle), 2, len(parent)-1, 0]
        origins = {m["id"]: (m["path"], m["anchor"], m["version"], "raw", start, start+m["size"])
                   for m,start in zip(methods,starts)}
        blocks = sc.method_blocks(methods, bodies, origins)
        self.assertEqual([i for i,b in enumerate(blocks) if b[0]=="method-ref"], [0,1,4])
        self.assertEqual(blocks[0][1][3:], [2,2,len(child)])
        self.assertEqual(blocks[4][1][3:], [2,1+len(middle),len(child)])
        self.assertEqual(sc.restore_methods(methods, blocks, origins), bodies)
        self.assertEqual(sc.method_blocks(methods[:1], bodies[:1], {"0": origins["0"]})[0][2], child)
        self.assertTrue(all(k=="methods" for k,_,_ in sc.method_blocks(methods, bodies, None)))
        for j,off,n in ((-1,2,len(child)),(True,2,len(child)),(0,0,len(child)),(1,1,len(child)),
                        (2,-1,len(child)),(2,2,9999),(2,1+len(middle),len(child)),(8,2,len(child))):
            bad = [("method-ref", blocks[0][1][:3]+[j,off,n], None)] + blocks[1:]
            self.assertRaises(st.Error, sc.restore_methods, methods, bad, origins)
        self.assertRaises(st.Error, sc.restore_methods, methods, blocks[:-1], origins)
        for field,value in ((2,"changed"),(3,"different snapshot")):
            bad = list(origins["0"])
            bad[field] = value
            self.assertRaises(st.Error, sc.method_blocks, methods, bodies, {**origins,"0":tuple(bad)})
        self.assertRaises(st.Error, sc.method_blocks, methods[1:], bodies[1:], origins)
        self.assertRaises(st.Error, sc.method_blocks, [dict(methods[0],revision="forged")]+methods[1:], bodies, origins)

    def test_reference_packaging_and_repeated_batches(self):
        from copy import deepcopy
        child = "甲😀" * 50
        parent = "开" + child + "合"
        bodies = [parent,child]
        methods = [dict(id=str(i),path="a",anchor=str(i),version="1",size=len(t),
                        revision=st._snapshot(t)) for i,t in enumerate(bodies)]
        origins = {m["id"]: ("a",m["id"],"1","source",i,i+len(t))
                   for i,(m,t) in enumerate(zip(methods,bodies))}
        source = "SC000001\n"+"雨"*280+"\nSC000002\n"+"雪"*280
        parts = [dict(kind="scene",id="A",end=2),dict(kind="scene",id="B",end=4)]
        units = {"EP0001":dict(id="EP0001",lines=[1,4],parts=parts)}
        def run(limit):
            return sc.estimate(self.root,source,units,"EP0001","all",methods,[],
                               dict(budget=dict(limit=limit,output=10,reserve=10)),bodies=bodies,
                               identity={},origins=origins)
        v = run(700)
        self.assertEqual(len(v["batches"]),2)
        for text,b in zip(v["readings"],v["batches"]):
            self.assertIn('method-ref ["a","1","1",0,1,100]\n', text)
            self.assertEqual(text.count(child),1)
            self.assertEqual(b["costs"]["methods"],len(parent))
            self.assertEqual(sum(b["costs"].values()),len(text))
            self.assertEqual(b["shared"],len(text)-b["costs"]["script"])
        self.assertEqual(v["repeated_shared"], v["total_input"]-v["slice_input"])
        self.assertEqual(run(100)["batches"][0]["reason"], "共享材料超限")
        self.assertEqual(run(1000)["context_size"],run(999)["context_size"]+1)
        for delta in (0,-1,1):
            b = run(v["batches"][0]["input"]+20+delta)["batches"][0]
            self.assertEqual(b["remaining"],delta)
        for change in (lambda r:r.pop(), lambda r:r.reverse()):
            bad=deepcopy(v)
            change(bad["readings"])
            self.assertRaises(st.Error,sc.consume_readings,bad)
        self.assertEqual(sc.consume_readings(deepcopy(v)),v["readings"])

    def test_exact_boundary(self):
        before = self.task(self.job, planning=True)
        self.assertIn("TASK-INPUT-BUDGET", before["readings"][0])
        self.assertEqual(before["readings"], self.task(self.job)["readings"])
        limit = before["budget"]["slice_input"] + 200
        for delta in (0, -1, 1):
            job = dict(self.job, budget=dict(self.job["budget"], limit=limit+delta))
            result = self.task(job)
            b, = result["budget"]["batches"]
            text, = result["readings"]
            self.assertEqual(b["input"], len(text))
            self.assertEqual(b["remaining"], delta)
            self.assertEqual(sum(b["costs"].values()), len(text))
            self.assertEqual(b["sha256"], hashlib.sha256(text.encode()).hexdigest())
            self.assertIn("动作同向｜复核😀", text)
            self.assertEqual("PART_OVER_LIMIT" in result["failures"], delta < 0)
            if delta < 0:
                self.assertEqual(b["shortfall"], 1)
                self.assertEqual(result["budget_issue"]["gate_id"], "TASK-INPUT-BUDGET")
                self.assertEqual(result["objects"], [])

    def test_stage_and_audit_rebuild_original(self):
        from production_validation import validate_configured
        def save():
            return self.task(self.job, apply=True, preview_id=self.task(self.job)["preview_id"])
        def checks():
            return [c for c in validate_configured(self.args[0],"production","P10",WL)["checks"]
                    if c["id"] == "TASK-INPUT-BUDGET"]
        result = save()
        self.assertFalse(checks())
        p = self.root / "交付" / WL / "分集登记/SC000001.md"
        text = p.read_text(encoding="utf-8")
        self.assertNotIn(result["readings"][0], text)
        self.assertIn("unicode-codepoint-v3", text)
        for old, replacement in ((result["budget"]["batches"][0]["sha256"], "old"),
                                 ("unicode-codepoint-v3", "unicode-codepoint-v2"),
                                 (result["budget"]["method_stamp"], "forged")):
            p.write_text(text.replace(old, replacement), encoding="utf-8")
            self.assertEqual(checks()[0]["diagnostic"]["code"], "INPUT_REPLAY_REQUIRED")
            for args in (self.args, (self.args[0],)):
                issues = audit.audit(*args, phase="P10")["reports"][0]["issues"]
                self.assertIn("INPUT_REPLAY_REQUIRED", [i["code"] for i in issues])
        save()
        self.assertFalse(checks())

    def test_pairs_and_full_read(self):
        md = "# 桥\r\n底色\r\n## 图一\r\n说明\n```text\n动作😀\n```\n## 图二\n邻集专属\n"
        items = [dict(id=i, locator=dict(heading=i,block=0), data={"原文":i}) for i in ("图一","图二")]
        obj = dict(records=items, artifact_id="A", workline=WL, revision="v1",
                   document=dict(path="a.md",sha256=sc.sha(md)))
        raw = json.dumps(obj, indent=2, ensure_ascii=False)
        (self.root/"a.md").write_bytes(md.encode())
        (self.root/"a.json").write_bytes(raw.encode())
        rows = [dict(id=i["id"], reason="本集依据", scope=dict(workline=WL),
                     source_locator=dict(path="a.md", record_path="a.json", artifact_id="A", locator=i["locator"]),
                     version=dict(revision="v1", sha256=sc.sha(md)), record_sha256=sc.sha(raw)) for i in items]
        pair, = sc.originals(self.root, rows)[0]
        loc, body, record = sc.project(pair, rows[:1], [])
        self.assertEqual(body, md.split("## 图二")[0])
        self.assertEqual(json.loads(record)["records"], items[:1])
        self.assertEqual(loc["records"][0][:2], [0,"图一"])
        self.assertRaises(st.Error, sc.project, pair, rows[:1], ["a.json"])
        self.assertEqual(sc.project(pair, rows, ["a.md"])[1:], (md, raw))
        items[1]["locator"] = items[0]["locator"]
        overlap = (*pair[:4], obj, *pair[5:])
        self.assertRaises(st.Error, sc.project, overlap, rows[:1], [])
        self.assertEqual(sc.project(overlap, rows, ["a.md"])[1], md)
        (self.root/"a.md").write_bytes(md.replace("底色","改色").encode())
        self.assertRaises(st.Error, sc.originals, self.root, rows)

    def test_cycle_and_revision(self):
        scope = dict(project="work", workline=WL)
        def row(a):
            return dict(id="same", kind="asset", scope=scope, payload=dict(uses=[]),
                        source_locator=dict(artifact_id=a), version=dict(revision="v1"))
        def ref(a):
            return dict(artifact_id=a, record_id="same", scope=scope, revision="v1")
        a, b = row("a"), row("b")
        a["payload"]["uses"] = [ref("b")]
        result = pc.dependencies([a], [b,a], set())
        self.assertEqual([sc.key(r) for r in result], [sc.key(b),sc.key(a)])
        b["payload"]["uses"] = [ref("a")]
        self.assertRaises(st.Error, pc.dependencies, [a], [a,b], set())
        b["version"]["revision"] = "v2"
        self.assertRaises(st.Error, pc.dependencies, [a], [a,b], set())

    def test_scene_batches_and_repeated_text(self):
        uid = "EP0001"
        source = "SC000001\r\n" + "起身" * 200 + "\nSC000002\n" + "转头" * 200
        cuts = [dict(kind="scene", id="A",end=2),dict(kind="scene",id="B",end=4)]
        units = {uid:dict(id=uid, lines=[1,4], parts=cuts)}
        def run():
            t = "同一句不能删"
            m = dict(path="a",anchor="one",version="1",revision=st._snapshot(t))
            return sc.estimate(self.root,source,units,uid,"all",[m,dict(m,anchor="two")],[],
                               dict(budget=dict(limit=800,output=10,reserve=10)),bodies=[t,t],identity={})
        v = run()
        self.assertEqual([b["parts"] for b in v["batches"]], [["A"],["B"]])
        self.assertEqual(v["total_input"], sum(map(len,v["readings"])))
        self.assertIn("SC000001\r\n", v["readings"][0])
        self.assertTrue(all(t.count("同一句不能删")==2 for t in v["readings"]))
        cuts[0]["end"] = 1
        self.assertRaises(st.Error, run)

    def test_horizontal_revisions_and_opinions(self):
        tid = "N2D-P11-EDIT-T02"
        def row(ident, kind, scene, **fields):
            return dict(id=ident, kind=kind, payload=fields,
                        source_locator=dict(path=f"P11-scenes/line/EP0001/{scene}.md"))
        rows = [row("A", "storyboard", "SC000001", scene_id="SC000001"),
                row("B", "storyboard", "SC000002", scene_id="SC000002"),
                row("prior", "professional_review", "SC000001", task_id="other", findings=[{"finding":"轴线"}]),
                row("closed", "professional_review", "SC000001", task_id="other", findings=[]),
                row("same", "professional_review", "SC000001", task_id=tid, findings=[])]
        job = dict(objects=[dict(id="A")])
        def chosen():
            return [r["id"] for r in pc.budget_inputs(rows,job,tid,"P11")]
        self.assertEqual(chosen(), ["A","prior","same"])
        job["inputs"] = ["B"]
        self.assertEqual(chosen(), ["A","B","prior","same"])
        job["inputs"] = ["EP0002"]
        self.assertRaises(st.Error, chosen)

    def test_hidden_board_uses_same_order(self):
        import test_audit_return_scope as returns
        from production_resources import index, ROOT
        case = returns.AuditReturns()
        self.addCleanup(case.doCleanups)
        case.setUp()
        tid = "N2D-P10-T04"
        entry = index(ROOT, "task-definitions.json", "tasks")[tid]
        context = {k:v[0] for k,v in entry.get("context_choices",{}).items()}
        context.update(scene_fused=True, standing_white=False, empty_white=False, scene_design=True)
        unit = returns.UNIT
        def run(state):
            data, root, rows, _ = returns.records(case.t.config, returns.WL, state_override=state)
            source = st.read_script(root, data)
            units = {unit:dict(id=unit, range="all", lines=[1,len(source["content"].splitlines())])}
            return pc.measure(root,data,state,source,units,unit,returns.WL,tid,"P10",rows,
                              dict(self.job,context=context),"")[-1]
        stage = run(case.view())
        self.assertIn("p11-board", stage["readings"][0])
        self.assertEqual(stage, run(case.t.state))
