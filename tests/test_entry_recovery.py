"""Real paired records and entry-specific P10 recovery across two delivery units."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from test_p12_deliverable_contract import build_white, ref, write_pair, _mutate_pair, WL, run_cli
from production_compile import compile_registered
from production_project import records
from production_recovery import handoff, resume
from production_records import validate_placement, require_matching_white, match_entries
from production_state import Error
from production_storyboard import entry_points
from production_validation import board_plan


class EntryRecovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = self.root/"production-project.json"
        self.path = self.root/"production-state.json"
        self.state = build_white(self.root)
        self.arts = {a["artifact_id"]:a for a in self.state["artifacts"]}
        self.data, _, self.rows, _ = records(self.config,WL)
        self.board = next(r for r in self.rows if r["kind"]=="storyboard")
        self.target = next(r["payload"] for r in self.rows if r["id"]=="SCENE-1-BLOCK")
        self.scene = self.board["payload"]
        self.entry = self.scene["entry_state"]

    def setup_units(self):
        self.state.update(current_phase="P11",current_task="N2D-P11-T04")
        def inventory(obj):
            inv = obj["records"][0]["data"]
            inv.update(scene_ids=["SC000001","SC000002"], unit_ids=["EP0001","EP0002"],
                       scene_unit_map={"SC000001":"EP0001","SC000002":"EP0002"})
            inv["white_block_checks"].append(dict(inv["white_block_checks"][0],scene_id="SC000002"))
        _mutate_pair(self.root,self.arts["p10-inventory"],inventory)
        for art in self.arts.values():
            if art["phase_anchor"] == "N2D-P12":
                saved = json.loads((self.root/art["record_path"]).read_text())["records"]
                art.update(write_pair(self.root, art["artifact_id"], "P12", art["kind"],
                    art["path"].replace("SC000001","EP0001"), saved, (self.root/art["path"]).read_text()))
        a=self.arts["p11-board"]
        rows=json.loads((self.root/a["record_path"]).read_text())["records"]
        md=(self.root/a["path"]).read_text()
        a.update(write_pair(self.root,"p11-board","P11","storyboard","P11-storyboards/line-a/EP0001/SC000001.md",rows,md))
        def second(text):
            return text.replace("SC000001","SC000002").replace("SEG000001","SEG000002").replace("BOARD","SECOND")
        rows=json.loads(second(json.dumps(rows)))
        board=rows[0]["data"]
        for field in ("entry_state","exit_state"):
            board[field]["prop_positions"][0]["position"]="中央木桌东侧"
        md=second(md).replace("图6入口站位","入口账簿移至中央木桌东侧，待补站位")
        b=write_pair(self.root,"p11-next","P11","storyboard","P11-storyboards/line-a/EP0002/SC000002.md",rows,md)
        self.state["artifacts"].append(b)
        self.path.write_text(json.dumps(self.state))
        self.request=dict(upstream_authorized=True,source_task="N2D-P10-T04",original_task="N2D-P11-T04",unit="EP0002",
                          segment_id="SEG000002",source_record="SC000002-SH0001",occurrence=1,
                          completed_boundary="第二集首镜调度已确认")

    def supplement(self, number=7, target_id="EAST"):
        state=json.loads(self.path.read_text())
        arts={a["artifact_id"]:a for a in state["artifacts"]}
        white=arts["p10-white"]
        text=(self.root/white["path"]).read_text()
        block="## 图6"+text.split("## 图6")[-1].split("## 图7")[0]
        new=block.replace("图6",f"图{number}").replace("中央木桌桌面","中央木桌东侧")
        def add_target(obj):
            target=deepcopy(next(r for r in obj["records"] if r["id"]=="SCENE-1-BLOCK"))
            target.update(id=target_id,locator=dict(heading=f"图{number}｜渡口茶棚｜初始站位白模",block=1))
            w=target["data"]["white_block"]
            w.update(state_key="east")
            w["prop_positions"][0]["position"]="中央木桌东侧"
            target["data"]["source_refs"]=[w["scene_ref"],*w["prop_refs"],ref("p10-white","SCENE-1-BLOCK")]
            obj["records"].append(target)
        _mutate_pair(self.root,white,add_target,text+"\n"+new)
        inv=arts["p10-inventory"]
        def register(obj):
            obj["records"][0]["data"]["image_figures"].append(dict(
                figure_number=number,image_target_ref=ref("p10-white",target_id),state="active"))
        _mutate_pair(self.root,inv,register,(self.root/inv["path"]).read_text()+f"\n图{number}｜渡口茶棚｜初始站位白模\n")
        self.path.write_text(json.dumps(state))

    def bind_second(self, result):
        state=json.loads(self.path.read_text())
        art=next(a for a in state["artifacts"] if a["artifact_id"]=="p11-next")
        def compile_scene():
            return compile_registered("storyboard",self.config,WL,"p11-next","SECOND")[0]
        with self.assertRaisesRegex(Error,"登记图7"):
            compile_scene()
        text=(self.root/art["path"]).read_text().replace("待补站位","图7入口站位 r1").replace(
            "调度：林晚", "调度：SEG000002 第1次入口，账簿位于中央木桌东侧，图7 r1。林晚")
        def bind(obj):
            obj["records"][0]["data"]["segment_plan"][0]["spans"][0]["entry_ref"]=result["entry"]["ref"]
        _mutate_pair(self.root,art,bind,text)
        self.path.write_text(json.dumps(state))
        actual=compile_scene()
        self.assertEqual(actual["entries"][0]["figure_number"],7)
        self.assertIn("图7入口站位",actual["prompt"])
        self.assertNotIn("待补站位",actual["prompt"])

    def consume_second(self):
        state=json.loads(self.path.read_text())
        def adapt(value):
            for old,new in (("SC000001","SC000002"),("SEG000001","SEG000002"),
                            ("SEG-PLAN","NEXT-PLAN"),("BOARD","SECOND"),("p11-board","p11-next"),
                            ("p12-video","p12-next"),("p12-wiring","p12-link"),("p12-previs","p12-board"),
                            ("SE-S0","SE-B0"),("SCENE-1-BLOCK","EAST"),("图6","图7"),("@图片6","@图片7"),
                            ("账簿在桌面中央","账簿在中央木桌东侧"),("账册合拢在桌面","账册合拢在桌面东侧")):
                value=value.replace(old,new)
            return value
        for a in self.arts.values():
            if a["phase_anchor"]!="N2D-P12":
                continue
            rows=json.loads(adapt((self.root/a["record_path"]).read_text()))["records"]
            for row in rows:
                for slot in row["data"].get("reference_plan",[]):
                    if slot.get("figure_number")==6:
                        slot["figure_number"]=7
            text=adapt((self.root/a["path"]).read_text())
            state["artifacts"].append(write_pair(self.root,adapt(a["artifact_id"]),"P12",a["kind"],
                                                 a["path"].replace("EP0001","EP0002"),rows,text))
        from test_p12_deliverable_contract import bind_fixture
        bind_fixture(self.root,state)
        self.path.write_text(json.dumps(state))
        result=compile_registered("video",self.config,WL,"p12-next","SEG000002")[0]
        self.assertEqual(result["p12_contract"]["figure_numbers"],[1,2,3,4,7])
        self.assertIn("@图片7",result["prompt"])
        self.assertNotIn("@图片6",result["prompt"])

    def test_recovery(self):
        self.setup_units()
        def untouched():
            return [(self.root/a[k]).read_bytes() for a in self.state["artifacts"]
                    if "EP0001" in a["path"] or a["phase_anchor"]=="N2D-P12" for k in ("path","record_path")]
        before=untouched()
        with self.assertRaises(Error) as err:
            handoff(self.config,WL,dict(self.request,upstream_authorized=False))
        self.assertEqual(err.exception.code,"UPSTREAM_AUTHORIZATION_REQUIRED")
        out=handoff(self.config,WL,self.request)
        self.assertEqual(out["entry"]["action"],"supplement")
        self.assertIn("n2d-p10-tpl-white-block",out["assembled_resources"]["N2D-P10-T04"])
        ident=out["recovery"]["recovery_id"]
        def finish():
            return resume(self.config,WL,ident,upstream_complete=True,impact_reviewed=True)
        with self.assertRaises(Error) as caught:
            finish()
        self.assertEqual(caught.exception.code,"WHITE_BLOCK_REQUIRED")
        self.supplement()
        result=finish()
        self.assertEqual(result["active_task"]["task"],"N2D-P11-T04")
        self.assertEqual(result["resume_locator"]["shot_ref"],"SC000002-SH0001")
        self.assertEqual(result["entry"]["figure_number"],7)
        self.bind_second(result)
        self.consume_second()
        self.assertEqual(before,untouched())
        self.assertEqual(compile_registered("video",self.config,WL,"p12-video","SEG000001")[0]["p12_contract"]["figure_numbers"],[1,2,3,4,6])
        with self.assertRaises(Error):
            finish()

    def source_units(self, task_id, *, keep_video=False):
        self.setup_units()
        self.state.update(current_task=task_id, current_phase=task_id[4:7])
        if not keep_video:
            self.state["artifacts"] = [a for a in self.state["artifacts"] if a["phase_anchor"] != "N2D-P12"]

        def migrate(obj):
            board = obj["records"][0]["data"]
            board["source_intents"] = board.pop("segment_plan")[0]["intents"]
            board.pop("model_key")

        for art in self.state["artifacts"]:
            if art["kind"] == "storyboard":
                text = (self.root / art["path"]).read_text()
                _mutate_pair(self.root, art, migrate, "\n".join(
                    line for line in text.splitlines() if not line.startswith(("段意图 ", "段落镜 "))) + "\n")
        self.path.write_text(json.dumps(self.state))
        self.request.update(original_task=task_id)
        self.request.pop("segment_id")
        self.request.pop("occurrence")
        return next(a for a in self.state["artifacts"] if a["artifact_id"] == "p11-next")

    def check_source_recovery(self, task_id):
        from production_project import affected
        art = self.source_units(task_id)
        original = {p: p.read_bytes() for a in self.state["artifacts"] if a["kind"] == "storyboard"
                    for p in (self.root / a["path"], self.root / a["record_path"])}
        old = self.arts["p10-white"]
        def compile_scene():
            return compile_registered("storyboard", self.config, WL, "p11-next", "SECOND")[0]

        with self.assertRaises(Error) as error:
            compile_scene()
        self.assertEqual(error.exception.code, "WHITE_BLOCK_REQUIRED")
        out = handoff(self.config, WL, self.request)
        locator = out["resume_locator"]
        self.assertEqual((locator["unit"], locator["scene_id"], locator["shot_ref"]),
                         ("EP0002", "SC000002", "SC000002-SH0001"))
        self.assertEqual(locator["phase_refs"], ["PH1", "PH2"])
        self.assertEqual(locator["revision"], art["revision"])
        self.assertEqual(locator["completed_boundary"], self.request["completed_boundary"])
        self.assertFalse({"segment_id", "occurrence"} & locator.keys())
        self.assertEqual(out["entry"]["action"], "supplement")
        token = out["recovery"]["recovery_id"]
        def finish(**flags):
            return resume(self.config, WL, token, **dict(
                {"upstream_complete": True, "impact_reviewed": True}, **flags))

        for flags, code in [({}, "WHITE_BLOCK_REQUIRED"), (dict(upstream_complete=False),
                            "UPSTREAM_COMPLETION_REQUIRED"), (dict(impact_reviewed=False), "IMPACT_REVIEW_REQUIRED")]:
            pending = self.path.read_bytes()
            with self.assertRaises(Error) as error:
                finish(**flags)
            self.assertEqual(error.exception.code, code)
            self.assertEqual(pending, self.path.read_bytes())
        self.supplement()
        impact = affected(self.config, WL, old["artifact_id"], old["revision"], old["sha256"])
        self.assertIn("EAST", [r["id"] for r in impact["records"]])
        result = finish()
        self.assertEqual(result["resume_locator"], locator)
        self.assertEqual(result["active_task"]["task"], task_id)
        self.assertEqual(result["entry"]["figure_number"], 7)
        self.assertEqual(result["entry"]["ref"]["record_id"], "EAST")
        self.assertTrue(all(p.read_bytes() == content for p, content in original.items()))
        with self.assertRaisesRegex(Error, "登记图7"):
            compile_scene()
        state = json.loads(self.path.read_text())
        board = next(a for a in state["artifacts"] if a["artifact_id"] == "p11-next")
        text = (self.root / board["path"]).read_text().replace("待补站位", "图7入口站位 r1")
        _mutate_pair(self.root, board, md_text=text)
        self.path.write_text(json.dumps(state))
        actual = compile_scene()
        self.assertEqual(actual["entries"][0]["figure_number"], 7)
        self.assertIn("图7入口站位", actual["prompt"])
        with self.assertRaises(Error):
            finish()

    def test_source_design_recovery(self):
        self.check_source_recovery("N2D-P11-T04")

    def test_basis_does_not_move_white_block_return_point(self):
        from production_state import with_basis
        tid = "N2D-P11-T05"
        self.source_units(tid)
        original = handoff(self.config, WL, self.request)["resume_locator"]
        state = with_basis(self.state, WL, "EP0002", "", [dict(task=tid, context={})])
        self.path.write_text(json.dumps(state))
        current = handoff(self.config, WL, self.request)["resume_locator"]
        self.assertEqual(original, current)
        self.assertEqual(current["shot_ref"], "SC000002-SH0001")

    def test_source_review_recovery(self):
        self.check_source_recovery("N2D-P11-T05")

    def test_source_rejects_wrong_identity_and_reuse(self):
        self.source_units("N2D-P11-T04")
        before = self.path.read_bytes()
        for change in (dict(segment_id="SEG000002"), dict(occurrence=1), dict(unit="EP0001"),
                       dict(scene_id="SC000001"), dict(phase_refs=["PH3"]), dict(revision="stale"),
                       dict(source_record="SC000002-SH9999"), dict(upstream_authorized=False),
                       dict(workline="other"), dict(start_ms=1200)):
            with self.subTest(change=change), self.assertRaises(Error):
                handoff(self.config, WL, dict(self.request, **change))
            self.assertEqual(before, self.path.read_bytes())
        with self.assertRaisesRegex(Error, "已有匹配目标"):
            handoff(self.config, WL, dict(self.request, unit="EP0001", source_record="SC000001-SH0001"))
        self.assertEqual(before, self.path.read_bytes())

        next(p for p in self.state["phases"] if p["phase"] == "P10").update(
            lifecycle="accepted", review_status="accepted")
        self.path.write_text(json.dumps(self.state))
        before = self.path.read_bytes()
        with self.assertRaises(Error) as error:
            handoff(self.config, WL, self.request)
        self.assertEqual(error.exception.code, "ACCEPTED_STATE_CHANGED")
        self.assertEqual(before, self.path.read_bytes())

    def test_source_adjacent_state(self):
        art = self.source_units("N2D-P11-T04")

        def change(obj):
            data = obj["records"][0]["data"]
            data["entry_state"]["prop_positions"][0]["position"] = "中央木桌桌面"
            data["state_events"] = [dict(id="shift", story_order=1, instance_ref="PROP-1-T",
                shot_or_phase_ref=dict(kind="shot", id="SC000002-SH0001"),
                changes={"position": {"from": "中央木桌桌面", "to": "中央木桌东侧"}})]

        _mutate_pair(self.root, art, change)
        self.path.write_text(json.dumps(self.state))
        out = handoff(self.config, WL, dict(self.request, source_record="SC000002-SH0002"))
        self.assertEqual([e["action"] for e in out["checked_entries"]], ["reuse", "supplement"])
        self.supplement()
        result = resume(self.config, WL, out["recovery"]["recovery_id"],
                        upstream_complete=True, impact_reviewed=True)
        self.assertEqual([(e["shot_ref"], e["figure_number"]) for e in result["checked_entries"]],
                         [("SC000002-SH0001", 6), ("SC000002-SH0002", 7)])

    def test_execution_occurrence_recovery(self):
        from production_video import plan_revision
        self.source_units("N2D-P12-T03", keep_video=True)
        from test_production_acceptance_gates_728 import user_decision
        config = json.loads(self.config.read_text())
        config["scope"]["authorization_note"] = "approved"
        config["production_spec"]["video_model"] = dict(
            model_key="seedance25", source="default_execution_path",
            policy_ref="seedance25-v1", authorization_id="grant")
        self.config.write_text(json.dumps(config))
        self.state["decisions"].append(user_decision(
            "grant", "authorization", "approved", {"project": config["production_project_id"]}))

        def timed(obj):
            data = obj["records"][0]["data"]
            # The transfer has finished before the 3700 ms resumption.
            data["ordered_shots"][0]["resume_ms"] = [3700]
            data["state_events"] = [dict(
                id="shift", story_order=1, instance_ref="PROP-1-T", at_ms=3699,
                shot_or_phase_ref=dict(kind="shot", id="SC000001-SH0001"),
                changes={"position": {"from": "中央木桌桌面", "to": "中央木桌东侧"}})]
        _mutate_pair(self.root, self.arts["p11-board"], timed)
        self.path.write_text(json.dumps(self.state))
        self.supplement()
        state = json.loads(self.path.read_text())
        arts = {a["artifact_id"]: a for a in state["artifacts"]}
        # The existing east-side reference belongs only to EP0002.
        _mutate_pair(self.root, arts["p10-white"],
                     lambda obj: obj["records"][-1]["data"].update(unit_ids=["EP0002"]))
        east = ref("p10-white", "EAST")
        def wire(obj):
            slots = obj["records"][0]["data"]["reference_plan"]
            slots.append(dict(slots[-1], ref=east, figure_number=7))
        _mutate_pair(self.root, arts["p12-wiring"], wire)
        board = dict(self.board, version=dict(revision=arts["p11-board"]["revision"],
                                             sha256=arts["p11-board"]["sha256"]))
        old = self.scene["segment_plan"][0]

        def split(obj):
            p = obj["records"][0]["data"]
            p.update({k: old[k] for k in ("order", "strategy", "cut", "entry", "exit", "intents")})
            spans = p["ordered_spans"]
            first = spans[0]
            first["handoff"] = "推至东侧后接下半镜"
            second = deepcopy(first)
            second.update(span_id="SP1B", phase_refs=["PH2"])
            first["phase_refs"] = ["PH1"]
            for key in ("source_interval", "local_interval"):
                first[key]["end_ms"] = second[key]["start_ms"] = 3700
            spans.insert(1, second)
            p["white_block_checks"].append(dict(p["white_block_checks"][0],
                entry_span_id="SP1B", entry_white_ref=east))
            p["plan_revision"] = plan_revision([board], p["model_key"], [spans])

        _mutate_pair(self.root, arts["p12-video"], split)
        self.path.write_text(json.dumps(state))
        request = dict(self.request, unit="EP0001", source_record="SC000001-SH0001",
                       segment_id="SEG000001", occurrence=2, completed_boundary="推至桌东")
        before = self.path.read_bytes()
        for change in (dict(segment_id="SEG000002"), dict(occurrence=1), dict(occurrence=3),
                       dict(occurrence=None), dict(revision="stale")):
            with self.subTest(change=change), self.assertRaises(Error):
                handoff(self.config, WL, dict(request, **change))
            self.assertEqual(before, self.path.read_bytes())
        out = handoff(self.config, WL, request)
        self.assertEqual(out["entry"]["start_ms"], 3700)
        self.supplement(number=8, target_id="EAST-1")
        result = resume(self.config, WL, out["recovery"]["recovery_id"],
                        upstream_complete=True, impact_reviewed=True)
        self.assertEqual([(e["occurrence"], e["figure_number"]) for e in result["checked_entries"]],
                         [(1, 6), (2, 8)])
        self.assertEqual(result["resume_locator"]["phase_refs"], ["PH2"])
        self.assertEqual(result["active_task"]["task"], "N2D-P12-T03")

    def test_reset_clock_matches_director_and_keeps_action_after_entry(self):
        from production_records import white_state_at
        from production_storyboard import _director_states
        from production_contract import director_review_key
        first, second = self.scene["ordered_shots"][:2]
        a, b = first["shot_id"], second["shot_id"]
        end = first["duration_budget_ms"]
        old = self.entry["occupants"][0]["pose"]
        new = deepcopy(self.entry)
        new["geometry_revision"] = "g2"
        new["scene_ref"]["record_id"] = "OTHER"
        new["occupants"].pop()
        new["occupants"][0].update(pose="门内站定", occlusion="右臂在门后")
        reset = dict(shot_ref=b, at_ms=0, from_shot=a, reason="转入内室", entry_state=new,
                     departed=["CHAR-2"], joined=[], carried_props=["PROP-1-T"])
        self.scene["blocking_resets"] = [reset]
        second["blocking_entry"] = deepcopy(new)
        def event(key, order, t, before, after):
            return dict(id=f"evt{order}", story_order=order, instance_ref="CHAR-1", at_ms=t,
                        shot_or_phase_ref=dict(kind="shot", id=key),
                        changes={"pose":{"from":before, "to":after}})
        self.scene["state_events"] = [event(a,1,end,old,"起身"), event(b,2,0,"门内站定","伸手")]
        def project(key=b, ms=0):
            return white_state_at(self.scene, dict(shot_ref=key,source_interval=dict(start_ms=ms)))
        def review():
            return director_review_key(self.root, [self.board], self.rows, self.state)
        source = review()
        self.assertEqual(project(a,end)["occupants"][0]["pose"], "起身")
        self.assertEqual(project()["occupants"][0]["pose"], "门内站定")
        self.assertEqual(project(b,1)["occupants"][0]["pose"], "伸手")
        snapshots, _ = _director_states(self.scene, {a:[], b:[]})
        self.assertEqual(snapshots[b,0]["instances"]["CHAR-1"], project()["occupants"][0])
        self.assertNotIn("CHAR-2", snapshots[b,0]["instances"])
        self.assertEqual(snapshots[b,0]["geometry_revision"], "g2")
        self.assertEqual(snapshots[a,end]["instances"]["CHAR-1"]["pose"], "起身")
        new["occupants"].append(deepcopy(self.entry["occupants"][1]))
        self.assertNotEqual(review(), source)
        with self.assertRaises(Error) as caught:
            project()
        self.assertEqual(caught.exception.diagnostic["evidence"], dict(shot_ref=b,at_ms=0))
        self.assertEqual(caught.exception.diagnostic["actual"], ["CHAR-2"])
        new["occupants"].pop()
        self.scene["blocking_resets"].clear()
        with self.assertRaisesRegex(Error, "blocking_entry"):
            project()
        self.scene["blocking_resets"] = [reset,reset]
        with self.assertRaisesRegex(Error, "重复换入"):
            project()
        self.scene["blocking_resets"].pop()
        self.scene["state_events"].append(event(b,3,0,"伸手","收回"))
        with self.assertRaisesRegex(Error, "写入冲突"):
            project(b,1)
        self.scene["state_events"].pop()
        with self.assertRaisesRegex(Error, "缺时点"):
            del reset["at_ms"]
            project()
        reset["at_ms"] = 0
        self.assertEqual(review(),source)
        self.assertEqual(project()["occupants"], new["occupants"])

    def test_reset_is_not_a_second_layout_or_later_action(self):
        from production_records import white_state_at
        shot = self.scene["ordered_shots"][0]
        key = shot["shot_id"]
        placement = deepcopy(self.entry)
        placement.update(geometry_revision="g2")
        placement["occupants"][0]["occlusion"] = "柱后只露右肩"
        reset = dict(shot_ref=key, at_ms=2400, from_shot=key, reason="遮幅后换位", entry_state=placement,
                     departed=[], joined=[], carried_props=["PROP-1-T"])
        self.scene["blocking_resets"] = [reset]
        def read(at):
            return white_state_at(self.scene, dict(shot_ref=key,source_interval=dict(start_ms=at)))
        self.assertNotIn("occlusion", read(2399)["occupants"][0])
        self.assertEqual(read(2400)["occupants"][0]["occlusion"],"柱后只露右肩")
        target = deepcopy(self.target)
        target["white_block"].update(read(2400), geometry_revision="g1")
        with self.assertRaisesRegex(Error, "geometry_revision") as mismatch:
            require_matching_white(read(2400), target, shot=key, at=2400)
        diag = mismatch.exception.diagnostic
        self.assertEqual((diag["evidence"]["at_ms"], diag["actual"], diag["limit"]), (2400, "g2", "g1"))
        reset["from_shot"] = "future"
        with self.assertRaisesRegex(Error, "from_shot"):
            read(2400)
        reset["from_shot"] = key
        placement["occupants"][0]["location_anchors"][0] = "不存在的门"
        with self.assertRaisesRegex(Error, "地标"):
            read(2400)
        placement["occupants"][0]["location_anchors"][0] = "中央木桌"
        placement["prop_positions"][0]["holder_ref"] = placement["occupants"][1]["identity_ref"]
        with self.assertRaisesRegex(Error, "持有者"):
            read(2400)
        placement["prop_positions"][0]["holder_ref"] = None
        shot.update(entry_white_ref=ref("white","A"), entry_layout_ref=ref("layout","B"))
        seg = self.scene["segment_plan"][0]
        with self.assertRaisesRegex(Error, "混用"):
            list(entry_points([self.board], {seg["id"]:seg}, "EP0001",
                              source_only=True))

    def test_reissue_changed_source_and_require_image_evidence(self):
        from unittest.mock import patch
        self.source_units("N2D-P11-T04")
        old = handoff(self.config, WL, self.request)
        token = old["recovery"]["recovery_id"]
        state = json.loads(self.path.read_text())
        art = next(a for a in state["artifacts"] if a["artifact_id"]=="p11-next")
        text = (self.root/art["path"]).read_text().replace("待补站位","待补站位，核清门边遮挡")
        _mutate_pair(self.root, art, md_text=text)
        self.path.write_text(json.dumps(state))
        def finish(ident):
            return resume(self.config, WL, ident, upstream_complete=True, impact_reviewed=True)
        before = self.path.read_bytes()
        with self.assertRaisesRegex(Error,"源镜已变"):
            finish(token)
        with self.assertRaises(Error):
            handoff(self.config, WL, dict(self.request, replace_recovery_id=token, unit="EP0001"))
        self.assertEqual(before, self.path.read_bytes())
        updated = handoff(self.config, WL, dict(self.request, replace_recovery_id=token))
        current = updated["recovery"]["recovery_id"]
        self.assertNotEqual(current, token)
        self.assertEqual(updated["controls"]["state"]["prop_positions"][0]["position"],"中央木桌东侧")
        self.supplement()
        with self.assertRaises(Error):
            finish(token)
        def damaged(*args, **kwargs):
            image, meta = compile_registered(*args, **kwargs)
            image["sources"] = []
            return image, meta
        with patch("production_compile.compile_registered", side_effect=damaged), self.assertRaisesRegex(Error,"图源"):
            finish(current)
        result = finish(current)
        self.assertEqual(result["active_task"]["task"], self.request["original_task"])
        self.assertEqual(result["image_evidence"]["source"]["record_id"], "EAST")
        self.assertEqual(result["image_evidence"]["review"]["figure_number"], 7)
        self.assertEqual(len(result["image_evidence"]["markers"]),2)

    def test_timed_entries(self):
        seg=self.scene["segment_plan"][0]
        first=seg["spans"][0]
        first.update(end_ms=3700,handoff="接稳后换手")
        seg["spans"].insert(1,dict(first,start_ms=3700,end_ms=5000,phase_refs=["PH2"]))
        old=self.entry["occupants"][0]
        self.scene["state_events"]=[dict(id="stand",instance_ref="CHAR-1",story_order=1,
             shot_or_phase_ref=dict(kind="shot",id=first["shot_ref"]),at_ms=3700,
             changes={"pose":{"from":old["pose"],"to":"站姿"}})]
        def check():
            return board_plan(self.data,self.state,self.rows,self.board)[1]["entries"]
        self.assertEqual([(e["occurrence"],e["action"]) for e in check()],[(1,"reuse"),(2,"supplement")])
        event=self.scene["state_events"][0]
        event["changes"]={"gaze_target":{"from":"北侧门","to":"木桌"}}
        self.assertEqual(len(check()),1)
        event["changes"]={"facing":{"from":"北侧门","to":"西窗"}}
        self.assertEqual(check()[1]["state"]["occupants"][0]["facing"],"西窗")
        event.pop("at_ms")
        with self.assertRaises(Error) as caught:
            check()
        self.assertEqual(caught.exception.code,"WHITE_STATE_ENTRY_UNVERIFIED")
        event["shot_or_phase_ref"]=dict(kind="phase",id="PH1")
        self.assertEqual(check()[1]["start_ms"],3700)

    def test_geometry_and_identity(self):
        def action():
            return board_plan(self.data,self.state,self.rows,self.board)[1]["entries"][0]["action"]
        self.assertEqual(action(),"reuse")
        self.entry["geometry_anchors"].append("新隔墙")
        self.assertEqual(action(),"rebuild_geometry")
        self.entry["geometry_anchors"].pop()
        actor=self.entry["occupants"][0]
        actor["location_anchors"]=["北侧门","西窗"]
        self.assertEqual(action(),"supplement")
        actor["location_anchors"]=["中央木桌","西窗"]
        actor["occlusion"]="被隔扇遮住右臂"
        self.assertEqual(action(),"supplement")
        actor.pop("occlusion")
        actor["gaze_target"]="门外"
        self.assertEqual(action(),"reuse")
        self.target["white_block"]["occupants"][0]["marker_carrier"]="色座"
        self.assertEqual(action(),"reuse")
        actor["marker_carrier"]="身体"
        self.assertEqual(action(),"supplement")

    def test_transfer(self):
        a,b=self.entry["occupants"]
        prop=self.entry["prop_positions"][0]
        r=prop["prop_ref"]
        prop.update(holder_ref=a["identity_ref"],position="手中",hand="右手")
        a["held_prop_refs"]=[r]
        seg=self.scene["segment_plan"][0]
        def points():
            return list(entry_points([self.board],{seg["id"]:seg},"SC000001"))
        self.assertEqual(len(points()),1)
        for i,(who,fields) in enumerate([("CHAR-1",dict(held_prop_refs=([r],[]))),
                                          ("CHAR-2",dict(held_prop_refs=([],[r]))),
                                          ("PROP-1-T",dict(holder_ref=(a["identity_ref"],b["identity_ref"]),hand=("右手","左手")))]):
            self.scene["state_events"].append(dict(instance_ref=who,story_order=i,
                shot_or_phase_ref=dict(kind="shot",id="SC000001-SH0001"),
                changes={k:{"from":v[0],"to":v[1]} for k,v in fields.items()}))
        old,new=points()
        self.assertEqual(old["state"]["prop_positions"][0]["hand"],"右手")
        self.assertEqual(new["state"]["prop_positions"][0]["holder_ref"],b["identity_ref"])
        target=deepcopy(self.target)
        target["white_block"].update(deepcopy(new["state"]))
        target["white_block"]["prop_positions"][0]["hand"]="右手"
        with self.assertRaises(Error):
            require_matching_white(new["state"],target)
        target["white_block"]["prop_positions"][0]["hand"]="左手"
        require_matching_white(new["state"],target)
        self.scene["state_events"].pop()
        with self.assertRaises(Error):
            points()

    def test_group_and_color(self):
        from production_records import validate_links
        w=self.target["white_block"]
        self.rows=[r for r in self.rows if r["kind"]!="generation_segment"]
        a,b=w["occupants"]
        a.update(group_count=3,region="西")
        b.update(region="东",marker_carrier="色座")
        w.update(region_counts={"西":3,"东":1},total_count=4)
        validate_placement(w,target=True)
        with self.assertRaisesRegex(Error,"group_count"):
            validate_links(self.rows,WL)
        a["group_count"]=2
        with self.assertRaisesRegex(Error,"region_counts"):
            validate_placement(w,target=True)
        a["group_count"]=3
        actor=next(r for r in self.rows if r["id"]=="CHAR-1")
        actor["payload"]["category"]="extras"
        for r in self.rows:
            if r["kind"]=="image_target" and r["payload"]["asset_id"]=="CHAR-1":
                r["payload"]["category"]="extras"
        validate_links(self.rows,WL)
        b["marker_carrier"]="未指定"
        with self.assertRaisesRegex(Error,"marker_carrier"):
            validate_placement(w,target=True)

    def test_different_scene_color(self):
        from production_records import validate_links
        def duplicate(key):
            record=deepcopy(next(r for r in self.rows if r["id"]==key))
            record["id"]+="-OTHER"
            self.rows.append(record)
            link=ref(record["source_locator"]["artifact_id"],record["id"])
            inv=next(r["payload"] for r in self.rows if r["kind"]=="inventory")
            inv["image_figures"].append(dict(figure_number=len(inv["image_figures"])+1,image_target_ref=link,state="active"))
            return record["payload"].get("white_block"),link
        _,scene=duplicate("SCENE-1-T")
        empty,base=duplicate("SCENE-1-EMPTY")
        empty["scene_ref"]=scene
        w,_=duplicate("SCENE-1-BLOCK")
        w.update(scene_ref=scene,base_white_ref=base)
        w["occupants"][0]["marker_color"]="绿色"
        with self.assertRaises(Error) as err:
            validate_links(self.rows,WL)
        self.assertEqual(err.exception.code,"WHITE_BLOCK_COLOR_CHANGED")
        w["occupants"][0]["marker_color"]="青色"
        validate_links(self.rows,WL)

    def test_cli_resume(self):
        self.setup_units()
        req=self.root/"request.json"
        self.state.update(current_phase="P12",current_task="N2D-P12-T01")
        self.path.write_text(json.dumps(self.state))
        self.request.update(original_task="N2D-P12-T01")
        def cli(action,*opts):
            result=run_cli("project",action,"--workline",WL,"--config",self.config,*opts)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            return json.loads(result.stdout)["result"]
        req.write_text(json.dumps(self.request))
        out=cli("handoff","--input",req)
        self.supplement()
        result=cli("resume","--id",out["recovery"]["recovery_id"],"--upstream-complete","--impact-reviewed")
        self.assertEqual(result["active_task"]["task"],"N2D-P12-T01")
        self.bind_second(result)
        self.consume_second()
        self.assertEqual(result["resume_locator"]["completed_boundary"],self.request["completed_boundary"])

    def test_fused_and_unit_scope(self):
        self.scene["white_block_check"]["scene_scheme"]="fused"
        def select():
            return board_plan(self.data,self.state,self.rows,self.board)[1]["entries"][0]
        self.assertNotIn("ref",select())
        layout=self.target.pop("white_block")
        self.target.update(template_id="SCENE-FUSED",scene_layout=layout)
        layout.update(geometry_revision="g1",materials="木柱",lighting="门口天光")
        self.entry.update(geometry_revision="g1")
        self.assertEqual(select()["figure_number"],6)
        self.target["unit_ids"]=["EP0002"]
        self.assertNotIn("ref",select())
        self.target.pop("unit_ids")
        self.entry.update(geometry_revision="g2")
        self.assertEqual(select()["action"],"rebuild_geometry")
        self.entry.update(geometry_revision="g1")
        self.assertEqual(select()["action"],"reuse")

    def test_isolated_resources(self):
        import shutil
        from production_resources import task,skills_dir
        for name in ("storyboard-director","storyboard-development","visual-asset-prompt-design"):
            shutil.copytree(skills_dir()/name,self.root/"skills"/name)
        def read():
            result=task("N2D-P11-T04",root=self.root,context={"storyboard_artifact":False})
            return next(r["content"] for r in result["resources"] if r["id"]=="n2d-p11-world-state-contract")
        original=read()
        self.assertIn("实际入口与回补",original)
        path=self.root/"skills/storyboard-development/references/world-state-contract.md"
        source=path.read_bytes()
        path.unlink()
        with self.assertRaises(Error):
            read()
        path.write_bytes(source)
        self.assertEqual(read(),original)

    def test_original_and_wrong_scope(self):
        self.setup_units()
        start=self.path.read_bytes()
        for correction in (dict(unit="EP0001"),dict(source_record="SC000001-SH0001"),
                           dict(occurrence=2),dict(segment_id="SEG000001")):
            with self.assertRaises(Error):
                handoff(self.config,WL,dict(self.request,**correction))
            self.assertEqual(start,self.path.read_bytes())
        out=handoff(self.config,WL,self.request)
        self.supplement()
        state=json.loads(self.path.read_text())
        art=next(a for a in state["artifacts"] if a["artifact_id"]=="p10-white")
        original=(self.root/art["path"]).read_text()
        def update(text):
            _mutate_pair(self.root,art,md_text=text)
            self.path.write_text(json.dumps(state))
        def finish():
            return resume(self.config,WL,out["recovery"]["recovery_id"],upstream_complete=True,impact_reviewed=True)
        update(original.replace("青色人偶","紫色人偶",1))
        with self.assertRaises(Error) as caught:
            finish()
        self.assertEqual(caught.exception.code,"RECOVERY_SCOPE_MISMATCH")
        update(original.replace("中央木桌东侧","中央木桌西侧"))
        with self.assertRaisesRegex(Error,"position"):
            finish()
        update(original.split("## 图7")[0]+"## 图7｜渡口茶棚｜初始站位白模\n\n```text\n待补\n```\n")
        with self.assertRaises(Error):
            finish()
        update(original)
        self.assertEqual(finish()["entry"]["figure_number"],7)

    def test_adjacent_entries_rechecked(self):
        self.setup_units()
        state=json.loads(self.path.read_text())
        source=next(a for a in state["artifacts"] if a["artifact_id"]=="p11-next")
        def change(obj):
            data=obj["records"][0]["data"]
            data["entry_state"]["prop_positions"][0]["position"]="中央木桌桌面"
            data["state_events"]=[dict(id="shift",story_order=1,instance_ref="PROP-1-T",
                shot_or_phase_ref=dict(kind="shot",id="SC000002-SH0001"),
                changes={"position":{"from":"中央木桌桌面","to":"中央木桌东侧"}})]
            first=data["segment_plan"][0]
            next_seg=deepcopy(first)
            next_seg.update(id="SEG000003",order=2,entry="账簿移至东侧",handoff="停在桌东，位置保持",
                            spans=[first["spans"].pop()])
            first["exit"]=next_seg["entry"]
            for seg,i,excerpts in [(first,0,["认出来人","转向北门","固定保留门口","脚步停下","收步时切近"]),
                                   (next_seg,1,["回避","停在桌东","观察周砚","衣料轻响","留0.4秒静默"])]:
                for link,excerpt in zip(seg["intents"].values(),excerpts):
                    link.update(shot_ref=data["ordered_shots"][i]["shot_id"],excerpt=excerpt,reason="观察"+excerpt)
            data["segment_plan"].append(next_seg)
        from test_n2d_p12_integration import with_intents
        before=json.loads((self.root/source["record_path"]).read_text())
        change(before)
        text=(self.root/source["path"]).read_text().replace("入口账簿移至中央木桌东侧，待补站位","图6入口站位")
        text=text.replace("开口时松手","开口时把账簿推到桌东后松手")
        text=text.replace("调度：周砚","调度：图7账簿停在中央木桌东侧，周砚")
        text=text.replace("借雨转移话题","借雨回避追问")
        _mutate_pair(self.root,source,change,with_intents(text,before["records"][0]["data"]["segment_plan"]))
        self.path.write_text(json.dumps(state))
        out=handoff(self.config,WL,dict(self.request,source_record="SC000002-SH0002",segment_id="SEG000003"))
        self.assertEqual([e["action"] for e in out["checked_entries"]],["reuse","supplement"])
        self.supplement()
        returned=resume(self.config,WL,out["recovery"]["recovery_id"],upstream_complete=True,impact_reviewed=True)
        self.assertEqual([(e["segment_id"],e["figure_number"]) for e in returned["checked_entries"]],
                         [("SEG000002",6),("SEG000003",7)])
        compiled=compile_registered("storyboard",self.config,WL,"p11-next","SECOND")[0]
        self.assertEqual(compiled["entries"],returned["checked_entries"])


class VoiceReturnTests(unittest.TestCase):
    def test_baseline_returns_only_to_original_task(self):
        from test_production_audit import episode_project, read, save, UNITS, pair, rec
        from production_state import read_script
        path, _ = episode_project(self)
        root = path.parent
        file = root / "production-state.json"
        state = read(file)
        state.update(workline=WL, status="in_progress", current_phase="P11", current_task="N2D-P11-T01")
        req = dict(original_task=state["current_task"], unit=UNITS[0], source_task="N2D-P13-T01",
                   completed_boundary="SC000001 开口之前", speaker_id="甲", upstream_authorized=True)
        save(file, state)
        with self.assertRaises(Error):
            handoff(path, WL, req)
        for phase in state["phases"]:
            phase.update(lifecycle="pending", review_status="not_started")
        save(file, state)
        result = handoff(path, WL, req)
        rid = result["recovery"]["recovery_id"]
        def back():
            return resume(path, WL, rid, upstream_complete=True, impact_reviewed=True)
        with self.assertRaises(Error):
            back()
        current = read(file)
        self.assertEqual(current["current_task"], "N2D-P13-T01")
        script = read_script(root, read(path))
        ref = dict(scope=dict(project="demo"), artifact_id="script-input", record_id="SCRIPT",
                   revision=script["revision"], sha256=script["sha256"])
        loc = dict(heading="VOICE-A", block=1)
        voice = rec("VOICE-A", "voice_profile", dict(speaker_id="甲", speaker_kind="narrator",
                    character_ref=None, script_ref=ref, voice_state="baseline", audio_refs=[],
                    description_locator=loc, lock_locator=loc))
        art = next(a for a in current["artifacts"] if a["path"].endswith("/voice-profiles.md"))
        items = read(root/art["record_path"])["records"]
        art.update(pair(root, "P13", "audio_editing_plan", art["artifact_id"], "voice-profiles.md",
                        items+[voice], prompt_text={"VOICE-A":"甲低声，语气克制"}))
        save(file, current)
        restored = back()
        self.assertEqual(restored["active_task"]["task"], req["original_task"])
        self.assertEqual(restored["resume_locator"], req["completed_boundary"])
        self.assertEqual(read(file)["phases"], state["phases"])
        with self.assertRaises(Error):
            back()
