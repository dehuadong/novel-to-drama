import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_resources import task, resource
from production_storyboard import apply_events, validate


class StoryboardResourceTests(unittest.TestCase):
    def test_six_phase_tasks_and_conditional_specialist_routes(self):
        expected = {
            1: {"n2d-p11-t01", "n2d-p11-m01", "n2d-p10-m01", "n2d-p10-m09"},
            2: {"n2d-p11-t02",
                "n2d-p10-m04", "n2d-p10-m06", "n2d-p11-m07"},
            3: {"n2d-p11-t03", "style-translation"},
            4: {"n2d-p11-t04", "n2d-p11-m07"},
            5: {"n2d-p11-t05", "n2d-p11-m09"},
            6: {"n2d-p11-t06", "n2d-p11-m07", "n2d-p11-world-state-contract", "n2d-p11-m10"},
        }
        contexts = {
            2: {"complex_space": False},
            3: {"style_fit": False},
            4: {"storyboard_artifact": False},
        }
        for number, required in expected.items():
            result = task(f"N2D-P11-T{number:02d}", context=contexts.get(number, {}))
            self.assertTrue(required <= {item["id"] for item in result["resources"]})
            self.assertEqual(result["phase"], "P11")

        t2 = {r["id"] for r in task("N2D-P11-T02", context={"complex_space": True})["resources"]}
        self.assertTrue({"n2d-p10-m08", "n2d-p10-tpl-white-block"} <= t2)
        t2_simple = {r["id"] for r in task("N2D-P11-T02", context={"complex_space": False})["resources"]}
        self.assertNotIn("n2d-p10-m08", t2_simple)
        self.assertNotIn("n2d-p11-m02", t2_simple)
        self.assertNotIn("n2d-p11-m03", t2_simple)

        t3_mixed = {r["id"] for r in task("N2D-P11-T03", context={"style_fit": False})["resources"]}
        for owner in ("real", "martial", "fantasy", "cam", "fight", "vfx"):
            self.assertNotIn(f"n2d-p11-{owner}-t01", t3_mixed)
        for legacy in ("n2d-p11-m04", "n2d-p11-m05", "n2d-p11-m06"):
            self.assertNotIn(legacy, t3_mixed)

        t3_style = {r["id"] for r in task("N2D-P11-T03", context={
            "style_fit": True})["resources"]}
        self.assertTrue({"n2d-p10-m09", "style-fit", "style-translation"} <= t3_style)

    def test_space_trigger_method_and_approved_entry_are_distinct(self):
        def assembled(number, **context):
            rows = task(f"N2D-P11-T0{number}", context=context)["resources"]
            return {r["id"]: r["content"] for r in rows}

        scene = assembled(1)
        check = scene["n2d-p10-white-check"]
        for n in range(1, 8):
            self.assertIn(f"WB0{n}", check)
        for term in ("WB01—WB07", "trigger_codes", "required", "同轴反打", "N2D-P11-TPL-SHOT"):
            self.assertIn(term, scene["n2d-p11-t01"])
        for enabled in (False, True):
            space = assembled(2, complex_space=enabled)
            self.assertEqual(space["n2d-p10-white-check"], check)
            for key in ("n2d-p10-m08", "n2d-p10-white-fixed", "n2d-p10-tpl-white-block"):
                self.assertEqual(key in space, enabled)
            self.assertRegex(space["n2d-p11-t02"], r"融合[^。]*true")
            self.assertRegex(space["n2d-p11-t02"], r"方法复核[^。]*不授权")
        shot = resource("n2d-p11-tpl-shot")["content"]
        layout = resource("n2d-p11-tpl-space")["content"]
        for n in (4, 5):
            for enabled in (False, True):
                texts = assembled(n, storyboard_artifact=enabled)
                self.assertIn("N2D-P11-TPL-SHOT", texts[f"n2d-p11-t0{n}"])
                for template in (shot, layout, resource("n2d-p11-tpl-state")["content"]):
                    self.assertEqual(texts["n2d-p11-m07"].count(template), 1)
                self.assertIn("同版", texts["n2d-p11-world-state-contract"])
        self.assertRegex(shot, r"separate[^。]*WHITE-EMPTY[^。]*WHITE-BLOCK[^。]*white_block")
        self.assertRegex(shot, r"fused[^。]*同版[^。]*SCENE-FUSED[^。]*scene_layout[^。]*免同用途")
        self.assertIn("纯白模不得替代", shot)
        self.assertRegex(shot, r"白模栏[^。]*未触发[^。]*图号")
        review = assembled(5)["n2d-p11-t05"]
        self.assertRegex(review, r"entry_white_ref[^。]*entry_layout_ref[^。]*互斥")
        for term in ("同入口复用", "几何版本", "换手"):
            self.assertIn(term, layout)
        entry = assembled(4, storyboard_artifact=False)["n2d-p11-t04"]
        self.assertIn("错绑只修引用", entry)
        self.assertRegex(entry, r"按权限调用 `visual-asset-prompt-design`[^。]*#N2D-P10-T04[^。]*#N2D-P10-T05[^。]*回原镜")

    def test_scene_inputs_and_budget_reach_their_task_slices(self):
        def assembled(number, **context):
            return {r["id"]: r["content"] for r in task(f"N2D-P11-T0{number}", context=context)["resources"]}

        for number, terms in [(1, ("production_requirements", "aspect_ratio", "medium", "record_path",
                                  "document.path", "locator", "style_ref", "image_target", "无权")),
                              (5, ("只变画幅", "关键相位", "邻镜连续性", "N2D-P11-TPL-SHOT", "交用户决定"))]:
            key = f"n2d-p11-t0{number}"
            entry = assembled(number)[key]
            self.assertEqual(entry, resource(key)["content"])
            for term in terms:
                self.assertIn(term, entry)
        shot = resource("n2d-p11-tpl-shot")["content"]
        for attachments in (False, True):
            self.assertEqual(assembled(4, storyboard_artifact=attachments)["n2d-p11-m07"].count(shot), 1)
        for term in ("横版人物板", "4.5 字/秒", "仅普通短促且无指定演法", "慢说", "同步取并集",
                     "跨镜动作", "duration_budget_ms", "scene_unit_map", "估算，未实测",
                     "phase_refs", "source_interval", "保留镜号和剧情预算"):
            self.assertIn(term, shot)

    def test_retained_p11_modules_and_seven_templates_are_extractable(self):
        for number in (1, 7, 8, 9):
            result = resource(f"n2d-p11-m{number:02d}")
            self.assertEqual(result["anchor"], f"N2D-P11-M{number:02d}")
            self.assertIn(result.get("heading", result["anchor"]), result["content"])
        for key in ("beat", "space", "shot", "state", "action", "vfx", "panel"):
            result = resource("n2d-p11-tpl-" + key)
            if key == "vfx":
                self.assertEqual(result["anchor"], "N2D-P11-TPL-VFX")
                self.assertTrue(result["content"].startswith("## 把变化写进镜头\n"))
                self.assertIn("持续、消散与后态", result["content"])
            else:
                self.assertEqual(result["anchor"], "N2D-P11-TPL-" + key.upper())
                self.assertIn(result.get("heading", result["anchor"]), result["content"])

    def test_blocking_uses_p10_white_block_without_copying_template(self):
        spatial = resource("n2d-p11-block-m02")["content"]
        template = resource("n2d-p10-tpl-white-block")
        self.assertEqual(template["anchor"], "N2D-P10-TPL-WHITE-BLOCK")
        self.assertTrue(template["path"].startswith("visual-asset-prompt-design/"))
        for enabled in (False, True):
            rows = task("N2D-P11-BLOCK-T01", context={"spatial_layout": True, "white_block": enabled})["resources"]
            self.assertEqual(sum(r["content"].count(template["content"]) for r in rows), int(enabled))
            self.assertIn("n2d-p10-white-check", {r["id"] for r in rows})
        self.assertNotIn(template["content"], spatial)
        self.assertNotIn("空场景白模：", spatial)
        self.assertNotIn("人物站位白模：", spatial)

    def test_formal_p11_skill_has_no_project_or_external_library_names(self):
        forbidden = ("dehuadong/manju-laoli-skill", "sd-asset-engine", "short-drama-director",
                     "狐女永儿", "贝州风云", "新平妖传")
        paths = [
            ROOT / ".agents/skills/storyboard-development/SKILL.md",
            *sorted((ROOT / ".agents/skills/storyboard-development/references").glob("*.md")),
        ]
        for path in paths:
            text = path.read_text(encoding="utf-8")
            for name in forbidden:
                self.assertNotIn(name, text, f"{path.relative_to(ROOT)} contains {name}")


class StoryboardStructureTests(unittest.TestCase):
    def build_payload(self):
        scenes = [{"id": f"S{i:02d}"} for i in range(1, 19)]
        beats = [{"id": f"B{i:02d}", "scene_ref": f"S{i:02d}", "script_refs": ["script:scene:" + str(i)],
                  "narrative_function": "advance", "decision": "hold",
                  "action_refs": ["ACT-1"] if i == 1 else []} for i in range(1, 19)]
        shots = []
        for i in range(97):
            scene = (i % 18) + 1
            shots.append({"id": f"SH{i+1:03d}", "scene_ref": f"S{scene:02d}",
                          "beat_refs": [f"B{scene:02d}"], "edit_order": i + 1,
                          "planned_duration": 2.0, "camera": {
                              "world_direction": "toward-door", "screen_left_right": "subject-on-screen-left",
                              "distance": None}, "state_event_refs": []})
        shots[0]["state_event_refs"] = ["EV-1"]
        phases = [{"id": "PH-1", "action_ref": "ACT-1", "shot_refs": ["SH001"], "interval": {"start_ms": 0, "end_ms": 1200}},
                  {"id": "PH-2", "shot_refs": ["SH001"], "interval": {"start_ms": 900, "end_ms": 1800}}]
        instances = [{"id": "BOX-1", "asset_ref": "P-BOX-1", "presence": "present", "visibility": "offscreen"}]
        events = [{"id": "EV-1", "instance_ref": "BOX-1", "changes": {"holder": {"from": "A", "to": "B"}},
                   "source_locator": {"script_ref": "script:scene:1"}, "story_order": 1,
                   "shot_or_phase_ref": {"kind": "shot", "id": "SH001"}}]
        panels = [{"id": "PN-1", "source_refs": [{"kind": "shot", "id": "SH001"}],
                   "selection_kind": "production", "instant_or_phase": "PH-1",
                   "projection_ref": {"kind": "shot", "id": "SH001"}, "creates_cut": False}]
        return {"schema_version": 1, "scope": {"project": "demo", "workline": "line-a"},
                "scenes": scenes, "beats": beats, "actions": [{"id": "ACT-1"}], "shots": shots, "phases": phases,
                "instances": instances, "state_events": events, "panels": panels}

    def test_synthetic_97_shots_18_scenes_and_many_to_many_phase_mapping(self):
        # Synthetic structural fixture mirrors the historical 97-shot/18-scene count;
        # it deliberately contains no production-project story content.
        result = validate(self.build_payload())
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        self.assertEqual(result["coverage"]["scenes"], 18)
        self.assertEqual(result["coverage"]["shots"], 97)
        self.assertEqual(result["coverage"]["phases"], 2)
        # Multiple phases may map to one shot; one phase may also map to multiple shots.
        # Overlapping intervals are not rejected.
        payload = self.build_payload()
        payload["phases"][0]["shot_refs"] = ["SH001", "SH002"]
        fanout = validate(payload)
        self.assertEqual(fanout["status"], "OK", fanout["diagnostics"])
        self.assertEqual(result["coverage"]["panels"], 1)

    def test_shot_rejects_beat_from_another_scene(self):
        payload = self.build_payload()
        payload["shots"][0]["beat_refs"] = ["B02"]
        result = validate(payload)
        mismatch = [d for d in result["diagnostics"] if d["code"] == "SHOT_BEAT_SCENE_MISMATCH"]
        self.assertEqual(len(mismatch), 1)
        self.assertEqual(mismatch[0]["ref"], {
            "shot": "SH001", "beat": "B02", "shot_scene": "S01", "beat_scene": "S02"})
        self.assertEqual(result["status"], "ERROR")

    def test_unknown_distance_offscreen_presence_and_projection_frames_are_preserved(self):
        payload = self.build_payload()
        result = validate(payload)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        shot = payload["shots"][0]
        self.assertIsNone(shot["camera"]["distance"])
        self.assertEqual(shot["camera"]["world_direction"], "toward-door")
        self.assertEqual(shot["camera"]["screen_left_right"], "subject-on-screen-left")
        self.assertEqual(payload["instances"][0]["presence"], "present")
        self.assertEqual(payload["instances"][0]["visibility"], "offscreen")

    def test_camera_projection_empty_and_minimal(self):
        for camera in ({}, None, [], "toward-door"):
            with self.subTest(camera=camera):
                payload = self.build_payload()
                payload["shots"][0]["camera"] = camera
                result = validate(payload)
                self.assertEqual(result["status"], "ERROR")
                self.assertIn("MISSING_CAMERA_PROJECTION", {d["code"] for d in result["diagnostics"]})
        for camera in ({"world_direction": "toward-door"},
                       {"world_direction": "toward-door", "distance": None}):
            with self.subTest(camera=camera):
                payload = self.build_payload()
                payload["shots"][0]["camera"] = camera
                result = validate(payload)
                self.assertEqual(result["status"], "OK", result["diagnostics"])
                self.assertEqual(payload["shots"][0]["camera"], camera)

    def test_unmapped_legacy_panel_range_is_not_guessed(self):
        payload = self.build_payload()
        payload["panels"][0]["source_refs"] = [{"kind": "shot", "id": "SH001-SH005"}]
        result = validate(payload)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("UNRESOLVED_PANEL_SOURCE", {d["code"] for d in result["diagnostics"]})

    def test_panel_boundary_cannot_create_edit_cut(self):
        payload = self.build_payload()
        payload["panels"][0]["creates_cut"] = True
        result = validate(payload)
        self.assertIn("PANEL_IMPLICIT_CUT", {d["code"] for d in result["diagnostics"]})

    def test_same_asset_instances_do_not_share_event_history(self):
        payload = self.build_payload()
        payload["instances"].append(dict(payload["instances"][0], id="BOX-2"))
        event = payload["state_events"][0]
        event["instance_ref"] = "BOX-2"
        self.assertEqual(validate(payload)["status"], "OK")
        # The reference exists, but its actual holder does not match the proposed transfer.
        initial = {"BOX-1": {"holder": "A"}, "BOX-2": {"holder": "C"}}
        rejected = apply_events(initial, [event])
        self.assertEqual(rejected["diagnostics"][0]["code"], "STATE_PRECONDITION_CONFLICT")
        self.assertEqual(rejected["states"], initial)
        event["instance_ref"] = "BOX-1"
        result = apply_events(initial, [event])
        self.assertEqual(result["diagnostics"], [])
        self.assertEqual(result["states"], {"BOX-1": {"holder": "B"}, "BOX-2": {"holder": "C"}})

    def test_standalone_duration_is_optional_and_nonnegative(self):
        payload = self.build_payload()
        shot = payload["shots"][0]
        del shot["planned_duration"]
        self.assertEqual(validate(payload)["status"], "OK")
        shot["planned_duration"] = 0
        self.assertEqual(validate(payload)["status"], "OK")
        shot["planned_duration"] = -1
        self.assertIn("INVALID_DURATION", [d["code"] for d in validate(payload)["diagnostics"]])

    def test_phase_windows_cover_pauses_overlap_and_silent_reaction(self):
        payload = self.build_payload()
        shot = payload["shots"][0]
        speech, gesture = payload["phases"]
        speech["interval"]["end_ms"] = 2500  # Nine syllables at 4.5/s plus a half-second pause.
        gesture["interval"].update(start_ms=900, end_ms=2500)
        self.assertEqual(validate(payload)["status"], "ERROR")
        shot["planned_duration"] = 2.5
        self.assertEqual(validate(payload)["status"], "OK")
        payload["phases"].append({"id": "listen", "shot_refs": ["SH001"],
                                  "interval": {"start_ms": 2500, "end_ms": 3000}})
        errors = validate(payload)["diagnostics"]
        self.assertEqual(errors[0]["code"], "INVALID_DURATION")
        self.assertEqual(errors[0]["ref"]["phase"], "listen")
        self.assertEqual(errors[0]["actual"], 3000)
        self.assertEqual(errors[0]["limit"], {"planned_seconds": 2.5})
        self.assertIn("N2D-P11-M07", errors[0]["requirement_source"])
        shot["planned_duration"] = 3
        self.assertEqual(validate(payload)["status"], "OK")

    def test_window_bounds_and_shared_action_domains(self):
        payload = self.build_payload()
        phase = payload["phases"][0]
        for window in ({"start_ms": 0}, {"end_ms": 10}, *(
                {"start_ms": a, "end_ms": b} for a, b in
                [(-1, 20), (1, 1), (5, 4), (False, 2), (0, 2.5)])):
            phase["interval"] = window
            self.assertIn("INVALID_INTERVAL", [d["code"] for d in validate(payload)["diagnostics"]])
        phase["shot_refs"] = ["SH001", "SH002"]
        phase["interval"] = {"start_ms": 0, "end_ms": 3000}
        self.assertEqual(validate(payload)["status"], "OK")
        phase["interval"]["domain"] = "shot:SH002"
        self.assertEqual(validate(payload)["status"], "ERROR")
        payload["shots"][1]["planned_duration"] = 3
        self.assertEqual(validate(payload)["status"], "OK")
        phase["interval"]["domain"] = "shot:SH003"
        self.assertEqual(validate(payload)["status"], "ERROR")
        del phase["interval"]
        for value in (float("nan"), float("inf")):
            payload["shots"][1]["planned_duration"] = value
            self.assertEqual(validate(payload)["status"], "ERROR")

    def test_atomic_state_event_preconditions(self):
        initial = {"BOX-1": {"holder": "A", "location": "table", "condition": "intact"}}
        events = [
            {"id": "E1", "story_order": 1, "instance_ref": "BOX-1", "changes": {
                "holder": {"from": "A", "to": "B"}, "location": {"from": "table", "to": "B-hand"}}},
            {"id": "E2", "story_order": 2, "instance_ref": "BOX-1", "changes": {
                "holder": {"from": "A", "to": "C"}, "condition": {"from": "intact", "to": "damaged"}}},
        ]
        result = apply_events(initial, events)
        self.assertEqual(result["states"]["BOX-1"], {"holder": "B", "location": "B-hand", "condition": "intact"})
        self.assertEqual(result["diagnostics"][0]["code"], "STATE_PRECONDITION_CONFLICT")
        self.assertEqual(initial["BOX-1"]["holder"], "A")

    def test_known_state_requires_explicit_from_and_keeps_event_atomic(self):
        initial = {"BOX-1": {"holder": "A", "location": "table"}}
        result = apply_events(initial, [{
            "id": "E1", "story_order": 1, "instance_ref": "BOX-1",
            "changes": {
                "holder": {"from": "A", "to": "B"},
                "location": {"to": "B-hand"},
            },
        }])
        self.assertEqual(result["states"], initial)
        self.assertEqual(result["diagnostics"], [{
            "code": "STATE_PRECONDITION_MISSING",
            "detail": "event not applied; explicit from pre-state required",
            "ref": {"event": "E1", "instance": "BOX-1", "fields": ["location"]},
        }])

    def test_state_events_are_not_reordered_by_the_validator(self):
        result = apply_events({"BOX-1": {"holder": "A", "location": "table"}}, [
            {"id": "E2", "story_order": 2, "instance_ref": "BOX-1", "changes": {"location": {"from": "table", "to": "hand"}}},
            {"id": "E1", "story_order": 1, "instance_ref": "BOX-1", "changes": {"holder": {"from": "A", "to": "B"}}}])
        self.assertEqual(result["states"]["BOX-1"], {"holder": "A", "location": "hand"})
        self.assertEqual(result["diagnostics"][0]["code"], "EVENT_ORDER_MISMATCH")

    def test_unknown_precondition_is_not_fabricated(self):
        result = apply_events({"BOX-1": {"holder": None}}, [
            {"id": "E1", "story_order": 1, "instance_ref": "BOX-1", "changes": {"holder": {"to": "B"}}}])
        self.assertIsNone(result["states"]["BOX-1"]["holder"])
        self.assertEqual(result["diagnostics"][0]["code"], "STATE_PRECONDITION_UNVERIFIED")

    def test_unresolved_instance_does_not_partially_update(self):
        result = apply_events({"BOX-1": {"holder": "A"}}, [
            {"id": "E1", "story_order": 1, "instance_ref": "BOX-1", "changes": {"holder": {"from": "A", "to": "B"}}},
            {"id": "BOX-2", "story_order": 2, "instance_ref": "BOX-2", "changes": {"holder": {"from": "A", "to": "C"}}}])
        self.assertEqual(result["states"]["BOX-1"]["holder"], "B")
        self.assertEqual(result["diagnostics"][0]["code"], "UNRESOLVED_INSTANCE")

    def test_empty_storyboard_does_not_pass(self):
        result = validate({"schema_version": 1, "scope": {"project": "demo", "workline": "line-a"}})
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("EMPTY_STORYBOARD_COVERAGE", {d["code"] for d in result["diagnostics"]})

    def test_state_event_requires_bidirectional_shot_mapping(self):
        payload = self.build_payload()
        payload["shots"][0]["state_event_refs"] = []
        result = validate(payload)
        self.assertIn("EVENT_VIEW_BACKREF_MISSING", {d["code"] for d in result["diagnostics"]})

    def test_shot_cannot_reference_event_owned_by_another_shot(self):
        payload = self.build_payload()
        payload["shots"][1]["state_event_refs"] = ["EV-1"]
        result = validate(payload)
        mismatch = [d for d in result["diagnostics"] if d["code"] == "EVENT_OWNER_MISMATCH"]
        self.assertEqual(len(mismatch), 1)
        self.assertEqual(mismatch[0]["ref"], {
            "owner": "SH002", "event": "EV-1", "event_view": {"kind": "shot", "id": "SH001"}})

    def test_phase_cannot_reference_event_owned_by_a_shot(self):
        payload = self.build_payload()
        payload["phases"][0]["state_event_refs"] = ["EV-1"]
        result = validate(payload)
        mismatch = [d for d in result["diagnostics"] if d["code"] == "EVENT_OWNER_MISMATCH"]
        self.assertEqual(len(mismatch), 1)
        self.assertEqual(mismatch[0]["ref"], {
            "owner": "PH-1", "event": "EV-1", "event_view": {"kind": "shot", "id": "SH001"}})

    def test_cli_validate_returns_machine_envelope(self):
        payload = self.build_payload()
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "storyboard.json"
            source.write_text(json.dumps(payload), encoding="utf-8")
            proc = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"),
                                   "storyboard", "validate", "--input", str(source)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            result = json.loads(proc.stdout)
            self.assertEqual(result["status"], "OK")
            self.assertEqual(result["coverage"]["shots"], 97)

    def test_project_query_reads_explicit_storyboard_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'demo', 'title': 'Demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'script-v1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}), encoding="utf-8")
            (root / "script.md").write_text("场景甲。", encoding="utf-8")
            payload = {"id": "storyboard-v1", "kind": "storyboard", "schema_version": 1,
                       "scope": {"project": "demo", "workline": "line-a"},
                       "scenes": [{"id": "S1"}], "beats": [], "shots": [], "phases": [],
                       "instances": [], "state_events": [], "panels": []}
            from test_production_layout_v2 import pair, rec
            data={k:v for k,v in payload.items() if k not in ("id","kind")}
            data.update(scene_id="SC000001",ordered_shots=[],entry_state={},exit_state={},style_ref={},
                        white_block_check={"required":False,"trigger_codes":[],"evidence_locator":"storyboard-v1"})
            a=pair(root,"P11","storyboard","p11-storyboard","SC000001.md",[rec("storyboard-v1","storyboard",data)],revision="1")
            (root / "production-state.json").write_text(json.dumps({'artifacts': [a], 'schema_version': 2, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'script-v1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}), encoding="utf-8")
            proc = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "project", "query",
                "--config", str(config), "--workline", "line-a", "--kind", "storyboard", "--id", "storyboard-v1"],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            result = json.loads(proc.stdout)
            self.assertEqual(result["result"]["records"][0]["payload"]["kind"], "storyboard")
            self.assertEqual(result["scope"], {"project": "demo", "workline": "line-a"})


    def test_malformed_state_event_refs_return_diagnostics_not_typeerror(self):
        payload = self.build_payload()
        payload["shots"][0]["state_event_refs"] = None
        result = validate(payload)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("INVALID_REFERENCE_LIST", {d["code"] for d in result["diagnostics"]})
        diagnostic = next(d for d in result["diagnostics"] if d["code"] == "INVALID_REFERENCE_LIST")
        self.assertEqual(diagnostic["gate_id"], "P11-REFERENCE-SHAPES")
        self.assertIn("required_method", diagnostic)
        payload = self.build_payload()
        payload["state_events"][0]["instance_ref"] = []
        result = validate(payload)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("INVALID_REFERENCE_LIST", {d["code"] for d in result["diagnostics"]})


if __name__ == "__main__":
    unittest.main()


class StoryboardScriptRefsCase(unittest.TestCase):
    def test_blank_script_refs_are_rejected(self):
        payload = StoryboardStructureTests().build_payload()
        payload["beats"][0]["script_refs"] = [""]
        result = validate(payload)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("INVALID_SCRIPT_MAPPING", {d["code"] for d in result["diagnostics"]})
