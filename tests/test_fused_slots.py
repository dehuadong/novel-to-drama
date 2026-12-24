"""Replay a single tea house through registered Markdown and companion records."""
import json
import unittest

import test_p12_deliverable_contract as delivery
from test_p12_deliverable_contract import ref, WL, PROJECT, image_body, make_record
from test_production_acceptance_gates_728 import user_decision
from production_compile import compile_registered
from production_state import Error
from production_validation import video_release_checks

SID = "SEG000001"
LINK = ref("p10-scenes", "FUSED")


def fuse(t, outdoor=False):
    data = json.loads((t.root / t.artifact("p10-white")["record_path"]).read_text())
    layout = data["records"][-1]["data"].pop("white_block")
    del layout["base_white_ref"]
    surface = dict(terrain="青石地", sky="阴天") if outdoor else dict(ceiling="木板顶", walls="四壁通顶")
    layout.update(environment="outdoor" if outdoor else "indoor", geometry_revision="g1",
                  materials="深色木梁", lighting="北侧天光", **surface)
    for actor in layout["occupants"]:
        actor.update(marker_carrier="身体", spacing="相距两米", occlusion="无遮挡")
    layout["prop_positions"][0].update(location_anchors=["中央木桌", "西窗"])
    t.state["artifacts"].remove(t.artifact("p10-white"))
    cfg = json.loads(t.config.read_text())
    cfg["scope"]["authorization_note"] = "approved"
    model = dict(model_key="seedance25", source="confirmed")
    cfg["production_spec"]["video_model"] = dict(model, decision_id="video_model")
    t.config.write_text(json.dumps(cfg))
    for key, value in [("video_model", model), ("authorization", "approved"), ("scope", "all")]:
        t.state["decisions"].append(user_decision(key, key, value, {"project": PROJECT}))
    t.state["decisions"].append(user_decision("units", "delivery_units",
        dict(scope="all", units=[dict(id="SC000001", range="all")]),
        dict(project=PROJECT, workline=WL, revision="script-r1")))
    t.state["decisions"].append(user_decision("room", "scene_scheme", "fused", dict(project=PROJECT)))
    surface_text = "、".join(surface.values())
    heading = "图6｜渡口茶棚｜实景站位"
    def scene(obj):
        obj["records"][-1]["locator"]["block"] = 1
        master = obj["records"][-1]["data"]
        master.update(geometry_revision="g1", geometry_anchors=layout["geometry_anchors"],
                      environment=layout["environment"])
        obj["records"].append(make_record("FUSED", "image_target", heading, 1, dict(
            asset_ref=master["asset_ref"], asset_id="SCENE-1", category="scenes", template_id="SCENE-FUSED",
            reference_roles=["geometry","blocking"], scene_layout=layout,
            source_refs=[layout["scene_ref"], *layout["prop_refs"]])))
    prompt = image_body("SCENE-FUSED", "中央木桌、北侧门、西窗", "深色木梁，北侧天光", surface_text,
                        "二人", "桌区一人，门区一人",
                        "林晚青色身体人偶坐姿在中央木桌与西窗之间，朝向北侧门，头朝北侧门看北侧门；周砚灰褐色身体人偶站姿在北侧门与中央木桌之间，面向中央木桌，头朝中央木桌看林晚，相距两米，无遮挡",
                        "合拢未动的账簿在中央木桌桌面，靠西窗")
    fence = delivery.FENCE
    t.rewrite("p10-scenes", mutate=scene, md_text=t.paired_text("p10-scenes").replace("北门西窗","北侧门、西窗、中央木桌")+
              f"\n## {heading}\n\n{fence}text\n{prompt}\n{fence}\n")
    def inventory(obj):
        inv = obj["records"][0]["data"]
        inv["category_counts"]["white-blocks"] = 0
        inv["image_figures"] = inv["image_figures"][:4]+[dict(figure_number=6,image_target_ref=LINK,state="active")]
        inv["white_block_checks"][0].update(trigger_codes=["WB04"], scene_scheme="fused", scene_ref=LINK,
            entry_layout_ref=LINK, decision_id="room", geometry_revision="g1", selection_basis="入口与木构合图")
    t.rewrite("p10-inventory", mutate=inventory, md_text=t.paired_text("p10-inventory")+"\n"+heading+"\n")
    def board(obj):
        b = obj["records"][0]["data"]
        b["white_block_check"].update(trigger_codes=["WB04"])
        for state in (b["entry_state"], b["exit_state"]):
            state.update(geometry_revision="g1", occupants=[{k:v for k,v in actor.items()
                         if not k.startswith("marker_")} for actor in layout["occupants"]],
                         prop_positions=layout["prop_positions"])
    def locate_images(obj):
        for row in obj["records"]:
            if row["kind"] == "image_target":
                row["locator"]["block"] = 1
    for name in ("p10-props", "p10-protagonists"):
        t.rewrite(name, mutate=locate_images)
    t.rewrite("p11-board", mutate=board, md_text=t.paired_text("p11-board").replace(
        "按用户指定，图5空场与图6入口站位", "图6入口站位，深色木梁"))
    def wiring(obj):
        items = obj["records"][0]["data"]["reference_plan"]
        items.pop(0)
        items[-1].update(ref=LINK, logical_id="FUSED", representation="实景站位", excluded_roles=["外貌","动态"],
                         roles=[dict(target="渡口茶棚",controls=["空间","材质","站位"],excludes=["外貌","动态"])])
    md = "".join(line for line in t.paired_text("p12-wiring").splitlines(True)
                 if not line.startswith(("| 图1 ", "| 图6 ")))
    t.rewrite("p12-wiring", mutate=wiring, md_text=md+
              "| 图6 | 渡口茶棚实景站位 | 图 | scenes.md 图6 | 空间、材质、站位 | 外貌、动态 | 待制作 | 未挂载 |\n")
    def video(obj):
        check = obj["records"][0]["data"]["white_block_checks"][0]
        check.pop("entry_white_ref")
        check.update(trigger_codes=["WB04"],entry_layout_ref=LINK)
    md = t.paired_text("p12-video").replace(
        "渡口茶棚的空间结构、固定木柱、木桌、长凳、北侧门与时段光影参考 @图片1",
        f"渡口茶棚实景站位参考 @图片6，按中央木桌、北侧门、西窗确定初始站位，深色木梁、{surface_text}").replace(
        "渡口茶棚初始站位白模参考 @图片6，仅控制建筑几何及本段初始站位。","").replace(
        "@图片6 白模中对应青色人偶","原位替换 @图片6 中央木桌与西窗之间的青色坐姿人偶").replace(
        "@图片6 白模中对应灰褐色人偶","原位替换 @图片6 北侧门与中央木桌之间的灰褐色站姿人偶")
    if not outdoor:
        md = md.replace("沙盘剖面", "室内缺顶、沙盘剖面")
    t.rewrite("p12-video", mutate=video, md_text=md)


class FusedSlots(unittest.TestCase):
    def setUp(self):
        self.t = delivery.WhiteBlockContractTests()
        self.addCleanup(self.t.doCleanups)
        self.t.setUp()

    def compile(self):
        return compile_registered("video", self.t.config, WL, "p12-video", SID)[0]["p12_contract"]

    def two_entries(self):
        from copy import deepcopy
        from production_project import records
        from production_records import binding_basis
        from production_storyboard import entry_points
        t = self.t
        fuse(t)
        _, _, rows, _ = records(t.config, WL)
        board = next(r for r in rows if r["kind"] == "storyboard")
        b = board["payload"]
        prop = b["entry_state"]["prop_positions"][0]
        dest = "中央木桌东侧"
        b["state_events"] = [dict(id="shift", instance_ref=prop["prop_ref"]["record_id"],
            story_order=1, shot_or_phase_ref=dict(kind="shot", id=b["ordered_shots"][0]["shot_id"]),
            changes={"position":{"from":prop["position"], "to":dest}})]
        b["exit_state"]["prop_positions"][0]["position"] = dest
        def shift(obj):
            obj["records"][0]["data"].update(state_events=b["state_events"], exit_state=b["exit_state"])
        board_text = t.paired_text("p11-board").replace("开口时松手", "开口时将账簿推向桌东，随即松手").replace(
            "调度：周砚走到", "调度：图7入口，账簿已到中央木桌东侧。周砚走到").replace(
            "账册合拢未触碰", "账册合拢，停在桌东")
        t.rewrite("p11-board", mutate=shift, md_text=board_text)
        seg = b["segment_plan"][0]
        first, later = entry_points([board], {SID:seg}, "SC000001")
        new = ref("p10-scenes", "EAST")
        binding = binding_basis(board, later, seg["spans"][1])
        binding["entry_layout_ref"] = new
        def inventory(obj):
            inv = obj["records"][0]["data"]
            inv["image_figures"].append(dict(figure_number=7, image_target_ref=new, state="active"))
            inv["white_block_checks"][0]["entry_bindings"] = [binding]
        t.rewrite("p10-inventory", mutate=inventory, md_text=t.paired_text("p10-inventory")+"\n图7｜东侧\n")
        def add(obj):
            target = deepcopy(obj["records"][-1])
            target["id"] = "EAST"
            target["locator"]["heading"] = "图7｜渡口茶棚｜东侧"
            layout = target["data"]["scene_layout"]
            layout.update(state_key="east")
            layout["prop_positions"][0]["position"] = dest
            target["data"]["source_refs"].append(LINK)
            obj["records"].append(target)
        md = t.paired_text("p10-scenes")
        t.rewrite("p10-scenes", mutate=add, md_text=md+"\n## 图7｜渡口茶棚｜东侧"+
                  md.split("## 图6｜渡口茶棚｜实景站位")[-1].replace("中央木桌桌面", dest))
        def wire(obj):
            items = obj["records"][0]["data"]["reference_plan"]
            items.append(dict(items[-1], logical_id="EAST", figure_number=7, ref=new))
        md = t.paired_text("p12-wiring")
        t.rewrite("p12-wiring", mutate=wire, md_text=md+next(
            line for line in md.splitlines(True) if line.startswith("| 图6 ")).replace("图6","图7"))
        def video(obj):
            checks = obj["records"][0]["data"]["white_block_checks"]
            checks.append(dict(checks[0], entry_span_id="SP2", entry_layout_ref=new))
        lines = t.paired_text("p12-video").splitlines(True)
        t.rewrite("p12-video", mutate=video, md_text="".join(
            line+line.replace("@图片6","@图片7").replace("桌面中央","中央木桌东侧")
            if "@图片6" in line else line for line in lines).replace(
                "未被触碰", "林晚说完后将它推至桌东").replace("未触碰的账簿保持静止", "账簿被推后在桌东停稳").replace(
                "周砚在桌前站定。", "林晚把账簿推向桌东，周砚在桌前站定。"))
        return binding

    def test_bound_return(self):
        binding = self.two_entries()
        source = compile_registered("storyboard", self.t.config, WL, "p11-board", "BOARD")[0]
        self.assertEqual([e["figure_number"] for e in source["entries"]], [6, 7])
        result = self.compile()
        self.assertEqual(result["figure_numbers"], [2,3,4,6,7])
        uses = result["reference_usage"]
        self.assertEqual(uses["mounted"]["image"], 0)
        self.assertEqual([c["entry_layout_ref"] for c in uses["entries"]], [LINK, binding["entry_layout_ref"]])

    def test_stale_binding(self):
        binding = self.two_entries()
        def apply(items):
            def update(obj):
                obj["records"][0]["data"]["white_block_checks"][0]["entry_bindings"] = items
            self.t.rewrite("p10-inventory", mutate=update)
            return self.compile()
        for bad in ([], [dict(binding, entry_white_ref=LINK)], [binding,binding], [dict(binding, occurrence=1)], [dict(binding, entry_span_id="SP1")],
                    [dict(binding, source_record=dict(binding["source_record"], revision="past"))],
                    [dict(binding, state_version="changed")], [dict(binding, phase_refs=["wrong"])],
                    [dict(binding, unit="EP0002")], [dict(binding, geometry_revision="old")]):
            with self.subTest(bad=bad), self.assertRaises(Error) as caught:
                apply(bad)
            self.assertEqual(caught.exception.code, "FUSED_ENTRY_INVALID")
            self.assertIn("field", caught.exception.diagnostic)
        with self.assertRaises(Error) as mismatch:
            apply([dict(binding, entry_layout_ref=LINK)])
        self.assertEqual(mismatch.exception.code, "WHITE_BLOCK_ENTRY_STATE_MISMATCH")
        self.assertIn(7, apply([binding])["figure_numbers"])

    def test_audit_reads_binding_source_without_accepting_board(self):
        from production_project import records
        from production_records import AuditView
        self.two_entries()
        view = AuditView(self.t.state, WL, ["P10"], "SC000001", False)
        _, _, rows, _ = records(self.t.config, WL, state_override=view)
        self.assertFalse(any(row["kind"] == "storyboard" for row in rows))
        view.binding_sources = []
        with self.assertRaisesRegex(Error, "source_record"):
            records(self.t.config, WL, state_override=view)

    def test_cross_segment_reuse(self):
        from copy import deepcopy
        from production_project import records
        from production_records import binding_basis
        from production_storyboard import entry_points
        from production_validation import board_plan
        t = self.t
        fuse(t)
        data, _, rows, _ = records(t.config, WL)
        board = next(r for r in rows if r["kind"] == "storyboard")
        first = board["payload"]["segment_plan"][0]
        second = deepcopy(first)
        second.update(id="SEG000002", order=2, entry=first["exit"], handoff="反打，位置不动",
                      spans=[first["spans"].pop()])
        for seg in (first, second):
            for intent in seg["intents"].values():
                intent["shot_ref"] = seg["spans"][0]["shot_ref"]
        plans = [first, second]
        _, point = entry_points([board], {seg["id"]:seg for seg in plans}, "SC000001")
        binding = binding_basis(board, point, second["spans"][0])
        binding.update(entry_layout_ref=LINK)
        def inventory(obj):
            obj["records"][0]["data"]["white_block_checks"][0]["entry_bindings"] = [binding]
        t.rewrite("p11-board", mutate=lambda obj: obj["records"][0]["data"].update(segment_plan=plans))
        with self.assertRaisesRegex(Error, "entry_bindings"):
            records(t.config, WL)
        t.rewrite("p10-inventory", mutate=inventory)
        _, _, rows, _ = records(t.config, WL)
        plan = board_plan(data, t.state, rows, board)[1]
        self.assertEqual([(e["segment_id"], e["figure_number"]) for e in plan["entries"]],
                         [(SID, 6), ("SEG000002", 6)])

    def test_missing_source_or_unselected_target(self):
        from production_project import records
        self.two_entries()
        t = self.t
        t.state["artifacts"] = [a for a in t.state["artifacts"] if a["kind"] != "storyboard"]
        with self.assertRaisesRegex(Error, "source_record"):
            records(t.config, WL, state_override=t.state)
        def remove(obj):
            obj["records"][0]["data"]["white_block_checks"][0].pop("entry_bindings")
        t.rewrite("p10-inventory", mutate=remove)
        with self.assertRaisesRegex(Error, "EAST") as unused:
            records(t.config, WL)
        self.assertEqual(unused.exception.code, "FUSED_ENTRY_INVALID")

    def test_return_after_cutaway(self):
        from copy import deepcopy
        from production_project import records
        from production_records import binding_basis, match_entries
        from production_storyboard import entry_points
        fuse(self.t)
        _, _, rows, _ = records(self.t.config, WL)
        board = next(r for r in rows if r["kind"] == "storyboard")
        other = deepcopy(board)
        other["payload"].update(scene_id="SC000002", white_block_check={"required":False})
        plan = board["payload"]["segment_plan"][0]
        plan["spans"].insert(1, dict(plan["spans"][0], shot_ref="SC000002-SH0001"))
        segments = {SID:plan}
        boards = [board, other]
        first, again = entry_points(boards, segments, "SC000001")
        self.assertEqual((first["occurrence"], again["occurrence"]), (1, 3))
        choice = next(r for r in rows if r["kind"] == "inventory")["payload"]["white_block_checks"][0]
        with self.assertRaisesRegex(Error, "occurrence"):
            match_entries(rows, boards, {"segments":segments}, "SC000001")
        later = binding_basis(board, again, plan["spans"][2])
        choice["entry_bindings"] = [dict(later, entry_layout_ref=LINK)]
        entries = match_entries(rows, boards, {"segments":segments}, "SC000001")
        self.assertEqual([e["figure_number"] for e in entries], [6, 6])
        self.assertEqual(entries[-1]["entry_span_id"], "SP3")

    def test_entry(self):
        self.assertEqual(self.compile()["reference_usage"]["mounted"]["image"], 0)
        fuse(self.t)
        self.assertEqual(self.compile()["figure_numbers"], [2,3,4,6])

    def test_outdoor(self):
        fuse(self.t, outdoor=True)
        self.assertIn("阴天", compile_registered("image", self.t.config, WL, "p10-scenes", "FUSED")[0]["prompt"])
        self.assertEqual(self.compile()["reference_usage"]["entries"][0]["entry_layout_ref"], LINK)

    def test_indoor_and_errors(self):
        t = self.t
        fuse(t)
        self.assertIn("木板顶", compile_registered("image", t.config, WL, "p10-scenes", "FUSED")[0]["prompt"])
        md = t.paired_text("p12-video")
        for before, after, code in [
                ("青色坐姿", "灰褐色坐姿", "P12_WHITE_BLOCK_COLOR_BINDING"),
                ("青色坐姿", "非青色坐姿", "P12_WHITE_BLOCK_COLOR_BINDING"),
                ("原位替换", "对应", "P12_WHITE_BLOCK_BINDING_UNASSESSED"),
                ("四壁通顶", "矮墙", "P12_REFERENCE_INVALID"),
                ("室内缺顶、", "", "P12_REFERENCE_INVALID"),
                ("西窗之间的青色", "北门之间的青色", "P12_WHITE_BLOCK_BINDING_UNASSESSED")]:
            with self.subTest(after=after):
                t.rewrite("p12-video", md_text=md.replace(before,after,1))
                with self.assertRaises(Error) as cm:
                    self.compile()
                self.assertEqual(cm.exception.code, code)
        t.rewrite("p12-video", md_text=md)
        self.compile()
        def camera(obj):
            obj["records"][0]["data"]["ordered_shots"][0]["camera"]["angle"] = "南侧低机位仰拍"
        t.rewrite("p11-board", mutate=camera)
        md = md.replace("南侧略低平视","南侧低机位仰拍")
        t.rewrite("p12-video",md_text=md)
        with self.assertRaisesRegex(Error, "木板顶"):
            self.compile()
        t.rewrite("p12-video",md_text=md.replace("画面主体：","画面主体：上方没有木板顶，",1))
        with self.assertRaisesRegex(Error, "木板顶"):
            self.compile()
        t.rewrite("p12-video",md_text=md.replace("画面主体：","画面主体：上方露出木板顶，",1))
        self.compile()

    def test_duplicate_or_supplement(self):
        t = self.t
        fuse(t)
        text = t.paired_text("p12-wiring")
        t.rewrite("p12-video",md_text=t.paired_text("p12-video").replace("时段光影：",
            "渡口茶棚母版参考 @图片1 只补反打时的西窗背面。\n时段光影："))
        def apply(purpose):
            def extra(obj):
                items = obj["records"][0]["data"]["reference_plan"]
                items[:] = items[:4] + [dict(items[-1], logical_id="SIDE",figure_number=1,
                    representation="场景母版", ref=ref("p10-scenes","SCENE-1-T"),
                    roles=[dict(target="西窗",controls=[purpose],excludes=["人物"])],excluded_roles=["人物"])]
            t.rewrite("p12-wiring",mutate=extra,md_text=text+
                f"| 图1 | 渡口茶棚母版 | 图 | scenes.md 图1 | {purpose} | 人物 | 待制作 | 未挂载 |\n")
            return self.compile()
        with self.assertRaisesRegex(Error,"重复场景"):
            apply("空间、材质、站位")
        self.assertEqual(apply("反打补西窗背面")["figure_numbers"],[1,2,3,4,6])

    def test_slots_receipts_and_repair(self):
        t = self.t
        fuse(t)
        clean = t.paired_text("p12-wiring")
        def apply(slot):
            def bind(obj):
                plan = obj["records"][0]["data"]
                plan["reference_bindings"] = []
                delivery.register_image(t.root, plan, 6, slot)
            t.rewrite("p12-wiring",mutate=bind,md_text=clean.replace(
                "外貌、动态 | 待制作 | 未挂载", f"外貌、动态 | 已挂载 | {slot}"))
            return self.compile()
        for slot in ("@图片1","@图片3"):
            result = apply(slot)
            self.assertEqual(result["figure_numbers"],[2,3,4,6])
            self.assertEqual(result["reference_usage"]["mounted"]["image"],1)
            self.assertEqual(list(result["reference_usage"]["slots"]),[slot])
        with self.assertRaisesRegex(Error,"actual_slot"):
            apply("@图片999")
        apply("@图片1")
        t.rewrite("p12-wiring",md_text=t.paired_text("p12-wiring").replace("@图片1","@图片10"))
        with self.assertRaises(Error) as cm:
            self.compile()
        self.assertEqual(cm.exception.code,"P12_WIRING_BINDING_MISMATCH")
        apply("@图片1")
        receipt = t.root/"stub-6.json"
        receipt.write_text(json.dumps(dict(json.loads(receipt.read_text()),local_token="@图片1")))
        with self.assertRaisesRegex(Error,"mount_evidence"):
            self.compile()
        apply("@图片2")
        (t.root/"stub-6").unlink()
        with self.assertRaisesRegex(Error,"可读素材"):
            self.compile()
        apply("@图片2")

    def test_installed_routes(self):
        import shutil
        import subprocess
        import sys
        import os
        t = self.t
        fuse(t)
        dest = t.root/"skills"
        shutil.copytree(delivery.CLI.parents[2],dest,ignore=shutil.ignore_patterns("__pycache__"))
        def cli(entry,*args):
            p = subprocess.run([sys.executable, str(dest/"storyboard-director/scripts"/entry),
                *args,"--config",str(t.config)],cwd=t.root,env=dict(os.environ,
                PYTHONPATH="", N2D_REPOSITORY_ROOT=str(t.root)),text=True,capture_output=True)
            self.assertTrue(p.stdout,p.stderr)
            return json.loads(p.stdout)
        clean = t.paired_text("p12-video")
        for ok in (True,False,True):
            t.rewrite("p12-video",md_text=clean if ok else clean.replace("青色坐姿","非青色坐姿"))
            for args in (["compile","video"],["video-check"]):
                result = cli("production.py",*args,"--workline",WL,"--artifact","p12-video","--record",SID)
                self.assertEqual(result["status"]=="OK",ok,str(result)[:400])
                if not ok:
                    self.assertIn("P12_WHITE_BLOCK_COLOR_BINDING",str(result))
            report = cli("audit_contract.py","--all","--phase","P12")["reports"][0]
            unit = cli("audit_contract.py","--workline",WL,"--unit","SC000001","--phase","P12")["reports"][0]
            self.assertEqual([o for o in report["objects"] if o["record_id"]==SID],
                             [o for o in unit["objects"] if o["record_id"]==SID])
            obj = next(o for o in report["objects"] if o["record_id"]==SID)
            self.assertEqual("reference_usage" in obj.get("result",{}),ok)
            self.assertEqual("P12_WHITE_BLOCK_COLOR_BINDING" in str(report["issues"]),not ok)
            checks = video_release_checks(t.config,json.loads(t.config.read_text()),WL,"P12",state=t.state)
            self.assertEqual(next(c["status"] for c in checks if c["id"]=="P12-REFERENCE"),
                             "PASS" if ok else "FAIL")

    def test_source_cannot_replace_entry(self):
        t = self.t
        fuse(t)
        original = t.paired_text("p12-video")
        t.rewrite("p12-video",md_text=original.replace("机位沿","上一段截图覆盖本段入口。机位沿"))
        with self.assertRaisesRegex(Error,"截图"):
            self.compile()
        t.rewrite("p12-video",md_text=original.replace("机位沿","上一段截图不得覆盖本段入口。机位沿"))
        self.compile()
        t.rewrite("p12-video",md_text=original)
        self.compile()

    def test_marks_and_mutual_exclusion(self):
        from production_video import _check_marker
        from production_records import white_check
        check = dict(trigger_codes=["WB04"],required=True,entry_span_id="SP1",entry_layout_ref=LINK)
        white_check(check,segment=True)
        with self.assertRaises(Error):
            white_check(dict(check,entry_white_ref=ref("p10-white","SCENE-1-BLOCK")),segment=True)
        actor = dict(marker_carrier="色座",pose="坐姿",location_anchors=["木桌","西窗"])
        text = "林晚 @图片2 原位替换 @图片6 木桌与西窗之间的青色底座上的坐姿人偶"
        def run(line):
            _check_marker([line],{2},6,"青色","SP1","林晚",{3},occupant=actor,fused=True)
        run(text)
        with self.assertRaises(Error):
            run(text.replace("底座上的",""))
        run(text)

    def test_board_and_scene_share_capacity(self):
        from test_panel_feed import attach_feed, TITLE
        from production_video import segment_model_requirements
        t = self.t
        fuse(t)
        t.md_text = t.paired_text
        attach_feed(t)
        source = ref("grids","GRID-1")
        t.rewrite("p10-inventory",mutate=lambda o:o["records"][0]["data"]["image_figures"].append(
            dict(figure_number=7, image_target_ref=source, state="active")))
        t.rewrite("p12-video",md_text=t.paired_text("p12-video").replace(
            "时段光影：","本段生产故事板 @图片7 参考隔桌构图与先走近后停手的顺序。\n时段光影："))
        controls = ["构图","人物关系","动作节拍","镜序"]
        excludes = ["线稿风格","分格线","拼贴","身份","首尾帧"]
        clean = t.paired_text("p12-wiring")
        def apply(slot):
            def add(obj):
                plan = obj["records"][0]["data"]
                items = plan["reference_plan"]
                items[4:] = [dict(logical_id="GRID",representation="CLEAN_GRID",media_type="image",
                    necessity="optional",ref=source,figure_number=7,excluded_roles=excludes,status="planned",
                    roles=[dict(target="本段生产故事板",controls=controls,excludes=excludes)])]
                plan["reference_bindings"] = []
                delivery.register_image(t.root,plan,6,"@图片1")
                if slot:
                    delivery.register_image(t.root,plan,7,slot)
                    items[-1]["media_evidence"]["review"]["format"]="CLEAN_GRID"
                self.assertEqual(segment_model_requirements(plan)["reference_counts"]["image"],4+bool(slot))
            state = "mounted" if slot else "planned"
            binding = "已挂载 | "+slot if slot else "待制作 | 未挂载"
            line = f"| 图7 | 本段生产故事板 | 图 | {TITLE} | {'、'.join(controls)} | {'、'.join(excludes)} | {binding} |"
            text = clean.replace("外貌、动态 | 待制作 | 未挂载","外貌、动态 | 已挂载 | @图片1").replace(
                "\n\n逐格","\n"+line+"\n\n逐格",1).replace("｜无图","｜图7 "+state)
            t.rewrite("p12-wiring",md_text=text,mutate=add)
            return self.compile()["reference_usage"]["mounted"]["image"]
        self.assertEqual(apply(None),1)
        with self.assertRaisesRegex(Error,"REFERENCE_SLOT_CONFLICT"):
            apply("@图片1")
        self.assertEqual(apply("@图片2"),2)

    def test_method_assembly(self):
        from test_n2d_resources import task_with_context
        for key in ("T02","T03","T04","T05"):
            context = dict(reference_mapping=True,segment_boundaries=True,seven_section_body=True,
                           cross_segment_continuity=True,audio_dialogue_sync=True) if key == "T04" else {}
            parts = {r["id"]:r["content"] for r in task_with_context("N2D-P12-"+key,context)["resources"]}
            self.assertIn("entry_layout_ref", parts["n2d-p12-m03"])
            self.assertIn("原位替换", parts["n2d-p12-m05"])
            self.assertIn("上一段实际截图", parts["n2d-p12-m06"])


class ThreeSchemes(unittest.TestCase):
    def test_registered_static_paths(self):
        from production_templates import compile_derivative, DERIVATIVE_FIELDS
        from production_video import validate_registered_delivery
        from production_project import records
        from production_compile import consume_plan
        for scheme, expected in (("single",[1,2,3,4]), ("separate",[2,3,4,6,7]), ("fused",[2,3,4,6])):
            t=delivery.WhiteBlockContractTests()
            self.addCleanup(t.doCleanups)
            t.setUp()
            if scheme=="fused": fuse(t)
            else:
                if scheme=="single": t.state=delivery.build(t.root)
                t.state["decisions"].append(user_decision("scheme","scene_scheme",scheme,dict(project=PROJECT)))
                master=ref("p10-scenes","SCENE-1-T")
                link=ref("p10-scenes","VIEWS") if scheme=="separate" else master
                def inv(o):
                    d=o["records"][0]["data"]
                    check=d["white_block_checks"][0]
                    check.update(scene_scheme=scheme,decision_id="scheme",geometry_revision="g1",selection_basis="已选茶棚方案",scene_ref=link)
                    if scheme=="separate":
                        check.update(entry_white_ref=ref("p10-white","SCENE-1-BLOCK"))
                        d["image_figures"].append(dict(figure_number=7,image_target_ref=link,state="active"))
                t.rewrite("p10-inventory",mutate=inv)
                h="图7｜渡口茶棚｜五视图"
                def scene(o):
                    target=o["records"][-1]
                    target["locator"]["block"]=1
                    target["data"].update(geometry_revision="g1")
                    if scheme=="separate":
                        o["records"].append(make_record("VIEWS","image_target",h,1,dict(target["data"],template_id="SCENE-5",creation_mode="derivative",source_refs=[master])))
                text=t.paired_text("p10-scenes")
                if scheme=="separate":
                    fields=("changes","composition",*DERIVATIVE_FIELDS["SCENE-5"])
                    views=("只变观察位置","五格同棚","西南侧俯看北门与木桌","北门朝南，西窗在右","南墙朝北，西窗在左","西窗朝东看桌","东柱朝西看窗","北侧天光照木桌")
                    prompt = compile_derivative("SCENE-5", fields, dict(zip(fields, views)), None)["prompt"]
                    text += f"\n## {h}\n\n{delivery.FENCE}text\n{prompt}\n{delivery.FENCE}\n"
                    t.rewrite("p12-video",md_text=t.paired_text("p12-video").replace("@图片1","@图片7"))
                    def wire(obj):
                        obj["records"][0]["data"]["reference_plan"][0].update(
                            ref=link, figure_number=7, representation="五视图")
                    table = t.paired_text("p12-wiring").replace("图1","图7").replace("茶棚母版","茶棚五视图")
                    t.rewrite("p12-wiring", md_text=table, mutate=wire)
                t.rewrite("p10-scenes",md_text=text,mutate=scene)
            target={"single":"SCENE-1-T","separate":"VIEWS","fused":"FUSED"}[scheme]
            image=compile_registered("image",t.config,WL,"p10-scenes",target)[0]
            result=compile_registered("video",t.config,WL,"p12-video",SID)[0]
            data,_,rows,_=records(t.config,WL)
            row=next(r for r in rows if r["id"]==SID)
            plan=consume_plan(row["payload"],SID,row["scope"],data,t.state,rows)
            direct=validate_registered_delivery(t.root,data,t.state,WL,row,result["prompt"],rows,(t.root/"script.md").read_text(),board_context=plan)
            self.assertEqual(direct,result["p12_contract"])
            self.assertEqual(image["record_id"],target)
            self.assertEqual(direct["figure_numbers"],expected)
            self.assertEqual(direct["reference_usage"]["mounted"]["image"],0)
