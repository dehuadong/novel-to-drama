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
            self.assertIn("segment_plan",resources["n2d-p11-m07"])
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
