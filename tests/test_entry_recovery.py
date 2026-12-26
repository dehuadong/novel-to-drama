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

    def supplement(self):
        state=json.loads(self.path.read_text())
        arts={a["artifact_id"]:a for a in state["artifacts"]}
        white=arts["p10-white"]
        text=(self.root/white["path"]).read_text()
        block="## 图6"+text.split("## 图6")[-1]
        new=block.replace("图6","图7").replace("中央木桌桌面","中央木桌东侧")
        def add_target(obj):
            target=deepcopy(obj["records"][-1])
            target.update(id="EAST",locator=dict(heading="图7｜渡口茶棚｜初始站位白模",block=1))
            w=target["data"]["white_block"]
            w.update(state_key="east")
            w["prop_positions"][0]["position"]="中央木桌东侧"
            target["data"]["source_refs"]=[w["scene_ref"],*w["prop_refs"],ref("p10-white","SCENE-1-BLOCK")]
            obj["records"].append(target)
        _mutate_pair(self.root,white,add_target,text+"\n"+new)
        inv=arts["p10-inventory"]
        def register(obj):
            obj["records"][0]["data"]["image_figures"].append(dict(
                figure_number=7,image_target_ref=ref("p10-white","EAST"),state="active"))
        _mutate_pair(self.root,inv,register,(self.root/inv["path"]).read_text()+"\n图7｜渡口茶棚｜初始站位白模\n")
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


class FirstEntry(unittest.TestCase):
    """Start without any registered scene, segment or standing image."""

    def test_rebind_distinguishes_verified_derivation_from_facts(self):
        from production_rebind import comparable, preserve_sources
        source = ref("p11-board","BOARD")
        pin = dict(source=source, methods_sha256="old", state_version="g1")
        check = dict(scene_id="SC000001", director_basis=pin)
        rows = [dict(id="inv", kind="inventory", data=dict(white_block_checks=[check]), uses=[source])]
        candidate = deepcopy(rows)
        new = candidate[0]["data"]["white_block_checks"][0]["director_basis"]
        new["source"]["revision"] = "r2"
        new["methods_sha256"] = "new"
        key = ("SC000001","p11-board")
        original = comparable(rows, {key:"old"})
        self.assertEqual(original, comparable(candidate, {key:"new"}))
        self.assertNotEqual(original, comparable(candidate, {}))
        new["state_version"] = "g2"
        self.assertNotEqual(original, comparable(candidate, {key:"new"}))
        preserve_sources("inv", rows, candidate)
        candidate[0]["uses"] = []
        with self.assertRaises(Error):
            preserve_sources("inv", rows, candidate)
        self.assertEqual(pin["methods_sha256"], "old")

    def test_entry_identity(self):
        from production_storyboard import check_entry_identities
        from production_rebind import historical_sources
        from production_records import publish_pairs
        from production_gate_contract import error_diagnostic
        ident = self.start()
        original = self.path.read_bytes()
        self.register(ident)
        state = json.loads(self.path.read_text())
        art = state["artifacts"][-1]
        row = json.loads((self.root/art["record_path"]).read_text())["records"][0]
        figures = self.item["basis"]["figures"]
        actor = figures["CHAR-1-T"]["asset"]
        image = figures["CHAR-1-T"]["ref"]
        self.assertIn("EP0001", figures["CHAR-1-T"]["units"])
        self.assertIn("sources", figures["CHAR-1-T"])
        def check(data, uses=row["uses"]):
            check_entry_identities(dict(data, uses=uses), figures, "EP0001", cited={2,3})
        check(row["data"])
        for key in ("entry_state", "exit_state"):
            bad = deepcopy(row["data"])
            bad[key]["occupants"][0]["identity_ref"] = image
            with self.assertRaises(Error) as caught:
                check(bad)
            self.assertEqual(caught.exception.diagnostic["evidence"]["candidate"], actor)
        with self.assertRaises(Error):
            check(row["data"], [link for link in row["uses"] if link != image])
        prior = deepcopy(row)
        prior["data"]["entry_state"]["occupants"][0]["identity_ref"] = image
        prior["data"]["state_events"][0]["instance_ref"] = image["record_id"]
        self.assertEqual(historical_sources(prior, row, figures, "EP0001")["entry_state"], row["data"]["entry_state"])
        with self.assertRaises(Error):
            historical_sources(prior, prior, figures, "EP0001")
        self.path.write_bytes(original)
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            for field in ("path","record_path"):
                target = stage/art[field]
                target.parent.mkdir(parents=True,exist_ok=True)
                (self.root/art[field]).rename(target)
            def wrong(obj):
                obj["records"][0]["data"]["entry_state"]["occupants"][0]["identity_ref"] = image
            _mutate_pair(stage,art,wrong)
            with self.assertRaises(Error) as caught:
                publish_pairs(self.config,state,stage,apply=True)
            diagnostic = error_diagnostic("update-state",caught.exception,{})
            self.assertEqual(diagnostic["gate_id"],"P11-ENTRY-IDENTITY")
            self.assertEqual(diagnostic["evidence"]["number"],2)
            self.assertEqual(original,self.path.read_bytes())
            self.assertFalse((self.root/art["path"]).exists())

    def test_returned_rebind(self):
        from production_rebind import guard_publish, closure, inventory, fingerprint
        ident = self.start()
        self.register(ident)
        self.verify()
        self.finish(ident)
        before = self.path.read_bytes()
        state = json.loads(before)
        arts = inventory(state, WL)
        affected, stale = closure(self.root, arts, {"p10-scenes"})
        self.assertIn("p11-board", affected)
        self.assertFalse(stale)
        with self.assertRaises(Error) as caught:
            guard_publish(self.root, state, [arts["p10-scenes"]])
        self.assertEqual(caught.exception.code, "ENTRY_REBIND_REQUIRED")
        guard_publish(self.root, state, [dict(arts["p10-scenes"], artifact_id="unrelated")])
        req = {k:self.req[k] for k in ("project","range","revision","workline","original_task",
                                      "completed_boundary","upstream_authorized")}
        req.update(mode="rebind_entry", state_digest=fingerprint(state), scenes={},
                   staging_dir=str(self.root.parent/"missing"))
        for changes in ({"state_digest":"old"}, {"upstream_authorized":False},
                        {"entry_return":{}}, {"workline":"other"}, {}):
            with self.assertRaises(Error):
                handoff(self.config, WL, dict(req, **changes), apply=True)
        self.assertEqual(before, self.path.read_bytes())

    def test_rebind_interrupt_drift_cancel_and_replay(self):
        """Exercise managed transitions independently of image and scene authoring."""
        from unittest.mock import patch
        from production_rebind import fingerprint
        ident = self.start()
        self.register(ident)
        self.verify()
        self.finish(ident)
        state = json.loads(self.path.read_text())
        art = state["artifacts"][-1]
        scene = dict(scene_id="SC000001", unit="EP0001", recovery_id=ident,
                     record_sha256=art["record_sha256"])
        proof = dict(changes={"p11-board":dict(before=art, after=art)},
                     scenes=[dict(scene, tasks=list(self.fields), figures=["master"], entries=[])])
        req = {k:self.req[k] for k in ("project","range","revision","workline","original_task",
                                      "completed_boundary","upstream_authorized")}
        with tempfile.TemporaryDirectory() as tmp, patch("production_rebind.candidate",
                return_value=(state,proof)):
            req.update(mode="rebind_entry", state_digest=fingerprint(state), scenes={}, staging_dir=tmp)
            preview = handoff(self.config, WL, req)
            req.update(preview_id=preview["preview_id"])
            marker = Path(tmp)/"candidate"
            marker.write_text("changed")
            with self.assertRaises(Error):
                handoff(self.config, WL, req, apply=True)
            marker.unlink()
            item = handoff(self.config, WL, req, apply=True)["recovery"]
            self.assertEqual(item["pending"], ["SC000001"])
            def step(data, apply=False):
                return resume(self.config, WL, item["recovery_id"], upstream_complete=True,
                              impact_reviewed=True,review=data,apply=apply)
            before = self.path.read_bytes()
            review = dict(scene, judgments=self.fields, independent_review=self.review["independent_review"],
                          static_review={"master":"桌门关系未变"}, impact="桌边视线不变")
            for invalid in [review,dict(review, unit="EP0002"),dict(review, record_sha256="wrong"),
                            dict(publish=True)]:
                with self.assertRaises(Error):
                    step(invalid)
            self.assertEqual(before,self.path.read_bytes())
            review["independent_review"] = {t:"入门后同镜可见"+v for t,v in self.fields.items()}
            token = step(review)["preview_id"]
            self.assertFalse(step(dict(review,preview_id=token), True)["recovery"]["pending"])
            with self.assertRaises(Error):
                step(dict(review,preview_id=token), True)
            marker.write_text("lost original")
            with self.assertRaises(Error):
                step(dict(publish=True))
            token = step(dict(cancel=True))["preview_id"]
            step(dict(cancel=True,preview_id=token),True)
            self.assertEqual(state,json.loads(self.path.read_text()))
            with self.assertRaises(Error):
                step(dict(cancel=True,preview_id=token),True)


    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = self.root / "production-project.json"
        self.path = self.root / "production-state.json"
        state = build_white(self.root)
        arts = {a["artifact_id"]:a for a in state["artifacts"]}
        self.voice = arts["p13-voice"]
        self.board = arts["p11-board"]
        state.update(current_phase="P10", current_task="N2D-P10-T04",
                     artifacts=[a for a in arts.values() if a["phase_anchor"] == "N2D-P10"
                                and a["artifact_id"] != "p10-white"])
        data = json.loads(self.config.read_text())
        from production_state import read_script
        state["script_input"]["sha256"] = read_script(self.root, data)["sha256"]
        data["scope"]["authorization_note"] = "授权全稿调度"
        self.config.write_text(json.dumps(data))
        scope = dict(project=data["production_project_id"])
        self.req = dict(mode="first_entry", upstream_authorized=True, **scope, workline=WL,
                        unit="EP0001", scene_id="SC000001", original_task=state["current_task"],
                        revision="script-r1", completed_boundary="母版核毕", question="需源镜遮挡依据",
                        master="SCENE-1-T", geometry_revision="g1", scene_scheme="fused",
                        decision_id="scene_scheme", range=state["range"],
                        camera=dict(real_action=False, martial_action=False, fantasy_action=False, style_fit=False))
        roster = dict(scope=state["range"], units=[dict(id="EP0001", range="L1-4")])
        for key, value in dict(authorization="授权全稿调度", scope=state["range"], delivery_units=roster,
                               scene_scheme="fused", visual_style=dict(id="fixture-confirmed",version="1")).items():
            target = dict(scope, workline=WL, revision="script-r1") if key == "delivery_units" else scope
            if key == "visual_style":
                target = dict(scope, workline=WL, phase="P10", revision="script-r1")
            state["decisions"].append(dict(state["decisions"][0], key=key, value=value, scope=target,
                                           decision_id=key, evidence="授权两方入场调度与融合方案"))
        def inventory(obj):
            inv = obj["records"][0]["data"]
            inv.update(unit_ids=["EP0001"], scene_unit_map={"SC000001":"EP0001"},
                       image_figures=inv["image_figures"][:4])
            inv["white_block_checks"][0].update(trigger_codes=["WB03"], pending_entry="待源镜")
        def scene(obj):
            obj["records"][-1]["data"].update(geometry_revision="g1", geometry_anchors=["中央木桌","北侧门","西窗"])
        _mutate_pair(self.root, arts["p10-inventory"], inventory)
        _mutate_pair(self.root, arts["p10-scenes"], scene, (self.root/arts["p10-scenes"]["path"]).read_text().replace("北门西窗","北侧门、西窗、中央木桌"))
        def locate(obj):
            for row in obj["records"]:
                if row["kind"] == "image_target":
                    row["locator"]["block"] = 1
        for name in ("p10-scenes", "p10-protagonists", "p10-props"):
            _mutate_pair(self.root, arts[name], locate)
        self.path.write_text(json.dumps(state))

    def act(self, action, tid, **fields):
        from production_state import horizontal_transition
        state = json.loads(self.path.read_text())
        req = dict(workline=WL, scene_id=self.req["scene_id"], unit="EP0001",
                   recovery_id=self.item["recovery_id"], instance_id="design-"+tid)
        req.update(fields)
        horizontal_transition(json.loads(self.config.read_text()), self.root, state, action, req)
        self.path.write_text(json.dumps(state))
        return next(json.loads(q) for q in state["open_questions"] if "first_entry" in q)

    def start(self, submit=True):
        before = self.path.read_bytes()
        self.fields = {"N2D-P11-ACT-T01":"林晚捏住桌沿", "N2D-P11-CAM-T01":"南侧略低平视",
                       "N2D-P11-BLOCK-T01":"沿桌东侧走到桌前", "N2D-P11-EDIT-T01":"周砚收步时切近"}
        plans = {"ACT":["dialogue_or_listening"], "CAM":["camera_geometry"],
                 "BLOCK":["spatial_layout","prop_interaction","spatial_continuity"],
                 "EDIT":["continuity_boundary"]}
        self.req["required_tasks"] = {"N2D-P11-"+key+"-T01":dict(context=dict.fromkeys(keys, True),
              reason="进门到桌前的视线和交接节拍") for key,keys in plans.items()}
        result = handoff(self.config, WL, self.req)
        self.assertFalse(result["applied"])
        self.assertEqual(before, self.path.read_bytes())
        self.assertFalse(result["records"])
        self.req["basis_id"] = result["recovery"]["basis_id"]
        self.req["static_review"] = {k:"桌与窗可辨，账簿可持" for k in result["recovery"]["basis"]["figures"]}
        self.item = handoff(self.config, WL, self.req, apply=True)["recovery"]
        if submit:
            for tid in self.fields:
                self.design(tid)
                self.submit(tid)
        return self.item["recovery_id"]

    def design(self, tid):
        spec = self.item["required_tasks"][tid]
        art = next(a for a in json.loads(self.path.read_text())["artifacts"] if a["artifact_id"]=="p10-scenes")
        return self.act("start", tid, task_id=tid, mode="design", project=self.item["project"],
                        range=self.item["range"], script_revision=self.item["revision"],
                        script_sha256=self.item["basis"]["script_sha256"], authorization=self.req["question"],
                        source_refs=[{k:art[k] for k in ("artifact_id","revision","sha256")}],
                        definition_version=spec["version"], context=spec["context"],
                        completed_boundary="门口", locator=spec["locator"], return_condition="到桌前")

    def submit(self, tid):
        return self.act("checkpoint", tid, submit_for_review=True, completed_boundary="到桌前",
                        decision="保留北门至桌东通路，"+self.fields[tid], field=self.fields[tid])

    def register(self, ident):
        state = json.loads(self.path.read_text())
        obj = json.loads((self.root/self.board["record_path"]).read_text())
        md = (self.root/self.board["path"]).read_text().replace("图5空场与图6入口站位","图1母版，待融合")
        board = obj["records"][0]["data"]
        parent = next(json.loads(q) for q in state["open_questions"] if "first_entry" in q)
        board.update(blocking_draft=ident, entry_methods={
            k:dict(c["mapping"], shot="SC000001-SH0001", phase="PH1", event=0)
            for k,c in parent["contributions"].items()})
        board["state_events"] = [dict(id="look", story_order=1, instance_ref="CHAR-1",
             shot_or_phase_ref=dict(kind="phase", id="PH1"),
             changes={"gaze_target":{"from":"北侧门","to":"周砚"}})]
        self.board_id = obj["records"][0]["id"]
        from production_state import read_script
        data = json.loads(self.config.read_text())
        script = read_script(self.root, data)
        obj["records"][0]["uses"] = [board["entry_state"]["scene_ref"],
            ref("p10-protagonists","CHAR-1-T"), ref("p10-protagonists","CHAR-2-T"),
            dict(scope=dict(project=data["production_project_id"]),artifact_id="script-input",
                 record_id="SCRIPT",revision=script["revision"],sha256=script["sha256"])]
        board["white_block_check"].update(trigger_codes=["WB03"], scene_scheme="fused")
        board["entry_state"]["geometry_revision"] = "g1"
        state["artifacts"].append(write_pair(self.root,"p11-board","P11","storyboard",
            "P11-storyboards/line-a/EP0001/SC000001.md",obj["records"],md))
        self.path.write_text(json.dumps(state))

    def verify(self):
        art = json.loads(self.path.read_text())["artifacts"][-1]
        self.review = dict(record_sha256=art["record_sha256"], independent_review={})
        for tid, field in self.fields.items():
            self.act("resume", tid, record_sha256=art["record_sha256"])
            self.act("complete", tid, record_sha256=art["record_sha256"], reviewed=True, impact_reviewed=True,
                     judgment="首镜入门动作衔接："+field,
                     evidence=[{k:art[k] for k in ("artifact_id","revision","sha256")}])
            self.review["independent_review"][tid] = "对照门与桌后确认："+field

    def finish(self, ident, apply=True):
        return resume(self.config, WL, ident, upstream_complete=True, impact_reviewed=True, apply=apply,
                      review=getattr(self,"review",None))

    def test_init_with_active_revision(self):
        from test_delivery_init import installed_commands, run_installed
        self.open_revision()
        original = self.path.read_bytes()
        art = json.loads(original)["artifacts"][-1]
        direct, via = installed_commands(self.root, self.config, WL, "EP0001")
        preview = run_installed(self.root, direct)
        self.assertEqual(preview, run_installed(self.root, via))
        self.assertEqual(preview["status"], "PREVIEW")
        args = ["--apply", "--preview-id", preview["result"]["preview_id"]]
        for key in ("path", "record_path"):
            f = self.root / art[key]
            saved = f.read_bytes()
            for content in (None, saved + b" "):
                if content is None:
                    f.unlink()
                else:
                    f.write_bytes(content)
                errors = [run_installed(self.root, cmd + args, 1) for cmd in (direct, via)]
                self.assertEqual(*errors)
                self.assertEqual(errors[0]["status"], "BLOCKED")
                self.assertNotEqual(errors[0]["code"], "INIT_RUNTIME_UNAVAILABLE")
                self.assertEqual(self.path.read_bytes(), original)
                self.assertFalse((self.root / "交付").exists())
            f.write_bytes(saved)
        fresh = run_installed(self.root, via)["result"]
        run_installed(self.root, direct + ["--apply", "--preview-id", fresh["preview_id"]])
        self.assertEqual(run_installed(self.root, via)["result"]["changes"], [])
        self.assertEqual(self.path.read_bytes(), original)

    def test_first_entry_voice_projection(self):
        from audit_contract import audit, initialize
        from production_state import checked_state
        from production_records import AuditView
        state = json.loads(self.path.read_text())
        state["artifacts"].append(self.voice)
        self.path.write_text(json.dumps(state))
        args = self.config, WL, "EP0001"
        initialize(*args, True, initialize(*args)["preview_id"])
        ident = self.start()
        data = json.loads(self.config.read_text())
        state = json.loads(self.path.read_text())
        view = AuditView(state, WL, ["P10"], "EP0001", False)
        with self.assertRaises(Error) as caught:
            checked_state(data, dict(view), self.root, WL)
        self.assertEqual(caught.exception.code, "BLOCKING_DRAFT_ONLY")
        self.register(ident)
        voice = self.root / self.voice["path"]
        original = voice.read_bytes()
        voice.write_bytes(original + b" ")
        before = self.path.read_bytes()
        for scope in (args, (self.config,)):
            report = audit(*scope, phase="P10")["reports"][0]
            self.assertEqual(report["draft_content"], "NOT_ASSESSED")
            self.assertEqual(report["recovery"]["original_task"], self.req["original_task"])
            self.assertIn("ASSET_CATEGORY_COVERAGE", str(report["issues"]))
            self.assertNotIn("BLOCKING_DRAFT_ONLY", str(report["issues"]))
            self.assertTrue(report["objects"])
        self.assertEqual(audit(self.config, phase="P11")["reports"][0]["issues"][0]["code"],
                         "ARTIFACT_DIGEST_MISMATCH")
        self.assertEqual(before, self.path.read_bytes())
        voice.write_bytes(original)
        for scope in (args, (self.config,)):
            report = audit(*scope, phase="P11")["reports"][0]
            draft = next(o for o in report["objects"] if o["artifact_id"] == "p11-board")
            self.assertEqual(draft["result"], dict(delivery="UNVERIFIED", blocking_draft=ident))
            self.assertNotIn("BLOCKING_DRAFT_ONLY", [i["code"] for i in report["issues"]])
            self.assertNotEqual(report["exit"], 0)
        self.verify()
        self.assertEqual(self.finish(ident)["active_task"]["task"], self.req["original_task"])
        for scope in (args, (self.config,)):
            report = audit(*scope, phase="P10")["reports"][0]
            self.assertNotIn("draft_content", report)
            self.assertIn("ASSET_CATEGORY_COVERAGE", str(report["issues"]))

    def test_audit_scope_snapshot(self):
        from production_records import AuditView
        from production_validation import validate_configured
        from production_state import checked_state
        ident = self.start()
        self.register(ident)
        data = json.loads(self.config.read_text())
        state = json.loads(self.path.read_text())
        draft = state["artifacts"][-1]
        path = self.root / draft["record_path"]
        raw = path.read_bytes()
        hidden = AuditView(state, WL, ["P10"], "EP0001", True)
        self.assertEqual(hidden.draft, draft)
        self.assertNotIn(draft, hidden.binding_sources)
        with self.assertRaises(Error) as omitted:
            records(self.config, WL, state_override=json.loads(json.dumps(hidden)))
        self.assertEqual(omitted.exception.code, "BLOCKING_DRAFT_ONLY")
        visible = AuditView(state, WL, ["P10", "P11"], "EP0001", True)
        adjacent = AuditView(state, WL, ["P10", "P11"], "EP0002", True)
        checked_state(data, visible, self.root, WL)
        path.write_bytes(raw + b" ")
        for view in (hidden, adjacent):
            checked_state(data, view, self.root, WL)
        for view in (state, visible):
            with self.assertRaises(Error) as caught:
                checked_state(data, view, self.root, WL)
            self.assertEqual(caught.exception.code, "ARTIFACT_DIGEST_MISMATCH")
        path.write_bytes(raw)
        changed = deepcopy(state)
        changed["artifacts"].reverse()
        with self.assertRaises(Error):
            AuditView(changed, WL, ["P10"], None, True)
        with self.assertRaises(Error):
            checked_state(data, dict(hidden, artifacts=hidden["artifacts"][1:]), self.root, WL)
        hidden["artifacts"].append(draft)
        with self.assertRaises(Error) as error:
            records(self.config, WL, state_override=hidden)
        self.assertEqual(error.exception.code, "AUDIT_SCOPE_CHANGED")
        cache = {}
        def validate():
            return validate_configured(self.config, "production", "P10", WL,
                                       state_override=visible, audit_unit="EP0001", _audit_cache=cache)
        validate()
        self.assertTrue(cache)
        self.path.write_text(json.dumps(changed))
        with self.assertRaises(Error) as error:
            validate()
        self.assertEqual(error.exception.code, "AUDIT_SCOPE_CHANGED")
        self.path.write_text(json.dumps(state))
        _mutate_pair(self.root, draft, lambda obj: obj["records"][0]["data"].update(
            blocking_draft=ident + "-wrong"))
        self.path.write_text(json.dumps(state))
        with self.assertRaises(Error) as error:
            checked_state(data, AuditView(state, WL, ["P10", "P11"], None, True), self.root, WL)
        self.assertEqual(error.exception.code, "BLOCKING_DRAFT_ONLY")

    def open_revision(self):
        from production_blocking import method_spec, fingerprint
        self.register(self.start())
        self.verify()
        tid = "N2D-P11-CAM-T01"
        art = json.loads(self.path.read_text())["artifacts"][-1]
        parent = self.act("resume", tid, record_sha256=art["record_sha256"])["active"]
        self.act("pause", tid, question="取景落栏需改述", completed_boundary="首镜")
        child = dict(parent, instance_id="fix", mode="revision", task_id="N2D-P11-CAM-T02",
                     revision_authorized=True, source_refs=[{k:art[k] for k in ("artifact_id","revision","sha256")}])
        child["definition_version"] = method_spec(child["task_id"],child["context"])["version"]
        self.act("repair", tid, repair=child)
        link = json.loads((self.root/art["record_path"]).read_text())["records"][0]["data"]["entry_methods"][tid]
        loc = dict(mapping_sha256=fingerprint(link), shot=link["shot"], phase="PH1", event=0, event_id="look",
                   column="摄影", field="南边略低平视", reason="改述低机位", impact="复核手部遮挡和视线")
        return tid, dict(instance_id="fix", completed_boundary="复核首镜", mapping_revision=loc,
                         record_sha256=art["record_sha256"])

    def publish_revision(self, tid, loc, *, apply=False, duplicate=False, tamper=False, second=None):
        from production_records import publish_pairs
        from production_blocking import POSITION
        state = json.loads(self.path.read_text())
        art = state["artifacts"][-1]
        records = json.loads((self.root/art["record_path"]).read_text())["records"]
        link = records[0]["data"]["entry_methods"][tid]
        link.update({k:loc[k] for k in POSITION})
        if tamper:
            link.update(decision="改写原结论")
        md = (self.root/art["path"]).read_text().replace("南侧略低平视","南边略低平视"*(2 if duplicate else 1))
        if second:
            other = records[0]["data"]["entry_methods"]["N2D-P11-BLOCK-T01"]
            md = md.replace(other["field"], second["field"])
            other.update({k:second[k] for k in POSITION})
        with tempfile.TemporaryDirectory() as tmp:
            state["artifacts"][-1] = write_pair(Path(tmp), art["artifact_id"], "P11", "storyboard",
                                                art["path"], records, md, "r2")
            original = deepcopy(state)
            result = publish_pairs(self.config, state, tmp, apply=apply)
            self.assertEqual(original, state)
            return json.loads(result["state"]["open_questions"][0])

    def test_revision_mapping_publication(self):
        tid, req = self.open_revision()
        self.act("checkpoint", tid, defer_publication=True, **req)
        with self.assertRaises(Error):
            self.finish(self.item["recovery_id"])
        self.act("resume", tid, instance_id="fix", record_sha256=req["record_sha256"])
        loc = req["mapping_revision"]
        before = self.path.read_bytes()
        preview = self.publish_revision(tid, loc)
        self.assertEqual(before, self.path.read_bytes())
        item = self.publish_revision(tid, loc, apply=True)
        self.assertEqual(preview, item)
        self.assertTrue(all("verified" not in c and "judgment" not in c for c in item["contributions"].values()))
        self.assertEqual(item["revision_history"][0]["links"][tid]["field"], self.fields[tid])
        self.assertEqual(item["contributions"][tid]["mapping"]["field"], loc["field"])
        self.assertEqual(item["active"]["parent"]["lifecycle"], "blocked")
        with self.assertRaises(Error):
            self.act("checkpoint", tid, **req)

    def test_revision_group_is_atomic_and_resumable(self):
        from production_blocking import fingerprint, method_spec
        from production_provenance import artifact_contexts
        tid, req = self.open_revision()
        self.act("checkpoint", tid, defer_publication=True, **req)
        other = "N2D-P11-BLOCK-T01"
        art = json.loads(self.path.read_text())["artifacts"][-1]
        parent = self.act("resume", other, record_sha256=art["record_sha256"])["active"]
        self.act("pause", other, question="桌东通路复核", completed_boundary="首镜")
        child = dict(parent, instance_id="second", mode="revision", task_id="N2D-P11-BLOCK-T02",
                     revision_authorized=True, source_refs=[{k:art[k] for k in ("artifact_id","revision","sha256")}])
        child["definition_version"] = method_spec(child["task_id"], child["context"])["version"]
        with self.assertRaises(Error):
            self.act("repair", other, repair=dict(child,instance_id="fix"))
        self.act("repair", other, repair=child)
        link = json.loads((self.root/art["record_path"]).read_text())["records"][0]["data"]["entry_methods"][other]
        loc = dict(req["mapping_revision"], mapping_sha256=fingerprint(link), column="调度",
                   field="循桌东侧走至桌前", reason="改述路径", impact="核门线")
        self.act("checkpoint", other, **dict(req, mapping_revision=loc, instance_id="second", defer_publication=True))
        self.act("resume", tid, instance_id="fix", record_sha256=art["record_sha256"])
        self.act("checkpoint", tid, defer_publication=True, **req)
        self.act("resume", other, instance_id="second", record_sha256=art["record_sha256"])
        before = self.path.read_bytes()
        with self.assertRaises(Error):
            self.publish_revision(tid, req["mapping_revision"], apply=True)
        self.assertEqual(before, self.path.read_bytes())
        item = self.publish_revision(tid, req["mapping_revision"], second=loc, apply=True)
        self.assertEqual(item["awaiting_impact"][0]["instance_id"], "fix")
        self.assertEqual(item["active"]["instance_id"], "second")
        data, _, rows, _ = records(self.config, WL)
        state = json.loads(self.path.read_text())
        contexts = artifact_contexts(self.root, data, state, WL, rows, art["path"], unit="EP0001")
        self.assertTrue(self.fields.keys() <= contexts.keys())
        self.assertNotIn(child["task_id"], contexts)

    def test_revision_mapping_rejections(self):
        tid, req = self.open_revision()
        loc = req["mapping_revision"]
        before = self.path.read_bytes()
        with self.assertRaises(Error):
            self.publish_revision(tid, loc, apply=True)
        for changes in (dict(mapping_sha256="stale"), dict(task_id=tid), dict(field="摄影"),
                        dict(field=" "), dict(event=True), dict(event=-1), dict(column="镜题")):
            with self.subTest(changes=changes), self.assertRaises(Error):
                self.act("checkpoint", tid, **dict(req, mapping_revision=dict(loc, **changes)))
        self.assertEqual(before, self.path.read_bytes())
        for changes in (dict(shot="SC000001-SH0002"), dict(phase="PH2"), dict(column="构图"),
                        dict(event=1), dict(event_id="old"), dict(field="不在本镜")):
            bad = dict(loc, **changes)
            self.act("checkpoint", tid, **dict(req, mapping_revision=bad))
            before = self.path.read_bytes()
            with self.subTest(changes=changes), self.assertRaises(Error):
                self.publish_revision(tid, bad, apply=True)
            self.assertEqual(before, self.path.read_bytes())
        self.act("checkpoint", tid, **req)
        before = self.path.read_bytes()
        for kw in (dict(duplicate=True), dict(tamper=True)):
            with self.assertRaises(Error):
                self.publish_revision(tid, loc, apply=True, **kw)
        self.assertEqual(before, self.path.read_bytes())

    def test_entry_method_drift_and_scoped_revision(self):
        from unittest.mock import patch
        from production_blocking import method_spec
        ident = self.start()
        self.register(ident)
        tid = "N2D-P11-CAM-T01"
        state = json.loads(self.path.read_text())
        art = state["artifacts"][-1]
        before = self.path.read_bytes()
        with patch("production_blocking.method_spec",
                   side_effect=lambda t,c: dict(method_spec(t,c), version="changed")):
            with self.assertRaisesRegex(Error, "methods"):
                self.act("resume", tid, record_sha256=art["record_sha256"])
        with self.assertRaises(Error):
            self.act("resume", tid, record_sha256="wrong")
        self.assertEqual(self.path.read_bytes(), before)
        active = self.act("resume", tid, record_sha256=art["record_sha256"])["active"]
        self.act("pause", tid, question="手指被遮挡", completed_boundary="首镜")
        repair = dict(active, instance_id="fix", mode="revision", task_id="N2D-P11-CAM-T02",
                      source_refs=[{k:art[k] for k in ("artifact_id","revision","sha256")}])
        repair["definition_version"] = method_spec(repair["task_id"],repair["context"])["version"]
        with self.assertRaises(Error):
            self.act("repair",tid,repair=repair)
        repair.update(revision_authorized=True)
        with self.assertRaises(Error):
            self.act("repair",tid,repair=dict(repair,locator="SC000002"))
        child = self.act("repair",tid,repair=repair)["active"]
        self.assertEqual(child["parent"]["instance_id"], active["instance_id"])
        self.act("pause",tid,instance_id="fix",question="镜位待复核",completed_boundary="首镜")
        before = self.path.read_bytes()
        with self.assertRaises(Error):
            self.act("repair",tid,instance_id="fix",repair=repair)
        self.assertEqual(before, self.path.read_bytes())

    def test_entry_revalidation_and_trigger_omission(self):
        ident = self.start(submit=False)
        before = self.path.read_bytes()
        req = dict(self.req, revalidate=True, recovery_id=ident)
        for tasks in ({}, {"N2D-P11-CAM-T01":dict(context={}, reason="省略几何")}):
            with self.assertRaises(Error):
                handoff(self.config, WL, dict(req, required_tasks=tasks), apply=True)
        with self.assertRaises(Error):
            handoff(self.config, WL, dict(req, recovery_id="wrong"), apply=True)
        self.assertEqual(before, self.path.read_bytes())
        req["basis_id"] = handoff(self.config, WL, req)["recovery"]["basis_id"]
        again = handoff(self.config, WL, req, apply=True)["recovery"]
        self.assertEqual(again["recovery_id"], ident)
        self.assertEqual(again["protected"], self.item["protected"])

    def test_entry_guard_and_exit(self):
        from production_state import _snapshot, protect_managed_context
        ident = self.start(submit=False)
        tid = "N2D-P11-CAM-T01"
        self.design(tid)
        before = self.path.read_bytes()
        for action, changes in (("pause",dict(unit="EP0002")), ("checkpoint",dict(recovery_id="wrong")),
                                ("complete",dict(reviewed=True)), ("checkpoint",dict(submit_for_review=True))):
            with self.subTest(action=action), self.assertRaises(Error):
                self.act(action, tid, **changes)
            self.assertEqual(before, self.path.read_bytes())
        with self.assertRaises(Error):
            self.design("N2D-P11-ACT-T01")
        state = json.loads(before)
        with self.assertRaises(Error):
            protect_managed_context(state, dict(state, decisions=[]))
        self.act("pause", tid, question="焦点是否被挡", completed_boundary="北门")
        with self.assertRaises(Error):
            self.act("resume", tid, resolved=False)
        self.act("resume", tid, resolved=True)
        self.submit(tid)
        self.register(ident)
        with self.assertRaises(Error):
            records(self.config, WL)
        self.path.write_bytes(before)
        req = dict(state_digest=_snapshot(state), unit="EP0001", scene_id="SC000001", reason="回核原门位置")
        for invalid in (dict(req, state_digest="stale"),dict(req,scene_id="SC000002")):
            with self.assertRaises(Error):
                resume(self.config,WL,ident,review=invalid,return_incomplete=True,apply=True)
        with self.assertRaises(Error):
            resume(self.config,WL,ident,review=req,return_incomplete=True,upstream_complete=True)
        out = resume(self.config,WL,ident,review=req,return_incomplete=True)
        self.assertNotIn("checked_entries",out)
        self.assertEqual(before,self.path.read_bytes())
        resume(self.config,WL,ident,review=req,return_incomplete=True,apply=True)
        state = json.loads(self.path.read_text())
        self.assertEqual((state["current_task"],state["status"]),("N2D-P10-T04","blocked"))
        self.assertIn(ident, str(state["open_questions"]))

    def test_draft_requires_instances_and_live_review(self):
        from production_state import protect_managed_context
        ident = self.start()
        self.register(ident)
        old = json.loads(self.path.read_text())
        art = old["artifacts"][-1]
        saved = {p:p.read_bytes() for p in (self.path,self.root/art["record_path"])}
        for field in ("entry_methods","phase","event","field"):
            state = deepcopy(old)
            def break_link(obj):
                board = obj["records"][0]["data"]
                if field == "entry_methods":
                    del board[field]
                else:
                    next(iter(board["entry_methods"].values()))[field] = "wrong"
            _mutate_pair(self.root,state["artifacts"][-1],break_link)
            self.path.write_text(json.dumps(state))
            with self.assertRaises(Error) as failure:
                records(self.config,WL)
            self.assertEqual(failure.exception.code,"ENTRY_EXECUTION_INVALID")
            for p,raw in saved.items():
                p.write_bytes(raw)
        with self.assertRaises(Error):
            self.finish(ident)
        self.verify()
        self.review["record_sha256"] = "stale"
        with self.assertRaises(Error):
            self.finish(ident)
        self.review["record_sha256"] = art["record_sha256"]
        result = self.finish(ident)
        self.assertIn("methods_sha256",result["checked_entries"][0]["director_basis"])
        state = json.loads(self.path.read_text())
        fake = deepcopy(state)
        fake["artifacts"][-1]["entry_return"]["record_sha256"] = "fake"
        with self.assertRaises(Error):
            protect_managed_context(state, fake)

    def test_first_round_trip(self):
        ident = self.start()
        from production_recovery import audit_return
        audit = audit_return(json.loads(self.path.read_text()), [], ["P10"], "EP0001", [])
        self.assertEqual(audit["then"], "HOLD")
        self.assertEqual(audit["original_task"], self.req["original_task"])
        self.assertEqual(audit["locator"], {k:self.req[k] for k in
                         ("workline","unit","scene_id","revision","completed_boundary")})
        with self.assertRaises(Error):
            self.finish(ident)
        self.register(ident)
        self.verify()
        before = self.path.read_bytes()
        preview = self.finish(ident, False)
        self.assertEqual(before, self.path.read_bytes())
        result = self.finish(ident)
        self.assertEqual(preview["checked_entries"], result["checked_entries"])
        self.assertEqual(result["checked_entries"][0]["shot_ref"], "SC000001-SH0001")
        self.assertEqual(result["resume_locator"]["completed_boundary"], "母版核毕")
        self.assertEqual(result["active_task"]["task"], self.req["original_task"])
        self.assertTrue(all(p["lifecycle"]=="pending" for p in json.loads(self.path.read_text())["phases"]))
        with self.assertRaises(Error):
            self.finish(ident)

    def test_scope_and_reentry(self):
        for change in (dict(upstream_authorized=False), dict(scene_id="SC000002"), dict(master="CHAR-1-T"),
                       dict(decision_id="stale"), dict(original_task="N2D-P10-T05"),
                       dict(geometry_revision="g2"), dict(segment_id="SEG000001")):
            before = self.path.read_bytes()
            with self.subTest(change=change), self.assertRaises(Error):
                handoff(self.config, WL, dict(self.req, **change), apply=True)
            self.assertEqual(before, self.path.read_bytes())
        ident = self.start()
        with self.assertRaisesRegex(Error, WL):
            handoff(self.config, WL, self.req, apply=True)
        self.register(ident)
        with self.assertRaises(Error) as caught:
            compile_registered("storyboard", self.config, WL, "p11-board", self.board_id)
        self.assertEqual(caught.exception.code, "BLOCKING_DRAFT_ONLY")
        state = json.loads(self.path.read_text())
        state["decisions"][-1]["revision"] = "2"
        self.path.write_text(json.dumps(state))
        with self.assertRaises(Error) as caught:
            self.finish(ident)
        self.assertEqual(caught.exception.code, "RECOVERY_SCOPE_MISMATCH")

    def test_two_units_without_staging_need_no_handoff(self):
        from production_records import require_phase_delivery
        state = json.loads(self.path.read_text())
        inv = next(a for a in state["artifacts"] if a["kind"] == "asset_inventory")
        def ordinary(obj):
            data = obj["records"][0]["data"]
            data.update(unit_ids=["EP0001","EP0002"], scene_ids=["SC000001","SC000002"],
                        scene_unit_map={"SC000001":"EP0001","SC000002":"EP0002"})
            data["category_counts"]["white-blocks"] = 0
            data["white_block_checks"] = [
                dict(scene_id=scene, trigger_codes=[], required=False, evidence_locator="单人固定机位")
                for scene in data["scene_ids"]]
        _mutate_pair(self.root, inv, ordinary)
        grant = next(d for d in state["decisions"] if d["key"] == "delivery_units")
        grant["value"]["units"] = [dict(id="EP0001", range="L1-2"),dict(id="EP0002", range="L3-4")]
        self.path.write_text(json.dumps(state))
        data = json.loads((self.root/inv["record_path"]).read_text())["records"][0]["data"]
        require_phase_delivery("P10", WL, state["artifacts"], data)
        before = self.path.read_bytes()
        for unit, scene in zip(data["unit_ids"], data["scene_ids"]):
            with self.assertRaises(Error) as caught:
                handoff(self.config, WL, dict(self.req,unit=unit,scene_id=scene))
            self.assertEqual(caught.exception.diagnostic.get("field"), "pending_entry")
        self.assertEqual(before, self.path.read_bytes())

    def test_no_advance_or_unscoped_draft(self):
        from production_state import checked_state, protect_managed_context
        ident = self.start()
        self.register(ident)
        state = json.loads(self.path.read_text())
        data = json.loads(self.config.read_text())
        with self.assertRaises(Error) as caught:
            protect_managed_context(state, dict(state, current_phase="P12"))
        self.assertEqual(caught.exception.code, "MANAGED_TASK_TRANSITION_REQUIRED")
        other = deepcopy(state)
        other["artifacts"].pop(0)
        with self.assertRaises(Error) as caught:
            checked_state(data, other, self.root)
        self.assertEqual(caught.exception.code, "BLOCKING_DRAFT_ONLY")
        self.verify()
        self.finish(ident)
        with self.assertRaises(Error) as caught:
            compile_registered("storyboard", self.config, WL, "p11-board", self.board_id)
        self.assertEqual(caught.exception.code, "BLOCKING_DRAFT_ONLY")

    def test_missing_static_and_unconfirmed_review(self):
        specs = handoff(self.config, WL, self.req)["recovery"]["required_tasks"]
        self.req["required_tasks"] = {k:dict(context=v["context"],reason="门口交接") for k,v in specs.items()}
        preview = handoff(self.config, WL, self.req)
        self.req["basis_id"] = preview["recovery"]["basis_id"]
        with self.assertRaises(Error) as stale:
            handoff(self.config, WL, dict(self.req, completed_boundary="已改边界"), apply=True)
        self.assertEqual(stale.exception.diagnostic["field"], "basis_id")
        with self.assertRaises(Error) as caught:
            handoff(self.config, WL, self.req, apply=True)
        self.assertEqual(caught.exception.diagnostic["field"], "static_review")
        state = json.loads(self.path.read_text())
        art = next(a for a in state["artifacts"] if a["artifact_id"] == "p10-scenes")
        path = self.root/art["path"]
        original = path.read_bytes()
        path.unlink()
        with self.assertRaises(Error):
            handoff(self.config, WL, self.req)
        path.write_bytes(original)
        self.assertFalse(handoff(self.config, WL, self.req)["applied"])
