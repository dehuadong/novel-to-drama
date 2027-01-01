"""Exercise the production unit from P11 text through the P12 registered reader."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from test_production_acceptance_gates_728 import user_decision
from test_n2d_p12_integration import cup_plan
from test_p12_deliverable_contract import build, board_md, WL
from production_compile import compile_registered
from production_decisions import board_scope, board_duties
from production_project import records
from production_resources import task
from production_state import Error
from production_storyboard import segment_plan
from production_video import compare_plan


class BoardPlanTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.state = build(self.root)
        self.path = self.root/"production-project.json"
        self.data, _, rows, _ = records(self.path, WL)
        self.board = next(r for r in rows if r["kind"] == "storyboard")
        self.video = next(r for r in rows if r["kind"] == "generation_segment")
        self.unit = "SC000001"
        self.scope = dict(self.board["scope"],phase="P11")
        self.state["decisions"] = [user_decision("text","storyboard_artifact",False,self.scope)]
        self.state["phases"][1]["revision"] = "r1"

    def test_board_scope(self):
        def read():
            return board_scope(self.data,self.state,WL)
        self.assertTrue(read()["final_previs"])
        decision = self.state["decisions"][0]
        decision["value"] = dict(storyboard_artifact=False,final_previs=False)
        self.assertFalse(read()["final_previs"])
        decision["value"] = None
        self.assertEqual(read()["status"],"NEEDS_DECISION")
        decision["value"] = False
        decision["scope"]["revision"] = "old"
        self.assertEqual(read()["status"],"NEEDS_DECISION")
        decision["scope"]["revision"] = "r1"
        self.assertEqual(read()["status"],"READY")
        decision["evidence"] = "继续"
        self.assertEqual(read()["status"],"NEEDS_DECISION")
        decision["source"] = "agent"
        with self.assertRaises(Error):
            read()
        self.state["decisions"] = []
        self.assertIsNone(read()["production"])

    def test_unit_override_and_transition(self):
        decision = self.state["decisions"][0]
        decision["value"] = dict(storyboard_artifact=True,basis="user_confirmed",
                                 selections=[dict(selection_kind="production",scope_refs=[dict(kind="shot",id="S")])])
        local = user_decision("local","storyboard_artifact",dict(storyboard_artifact=False),
                              dict(self.scope,unit=self.unit),"2026-12-21T00:00:00Z")
        self.state["decisions"].append(local)
        self.assertEqual(board_scope(self.data,self.state,WL,self.unit)["status"],"NEEDS_DECISION")
        local["value"]["overrides"]="text"
        self.assertFalse(board_scope(self.data,self.state,WL,self.unit)["production"])
        self.assertTrue(board_scope(self.data,self.state,WL,"EP0002")["production"])
        out = task("N2D-P11-T04", project_config=self.data, state=self.state,
                   decisions=self.state["decisions"], decision_scope=dict(workline=WL, unit=self.unit))
        self.assertNotIn("n2d-p11-m08", [r["id"] for r in out["resources"]])
        self.state["decisions"].pop()
        seg = cup_plan([0,6000])[0]
        seg.update(scene_type="纯过渡",max_in_frame=1,exemptions=[dict(kind="production",owner="导演",
                   reason="单镜过渡",basis="转场",revision=seg["revision"],segment=seg["id"],unit=self.unit)])
        def duties():
            return board_duties(self.data,self.state,WL,self.unit,seg,[self.unit])
        self.assertFalse(duties()["production"])
        self.assertTrue(duties()["final_previs"])
        seg["scene_type"]="重场"
        with self.assertRaises(Error):
            duties()
        seg["scene_type"]="纯过渡"
        decision["value"]["required_segments"]=[seg["id"]]
        with self.assertRaises(Error):
            duties()

    def test_board_plan(self):
        def check():
            return segment_plan([self.board],30000,unit=self.unit)
        self.assertEqual(check()["narrative_ms"],10000)
        plan = self.board["payload"]["segment_plan"]
        original = deepcopy(plan)
        for damage in (lambda:plan.clear(), lambda:plan[0]["spans"].pop(),
                       lambda:plan[0]["spans"][0].update(start_ms=1),
                       lambda:plan[0]["spans"][1].update(phase_refs=["PH1"]),
                       lambda:plan[0]["intents"].pop("核心动机"),
                       lambda:plan[0].update(revision="r0")):
            damage()
            with self.assertRaises(Error):
                check()
            plan[:] = deepcopy(original)
            self.assertEqual(check()["narrative_ms"],10000)
        with self.assertRaises(Error):
            segment_plan([self.board],9999)
        with self.assertRaisesRegex(Error,"时长"):
            segment_plan([self.board],None)

    def test_split_overlap_and_recovery(self):
        data = self.board["payload"]
        data["ordered_shots"] = [dict(data["ordered_shots"][0],duration_budget_ms=12000,
                                      phase_ids=["PHASE-001"],speech=[])]
        plan = data["segment_plan"] = cup_plan([0,6000,12000])
        for seg in plan:
            seg["revision"]="r1"
        def check(grants=()):
            return segment_plan([self.board],7000,unit=self.unit,decisions=grants)
        self.assertEqual(check()["narrative_ms"],12000)
        span = plan[1]["spans"][0]
        span.update(start_ms=5000,decision_id="overlap",purpose="匹配切点")
        with self.assertRaisesRegex(Error,"overlap"):
            check()
        grant = user_decision("overlap","segment_overlap",dict(shot_ref=span["shot_ref"],
                   start_ms=5000,end_ms=6000,purpose="匹配切点"),
                   dict(self.scope,unit=self.unit,segment=plan[1]["id"],revision="r1"))
        self.assertEqual(check([grant])["narrative_ms"],12000)
        plan[1]["entry"]="错手"
        with self.assertRaisesRegex(Error,"handoff"):
            check([grant])
        plan[1]["entry"]=plan[0]["exit"]
        data["ordered_shots"][0]["speech"]=[dict(start_ms=4900,end_ms=6700)]
        with self.assertRaisesRegex(Error,"不得切断发声"):
            check([grant])
        data["ordered_shots"][0]["speech"]=[]
        self.assertEqual(check([grant])["narrative_ms"],12000)

    def test_cross_scene(self):
        second = deepcopy(self.board)
        second["id"]="NEXT"
        second["source_locator"]["artifact_id"]="next-scene"
        data=second["payload"]
        data["scene_id"]="SC000002"
        data["ordered_shots"]=[dict(data["ordered_shots"][0],shot_id="SC000002-SH0001")]
        data["segment_plan"]=[]
        seg=self.board["payload"]["segment_plan"][0]
        span=dict(seg["spans"][0],shot_ref="SC000002-SH0001")
        seg["spans"].append(span)
        with self.assertRaisesRegex(Error,"board_ref"):
            segment_plan([self.board,second],30000)
        span["board_ref"]=dict(scope=second["scope"],artifact_id="next-scene",record_id="NEXT",revision="r1")
        self.assertEqual(segment_plan([self.board,second],30000)["narrative_ms"],15000)
        data["segment_plan"].append(seg)
        with self.assertRaises(Error):
            segment_plan([self.board,second],30000)

    def test_relationship_warning(self):
        data=self.board["payload"]
        seg=data["segment_plan"][0]
        def check():
            return segment_plan([self.board],30000)["notices"]
        for i in range(3,7):
            key=f"SC000001-SH{i:04}"
            data["ordered_shots"].append(dict(data["ordered_shots"][0],shot_id=key))
            seg["spans"].append(dict(seg["spans"][0],shot_ref=key))
            if i==5:
                self.assertFalse(check())
        self.assertEqual(check()[0]["status"],"WARN")
        seg["exception"]="远程通话"
        with self.assertRaises(Error):
            check()
        seg["basis"]="第六镜接通异地电话"
        self.assertFalse(check())
        del seg["exception"]
        data["ordered_shots"][1]["relation"]="过肩反打"
        self.assertFalse(check())
        data["ordered_shots"][0].pop("present")
        with self.assertRaises(Error) as caught:
            check()
        self.assertEqual(caught.exception.code,"BOARD_PLAN_UNKNOWN")

    def test_board_consumption(self):
        video=self.video["payload"]
        plan=segment_plan([self.board],30000)
        original=deepcopy(video)
        for damage in (lambda:video.update(plan_revision="r0"),
                       lambda:video["ordered_spans"].reverse(),
                       lambda:video["ordered_spans"][0]["source_interval"].update(end_ms=4999)):
            damage()
            with self.assertRaises(Error) as caught:
                compare_plan(video,self.video["id"],plan)
            self.assertEqual(caught.exception.code,"BOARD_PLAN_MISMATCH")
            video.update(deepcopy(original))
            compare_plan(video,self.video["id"],plan)

    def test_registered_recovery(self):
        from test_p12_deliverable_contract import _mutate_pair
        board=next(a for a in self.state["artifacts"] if a["kind"]=="storyboard")
        def compile_scene():
            return compile_registered("storyboard",self.path,WL,"p11-board","BOARD")[0]["prompt"]
        def change(text):
            _mutate_pair(self.root,board,md_text=text)
            (self.root/"production-state.json").write_text(json.dumps(self.state))
        text=(self.root/board["path"]).read_text()
        for old,new in (("保留疑问","无"),("·声音","·调度"),("观察周砚","看着桌面"),("主重音总算","主重音来了"),("林晚停住手","林晚转身")):
            change(text.replace(old,new))
            with self.assertRaises(Error):
                compile_scene()
            change(text)
            self.assertIn(board_md().strip(),compile_scene())

    def test_real_assembly(self):
        for enabled in (False, True):
            value = dict(storyboard_artifact=True,basis="user_confirmed",selections=[dict(
                selection_kind="production",scope_refs=[dict(kind="shot",id="SC000001-SH0001")])]) if enabled else False
            self.state["decisions"][0]["value"]=value
            out=task("N2D-P11-T04",project_config=self.data,state=self.state,decisions=self.state["decisions"],
                     decision_scope=dict(workline=WL))
            resources={r["id"]:r["content"] for r in out["resources"]}
            self.assertIn("source_intents",resources["n2d-p11-m07"])
            self.assertIn("resume_ms",resources["n2d-p11-m07"])
            self.assertNotIn("生成唯一段计划",resources["n2d-p11-t04"])
            self.assertIn("final_previs",resources["n2d-p11-board-scope"])
            self.assertEqual("n2d-p11-m08" in resources,enabled)

    def test_six_shot_dialogue_in_scene(self):
        from production_storyboard import storyboard_body, verify_plan_text
        data = self.board["payload"]
        seg = data["segment_plan"][0]
        text, footer = board_md().split("段落镜 ")
        beats = [
            ("追问","林晚","账册呢。","账册","周砚按住封皮","林晚向右伸手"),
            ("掩饰","周砚","淋湿了。","湿","林晚缩回手","周砚把账册移向右侧"),
            ("逼问","林晚","那是什么。","那","周砚屏息","林晚指向封皮下的红印"),
            ("松口","周砚","是欠条。","欠条","林晚垂下手","周砚翻开封皮")]
        for i,(beat,who,quote,stress,reaction,blocking) in enumerate(beats,3):
            key = f"SC000001-SH{i:04}"
            title = key+"｜"+beat
            shot = dict(data["ordered_shots"][1], shot_id=key, locator=dict(heading=title,block=0),
                        phase_ids=[f"PH{i+1}"],speech=[dict(quote=quote,stress=stress,reaction=reaction,
                                                            start_ms=500,end_ms=2100)])
            data["ordered_shots"].append(shot)
            seg["spans"].append(dict(seg["spans"][1], shot_ref=key, phase_refs=shot["phase_ids"]))
            text += f"""## {title}
时间预算：5秒，估算，相位PH{i+1}
叙事任务：{who}{beat}。
摄影：中景，50毫米，桌南平视，固定观察双手。
构图：林晚在左，周砚在右，封皮居中。
调度：{blocking}。
表演与动作：{who}换气后开口，{reaction}。
光影：门光映在纸上。
声音：雨声转弱。
台词：{who}：“{quote}”（主重音{stress}）
剪辑：{reaction}后停一拍。
"""
        seg.update(exit="封皮打开，林晚垂手",cut="听清欠条后停一拍")
        seg["intents"]["段缝"].update(shot_ref=key,excerpt="垂下手后停一拍",reason="欠条揭晓后留白")
        text = (text+"段落镜 "+footer).replace("保留疑问","欠条揭晓后留白").replace(
            "段缝：SC000001-SH0002","段缝：SC000001-SH0006").replace("账册合拢未触碰","封皮翻开")
        def review(source):
            bodies = {}
            storyboard_body(source, self.board, bodies=bodies)
            plan = segment_plan([self.board],30000)
            verify_plan_text([self.board],plan,bodies)
            return plan["notices"]
        self.assertEqual(review(text)[0]["code"],"BOARD_RELATION_MISSING")
        seg.update(exception="远程通话",basis="相隔两地")
        with self.assertRaisesRegex(Error,"basis"):
            review(text)
        del seg["exception"],seg["basis"]
        data["ordered_shots"][2]["relation"]="双人同框"
        with self.assertRaisesRegex(Error,"relation"):
            review(text)
        resolved=text.replace("构图：林晚在左","构图：双人同框，林晚在左",1)
        self.assertEqual(review(resolved),[])
        with self.assertRaisesRegex(Error,"stress/reaction"):
            review(resolved.replace("主重音雨","主重音不能").replace("主重音不能）\n剪辑","主重音雨）\n剪辑"))
        self.assertFalse(review(resolved))

    def test_isolated_assembly(self):
        import shutil
        from production_resources import skills_dir
        for name in ("storyboard-director","storyboard-development","visual-asset-prompt-design"):
            shutil.copytree(skills_dir()/name, self.root/"skills"/name)
        def assemble():
            return task("N2D-P11-T04",root=self.root,context={"storyboard_artifact":False})
        target=self.root/"skills/storyboard-development/references/storyboard-and-state-templates.md"
        expected=assemble()["resources"]
        content=target.read_bytes()
        target.unlink()
        with self.assertRaises(Error):
            assemble()
        target.write_bytes(content)
        self.assertEqual(assemble()["resources"],expected)

    def test_replan_at_new_cut_requires_fresh_video(self):
        data = self.board["payload"]
        data["ordered_shots"] = [dict(data["ordered_shots"][0], duration_budget_ms=12000,
                                      phase_ids=["PHASE-001"], speech=[])]
        def rebuild(cut, version):
            self.board["version"]["revision"] = version
            data["segment_plan"] = cup_plan([0, cut, 12000])
            for seg in data["segment_plan"]:
                seg["revision"] = version
            return segment_plan([self.board], 7000, unit=self.unit)["segments"]
        def mapping(seg):
            span = seg["spans"][0]
            return dict(plan_revision=seg["revision"],ordered_spans=[dict(
                shot_ref=span["shot_ref"],phase_refs=span["phase_refs"],
                source_interval=dict(start_ms=span["start_ms"],end_ms=span["end_ms"]))])
        old = rebuild(6000,"r1")
        fresh = rebuild(5400,"r2")
        self.assertEqual(fresh["SEG000001"]["exit"],fresh["SEG000002"]["entry"])
        self.assertNotEqual(old["SEG000002"]["entry"],fresh["SEG000002"]["entry"])
        for sid in old:
            stale = mapping(old[sid])
            with self.assertRaisesRegex(Error,"ordered_spans"):
                compare_plan(stale,sid,dict(segments=fresh))
            compare_plan(mapping(fresh[sid]),sid,dict(segments=fresh))

    def test_paired_source_and_video(self):
        from test_p12_deliverable_contract import P12DeliverableContractTests
        fixture = P12DeliverableContractTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        def video():
            return fixture.compile_video()["result"]["prompt"]
        prompt = video()
        self.assertIn("右手悬停在账簿上方",prompt)
        self.assertIn("林晚停住手",prompt)
        self.assertNotIn("段意图",prompt)
        shots = self.board["payload"]["ordered_shots"]
        events = [r["payload"] for r in records(self.path, WL)[2] if r["kind"] == "sound_event"]
        self.assertEqual([(event["interval"]["start_ms"],event["interval"]["end_ms"]) for event in events],
                         [(i*5000+e["start_ms"],i*5000+e["end_ms"]) for i,s in enumerate(shots) for e in s["speech"]])
        def revise(revision):
            fixture.rewrite("p12-video",mutate=lambda obj:obj["records"][0]["data"].update(plan_revision=revision))
        revise("r0")
        self.assertEqual(fixture.compile_video(1)["diagnostics"][0]["code"],"BOARD_PLAN_MISMATCH")
        revise("r1")
        self.assertEqual(video(),prompt)

    def source(self, lengths):
        source = deepcopy(self.board)
        p = source["payload"]
        intents = p.pop("segment_plan")[0]["intents"]
        p["source_intents"] = intents
        first = p["ordered_shots"][0]
        p["ordered_shots"] = [dict(first, shot_id=f"SC000001-SH{i:04}", duration_budget_ms=duration,
                                   speech=[], phase_ids=[f"phase-{i}"]) for i,duration in enumerate(lengths,1)]
        for link in intents.values():
            link.update(shot_ref=first["shot_id"])
        return source

    def test_director_global_paths_and_frozen_choices(self):
        from production_storyboard import director_plan
        def solve(b, *decisions):
            return director_plan([b], self.unit, revision="r1", decisions=decisions)
        board = self.source([24000,27000,17000])
        plan = solve(board)
        self.assertEqual(plan["boundaries"], [24000,51000,68000])
        board["payload"]["video_model"] = "changed"
        self.assertEqual(solve(board), plan)
        board["payload"]["ordered_shots"][0]["keep_next"] = True
        with self.assertRaises(Error) as caught:
            solve(board)
        self.assertEqual(caught.exception.diagnostic["field"], "unit_interval")
        board = self.source([6000]*4)
        domain = dict(self.scope, unit=self.unit, revision="r1")
        budget = user_decision("d","director_budget_ms",12000,domain)
        first = board["payload"]["ordered_shots"][0]
        first.update(cut_after=True, cut_basis="揭示结束")
        plan = solve(board,budget)
        self.assertEqual(plan["boundaries"], [6000,12000,24000])
        freeze = user_decision("f","director_boundaries",[12000,24000],
                               dict(domain,revision=plan["source_revision"]))
        self.assertEqual(solve(board,budget,freeze)["boundaries"], [12000,24000])
        del first["cut_basis"]
        self.assertEqual(solve(board,budget)["boundaries"], [12000,24000])
        budget["scope"] = dict(domain,unit="EP0002")
        self.assertEqual(solve(board,budget)["budget_ms"], 30000)

    def test_director_long_take_event_intersections_and_reuse(self):
        from production_storyboard import director_plan
        board = self.source([42000])
        p = board["payload"]
        shot, = p["ordered_shots"]
        def solve(*decisions):
            return director_plan([board], self.unit, revision="r1", decisions=decisions)
        with self.assertRaises(Error):
            solve()
        proof = dict(basis="前景遮满",action="仍前行",focus="门框",motion="匀速",sound="脚步延续",constraint="不回起点")
        shot.update(resume_ms=[23000],resume_evidence={"23000":proof},phase_ids=["跟","遮","出"])
        self.assertIsNone(solve()["director_revision"])
        shot["phase_windows"] = [dict(phase_ref=k,start_ms=a,end_ms=b) for k,a,b in
                                 [("跟",0,22000),("遮",21500,24000),("出",24000,42000)]]
        p["entry_state"] = dict(instances=dict(lamp=dict(lit=False)))
        p["state_events"] = [dict(id="ignite",at_ms=23000,story_order=1,instance_ref="lamp",
            shot_or_phase_ref=dict(kind="phase",id="遮"),changes=dict(lit={"from":False,"to":True}))]
        for field in ("protected","speech"):
            shot[field] = [dict(start_ms=21000,end_ms=24000)]
            with self.assertRaises(Error):
                solve()
            shot[field][0]["end_ms"] = 23000
            self.assertEqual(solve()["boundaries"], [23000,42000])
            shot[field] = []
        one,two = solve()["scenes"][self.unit]["director_segments"]
        self.assertEqual(one["exit"],two["entry"])
        self.assertFalse(one["exit"]["instances"]["lamp"]["lit"])
        self.assertTrue(two["exit"]["instances"]["lamp"]["lit"])
        self.assertEqual([s["ordered_spans"][0]["event_refs"] for s in (one,two)], [[],["ignite"]])
        self.assertEqual([s["ordered_spans"][0]["phase_refs"] for s in (one,two)], [["跟","遮"],["遮","出"]])
        shot["resume_ms"].insert(0,22000)
        shot["resume_evidence"]["22000"] = proof
        grant = user_decision("reuse","segment_overlap",dict(shot_ref=shot["shot_id"],start_ms=22000,
            end_ms=23000,purpose="遮挡匹配"),dict(self.scope,unit=self.unit,revision="r1",segment="SEG000002"))
        self.assertEqual((solve(grant)["cost_ms"],solve()["cost_ms"]), (43000,42000))
        self.assertEqual(len(p["ordered_shots"]),1)
        shot["phase_ids"] = []
        with self.assertRaises(Error):
            solve()

    def test_director_cross_scene_ownership(self):
        from production_storyboard import director_plan
        a = self.source([4000])
        b = json.loads(json.dumps(a).replace("SC000001","SC000002"))
        def solve():
            return director_plan([a,b],"EP0001",revision="r1")
        self.assertEqual(solve()["boundaries"], [4000,8000])
        a["payload"]["cross_scene"] = dict(next_scene="SC000002",basis="同一运动延续")
        result = solve()["scenes"]
        self.assertEqual(result["SC000002"]["director_refs"], [dict(owner=self.unit,id="SEG000001")])
        span = result[self.unit]["director_segments"][0]["ordered_spans"][1]
        self.assertEqual(span["board_ref"]["record_id"],b["id"])
        old = solve()["director_revision"]
        b["version"]["revision"] = "rebound"
        new = solve()
        self.assertEqual(new["director_revision"], old)
        spans = new["scenes"][self.unit]["director_segments"][0]["ordered_spans"]
        self.assertEqual(spans[1]["board_ref"]["revision"], "rebound")
        a["payload"]["cross_scene"]["separate_basis"] = "时间跳跃"
        self.assertEqual(solve()["boundaries"], [4000,8000])
        b["payload"]["unit"]="EP0002"
        with self.assertRaises(Error):
            solve()

    def test_director_source_roundtrip_and_dependency_identity(self):
        from production_contract import director_review_key
        from production_storyboard import registered_director_plan
        board = self.source([4000, 2000])
        deps = [dict(scope=board["scope"], artifact_id="upstream", record_id=k, revision="r1")
                for k in ("light", "prop")]
        board["payload"]["uses"] = deps

        def versions(b, rows=()):
            key = director_review_key(self.root, [b], rows, self.state)
            plan = registered_director_plan(self.root, self.data, self.state, self.unit, [b], review_key=key)
            return key, plan["director_revision"]

        expected = versions(board)
        memory = deepcopy(board)
        data = memory["data"] = memory.pop("payload")
        memory["uses"] = data.pop("uses")
        for field in ("id", "kind"):
            self.assertEqual(data.pop(field), memory[field])
        memory["uses"].reverse()
        self.assertEqual(versions(memory), expected)
        reread = json.loads(json.dumps(board, sort_keys=True))
        reread["payload"]["uses"].append(deps[0])
        self.assertEqual(versions(reread), expected)
        for name, value in (("id", "wrong"), ("kind", "asset"), ("uses", []),
                            ("locator", {"heading":"wrong"})):
            with self.subTest(name=name), self.assertRaises(Error):
                versions(dict(memory, data=dict(data, **{name:value})))
        del memory["uses"]
        with self.assertRaisesRegex(Error, "uses"):
            versions(memory)
        for change in (lambda p: p.update(uses=[]),
                       lambda p: p["uses"][0].update(revision="r2"),
                       lambda p: p["ordered_shots"].reverse(),
                       lambda p: p["ordered_shots"][0].update(professional_refs=[{"excerpt":"回身"}])):
            other = deepcopy(board)
            change(other["payload"])
            self.assertTrue(all(a != b for a,b in zip(expected, versions(other))))
        board["payload"].update(model_key="other", video_model={"mode":"other"})
        board["version"]["revision"] = "r2"
        self.state["phases"][1]["revision"] = "r2"
        self.assertEqual(versions(board), expected)
        panel = dict(id="cell", kind="panel", scope=board["scope"], version=dict(revision="r1",sha256="a"),
                     source_locator=dict(path="panels/SC000001/a.md", artifact_id="previs",locator={}),
                     payload=dict(selection_kind="director_previs", uses=[], key_ms=250))
        before = versions(board, [panel])
        panel["payload"]["key_ms"] += 1
        self.assertTrue(all(a != b for a,b in zip(before, versions(board, [panel]))))
        link = dict(scope=board["scope"], record_id=board["id"], revision="r2",
                    artifact_id=board["source_locator"]["artifact_id"])
        panel["payload"]["uses"] = [link]
        bound = versions(board, [panel])
        board["version"]["revision"] = "r3"
        self.assertNotEqual(versions(board, [panel]), bound)
        link["revision"] = "r3"
        self.assertEqual(versions(board, [panel]), bound)
        panel["payload"]["selection_kind"] = "production"
        self.assertEqual(versions(board, [panel]), expected)

    def test_director_appendix_only_and_parent_verification(self):
        from production_contract import director_review_key
        from production_records import digest
        from production_storyboard import DIRECTOR_HEADING, director_footer, registered_director_plan
        board = self.source([4000, 3000])
        path = self.root / board["source_locator"]["path"]
        body = path.read_text().rstrip() + "\n\n~~~\n" + DIRECTOR_HEADING + "\n~~~\n台词：且慢"

        def publish(text):
            path.write_bytes(text.encode())
            board["version"]["sha256"] = digest(path.read_bytes())
            return director_review_key(self.root, [board], [], self.state)

        def plan(key, verify=False):
            return registered_director_plan(self.root, self.data, self.state, self.unit, [board],
                                            review_key=key, verify=verify)

        key = publish(body)
        result = plan(key)
        out = result["scenes"][self.unit]
        for segment in out["director_segments"]:
            segment["review"] = dict(reason="镜末",inherit="承接视线",change="转身",
                                     interface="视线匹配",risk="避免反轴")
        board["payload"].update(deepcopy(out))
        board["version"]["revision"] = "r3"
        self.state["phases"][1]["revision"] = "r3"
        footer = "\n\n" + DIRECTOR_HEADING + "\n\n" + director_footer(out) + "\n"
        self.assertEqual(publish(body + footer), key)
        self.assertEqual(plan(key, True)["director_revision"], result["director_revision"])
        self.assertNotEqual(publish(body.replace("且慢","且住") + footer), key)
        for text in (body + footer + "伪造正文", body + footer*2, body + "\n" + DIRECTOR_HEADING + "\n正文"):
            with self.assertRaisesRegex(Error, "heading"):
                publish(text)
        self.assertEqual(publish(body + footer), key)
        for name, value in (("budget_ms", 1), ("director_refs", [{"owner":"other"}]),
                            ("director_revision","old")):
            board["payload"][name] = value
            with self.assertRaisesRegex(Error, "heading" if name != "director_revision" else name):
                plan(key, True)
            board["payload"][name] = out[name]
        self.state["decisions"].append(user_decision("budget", "director_budget_ms", 5000,
                                      dict(self.scope, unit=self.unit, revision="r3")))
        self.assertEqual(publish(body + footer), key)
        self.assertNotEqual(plan(key)["director_revision"], result["director_revision"])
        with self.assertRaises(Error):
            plan(key, True)
        self.state["decisions"].pop()
        self.assertEqual(plan(key, True)["director_revision"], result["director_revision"])

    def test_director_basis_rejects_changed_review_key(self):
        from production_contract import has_director_review, import_facts
        tid = "N2D-P11-T05"
        ledger = (f"\n### {tid} · 复验 · OBJECTS_CHECKED · t\n"
                  '复算输入 · {"context":{},"review":"复核镜序"}\n'
                  "专业依据与回补 · 复核镜序\n导演源镜复核 · same\n")
        facts, _, problems = import_facts(ledger, {tid}, [])
        self.assertFalse(problems)
        self.assertTrue(has_director_review("", "same", facts))
        self.assertFalse(has_director_review(ledger, "changed", facts))
        self.assertFalse(has_director_review(ledger, "same", []))
        self.assertFalse(has_director_review("", "same", [dict(task=tid, director="same")]))
        self.assertTrue(has_director_review(ledger, "same"))
        failed = ledger.replace("OBJECTS_CHECKED", "BLOCKED")
        self.assertFalse(has_director_review(failed, "same"))
        self.assertFalse(has_director_review("", "same", import_facts(failed, {tid}, [])[0]))

    def test_director_receipts_draft_and_withdrawal(self):
        import audit_contract as audit
        import production_contract as contract
        from production_storyboard import DIRECTOR_HEADING, director_footer
        from production_validation import video_release_checks
        from test_p11_panel_delivery_files import PlannedPanels
        from test_p12_deliverable_contract import _mutate_pair
        t = PlannedPanels()
        t.setUp()
        self.addCleanup(t.doCleanups)
        data = t.director_fixture()
        uid, project = "SC000001", data["production_project_id"]
        args = (t.fixture.config, WL, uid)
        decisions = t.state["decisions"]
        scope = dict(project=project, workline=WL)
        decisions.append(user_decision("none", "storyboard_extras", [], dict(scope,phase="P11",revision="r2")))
        for key,value in [("authorization",data["scope"]["authorization_note"]),("scope","all")]:
            if not any(d["key"] == key for d in decisions):
                decisions.append(user_decision(key,key,value,dict(project=project)))
        decisions.append(user_decision("units","delivery_units",dict(scope="all",units=[dict(id=uid,range="all")]),
                                       dict(scope,revision=data["script_input"]["revision"])))
        t.save()
        audit.initialize(*args,True,audit.initialize(*args)["preview_id"])
        job = dict(budget=dict(limit=500000,reserve=100,output=100),review="核过视点和逐镜动作",speakers=[])

        def run(task_id, estimate=False, save=False):
            request = (*args,task_id,None,job,estimate)
            result = contract.execute(*request)
            if save:
                self.assertEqual(result["status"], "OBJECTS_CHECKED", result["failures"])
                contract.execute(*request,True,result["preview_id"])
            return result

        run("N2D-P11-T05",save=True)
        scene = run("N2D-P11-T06",True)["director_plan"]["scenes"][uid]
        scene["director_segments"][0]["review"] = dict(reason="全场在预算内",inherit="原场入口",change="按镜序推进",
                                                        interface="场末结束",risk="核对末镜")
        text = (t.root/t.source["path"]).read_text().rstrip()+"\n\n"+DIRECTOR_HEADING+"\n"+director_footer(scene)+"\n"
        t.change(t.source,lambda obj: obj["records"][0]["data"].update(scene),text)
        run("N2D-P11-T06",save=True)
        t.state["phases"][1].update(lifecycle="accepted",review_status="accepted")
        video = next(a for a in t.state["artifacts"] if a["kind"]=="generation_segments")
        t.state["artifacts"] = [a for a in t.state["artifacts"] if a["phase_anchor"]!="N2D-P12"]
        t.save()
        tid = "N2D-P12-T01"
        self.assertEqual(run(tid,True)["diagnostic"]["code"],"NEEDS_DECISION")
        value = dict(model_key="seedance25",mode="全能参考",source="confirmed")
        decisions.append(dict(user_decision("M","video_model",value,dict(scope,unit=uid)),
                              evidence="本集确认 Seedance 2.5 全能参考"))
        t.save()
        estimate = run(tid,True)
        plan = estimate["generation_plan"]
        sid = "SEG000001"
        t.state["artifacts"].append(video)
        heading = plan["titles"][sid]
        header = (t.root/video["path"]).read_text().split("## "+sid)[0].replace("N2D-P12-T05",tid)
        header = header.replace("video-prompt-template.md#N2D-P12-M05","segment-continuity-and-editing.md#N2D-P12-M06")
        doc = header+"\n## "+heading+"\n仅执行映射草稿 [0,26000)\n"

        def put(**changes):
            payload = dict(plan["segments"][sid],execution_draft=True,**changes)
            item = dict(id=sid,kind="generation_segment",uses=[],locator=dict(heading=heading,block=0),data=payload)
            _mutate_pair(t.root,video,lambda obj: obj.update(records=[item]),doc)
            t.save()

        put()
        self.assertIn("TASK_RESOURCE_MISMATCH",str(run(tid)["failures"]))
        job["context"] = dict(execution_boundary=True,unit="SC000002")
        self.assertIn("INVALID_TASK_CONTEXT",str(run(tid)["failures"]))
        job["context"] = dict(execution_boundary=True)
        verified = run(tid,save=True)
        self.assertEqual(verified["context"]["unit"],uid)
        self.assertIn("n2d-p12-m06",[m["id"] for m in verified["methods"]])
        for change in [dict(execution_order=2),dict(plan_revision="exec-stale")]:
            put(**change)
            self.assertEqual(run(tid)["status"],"FAIL")
        put()
        self.assertEqual(run(tid)["status"],"OBJECTS_CHECKED")
        with self.assertRaisesRegex(Error,"草稿"):
            compile_registered("video",args[0],WL,video["artifact_id"],sid)
        checks = video_release_checks(args[0],data,WL,"P12",state=t.state)
        self.assertEqual([c["status"] for c in checks[:2]],["PASS","FAIL"])
        from production_validation import validate_configured
        phase = validate_configured(args[0],"production","P12",WL)
        self.assertTrue(any(c["id"]=="P12_DELIVERY_FILES" and c["status"]!="PASS" for c in phase["checks"]))
        decisions[-1]["value"] = "withdrawn"
        t.save()
        with self.assertRaises(Error) as denied:
            compile_registered("video",args[0],WL,video["artifact_id"],sid)
        self.assertEqual(denied.exception.code,"NEEDS_DECISION")
        self.assertEqual(video_release_checks(args[0],data,WL,"P12",state=t.state)[0]["status"],"FAIL")
        decisions[-1]["value"] = value
        t.save()
        self.assertEqual(run(tid)["status"],"OBJECTS_CHECKED")

    def test_director_projection_capacity_phase_event_and_resume(self):
        from production_storyboard import director_plan
        from production_video import director_execution, verified_execution, plan_generation
        from production_resources import model_capability
        board = self.source([27000])
        p = board["payload"]
        shot, = p["ordered_shots"]
        shot.update(resume_ms=[14000],phase_ids=["追随","遮挡","出巷"],phase_windows=[
            dict(phase_ref=k,start_ms=a,end_ms=b) for k,a,b in
            [("追随",0,13000),("遮挡",12000,17000),("出巷",17000,27000)]],
            resume_evidence={"14000":dict(basis="木柱遮挡",action="向前",focus="门框",
                                        motion="继续右移",sound="脚步不断",constraint="不能回到起点")})
        p.update(entry_state=dict(instances=dict(lamp=dict(lit=False))),state_events=[
            dict(id="ignite",at_ms=16000,story_order=1,instance_ref="lamp",shot_or_phase_ref=dict(kind="phase",id="遮挡"),
                 changes=dict(lit={"from":False,"to":True}))])
        p.update(director_plan([board],self.unit,revision="r1")["scenes"][self.unit])
        original = deepcopy(board)
        def model(seconds):
            from unittest.mock import patch
            from production_resources import resolve_execution_model
            value = dict(model_key="fixture",mode="跟随",source="confirmed")
            scope = dict(project="demo",workline=WL,unit=self.unit)
            grant = user_decision("grant","video_model",value,scope)
            project = dict(production_project_id="demo",script_input=dict(revision="r1"),
                           production_spec=dict(planning_contract="director_segments_v1",aspect_ratio="9:16"))
            caps = model_capability("seedance25")
            caps.update(model_key="fixture",max_duration_seconds=seconds,
                        execution_modes={"跟随":dict(version="1",aspect_ratios=["9:16"])})
            with patch("production_resources.model_capability",return_value=caps):
                return resolve_execution_model(project,[grant],{},WL,unit=self.unit)
        plan = director_execution([board],self.unit,model(15))
        one,two = plan["segments"].values()
        self.assertEqual([one["director_interval"],two["director_interval"]],[[0,14000],[14000,27000]])
        self.assertEqual(one["ordered_spans"][0]["phase_refs"],["追随","遮挡"])
        item, = two["ordered_spans"]
        self.assertEqual(item["events"],[dict(id="ignite",local_ms=2000)])
        self.assertEqual(item["phase_refs"],["遮挡","出巷"])
        self.assertEqual(one["exit"],two["entry"])
        self.assertTrue(two["exit"]["instances"]["lamp"]["lit"])
        self.assertEqual(two["director_segment_ref"]["record_id"],"SEG000001")
        long = director_execution([board],self.unit,model(30))
        self.assertEqual(len(long["segments"]),1)
        self.assertNotEqual(long["plan_revision"],plan["plan_revision"])
        self.assertEqual(board,original)
        with self.assertRaises(Error):
            plan_generation([board],"fixture",15000)
        rows = [dict(id=k,payload=v) for k,v in plan["segments"].items()]
        def verify(values):
            return verified_execution([board],self.unit,model(15),values)
        self.assertTrue(verify(rows)["execution"])
        for changed in (rows[:1],rows[::-1],[rows[0],rows[0]],rows[1:]):
            with self.assertRaises(Error):
                verify(changed)
        for field,value in (("execution_order",1),("director_interval",[13000,27000]),
                            ("director_segment_ref",dict(two["director_segment_ref"],phase="P12")),
                            ("plan_revision","old"),("ordered_spans",one["ordered_spans"])):
            bad = deepcopy(rows)
            bad[1]["payload"][field]=value
            with self.assertRaises(Error):
                verify(bad)
        self.assertTrue(verify(rows)["execution"])
        for field in ("speech","protected"):
            shot[field] = [dict(start_ms=13900,end_ms=14100)]
            with self.assertRaisesRegex(Error,"N2D-P11-T06"):
                director_execution([board],self.unit,model(15))
            shot[field] = []
        self.assertEqual(plan,director_execution([board],self.unit,model(15)))

    def test_director_projection_no_merging_and_measured_refinement(self):
        from production_storyboard import director_plan
        from production_video import director_execution
        from production_resources import model_capability
        board = self.source([14000,13000,14000])
        p = board["payload"]
        p["ordered_shots"][1].update(cut_after=True,cut_basis="转场")
        p.update(director_plan([board],self.unit,revision="r1")["scenes"][self.unit])
        selection = dict(capabilities=dict(model_capability("seedance25"),max_duration_seconds=60),
                         key="fixture",video_model=dict(model_key="fixture",mode="普通",decision_id="m"),
                         adapter_revision="v1",decision_revision="d1")
        def solve(reviews=None):
            return director_execution([board],self.unit,selection,reviews=reviews)
        full = solve()
        self.assertEqual([s["execution_order"] for s in full["segments"].values()],[1,1])
        demand = dict(prompt_characters=9500,reference_counts=dict(image=1,video=0,audio=0))
        review = dict(optimization="合并同一地点的重复说明后仍超限",after_optimization=dict(prompt_characters=15001),
                      windows=[dict(start_ms=a,end_ms=b,requirements=demand) for a,b in [(0,14000),(14000,27000)]])
        split = solve({"SEG000001":review})
        self.assertEqual([s["execution_order"] for s in split["segments"].values()],[1,2,1])
        self.assertNotEqual(full["plan_revision"],split["plan_revision"])
        review["after_optimization"]["prompt_characters"]=15000
        with self.assertRaises(Error):
            solve({"SEG000001":review})
        self.assertEqual(full,solve())

    def test_model_change_preserves_director(self):
        from production_video import plan_generation
        from production_validation import board_plan
        board = self.source([4000,5000,5000,4000,6000])
        frozen = deepcopy(board)
        self.assertEqual(board_plan({}, {}, [board], board)[1]["narrative_ms"],24000)
        versions = set()
        for cap in (15000,10000):
            draft = plan_generation([board],str(cap),cap)
            versions.add(draft["plan_revision"])
            groups = draft["groups"]
            self.assertEqual(len(groups), 2 if cap == 15000 else 3)
            self.assertEqual([s["shot_ref"] for g in groups for s in g],
                             [s["shot_id"] for s in board["payload"]["ordered_shots"]])
            self.assertTrue(all(sum(s["source_interval"]["end_ms"] for s in g)<=cap for g in groups))
        self.assertEqual(len(versions),2)
        self.assertEqual(board,frozen)

    def test_execution_window_permissions_and_stale_revision(self):
        from production_video import plan_generation, execution_plan, plan_revision
        board = self.source([12000])
        p = board["payload"]
        shot = p["ordered_shots"][0]
        shot.update(resume_ms=[5400,6000], present=["甲"])
        def split(t):
            spans = [[dict(shot_ref=shot["shot_id"],span_id=f"S{i}",phase_refs=shot["phase_ids"],
                           source_domain="shot:"+shot["shot_id"],
                           source_interval=dict(domain="shot:"+shot["shot_id"],start_ms=a,end_ms=b),
                           local_interval=dict(domain="segment",start_ms=0,end_ms=b-a),handoff="接稳再松手")]
                     for i,(a,b) in enumerate(((0,t),(t,12000)))]
            rev = plan_revision([board],"m",spans)
            return [dict(id=f"SEG{i:06}",payload=dict(model_key="m",plan_revision=rev,order=i,
                         strategy="续接",cut="落架",entry=str(i),exit=str(i+1),handoff="落架",
                         planned_generation_duration_ms=s[0]["local_interval"]["end_ms"],
                         intents=p["source_intents"],ordered_spans=s)) for i,s in enumerate(spans,1)]
        def verify(videos):
            return execution_plan([board],videos,"m",7000,[],self.unit)
        original = split(6000)
        later = split(5400)
        self.assertEqual(verify(later)["narrative_ms"],12000)
        for sid in verify(later)["segments"]:
            row = next(x for x in original if x["id"] == sid)
            with self.assertRaises(Error):
                compare_plan(row["payload"],sid,verify(later))
        slipped = deepcopy(later)
        slipped[1]["payload"]["ordered_spans"][0]["local_interval"]["start_ms"] = 10
        for bad in (later[:1], later[::-1], original[:1]+later[1:], slipped):
            with self.assertRaises(Error):
                verify(bad)
        for field in ("speech","protected"):
            shot[field] = [dict(start_ms=5300,end_ms=5800)]
            self.assertEqual(plan_generation([board],"m",7000)["groups"][0][0]["source_interval"]["end_ms"],6000)
            with self.assertRaises(Error):
                verify(later)
            verify(original)
            shot[field] = []
        shot["protected"] = [dict(start_ms=5200,end_ms=6200)]
        with self.assertRaisesRegex(Error, "无合法续接"):
            plan_generation([board],"m",7000)
        shot["protected"] = []
        self.assertEqual(verify(original)["narrative_ms"],12000)

    def test_replan_retires_only_versioned_video_duties(self):
        from production_contract import previous_objects
        task_id = "N2D-P12-T01"
        text = """### N2D-P12-T01 · 复验
执行计划版本 · exec-old
| N2D-P12-T01 | 对象 | SEG000003 | generation_segment | 原段 | x | x | x |
| N2D-P12-T01 | 对象 | SE1 | sound_event | 声音 | x | x | x |
### N2D-P12-T01 · 预算
| N2D-P12-T01 | 对象 | SEG000004 | generation_segment | 点名 | x | x | x |
"""
        row = dict(kind="generation_segment", payload=dict(plan_revision="exec-old"))
        self.assertEqual(len(previous_objects(text, task_id, rows=[row])), 3)
        row["payload"]["plan_revision"] = "exec-new"
        self.assertEqual(set(previous_objects(text, task_id, rows=[row])), {"SE1","SEG000004"})
