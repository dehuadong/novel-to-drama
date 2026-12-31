"""P11 typed panel files: one selection kind per file, per-cell mapping, confirmed coverage."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
from production_state import Error as ConfigError
from production_records import validate_state_pairs, panel_selection_kind
from test_production_layout_v2 import pair, rec


def board_record():
    shots = []
    for n, phases in ((1, ["PHASE-1"]), (2, ["PHASE-2", "PHASE-3"])):
        shots.append({"shot_id": f"SC000001-SH000{n}", "duration_budget_ms": 3000,
                      "phase_ids": phases, "locator": {"heading": "BOARD", "block": 0},
                      "professional_refs": [], "sound_refs": [], "camera": {
                          "shot_size": "中景", "equivalent_focal_mm": 50, "angle": "平视",
                          "movement": "固定", "purpose": "结构夹具"}})
    return rec("BOARD", "storyboard", {
        "scene_id": "SC000001", "ordered_shots": shots,
        "entry_state": {}, "exit_state": {}, "state_events": [], "style_ref": {},
        "white_block_check": {"trigger_codes": [], "required": False,
                              "evidence_locator": {"heading": "BOARD", "block": 0}},
        "beats": [{"id": "BEAT-1"}, {"id": "BEAT-2"}],
        "phases": [{"id": x} for x in ("PHASE-1", "PHASE-2", "PHASE-3")],
    })


def panel(pid, selection_kind, source_refs, *, shot="SC000001-SH0001", phases=None):
    return rec(pid, "panel", {"panel_id": pid, "selection_kind": selection_kind,
                               "shot_ref": shot, "phase_refs": phases or [],
                               "purpose": "夹具", "shot_size": "中景",
                               "source_refs": source_refs})


def coverage(selection_kind, scope_refs):
    return rec("COVERAGE", "panel_coverage", {
        "selection_kind": selection_kind, "scope_refs": scope_refs,
        "basis": "按本次确认范围", "decision_ref": "测试请求：本次只覆盖声明的范围"})


class TypedPanelFileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.artifacts = [pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board_record()])]

    def add_panels(self, selection_kind, records):
        name = f"panels/SC000001/{selection_kind}.md"
        artifact = pair(self.root, "P11", "storyboard_panels", "panels-" + selection_kind,
                        name, records)
        self.artifacts.append(artifact)
        return artifact

    def rejected(self, code):
        with self.assertRaises(ConfigError) as caught:
            validate_state_pairs(self.root, self.artifacts)
        self.assertEqual(caught.exception.code, code)

    def test_typed_path_detection(self):
        self.assertEqual(panel_selection_kind("P11-storyboards/main/panels/SC000001/line_art.md"), "line_art")
        self.assertIsNone(panel_selection_kind("P11-storyboards/main/panels/SC000001.md"))

    def test_confirmed_subset_of_shots_is_valid(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        self.add_panels("line_art", [coverage("line_art", [shot]),
                                     panel("LA-1", "line_art", [shot])])
        validate_state_pairs(self.root, self.artifacts)

    def test_declared_scope_must_be_fully_covered(self):
        shot1 = {"kind": "shot", "id": "SC000001-SH0001"}
        shot2 = {"kind": "shot", "id": "SC000001-SH0002"}
        self.add_panels("line_art", [coverage("line_art", [shot1, shot2]),
                                     panel("LA-1", "line_art", [shot1])])
        self.rejected("PANEL_COVERAGE_UNMET")

    def test_story_deduction_uses_beats_and_reports_missing(self):
        b1, b2 = {"kind": "beat", "id": "BEAT-1"}, {"kind": "beat", "id": "BEAT-2"}
        self.add_panels("story_deduction", [coverage("story_deduction", [b1, b2]),
                                            panel("SD-1", "story_deduction", [b1])])
        self.rejected("PANEL_COVERAGE_UNMET")

    def test_story_deduction_beats_fully_covered(self):
        b1, b2 = {"kind": "beat", "id": "BEAT-1"}, {"kind": "beat", "id": "BEAT-2"}
        self.add_panels("story_deduction", [coverage("story_deduction", [b1, b2]),
                                            panel("SD-1", "story_deduction", [b1]),
                                            panel("SD-2", "story_deduction", [b2])])
        validate_state_pairs(self.root, self.artifacts)

    def test_action_previs_requires_declared_phase_mapping(self):
        p1, p2 = {"kind": "phase", "id": "PHASE-1"}, {"kind": "phase", "id": "PHASE-2"}
        self.add_panels("action_previs", [coverage("action_previs", [p1]),
                                          panel("AP-1", "action_previs", [p1])])
        validate_state_pairs(self.root, self.artifacts)
        # Rebuild the same path with a declared target that the panel does not reference.
        other = [coverage("action_previs", [p2]), panel("AP-1", "action_previs", [p1])]
        self.artifacts.pop()
        self.add_panels("action_previs", other)
        self.rejected("PANEL_COVERAGE_UNMET")

    def test_panel_cut_and_projection_contract(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        for changes, code in (
            ({"creates_cut": True}, "PANEL_IMPLICIT_CUT"),
            ({"creates_cut": "false"}, "INVALID_PANEL_CUT"),
            ({"projection_ref": None}, "INVALID_PROJECTION_REF"),
            ({"projection_ref": {"kind": "beat", "id": "BEAT-1"}}, "INVALID_PROJECTION_REF"),
            ({"projection_ref": {"kind": "shot", "id": []}}, "INVALID_PROJECTION_REF"),
            ({"projection_ref": {"kind": "phase", "id": " "}}, "INVALID_PROJECTION_REF"),
            ({"projection_ref": {"kind": "shot", "id": "DEAD"}}, "UNRESOLVED_PROJECTION_REF"),
            ({"projection_ref": {"kind": "phase", "id": "DEAD"}}, "UNRESOLVED_PROJECTION_REF"),
        ):
            with self.subTest(changes=changes):
                item = panel("P1", "manual_previs", [shot])
                item["data"].update(changes)
                self.add_panels("manual_previs", [coverage("manual_previs", [shot]), item])
                self.rejected(code)
                self.artifacts.pop()

    def test_projection_does_not_resolve_in_another_scene_or_workline(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        for scene, line in (("SC000002", "line-a"), ("SC000001", "line-b")):
            board = board_record()
            board["data"]["scene_id"] = scene
            for row in board["data"]["ordered_shots"]:
                row["shot_id"] = row["shot_id"].replace("SC000001", scene)
            board["data"]["ordered_shots"][0]["phase_ids"].append(line)
            self.artifacts.append(pair(self.root, "P11", "storyboard", "board-" + line,
                                       scene + ".md", [board], wl=line))
        for phase in ("line-a", "line-b"):
            with self.subTest(phase=phase):
                item = panel("P1", "line_art", [shot])
                item["data"]["projection_ref"] = {"kind": "phase", "id": phase}
                self.add_panels("line_art", [coverage("line_art", [shot]), item])
                self.rejected("UNRESOLVED_PROJECTION_REF")
                self.artifacts.pop()

    def test_each_declared_phase_needs_a_source_shot(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        phase = {"kind": "phase", "id": "PHASE-2"}
        for refs, phases, field in (([shot], ["PHASE-1", "PHASE-2"], "phase_refs[1]"),
                                    ([shot, phase], [], "source_refs[1]")):
            with self.subTest(field=field):
                item = panel("P1", "production", refs, phases=phases)
                item["data"]["projection_ref"] = {"kind": "shot", "id": "SC000001-SH0002"}
                self.add_panels("production", [coverage("production", [shot]), item])
                with self.assertRaises(ConfigError) as error:
                    validate_state_pairs(self.root, self.artifacts)
                self.assertEqual(error.exception.code, "PANEL_PHASE_SHOT_MISMATCH")
                diag = error.exception.diagnostic
                self.assertEqual((diag["field"], diag["actual"], diag["limit"]),
                                 (field, "PHASE-2", [shot["id"]]))
                self.assertEqual(diag["evidence"]["panel_id"], "P1")
                self.assertIn("SC000001-SH0002", diag["reason"])
                self.artifacts.pop()

    def test_orphan_phase_differs_from_unknown_id(self):
        board = board_record()
        board["data"]["phases"].append({"id": "ORPHAN"})
        self.artifacts[0] = pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board])
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        for phase, code in (("ORPHAN", "PANEL_PHASE_OWNER_UNKNOWN"), ("DEAD", "UNRESOLVED_PANEL_PHASE")):
            with self.subTest(phase=phase):
                self.add_panels("production", [coverage("production", [shot]),
                                               panel("P1", "production", [shot], phases=[phase])])
                self.rejected(code)
                self.artifacts.pop()

    def test_multiple_panels_shared_phase_and_explicit_composite_sources(self):
        board = board_record()
        board["data"]["ordered_shots"][1]["phase_ids"].append("PHASE-1")
        self.artifacts[0] = pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board])
        first = {"kind": "shot", "id": "SC000001-SH0001"}
        second = {"kind": "shot", "id": "SC000001-SH0002"}
        phase = {"kind": "phase", "id": "PHASE-2"}
        a = panel("P1", "production", [first], phases=["PHASE-1"])
        a["data"].update(creates_cut=False, projection_ref=first)
        b = panel("P2", "production", [first, second, phase], phases=["PHASE-1", "PHASE-2"])
        b["data"]["projection_ref"] = phase
        c = panel("P3", "production", [second], shot=second["id"], phases=["PHASE-1"])
        self.add_panels("production", [coverage("production", [first, second]), a, b, c])
        validate_state_pairs(self.root, self.artifacts)

    def test_mixed_selection_kind_in_one_typed_file_is_rejected(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        self.add_panels("line_art", [coverage("line_art", [shot]),
                                     panel("LA-1", "production", [shot])])
        self.rejected("PANEL_SELECTION_KIND_MISMATCH")

    def test_missing_or_duplicate_coverage_record_is_rejected(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        self.add_panels("line_art", [panel("LA-1", "line_art", [shot])])
        self.rejected("PANEL_COVERAGE_REQUIRED")

    def test_unknown_source_id_is_rejected(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        self.add_panels("line_art", [coverage("line_art", [shot]),
                                     panel("LA-1", "line_art", [shot, {"kind": "beat", "id": "BEAT-X"}])])
        self.rejected("UNRESOLVED_PANEL_SOURCE")

    def test_legacy_single_file_path_is_rejected(self):
        a = pair(self.root, "P11", "storyboard_panels", "legacy-panels", "panels/SC000001.md", [
            panel("LEG-1", "production", [{"kind": "shot", "id": "SC000001-SH0001"}]),
        ])
        self.artifacts.append(a)
        self.rejected("INVALID_DELIVERY_PATH")

    def test_all_declared_shots_must_be_covered_when_scope_is_all(self):
        shot1 = {"kind": "shot", "id": "SC000001-SH0001"}
        shot2 = {"kind": "shot", "id": "SC000001-SH0002"}
        self.add_panels("production", [coverage("production", [shot1, shot2]),
                                       panel("PR-1", "production", [shot1]),
                                       panel("PR-2", "production", [shot2], shot="SC000001-SH0002")])
        validate_state_pairs(self.root, self.artifacts)


def production_pair(root, segments, images):
    from test_production_layout_v2 import ref
    from test_p12_deliverable_contract import _mutate_pair
    cells, layouts, sections, refs = [], [], [], []
    for seg in segments:
        sid = seg["id"]
        heading = sid + "｜放杯"
        ids = []
        count = len(seg["spans"])
        columns = min(count, 4)
        height = (count + columns - 1) // columns
        sections.append(f"## {heading}\n{count}镜{count}格，图2甲与图4茶杯，{seg['revision']}。"
                        f"{seg['entry']}至{seg['exit']}。\n```text\n"
                        f"16:9 横版纯白 #FFFFFF，纯黑极细线，{height}行{columns}列，从左到右、从上到下。"
                        "人物居左，桌面在右，侧面固定中景，杯与手无遮挡，单格竖幅。")
        for i, span in enumerate(seg["spans"], 1):
            key = span["shot_ref"]
            ident = f"GRID-{len(cells)+1}"
            ids.append(ident)
            refs.append(dict(kind="shot", id=key))
            cell = panel(ident, "production", refs[-1:], shot=key, phases=span["phase_refs"])
            cell["data"].update(cell=i, segment_id=sid, occurrences=[span])
            cell["locator"] = dict(heading=heading, block=1)
            cell["uses"] = [ref("p11-storyboard", "BOARD-001", seg["revision"])]
            sections.append(f"第{i}格：{images[len(cells)]}")
            cells.append(cell)
        sections.append("无灰洗、无色彩、无排线阴影、无渐变、无泛黄纹理、无对话框、无文字、无数字、无箭头、无标签、无水印。\n```\n")
        layouts.append(dict(segment_id=sid, revision=seg["revision"], decision_ref="D",
                            rows=height, columns=columns, panels=ids))
    declaration = coverage("production", refs)
    declaration["id"] = "GRID-COVERAGE"
    declaration["locator"] = dict(heading="覆盖", block=0)
    declaration["data"].update(basis="user_confirmed", decision_ref="D", segments=layouts)
    art = pair(root, "P11", "storyboard_panels", "grids", "panels/SC000001/production.md",
               [declaration, *cells])
    header = (root/art["path"]).read_text(encoding="utf-8").split("## 覆盖")[0]
    _mutate_pair(root, art, md_text=header+"## 覆盖\n逐段全镜。\n"+"\n".join(sections))
    return art


class PlannedPanels(unittest.TestCase):
    images = [
        "甲在桌左，右手持杯停在胸前", "甲看向门外，腕部停住", "指节收紧，杯口向内倾",
        "甲收回目光落到桌沿", "右肘离开身侧", "手腕带杯越过桌沿", "杯底贴近桌面尚留空隙",
        "杯底触桌，拇指仍压杯沿",
        "杯立稳，食指弯在杯壁", "甲拇指稍抬", "甲食指向外松开", "杯身向右微倾",
        "甲伸指抵住杯沿", "杯底重新贴稳桌面", "食指离杯，掌心仍悬在杯旁",
        "甲低头凝视杯中水纹", "水纹映出门框", "水面平静，甲手指微缩", "掌心转向自己",
        "甲视线从杯口挪向窗边", "甲手背擦过桌沿", "手收回半途停在桌角", "甲再看一眼杯子",
        "手指蜷入掌心", "右手退至身侧，杯留在原位", "甲转头望门，双手离杯，杯稳立桌面"]

    def setUp(self):
        from copy import deepcopy
        from test_production_acceptance_gates_728 import AcceptanceTransitionTests, user_decision
        from test_n2d_p12_integration import with_intents
        from test_p12_deliverable_contract import _mutate_pair
        case = AcceptanceTransitionTests()
        self.addCleanup(case.doCleanups)
        fixture = self.fixture = case.fixture()
        self.data, self.state = case.authorized_project(fixture)
        self.root = fixture.root
        self.state["phases"][0].update(lifecycle="accepted", review_status="accepted")
        self.state["phases"][1]["revision"] = "r2"
        b = board_record()
        b["id"] = "BOARD-001"
        source = self.source = pair(self.root, "P11", "storyboard", "p11-storyboard",
                                    "SC000001.md", [b], revision="story-r2")
        self.state["artifacts"] = [a for a in self.state["artifacts"] if a["kind"] != "storyboard"] + [source]
        data = b["data"]
        data["story_deduction"] = dict(trigger="非触发", reason="单人静默放杯，无关系转折")
        original = data["ordered_shots"][0]
        seed = data["segment_plan"][0]
        data.update(ordered_shots=[], segment_plan=[])
        text = (self.root/source["path"]).read_text(encoding="utf-8").split("段意图 ")[0]
        for i, count in enumerate((8, 7, 11), 1):
            seg = deepcopy(seed)
            seg.update(id=f"SEG{i:06}", order=i, spans=[], handoff="保持杯和桌的相对位置",
                       entry=["手持杯","杯底触桌未松手","食指已离杯"][i-1],
                       exit=["杯底触桌未松手","食指已离杯","杯留桌面"][i-1])
            for _ in range(count):
                n = len(data["ordered_shots"])+1
                key = f"SC000001-SH{n:04}"
                shot = dict(original, shot_id=key, locator=dict(heading=key, block=0),
                            duration_budget_ms=1000, phase_ids=[f"PHASE-{n}"])
                data["ordered_shots"].append(shot)
                seg["spans"].append(dict(shot_ref=key, start_ms=0, end_ms=1000, phase_refs=shot["phase_ids"]))
                text += f"""## {key}
时间预算：1秒，估算，相位PHASE-{n}
叙事任务：{self.images[n-1]}，显出犹豫。
摄影：固定平视中景，50mm。
构图：杯居右下，手指无遮挡。
调度：甲在桌左。
表演与动作：{self.images[n-1]}。
光影：侧窗光照亮杯沿。
声音：室内底噪。
台词：无
剪辑：动作结束切出。
"""
            for link in seg["intents"].values():
                link["shot_ref"] = key
            data["segment_plan"].append(seg)
        self.segments = data["segment_plan"]
        text = with_intents(text+"场出口与衔接：杯留桌上。\n", self.segments)
        _mutate_pair(self.root, source, lambda o: o.update(records=[b]), text)
        self.board = production_pair(self.root, self.segments, self.images)
        self.state["artifacts"].append(self.board)
        # A user selection of only the first shot cannot shrink the planned scope.
        self.state["decisions"].append(user_decision("D","storyboard_artifact", dict(
            storyboard_artifact=True, basis="user_confirmed", selections=[dict(selection_kind="production",
            scope_refs=[dict(kind="shot", id="SC000001-SH0001")])]),
            dict(project="demo", workline="line-a", phase="P11", revision="r2")))
        self.save()

    def save(self):
        import json
        path = self.root / "production-state.json"
        # Changing a paired artifact must not roll back a separately committed task.
        if path.exists():
            current = json.loads(path.read_text(encoding="utf-8"))
            if "task_basis" in current:
                self.state["task_basis"] = current["task_basis"]
        path.write_text(json.dumps(self.state), encoding="utf-8")

    def compile(self, ident="GRID-1"):
        from production_compile import compile_registered
        return compile_registered("preview", self.fixture.config, "line-a", "grids", ident)[0]

    def checks(self):
        from production_validation import validate_configured
        return validate_configured(self.fixture.config, "production", "P11", "line-a")["checks"]

    def director_fixture(self):
        import json
        from test_production_layout_v2 import ref
        data = json.loads(self.fixture.config.read_text(encoding="utf-8"))
        data["production_spec"]["planning_contract"] = "director_segments_v1"
        self.fixture.config.write_text(json.dumps(data), encoding="utf-8")
        self.state["decisions"] = [d for d in self.state["decisions"] if d["key"] != "storyboard_artifact"]
        self.state["artifacts"].remove(self.board)

        def convert(obj):
            p = obj["records"][0]["data"]
            p["source_intents"] = p.pop("segment_plan")[0]["intents"]
            p.pop("model_key", None)
        text = (self.root/self.source["path"]).read_text(encoding="utf-8")
        self.change(self.source, convert, "\n".join(line for line in text.splitlines()
                    if not line.startswith(("段意图 ", "段落镜 ")))+"\n")
        kind = "director_previs"
        body, pages, ids = page_pair("SC000001｜"+kind, 26, draw=lambda n, _: self.images[n-1],
                                    instructions="固定平视中景，甲居桌左，侧窗冷光，杯沿反暖色，手指无遮挡。")
        cells, refs = [], []
        for i, ident in enumerate(ids, 1):
            shot = f"SC000001-SH{i:04}"
            phases = [f"PHASE-{i}"]
            refs.append(dict(kind="shot", id=shot))
            cell = panel(ident, kind, refs[-1:], shot=shot, phases=phases)
            page = pages[(i-1)//12]
            page["revision"] = "story-r2"
            cell.update(locator=page["locator"], uses=[ref("p11-storyboard", "BOARD-001", "story-r2")])
            cell["data"].update(cell=i, creates_cut=False, purpose="确认触桌与松手先后", beat_ref="BEAT-1" if i<=8 else "BEAT-2",
                                occurrences=[dict(shot_ref=shot, key_ms=500, phase_refs=phases)])
            cells.append(cell)
        declaration = rec("COVER", "panel_coverage", dict(selection_kind=kind, scope_refs=refs,
                                                         basis="default", pages=pages))
        declaration["locator"] = pages[0]["locator"]
        self.board = pair(self.root, "P11", "storyboard_panels", "grids", "panels/SC000001/director_previs.md",
                          [declaration, *cells], revision="story-r2")
        header = (self.root/self.board["path"]).read_text(encoding="utf-8").split("## ")[0]
        notes = [f"{r['data']['shot_ref']}｜500ms｜无对白｜平视固定｜接触与松手的先后是否可辨？" for r in cells]
        self.state["artifacts"].append(self.board)
        self.change(self.board, text=header+body+"\n".join(notes)+"\n")
        return data

    def test_director_scene_before_and_after_extras(self):
        from test_production_acceptance_gates_728 import user_decision
        self.director_fixture()
        manifest = self.compile("C26")["panel_delivery"]["SC000001"]["director_previs"]
        self.assertEqual((manifest["pages"],len(manifest["panels"])), (3,26))
        checks = self.checks()
        self.assertEqual([c["diagnostic"]["code"] for c in checks if c["status"]!="PASS"], ["BOARD_PLAN_UNKNOWN", "NEEDS_DECISION"])
        self.state["decisions"].append(user_decision("none","storyboard_extras",[],
            dict(project="demo", workline="line-a", phase="P11", revision="r2")))
        self.save()
        self.assertEqual([c["diagnostic"]["code"] for c in self.checks() if c["status"]!="PASS"], ["BOARD_PLAN_UNKNOWN"])
        self.state["artifacts"].remove(self.board)
        self.save()
        failure = next(c["diagnostic"] for c in self.checks() if c["id"] == "P11-STORYBOARD-BODY")
        self.assertEqual(failure["code"], "PANEL_DELIVERY_INVALID")
        self.assertEqual((failure["actual"], failure["limit"]), ([], ["director_previs"]))
        self.assertTrue(failure["requirement_source"].endswith("#N2D-P11-M08-DIRECTOR"))

    def test_director_registered_single_fault_and_restore(self):
        import json
        from copy import deepcopy
        self.director_fixture()
        original = json.loads((self.root/self.board["record_path"]).read_text())["records"]
        for fault in ("window", "phase", "beat", "cut", "revision", "missing", "locator"):
            with self.subTest(fault=fault):
                bad = deepcopy(original)
                moment = bad[8]["data"]["occurrences"][0]
                if fault == "window":
                    moment["key_ms"] = 1000
                elif fault == "phase":
                    moment["phase_refs"] = ["PHASE-7"]
                elif fault == "beat":
                    bad[8]["data"]["beat_ref"] = "other"
                elif fault == "cut":
                    bad[8]["data"]["creates_cut"] = True
                elif fault == "revision":
                    bad[0]["data"]["pages"][1]["revision"] = "stale"
                elif fault == "missing":
                    bad.pop(8)
                else:
                    bad[8]["locator"] = bad[-1]["locator"]
                self.change(self.board, lambda obj: obj.update(records=bad))
                with self.assertRaises(ConfigError):
                    self.compile("C26")
                self.change(self.board, lambda obj: obj.update(records=original))
                self.assertIn("SC000001", self.compile("C26")["panel_delivery"])

    def test_named_attachments_and_withdrawal(self):
        from test_production_layout_v2 import ref
        from test_production_acceptance_gates_728 import user_decision
        self.director_fixture()
        scope = dict(project="demo", workline="line-a", phase="P11", revision="r2",
                     unit="SC000001", scene="SC000001")
        choice = user_decision("picked", "storyboard_extras", [], scope)
        self.state["decisions"].append(choice)
        for kind, axis, numbers in (("story_deduction", "beat", [8]), ("line_art","shot",[7,8]),
                                    ("action_previs","phase",[8])):
            text, pages, _ = page_pair("SC000001｜"+kind,len(numbers),draw=lambda i, _: self.images[numbers[i-1]-1])
            pages[0].update(revision="story-r2", panels=[])
            targets, cells = [], []
            for i,n in enumerate(numbers,1):
                shot = f"SC000001-SH{n:04}"
                phase = f"PHASE-{n}"
                targets.append(dict(kind=axis, id=dict(beat="BEAT-1",shot=shot,phase=phase)[axis]))
                key = kind+str(i)
                pages[0]["panels"].append(key)
                item = panel(key,kind,targets[-1:],shot=shot,phases=[phase])
                item.update(locator=pages[0]["locator"],uses=[ref("p11-storyboard","BOARD-001","story-r2")])
                item["data"].update(cell=i,creates_cut=False,key_ms=500)
                cells.append(item)
            selection = dict(selection_kind=kind,scope_refs=targets)
            if kind=="action_previs":
                selection.update(interval=dict(shot_ref=shot,start_ms=400,end_ms=600))
            choice["value"].append(selection)
            cover = rec(kind+"-cover","panel_coverage",dict(selection, basis="user_confirmed",
                                                          decision_ref="picked",pages=pages))
            cover.update(locator=pages[0]["locator"])
            art = pair(self.root,"P11","storyboard_panels",kind,f"panels/SC000001/{kind}.md",
                       [cover,*cells],revision="story-r2")
            header = (self.root/art["path"]).read_text(encoding="utf-8").split("## ")[0]
            self.state["artifacts"].append(art)
            self.change(art,text=header+text)
        self.assertEqual(len(self.compile("C1")["panel_delivery"]["SC000001"]),4)
        self.change(art,lambda obj: obj["records"][1]["data"].update(key_ms=600))
        with self.assertRaisesRegex(ConfigError,"区间"):
            self.compile("C1")
        self.change(art,lambda obj: obj["records"][1]["data"].update(key_ms=500))
        self.assertIn("action_previs",self.compile("C1")["panel_delivery"]["SC000001"])
        self.state["decisions"].append(user_decision("revised","storyboard_extras",choice["value"][:2],
                                                   scope,"2026-12-21T00:00:00Z"))
        self.save()
        with self.assertRaisesRegex(ConfigError,"应交"):
            self.compile("C1")
        self.state["artifacts"].remove(art)
        self.save()
        self.assertEqual(set(self.compile("C1")["panel_delivery"]["SC000001"]),
                         {"director_previs", "story_deduction", "line_art"})

    def test_three_sheets(self):
        from production_compile import consume_plan
        from production_project import records
        from test_production_layout_v2 import ref
        checks = self.checks()
        self.assertFalse([c for c in checks if c["status"] != "PASS"])
        manifest = next(c["manifest"] for c in checks if c["id"] == "BOARD-PLAN")
        self.assertEqual([s["count"] for s in manifest["production"]], [8,7,11])
        data, _, rows, _ = records(self.fixture.config, "line-a")
        source = ref("p11-storyboard", "BOARD-001", "story-r2")
        for sheet in manifest["production"]:
            result = self.compile(sheet["panels"][0])
            self.assertEqual(result["panel_delivery"], manifest)
            actual = [next(r["payload"] for r in rows if r["id"] == pid) for pid in sheet["panels"]]
            spans = [dict(shot_ref=s["shot_ref"], phase_refs=s["phase_refs"],
                          source_interval=dict(start_ms=s["start_ms"], end_ms=s["end_ms"]))
                     for p in actual for s in p["occurrences"]]
            video = dict(entry_state_ref=source, exit_state_ref=source, plan_revision="story-r2", ordered_spans=spans)
            consume_plan(video, sheet["segment_id"], source["scope"], data, self.state, rows)
            spans.reverse()
            with self.assertRaises(ConfigError):
                consume_plan(video, sheet["segment_id"], source["scope"], data, self.state, rows)
        self.assertIn("杯底触桌，拇指仍压杯沿", self.compile()["prompt"])
        self.assertNotIn("食指离杯", self.compile()["prompt"])

    def change(self, artifact, mutate=None, text=None):
        from test_p12_deliverable_contract import _mutate_pair
        _mutate_pair(self.root, artifact, mutate, text)
        self.save()

    def test_loss_reorder_and_restore(self):
        import json
        from copy import deepcopy
        original = json.loads((self.root/self.board["record_path"]).read_text(encoding="utf-8"))["records"]
        doc = (self.root/self.board["path"]).read_text(encoding="utf-8")
        def submit(records, text=doc):
            self.change(self.board, lambda obj: obj.update(records=records), text)
        for case in ("first_only","omit_sheet","reorder","stale_interval","shared","wrong_kind","stale_revision",
                     "dropped_line","placeholder","wrong_style","duplicate","cut"):
            with self.subTest(case=case):
                rows, text = deepcopy(original), doc
                layouts = rows[0]["data"]["segments"]
                if case == "first_only":
                    del rows[2:9]
                    layouts[0]["panels"] = ["GRID-1"]
                    rows[0]["data"]["scope_refs"][1:8] = []
                elif case == "omit_sheet":
                    del rows[9:16]
                    del layouts[1]
                    del rows[0]["data"]["scope_refs"][8:15]
                elif case == "reorder":
                    rows[1], rows[2] = rows[2], rows[1]
                elif case == "stale_interval":
                    rows[1]["data"]["occurrences"][0]["end_ms"] = 950
                elif case == "shared":
                    for row in rows[9:16]:
                        row["locator"] = rows[1]["locator"]
                elif case == "wrong_kind":
                    rows[1]["data"]["selection_kind"] = "story_deduction"
                elif case == "stale_revision":
                    layouts[1]["revision"] = "story-r1"
                elif case == "dropped_line":
                    text = text.replace("第8格：", "备注：")
                elif case == "placeholder":
                    text = text.replace(self.images[7], "待补")
                elif case == "wrong_style":
                    text = text.replace("纯黑极细线", "彩色厚涂")
                elif case == "duplicate":
                    text = text.replace(self.images[7], self.images[6])
                else:
                    rows[1]["data"]["creates_cut"] = True
                submit(rows, text)
                with self.assertRaises(ConfigError):
                    self.compile()
                submit(original)
                self.assertEqual(len(self.compile()["panel_delivery"]["production"]), 3)

    def test_no_sheets_and_disabled(self):
        self.state["artifacts"].remove(self.board)
        self.save()
        self.assertIn("PANEL_DELIVERY_INVALID", [c.get("diagnostic", {}).get("code") for c in self.checks()])
        self.state["decisions"][-1]["value"] = False
        self.save()
        checks = self.checks()
        self.assertFalse([c for c in checks if c["status"] != "PASS"])
        plan = next(c for c in checks if c["id"] == "BOARD-PLAN")
        self.assertEqual(len(plan["manifest"]["exemptions"]), 3)
        self.assertTrue(all(d["final_previs"] for d in plan["duties"].values()))

    def test_merge_requires_two_ordered_beats(self):
        import json
        rows = json.loads((self.root/self.board["record_path"]).read_text(encoding="utf-8"))["records"]
        text = (self.root/self.board["path"]).read_text(encoding="utf-8")
        first = rows[0]["data"]["segments"][0]
        first["panels"].pop()
        combined = rows[7]["data"]
        other = rows.pop(8)["data"]
        for k in ("phase_refs", "source_refs", "occurrences"):
            combined[k].extend(other[k])
        text = text.replace("8镜8格", "8镜7格").replace("尚留空隙\n第8格：", "而后")
        def submit():
            self.change(self.board, lambda obj: obj.update(records=rows), text)
        submit()
        with self.assertRaisesRegex(ConfigError, "合格"):
            self.compile()
        combined["merge_reason"] = "同侧固定中景，连续落杯，以杯底接触桌面、拇指未放为判断点"
        submit()
        sheet = self.compile()["panel_delivery"]["production"][0]
        self.assertEqual((sheet["shots"],sheet["count"]), (8,7))
        combined["occurrences"].pop()
        submit()
        with self.assertRaises(ConfigError):
            self.compile()

    def test_story_grid(self):
        self.exercise_story_grid()

    def exercise_story_grid(self):
        from test_production_layout_v2 import ref
        def trigger(obj):
            obj["records"][0]["data"]["story_deduction"] = dict(trigger="重场",reason="放杯后迟疑，决定离开")
        self.change(self.source, trigger)
        with self.assertRaisesRegex(ConfigError, "story_deduction"):
            self.compile()
        for stages, width, picks in [
            ("建立 触发 转折 结果",2,[0,3,7,25]),
            ("建立 触发 行动 受阻 转折 结果",3,[0,3,7,11,14,25]),
            ("空间 建立 触发 行动 对抗 强化 转折 结果 余波",3,[0,1,3,6,11,12,14,24,25])]:
            beats = [dict(kind="beat", id=f"BEAT-{n}") for n in (1,2)]
            declaration = coverage("story_deduction", beats)
            declaration["id"] = "STORY-COVER"
            declaration["data"].update(rows=len(picks)//width, columns=width, basis="user_confirmed",decision_ref="D")
            lines = [f"## 剧情\n```text\n{len(picks)//width}行{width}列，甲在桌左，左侧窗光，始终只有一只杯。"]
            cells = []
            for i,(stage,n) in enumerate(zip(stages.split(),picks),1):
                c = panel(f"BEAT-CELL-{i}", "story_deduction", [beats[int(n>=7)]], shot=f"SC000001-SH{n+1:04}")
                c["locator"] = dict(heading="剧情",block=1)
                c["data"].update(cell=i, stage=stage)
                c["uses"] = [ref("p11-storyboard", "BOARD-001","story-r2")]
                cells.append(c)
                lines.append(f"第{i}格："+self.images[n])
            art = pair(self.root,"P11","storyboard_panels","story","panels/SC000001/story_deduction.md",
                       [declaration,*cells])
            self.state["artifacts"].append(art)
            text = (self.root/art["path"]).read_text(encoding="utf-8").split("## 剧情")[0]
            self.change(art, text=text+"\n".join(lines+["```\n"]))
            self.assertEqual(self.compile()["panel_delivery"]["story_deduction"][0]["count"],len(picks))
            self.change(art,lambda o:o["records"][2]["data"].update(stage="结果"))
            with self.assertRaisesRegex(ConfigError, "因果"):
                self.compile()
            self.state["artifacts"].remove(art)

    def test_replay_and_repair(self):
        import json
        from audit_contract import initialize, audit
        from production_contract import execute
        from test_production_acceptance_gates_728 import user_decision
        unit, wl = "SC000001", "line-a"
        args = self.fixture.config, wl, unit
        model = dict(model_key="seedance25", source="confirmed")
        self.data["production_spec"]["video_model"] = dict(model,decision_id="video_model")
        self.fixture.config.write_text(json.dumps(self.data),encoding="utf-8")
        self.state["decisions"].extend([
            user_decision("video_model","video_model",model,dict(project="demo")),
            user_decision("units","delivery_units",dict(scope="all",units=[dict(id=unit,range="all")]),
                          dict(project="demo",workline=wl,revision="script-r1"))])
        self.save()
        initialize(*args, True, initialize(*args)["preview_id"])
        for tid in ("N2D-P11-T04","N2D-P11-T05"):
            req = (*args,tid,"P11",dict(speakers=[],budget=dict(limit=500000,reserve=100,output=100)),False)
            job = execute(*req)
            self.assertFalse(job["failures"] or job["pending"], job.get("failures"))
            self.assertEqual(len(job["panel_manifest"][0]["production"]),3)
            execute(*req,True,job["preview_id"])
        ledger = self.root/"交付/line-a/分集登记/SC000001.md"
        before = ledger.read_bytes()
        self.assertIn("SEG000003",before.decode())
        def replay():
            report = audit(*args,"P11")["reports"][0]
            self.assertEqual(ledger.read_bytes(),before)
            self.assertEqual([t["task"] for t in report["tasks"] if any(
                m["id"]=="n2d-p11-m08" for m in t["methods"])],["N2D-P11-T04","N2D-P11-T05"])
            return [i["code"] for i in report["issues"] if i["code"]!="TASK_REPLAY_REQUIRED"]
        self.assertEqual(replay(),[])
        original = (self.root/self.board["path"]).read_text(encoding="utf-8")
        self.change(self.board,text=original.replace(self.images[7],"待补"))
        self.assertIn("PANEL_DELIVERY_INVALID",replay())
        self.change(self.board,text=original)
        self.assertEqual(replay(),[])

    def test_installed_methods(self):
        import shutil
        from production_resources import task, skills_dir
        for name in ("storyboard-director","storyboard-development","visual-asset-prompt-design"):
            shutil.copytree(skills_dir()/name, self.root/"skills"/name)
        def read(tid, enabled):
            return {r["id"]:r["content"] for r in task(tid, root=self.root,
                    context=dict(storyboard_artifact=enabled))["resources"]}
        for tid in ("N2D-P11-T04","N2D-P11-T05"):
            self.assertNotIn("n2d-p11-m08",read(tid, False))
            body = read(tid,True)["n2d-p11-m08"]
            for label in ("CLEAN_GRID","逐镜线稿卡","动作专项预演","历史只读","第1格"):
                self.assertIn(label,body)
            doc = self.root/"skills/storyboard-development/references/storyboard-and-previs.md"
            original = doc.read_bytes()
            doc.unlink()
            with self.assertRaises(ConfigError):
                read(tid,True)
            doc.write_bytes(original)
            self.assertEqual(read(tid,True)["n2d-p11-m08"],body)

    def test_specialist_when_production_closed(self):
        from production_resources import task
        from test_production_layout_v2 import ref
        self.state["artifacts"].remove(self.board)
        self.state["decisions"][-1]["scope"]["unit"] = "SC000001"
        for kind, target in [("line_art",dict(kind="shot",id="SC000001-SH0001")),
                             ("action_previs",dict(kind="phase",id="PHASE-1"))]:
            value = self.state["decisions"][-1]["value"]
            value.update(storyboard_artifact=False, selections=[dict(selection_kind=kind,scope_refs=[target])])
            declaration = coverage(kind,[target])
            declaration["data"].update(decision_ref="D", basis="user_confirmed")
            c = panel("DIAG",kind,[target],phases=["PHASE-1"])
            c["uses"] = [ref("p11-storyboard","BOARD-001","story-r2")]
            art = pair(self.root, "P11", "storyboard_panels", "local", "panels/SC000001/"+kind+".md",
                       [declaration,c],prompt_text={"DIAG":"甲在桌左，右手握杯，桌前无挡。"})
            self.state["artifacts"].append(art)
            self.save()
            for tid in ("N2D-P11-T04","N2D-P11-T05"):
                result = task(tid, project_config=self.data, state=self.state, decisions=self.state["decisions"],
                              decision_scope=dict(workline="line-a",unit="SC000001"))
                self.assertIn("n2d-p11-m08",[r["id"] for r in result["resources"]])
            self.assertFalse([c for c in self.checks() if c["status"] != "PASS"])
            self.state["artifacts"].remove(art)
            self.save()
            self.assertIn("PANEL_COVERAGE_FILE_MISSING",[c.get("diagnostic",{}).get("code") for c in self.checks()])

    def test_manual_history_is_read_only(self):
        from copy import deepcopy
        from production_records import publish_pairs
        old = deepcopy(self.state)
        with tempfile.TemporaryDirectory() as tmp:
            kind = "manual_previs"
            target = [dict(kind="shot",id="SC000001-SH0001")]
            art = pair(Path(tmp), "P11", "storyboard_panels", "legacy",
                       "panels/SC000001/manual_previs.md",
                       [coverage(kind,target),panel("OLD",kind,target)])
            old["artifacts"].append(art)
            with self.assertRaises(ConfigError) as caught:
                publish_pairs(self.fixture.config,old,tmp)
            self.assertEqual(caught.exception.code,"PANEL_HISTORY_ONLY")
            self.assertFalse((self.root/art["path"]).exists())

    def test_scoped_exception_and_wrong_segment(self):
        from production_decisions import board_duties
        from production_preview import panel_delivery
        from production_project import records
        from production_validation import board_plan
        data, _, rows, _ = records(self.fixture.config,"line-a")
        source = next(r for r in rows if r["kind"]=="storyboard")
        boards, plan = board_plan(data,self.state,rows,source)
        sid = "SEG000002"
        seg = plan["segments"][sid]
        seg.update(scene_type="纯过渡",exemptions=[dict(kind="production",segment=sid,
            unit="SC000001",revision="story-r2",reason="静默空桌",owner="导演",basis="单镜过场")])
        def due():
            return {i:board_duties(data,self.state,"line-a","SC000001",s,boards) for i,s in plan["segments"].items()}
        with self.assertRaises(ConfigError):
            due()
        seg["spans"] = seg["spans"][:1]
        self.assertFalse(due()[sid]["production"])
        self.assertTrue(due()[sid]["final_previs"])
        with self.assertRaisesRegex(ConfigError,"应交段"):
            panel_delivery(self.root,boards,plan,due(),rows,self.state["decisions"])
        group = [r for r in rows if r["kind"]=="panel_coverage"][0]["payload"]
        group["segments"].pop(1)
        del group["scope_refs"][8:15]
        rows = [r for r in rows if r["id"] not in {f"GRID-{i}" for i in range(9,16)}]
        with self.assertRaisesRegex(ConfigError,"正文板数"):
            panel_delivery(self.root,boards,plan,due(),rows,self.state["decisions"])
        path = self.root/self.board["path"]
        doc = path.read_text(encoding="utf-8")
        self.change(self.board,text=doc[:doc.index("## SEG000002")]+doc[doc.index("## SEG000003"):])
        result = panel_delivery(self.root,boards,plan,due(),rows,self.state["decisions"])
        self.assertEqual([s["count"] for s in result["production"]],[8,11])
        self.assertEqual(result["exemptions"][0]["segment_id"],sid)
        self.state["decisions"][-1]["value"]["required_segments"] = [sid]
        with self.assertRaises(ConfigError):
            due()

    def test_cross_scene_single_owner(self):
        from copy import deepcopy
        from production_project import records
        from production_storyboard import segment_plan
        from production_preview import panel_delivery
        from production_decisions import board_duties
        from test_production_layout_v2 import ref
        data, _, rows, _ = records(self.fixture.config,"line-a")
        first = next(r for r in rows if r["kind"]=="storyboard")
        following = deepcopy(first)
        following.update(id="NEXT")
        following["source_locator"].update(artifact_id="next-board",path="P11-storyboards/line-a/SC000002.md")
        last = first["payload"]["ordered_shots"].pop()
        old = last["shot_id"]
        key = last["shot_id"] = "SC000002-SH0001"
        following["payload"].update(scene_id="SC000002",ordered_shots=[last],segment_plan=[])
        boards = [first,following]
        seg = first["payload"]["segment_plan"][-1]
        span = seg["spans"][-1]
        span.update(shot_ref=key,board_ref=ref("next-board","NEXT","story-r2"))
        for link in seg["intents"].values():
            link["shot_ref"] = key
        rows.append(following)
        for row in rows:
            if row["kind"] in ("panel","panel_coverage"):
                import json
                row["payload"] = json.loads(json.dumps(row["payload"]).replace(old,key))
        plan = segment_plan(boards,30000)
        def read():
            duties = {i:board_duties(data,self.state,"line-a","SC000001",s,boards)
                      for i,s in plan["segments"].items()}
            return panel_delivery(self.root,boards,plan,duties,rows,self.state["decisions"])
        self.assertEqual(read()["production"][-1]["path"],self.board["path"])
        duplicate = deepcopy(next(r for r in rows if r["kind"]=="panel_coverage"))
        duplicate["source_locator"]["path"] = self.board["path"].replace("SC000001","SC000002")
        rows.append(duplicate)
        with self.assertRaisesRegex(ConfigError,"超出范围"):
            read()
        rows.pop()
        self.assertEqual(len(read()["production"]),3)


    def test_named_beat_must_exist_and_be_delivered(self):
        value = self.state["decisions"][-1]["value"]
        target = dict(kind="beat", id="MISSING")
        value["selections"].append(dict(selection_kind="story_deduction",scope_refs=[target]))
        self.save()
        with self.assertRaisesRegex(ConfigError, "MISSING"):
            self.compile()
        self.assertIn("PANEL_DELIVERY_INVALID", [c.get("diagnostic",{}).get("code") for c in self.checks()])
        target.update(id="BEAT-1")
        self.save()
        with self.assertRaisesRegex(ConfigError, "story_deduction"):
            self.compile()
        self.exercise_story_grid()


# Fixed acceptance oracle, independent of the runtime rule parser.
LAYOUTS = ((1,), (2,), (3,), (2, 2), (3, 2), (3, 3), (4, 3), (4, 4),
           (3, 3, 3), (4, 4, 2), (4, 4, 3), (4, 4, 4))
PAGE_COUNTS = (*range(1, 13), 13, 22, 24, 26, 35)


def page_pair(owner, count, *, first=1, ratios=None, instructions="", draw=None):
    pages, ids, lines = [], [], []
    for offset in range(0, count, 12):
        page = len(pages) + 1
        n = min(12, count - offset)
        rows = list(LAYOUTS[n-1])
        canvas = (ratios or {}).get(page, "16:9")
        heading = f"{owner}｜第{page:02}页"
        begin = offset + first
        cells = [f"C{i}" for i in range(begin, begin + n)]
        ids.extend(cells)
        pages.append(dict(page=page, revision="v1", first_cell=begin, last_cell=begin+n-1,
                          panels=cells, locator=dict(heading=heading, block=1),
                          row_counts=rows, canvas_ratio=canvas, frame_ratio="9:16"))
        lines.extend([f"### {heading}", "```text",
                      f"恰好{n}格，逐行{'/'.join(map(str, rows))}，画布{canvas}，成片9:16", instructions])
        for i in range(begin, begin+n):
            action = f"甲右手持信，沿廊向前走到第{i}根柱旁"
            lines.append(f"第{i}格：" + (draw(i, action) if draw else action))
        lines.append("```")
    return "\n".join(lines) + "\n", pages, ids


class AttachmentPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from production_runtime import load_registered_modules
        load_registered_modules()

    def read(self, kind, text, pages, ids, **options):
        from production_preview import read_panel_pages
        cells = [dict(id=key, version={"revision": "v1"},
                      payload=dict(selection_kind=kind, cell=i+1),
                      source_locator={"locator": {"heading": f"SC000001｜{kind}｜第{i//12+1:02}页", "block": 1}})
                 for i, key in enumerate(ids)]
        return read_panel_pages(text, dict(selection_kind=kind, pages=pages), cells,
                                scene="SC000001", kind=kind, revision="v1", frame_ratio="9:16", **options)

    def test_four_p11_readers_use_actual_cells(self):
        for kind in ("director_previs", "story_deduction", "line_art", "action_previs"):
            for count in PAGE_COUNTS:
                with self.subTest(kind=kind, count=count):
                    pair = page_pair("SC000001｜"+kind, count)
                    prompts = self.read(kind, *pair)
                    self.assertEqual(len(prompts), (count+11)//12)
                    self.assertIn(f"第{count}格：甲右手持信", prompts[-1])
                    if count == 22:
                        self.assertIn("逐行4/4/2", prompts[1])
                        self.assertIn("第13格：甲右手持信", prompts[1])

    def test_attachment_page_faults_and_recovery(self):
        from copy import deepcopy
        from production_preview import _grid
        kind = "director_previs"
        text, pages, ids = page_pair("SC000001｜"+kind, 22)
        for field, bad in (("page", 1), ("first_cell", 12), ("last_cell", 23),
                           ("revision", "v0"), ("panels", ids[12:][::-1]),
                           ("locator", pages[0]["locator"]), ("canvas_ratio", "3:4"),
                           ("frame_ratio", "16:9"), ("row_counts", [5, 5]),
                           ("row_counts", [4, 4, 2, 0])):
            changed = deepcopy(pages)
            changed[1][field] = bad
            with self.subTest(field=field), self.assertRaises(ConfigError):
                self.read(kind, text, changed, ids)
        for bad in (text.replace("4/4/2", "2×5"), text.replace("第02页", "第01页"),
                    text.replace("第13格", "第12格"), text.replace("第21格", "第23格"),
                    text.replace("第17格：", "第17格：\n"), text.replace("```text", "```json"),
                    text.replace("第22格：", "第23格：占位\n第22格："),
                    text+"\n```text\n额外块\n```"):
            with self.assertRaises(ConfigError):
                self.read(kind, bad, pages, ids)
        for bad in (pages[:1], pages + [pages[-1]], None, []):
            with self.assertRaises(ConfigError):
                self.read(kind, text, bad, ids)
        with self.assertRaises(ConfigError):
            _grid(text, [], dict(pages=pages), "SC000001", False)
        self.assertEqual(len(self.read(kind, text, pages, ids)), 2)

    def test_canvas_precedence_and_safety_frame(self):
        for kind in ("director_previs", "story_deduction", "line_art", "action_previs"):
            for raw, normalized in (("9:16","9:16"), ("4:3","4:3"), ("3:4","3:4"),
                                    ("21:9","7:3"), ("32:18","16:9")):
                pair = page_pair("SC000001｜"+kind, 13, ratios={1:normalized, 2:"3:4"})
                for options in (dict(workline_ratio=raw), dict(canvas_ratio=raw, workline_ratio="1:1")):
                    prompts = self.read(kind, *pair, **options, page_ratios={2:"3:4"})
                    self.assertIn("逐行4/4/4", prompts[0])
                    self.assertIn("成片9:16", prompts[1])
        for bad in ("0:3", "-1:2", "1:0", "1.5:2", "x", False):
            with self.assertRaises(ConfigError):
                self.read(kind, *pair, canvas_ratio=bad, page_ratios={2:"3:4"})


if __name__ == "__main__":
    unittest.main()
