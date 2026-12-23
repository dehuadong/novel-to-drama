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
        for old,new in (("观察周砚","看着桌面"),("主重音总算","主重音来了"),("林晚停住手","林晚转身")):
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
