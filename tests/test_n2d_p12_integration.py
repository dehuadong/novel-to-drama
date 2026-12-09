import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from n2d_project import query, records
from n2d_video import compile_video, validate_segment, validate_segment_sources


def ref(artifact_id, revision, record_id, workline="line-a", project="demo", range_id="range-01"):
    return {"scope": {"project": project, "workline": workline, "range": range_id},
            "artifact_id": artifact_id, "revision": revision, "record_id": record_id}


def storyboard_payload():
    return {
        "id": "BOARD-001", "kind": "storyboard", "schema_version": 1,
        "scope": {"project": "demo", "workline": "line-a"}, "uses": [],
        "scenes": [{"id": "SCENE-001"}],
        "beats": [{"id": "BEAT-001", "scene_ref": "SCENE-001",
                   "script_refs": ["script:scene:001"], "narrative_function": "advance"}],
        "actions": [],
        "shots": [{"id": "SHOT-001", "scene_ref": "SCENE-001", "beat_refs": ["BEAT-001"],
                   "edit_order": 1, "camera": {"world_direction": "toward-door",
                   "screen_left_right": "subject-on-screen-left", "distance": None},
                   "state_event_refs": []}],
        "phases": [{"id": "PHASE-001", "shot_refs": ["SHOT-001"]}],
        "instances": [], "state_events": [], "panels": []
    }


def segment_payload():
    return {
        "id": "SEGMENT-001", "kind": "generation_segment", "schema_version": 1,
        "scope": {"project": "demo", "workline": "line-a", "range": "range-01"},
        "source_versions": {"storyboard": "story-r2"},
        "segment": {
            "id": "SEGMENT-001",
            "model_key": "happywan",
            "planned_generation_duration_ms": 6000,
            "entry_state_ref": ref("A-P11-STORYBOARD", "story-r2", "BOARD-001"),
            "exit_state_ref": ref("A-P11-STORYBOARD", "story-r2", "BOARD-001"),
            "reference_plan_ref": ref("A-P12-REFERENCE-PLAN", "plan-r1", "REFPLAN-001"),
            "ordered_spans": [{
                "shot_ref": "SHOT-001", "source_domain": "shot:SHOT-001",
                "source_interval": {"domain": "shot:SHOT-001", "start_ms": 0, "end_ms": 6000},
                "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 6000},
                "phase_refs": ["PHASE-001"]
            }],
            "reference_plan": [{
                "logical_id": "CHAR-A", "ref": ref("A-P10-ASSETS", "asset-r1", "CHAR-001"),
                "representation": "portrait-front", "media_type": "image",
                "necessity": "required",
                "roles": [{"target": "identity", "controls": ["face"], "excludes": ["pose"]}],
                "status": "planned"
            }],
            "reference_bindings": [{
                "segment_id": "SEGMENT-001", "logical_id": "CHAR-A", "local_token": "@图1", "order": 0
            }],
            "sound_refs": []
        },
        "sections": {
            "画幅风格": "9:16真人写实，低饱和自然光。",
            "场景资产": "@图1仅约束甲的人物身份，不约束姿态。",
            "核心人物": "甲，沿用已确认造型。",
            "站位声明": "甲坐在桌旁，右手持杯。",
            "时间轴分镜": "00:00–00:06甲放下杯。",
            "音效": "室内环境声，无配乐。",
            "强制禁止项": "不增加额外人物或对白。"
        },
        "declared_tokens": ["@图1"]
    }


class P10P11P12IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "script.md").write_text("合成场景：甲在桌旁放下杯。", encoding="utf-8")
        config = {
            "schema_version": 1, "project_id": "demo", "title": "Synthetic integration",
            "root": ".", "parts": {"production": {"state_path": "state.json"}},
            "inputs": {"script_ref": {"path": "script.md", "revision": "script-r1"}}
        }
        self.config = self.root / "项目配置.json"
        self.config.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")

        assets = [
            {"id": "CHAR-001", "kind": "asset", "aliases": ["甲"]},
            {"id": "PROP-001", "kind": "asset", "aliases": ["杯"]}
        ]
        board = storyboard_payload()
        plan = {"id": "REFPLAN-001", "kind": "reference_plan",
                "scope": {"project": "demo", "workline": "line-a", "range": "range-01"}}
        segment = segment_payload()
        other_asset = {"id": "CHAR-001", "kind": "asset", "aliases": ["other-line"]}

        def write_records(filename, rows):
            blocks = []
            for row in rows:
                blocks.append("<!-- N2D-RECORD: " + row["id"] + " -->\n\n"
                              + "```json\n" + json.dumps(row, ensure_ascii=False) + "\n```\n")
            (self.root / filename).write_text("\n".join(blocks), encoding="utf-8")

        write_records("assets.md", assets)
        write_records("storyboard.md", [board])
        write_records("reference-plan.md", [plan])
        write_records("segments.md", [segment])
        write_records("other-assets.md", [other_asset])
        state = {
            "project_id": "demo", "part": "production",
            "artifacts": [
                {"artifact_id": "A-P10-ASSETS", "owner_phase": "P10", "owner_task": "N2D-P10-T01",
                 "path": "assets.md", "revision": "asset-r1", "kind": "asset_inventory",
                 "range": "all", "workline": "line-a"},
                {"artifact_id": "A-P11-STORYBOARD", "path": "storyboard.md", "revision": "story-r2",
                 "kind": "storyboard", "owner_phase": "P11", "owner_task": "N2D-P11-T04",
                 "range": "range-01", "workline": "line-a"},
                {"artifact_id": "A-P12-REFERENCE-PLAN", "owner_phase": "P12", "owner_task": "N2D-P12-T02",
                 "path": "reference-plan.md", "revision": "plan-r1", "kind": "reference_plan",
                 "range": "range-01", "workline": "line-a"},
                {"artifact_id": "A-P12-SEGMENTS", "owner_phase": "P12", "owner_task": "N2D-P12-T03",
                 "path": "segments.md", "revision": "segment-r1", "kind": "generation_segments",
                 "range": "range-01", "workline": "line-a"},
                {"artifact_id": "A-P10-OTHER-LINE-ASSETS", "owner_phase": "P10", "owner_task": "N2D-P10-T01",
                 "path": "other-assets.md", "revision": "other-r1", "kind": "asset_inventory",
                 "range": "all", "workline": "line-b"}
            ]
        }
        (self.root / "state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        self.data, self.project_root, self.rows, self.project_diagnostics = records(self.config, "line-a")
        self.segment = segment

    def test_p12_sources_register_under_exact_task_and_batch(self):
        from n2d_workflow import register_artifact

        plan = register_artifact(
            self.config, "A-P12-REFERENCE-PLAN", "P12", "reference-plan.md",
            "plan-r1", "reference_plan", "line-a",
            owner_task="N2D-P12-T02", range_id="range-01")
        self.assertEqual(plan["result"]["p12_validation"]["record_ids"], ["REFPLAN-001"])

        segments = register_artifact(
            self.config, "A-P12-SEGMENTS", "P12", "segments.md",
            "segment-r1", "generation_segments", "line-a",
            owner_task="N2D-P12-T03", range_id="range-01")
        self.assertEqual(segments["result"]["p12_validation"]["record_ids"], ["SEGMENT-001"])

        with self.assertRaises(Exception) as caught:
            register_artifact(
                self.config, "A-P12-BAD-OWNER", "P12", "reference-plan.md",
                "plan-r1", "reference_plan", "line-a",
                owner_task="N2D-P12-T03", range_id="range-01")
        self.assertEqual(caught.exception.code, "P12_ARTIFACT_OWNER_AND_RANGE_REQUIRED")

        with self.assertRaises(Exception) as caught:
            register_artifact(
                self.config, "A-P12-NO-RANGE", "P12", "reference-plan.md",
                "plan-r1", "reference_plan", "line-a",
                owner_task="N2D-P12-T02")
        self.assertEqual(caught.exception.code, "P12_ARTIFACT_OWNER_AND_RANGE_REQUIRED")

    def test_generation_segment_source_can_also_carry_its_reference_plan(self):
        from n2d_workflow import register_artifact
        mixed_plan = {"id": "REFPLAN-MIXED", "kind": "reference_plan",
                      "scope": {"project": "demo", "workline": "line-a", "range": "range-01"},
                      "uses": []}
        mixed_segment = json.loads(json.dumps(self.segment))
        mixed_segment["id"] = "SEGMENT-MIXED"
        mixed_segment["segment"]["id"] = "SEGMENT-MIXED"
        mixed_segment["segment"]["reference_bindings"][0]["segment_id"] = "SEGMENT-MIXED"
        mixed_segment["segment"]["reference_plan_ref"] = ref(
            "A-P12-MIXED", "mixed-r1", "REFPLAN-MIXED")
        source = ""
        for row in (mixed_plan, mixed_segment):
            source += (f"<!-- N2D-RECORD: {row['id']} -->\\n\\n```json\\n"
                       + json.dumps(row, ensure_ascii=False) + "\\n```\\n")
        (self.root / "mixed-p12.md").write_text(source, encoding="utf-8")
        register_artifact(self.config, "A-P12-MIXED", "P12", "mixed-p12.md",
                          "mixed-r1", "generation_segments", "line-a",
                          owner_task="N2D-P12-T03", range_id="range-01")
        _, _, rows, diagnostics = records(self.config, "line-a", "range-01")
        self.assertEqual(diagnostics, [])
        result = validate_segment_sources(mixed_segment, rows, diagnostics)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
    def test_p12_source_content_cannot_change_without_revision_advance(self):
        from n2d_workflow import register_artifact
        register_artifact(self.config, "A-P12-REFERENCE-PLAN", "P12", "reference-plan.md",
                          "plan-r1", "reference_plan", "line-a",
                          owner_task="N2D-P12-T02", range_id="range-01")
        source = self.root / "reference-plan.md"
        source.write_text(source.read_text(encoding="utf-8") + "\n<!-- unregistered edit -->\n",
                          encoding="utf-8")
        result = query(self.config, "line-a", "reference_plan", range_id="range-01")
        self.assertIn("P12_ARTIFACT_DIGEST_MISMATCH",
                      {item["code"] for item in result["diagnostics"]})
        self.assertEqual(result["records"], [])
    def test_p12_phase_submission_uses_registered_sources_and_waits_for_user(self):
        from n2d_workflow import register_artifact, set_task_status, submit_phase
        register_artifact(self.config, "A-P12-REFERENCE-PLAN", "P12", "reference-plan.md",
                          "plan-r1", "reference_plan", "line-a",
                          owner_task="N2D-P12-T02", range_id="range-01")
        register_artifact(self.config, "A-P12-SEGMENTS", "P12", "segments.md",
                          "segment-r1", "generation_segments", "line-a",
                          owner_task="N2D-P12-T03", range_id="range-01")
        for number in range(1, 6):
            set_task_status(self.config, f"N2D-P12-T{number:02d}", "completed",
                            workline="line-a", range_id="range-01")
        report = self.root / "P12-delivery.md"
        report.write_text("P12阶段交付报告：测试夹具。", encoding="utf-8")
        submitted = submit_phase(self.config, "P12", "P12-delivery.md",
                                 ["A-P12-REFERENCE-PLAN", "A-P12-SEGMENTS"],
                                 workline="line-a", range_id="range-01")
        self.assertEqual(submitted["result"]["status"], "awaiting_user_confirmation")
        self.assertEqual(submitted["result"]["artifact_refs"],
                         ["A-P12-REFERENCE-PLAN", "A-P12-SEGMENTS"])
    def test_p12_sources_are_filtered_by_explicit_batch(self):
        plan = {"id": "REFPLAN-002", "kind": "reference_plan",
                "scope": {"project": "demo", "workline": "line-a", "range": "range-02"}}
        source = "<!-- N2D-RECORD: REFPLAN-002 -->\n\n```json\n" + json.dumps(plan, ensure_ascii=False) + "\n```\n"
        (self.root / "reference-plan-02.md").write_text(source, encoding="utf-8")
        state_path = self.root / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["artifacts"].append({
            "artifact_id": "A-P12-REFERENCE-PLAN-02", "owner_phase": "P12",
            "owner_task": "N2D-P12-T02", "path": "reference-plan-02.md",
            "revision": "plan-r2", "kind": "reference_plan", "range": "range-02",
            "workline": "line-a"
        })
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

        range_one = records(self.config, "line-a", "range-01")[2]
        range_two = records(self.config, "line-a", "range-02")[2]
        one_ids = {row["id"] for row in range_one if row["kind"] == "reference_plan"}
        two_ids = {row["id"] for row in range_two if row["kind"] == "reference_plan"}
        self.assertEqual(one_ids, {"REFPLAN-001"})
        self.assertEqual(two_ids, {"REFPLAN-002"})

        unscoped = records(self.config, "line-a")[3]
        self.assertIn("RANGE_SCOPE_REQUIRED", {item["code"] for item in unscoped})
        unscoped_query = query(self.config, "line-a", "reference_plan")
        self.assertEqual(unscoped_query["records"], [])
        self.assertIn("MATCH_COVERAGE_UNVERIFIED",
                      {item["code"] for item in unscoped_query["diagnostics"]})
    def test_p14_package_consumes_all_production_source_families(self):
        import hashlib
        from n2d_audio import compile_audio
        from n2d_storyboard import validate
        scope = {"project": "demo", "workline": "line-a"}
        sound = {"id": "SOUND-001", "kind": "sound_event", "source_ref": "SHOT-001",
                 "interval": {"domain": "segment", "start_ms": 0, "end_ms": 6000,
                              "status": "planned"}, "description": "室内环境声"}
        def write_record(path, row):
            path.write_text("<!-- N2D-RECORD: " + row["id"] + " -->\n\n" +
                            "```json\n" + json.dumps(row, ensure_ascii=False) + "\n```\n",
                            encoding="utf-8")
        write_record(self.root / "audio.md", sound)
        cue = {"id": "CUE-001", "kind": "bgm_cue", "cue_id": "CUE-001",
               "cue_version": "1", "scope_ref": {"scene": "SCENE-001"},
               "narrative_function": "场末收束", "music_state": "exit",
               "source_layer": "P13", "relation_to_p12": "none", "time_basis": "unset",
               "cue_design_status": "planned", "audio_asset_status": "not_created",
               "review_status": "text_reviewed", "rights_status": "unknown",
               "original_music_prompt": "稀疏弦乐，无人声，场末收束。"}
        write_record(self.root / "cue.md", cue)
        state_path = self.root / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["artifacts"].append({"artifact_id": "p13-audio", "path": "audio.md",
                                   "revision": "audio-r1", "kind": "audio_editing_plan",
                                   "workline": "line-a", "range": "range-01"})
        state["artifacts"].append({"artifact_id": "p13-cue", "path": "cue.md",
                                   "revision": "cue-r1", "kind": "audio_editing_plan",
                                   "workline": "line-a", "range": "range-01"})
        state_path.write_text(json.dumps(state), encoding="utf-8")
        sound_ref = ref("p13-audio", "audio-r1", "SOUND-001")
        sound_ref["sha256"] = hashlib.sha256((self.root / "audio.md").read_bytes()).hexdigest()
        self.segment["segment"]["sound_refs"] = [sound_ref]
        write_record(self.root / "segments.md", self.segment)
        _, _, rows, diagnostics = records(self.config, "line-a")
        by_id = {row["id"]: row for row in rows}
        self.assertNotEqual(validate(by_id["BOARD-001"]["payload"])["status"], "ERROR")
        video = compile_video(self.segment)["prompt"]
        audio = compile_audio({"schema_version": 1, "scope": scope,
                               "records": [by_id["SOUND-001"]]})["prompt"]
        script = (self.root / "script.md").read_text(encoding="utf-8")
        refs = [({"scope": {"project": "demo"}, "artifact_id": "script-input",
                  "revision": "script-r1", "record_id": "SCRIPT", "selector": "/text",
                  "sha256": hashlib.sha256((self.root / "script.md").read_bytes()).hexdigest()}, script)]
        for ident, body in (("CHAR-001", "甲的人物资产设计"), ("BOARD-001", "甲放下杯的分镜"),
                            ("REFPLAN-001", "人物身份参考映射"), ("SEGMENT-001", video),
                            ("SOUND-001", audio),
                            ("CUE-001", compile_audio({"schema_version": 1, "scope": scope,
                                "records": [by_id["CUE-001"]]})["prompt"])):
            row = by_id[ident]
            refs.append(({"scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                          "record_id": ident, **row["version"]}, body))
        data = {"schema_version": 1, "scope": scope,
                "expected_targets": [{"id": f"T{i}", "status": "planned"} for i in range(len(refs))],
                "ordered_batches": [{"id": f"B{i}", "target_ids": [f"T{i}"],
                                     "artifact_refs": [{"ref": source, "covers_target_ids": [f"T{i}"],
                                                        "execution_text": body}]}
                                    for i, (source, body) in enumerate(refs)]}
        def invoke():
            return subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "package",
                                   "--input", "-", "--config", str(self.config), "--workline", "line-a", "--range", "range-01"],
                                  input=json.dumps(data), capture_output=True, text=True, encoding="utf-8")
        run = invoke()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["coverage"]["covered"], 7)
        self.assertEqual({r["record_id"] for r in result["input_versions"]["resolved"]},
                         {"SCRIPT", "CHAR-001", "BOARD-001", "REFPLAN-001", "SEGMENT-001", "SOUND-001", "CUE-001"})
        self.assertEqual(result["result"]["acceptance_status"], "NOT_ACCEPTED")
        self.assertEqual(result["result"]["semantic_status"], "NEEDS_REVIEW")
        self.assertEqual(result["result"]["media_readiness"], "NOT_APPLICABLE")
        for i in range(7):
            batch = data["ordered_batches"].pop(i)
            self.assertNotEqual(invoke().returncode, 0)
            data["ordered_batches"].insert(i, batch)
        prompt = result["result"]["prompt"]
        self.assertEqual([prompt.index(f"## B{i}") for i in range(7)],
                         sorted(prompt.index(f"## B{i}") for i in range(7)))
        item = data["ordered_batches"][4]["artifact_refs"][0]
        old_hash = item["ref"]["sha256"]
        item["ref"]["sha256"] = "0" * 64
        self.assertNotEqual(invoke().returncode, 0)
        item["ref"]["sha256"] = old_hash
        cue_ref = data["ordered_batches"][6]["artifact_refs"][0]["ref"]
        original_scope = cue_ref["scope"]
        cue_ref["scope"] = {"project": "demo", "workline": "line-b"}
        self.assertNotEqual(invoke().returncode, 0)
        cue_ref["scope"] = original_scope
        body = item.pop("execution_text")
        partial = json.loads(invoke().stdout)
        self.assertEqual(partial["status"], "PARTIAL")
        self.assertEqual(partial["result"]["acceptance_status"], "NOT_ACCEPTED")
        item["execution_text"] = body
        sound_ref["revision"] = "stale"
        write_record(self.root / "segments.md", self.segment)
        refs[4][0]["sha256"] = hashlib.sha256((self.root / "segments.md").read_bytes()).hexdigest()
        run = invoke()
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("UNRESOLVED_P12_SOUND_REF", run.stdout)

    def test_image_cli_project_reference_and_output_protection(self):
        from n2d_templates import compile_template
        slots = compile_template("CHAR-4")["slots"]
        values = {slot["name"]: "已确认描述" for slot in slots if slot["required"]}
        values[next(iter(values))] = "保持所附人物的身份特征"
        data = {"schema_version": 1, "scope": {"project": "demo", "workline": "line-a"},
                "template_id": "CHAR-4", "values": values,
                "references": [{"asset": "CHAR-001", "role": "identity", "status": "planned",
                                "ref": ref("A-P10-ASSETS", "asset-r1", "CHAR-001")}]}
        def invoke(*extra):
            return subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"),
                                   "compile", "image", "--input", "-", "--config", str(self.config),
                                   "--workline", "line-a", *extra], input=json.dumps(data),
                                  capture_output=True, text=True, encoding="utf-8")
        original = (self.root / "assets.md").read_bytes()
        run = invoke()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["input_versions"]["resolved"][0]["record_id"], "CHAR-001")
        self.assertNotEqual(invoke("--output", str(self.root / "assets.md")).returncode, 0)
        self.assertEqual((self.root / "assets.md").read_bytes(), original)
        values[next(iter(values))] = "参考[REF:CHAR-001]"
        self.assertNotEqual(invoke().returncode, 0)
        values[next(iter(values))] = "保持所附人物的身份特征"
        data["references"][0]["ref"]["revision"] = "old"
        self.assertNotEqual(invoke().returncode, 0)
        data["references"][0]["ref"] = ref("A-P10-OTHER-LINE-ASSETS", "other-r1", "CHAR-001", "line-b")
        self.assertNotEqual(invoke().returncode, 0)

    def test_project_style_source_resolution(self):
        from n2d_compile import compile_prompt
        baseline = compile_prompt("image", {"schema_version": 1, "asset_type": "static_vfx",
            "prompt": "真人写实静态光团。", "style_ref": {"id": "09", "version": "1"}})["style_baseline"]
        source = self.root / "assets.md"
        content = source.read_text(encoding="utf-8")
        source.write_text(content.replace('"aliases": ["甲"]', '"aliases": ["甲"], "style_baseline": ' +
            json.dumps(baseline, ensure_ascii=False)), encoding="utf-8")
        data = segment_payload()
        data["style_ref"] = {"id": "09", "version": "1"}
        data["inherited_style"] = baseline
        data["style_source_ref"] = ref("A-P10-ASSETS", "asset-r1", "CHAR-001")
        def invoke():
            return subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "video",
                "--input", "-", "--config", str(self.config), "--workline", "line-a", "--range", "range-01"],
                input=json.dumps(data), capture_output=True, text=True, encoding="utf-8")
        run = invoke()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)["result"]
        self.assertEqual(result["style_inheritance_status"], "RECORD_MATCHED")
        self.assertEqual(result["style_source"]["record_id"], "CHAR-001")
        for bad in (ref("A-P10-ASSETS", "old", "CHAR-001"),
                    ref("A-P10-OTHER-LINE-ASSETS", "other-r1", "CHAR-001", "line-b"),
                    ref("A-P10-ASSETS", "asset-r1", "PROP-001")):
            data["style_source_ref"] = bad
            self.assertNotEqual(invoke().returncode, 0)

    def test_compiled_style_baseline_inheritance(self):
        from n2d_compile import compile_prompt
        from n2d_core import ConfigError
        image = compile_prompt("image", {"schema_version": 1, "asset_type": "static_vfx",
            "prompt": "真人写实，淡金色半透明球状光团，灰石表面微弱反光。",
            "style_ref": {"id": "09", "version": "1"}})
        baseline = image["style_baseline"]
        board = storyboard_payload()
        board["panels"] = [{"id": "PANEL-001", "source_refs": [{"kind": "shot", "id": "SHOT-001"}],
                            "selection_kind": "production"}]
        preview = {"schema_version": 1, "storyboard": board,
                   "source_versions": {"storyboard": "story-r2"},
                   "page_header": {"rows": 1, "columns": 1, "reading_order": "从左至右",
                                   "page_aspect": "16:9", "panel_aspect": "16:9"},
                   "ordered_panels": [{"panel_id": "PANEL-001", "cell": 1, "text": "甲坐在桌旁，右手持杯。"}],
                   "shared_constraints": "真人写实，自然光。",
                   "continuity_constraints": "保持人物身份及桌椅位置。",
                   "negative_constraints": "不增加人物。",
                   "style_ref": {"id": baseline["id"], "version": baseline["version"]},
                   "inherited_style": baseline}
        compiled_preview = compile_prompt("preview", preview)
        self.assertEqual(compiled_preview["style_baseline"], baseline)
        self.assertEqual(compiled_preview["style_inheritance_status"], "DECLARED_MATCH")
        self.assertNotIn("球状光团", compiled_preview["prompt"])
        data = segment_payload()
        data["style_ref"] = {"id": baseline["id"], "version": baseline["version"]}
        data["inherited_style"] = dict(compiled_preview["style_baseline"])
        result = compile_prompt("video", data)
        self.assertEqual(result["style_baseline"], baseline)
        self.assertEqual(result["style_inheritance_status"], "DECLARED_MATCH")
        self.assertIn("甲放下杯", result["prompt"])
        self.assertNotIn("球状光团", result["prompt"])
        for field, bad in (("id", "01"), ("version", "invalid"), ("sha256", "invalid"),
                           ("branch", "animation_2d"), ("hybrid_roles", {"character": "二维", "background": "三维"})):
            data["inherited_style"] = dict(baseline, **{field: bad})
            with self.assertRaisesRegex(ConfigError, "confirmed style baseline differs"):
                compile_prompt("video", data)
        data["inherited_style"] = baseline
        del data["style_ref"]
        with self.assertRaises(ConfigError):
            compile_prompt("video", data)

    def test_p10_p11_p12_records_validate_and_compile_end_to_end(self):
        result = validate_segment(self.segment)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        integrated = validate_segment_sources(self.segment, self.rows)
        self.assertEqual(integrated["status"], "OK", integrated["diagnostics"])
        self.assertEqual(integrated["coverage"], {"shots": 1, "phases": 1, "assets": 1})
        compiled = compile_video(self.segment)
        self.assertEqual(compiled["section_order"], [
            "画幅风格", "场景资产", "核心人物", "站位声明", "时间轴分镜", "音效", "强制禁止项"
        ])
        self.assertIn("@图1", compiled["prompt"])
        self.assertEqual(compiled["semantic_status"], "NEEDS_REVIEW")

    def test_revision_change_only_invalidates_segments_using_changed_artifact(self):
        state_path = self.root / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["artifacts"].append({
            "artifact_id": "p10-independent", "path": "independent.md",
            "revision": "independent-r1", "kind": "asset_inventory", "workline": "line-a", "range": "all"})
        (self.root / "independent.md").write_text(
            '<!-- N2D-RECORD: CHAR-002 -->\n\n```json\n'
            + json.dumps({"id": "CHAR-002", "kind": "asset", "aliases": ["乙"]})
            + "\n```\n", encoding="utf-8")
        state_path.write_text(json.dumps(state), encoding="utf-8")
        first = self.segment
        second = segment_payload()
        second["segment"]["id"] = "SEGMENT-002"
        second["segment"]["reference_bindings"][0]["segment_id"] = "SEGMENT-002"
        second["segment"]["reference_plan"][0]["ref"] = ref(
            "p10-independent", "independent-r1", "CHAR-002")
        second["sections"]["核心人物"] = "乙，沿用已确认造型。"
        _, _, rows, diagnostics = records(self.config, "line-a")
        for data in (first, second):
            self.assertEqual(validate_segment_sources(data, rows, diagnostics)["status"], "OK")
        unchanged = compile_video(second)
        for artifact in state["artifacts"]:
            if artifact["artifact_id"] == "A-P10-ASSETS":
                artifact["revision"] = "asset-r2"
        state_path.write_text(json.dumps(state), encoding="utf-8")
        _, _, rows, diagnostics = records(self.config, "line-a")
        stale = validate_segment_sources(first, rows, diagnostics)
        self.assertEqual(stale["status"], "ERROR")
        self.assertIn("PROJECT_REFERENCE_STALE", {d["code"] for d in stale["diagnostics"]})
        self.assertEqual(validate_segment_sources(second, rows, diagnostics)["status"], "OK")
        self.assertEqual(unchanged, compile_video(second))
        first["segment"]["reference_plan"][0]["ref"]["revision"] = "asset-r2"
        self.assertEqual(validate_segment_sources(first, rows, diagnostics)["status"], "OK")

    def test_affected_traces_segment_to_delivery_batch(self):
        import hashlib
        source = self.root / "assets.md"
        before = hashlib.sha256(source.read_bytes()).hexdigest()
        state_path = self.root / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        for artifact in state["artifacts"]:
            if artifact["artifact_id"] == "A-P10-ASSETS":
                artifact["revision"] = "asset-r2"
        state_path.write_text(json.dumps(state), encoding="utf-8")
        package = {"scope": {"project": "demo", "workline": "line-a"},
                   "ordered_batches": [
                       {"id": "video", "artifact_refs": [{
                           "ref": ref("A-P12-SEGMENTS", "segment-r1", "SEGMENT-001"),
                           "covers_target_ids": ["video-target"]}]},
                       {"id": "independent", "artifact_refs": [{
                           "ref": ref("A-P11-STORYBOARD", "story-r2", "BOARD-001"),
                           "covers_target_ids": ["board-target"]}]}]}
        change = self.root / "change.json"
        change.write_text(json.dumps({"artifact_id": "A-P10-ASSETS", "revision": "asset-r1",
                                      "sha256": before, "record_id": "CHAR-001",
                                      "package": package}), encoding="utf-8")
        snapshots = {p: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        proc = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"),
                               "project", "affected", "--config", str(self.config),
                               "--workline", "line-a", "--input", str(change)],
                              capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)["result"]
        self.assertEqual({row["id"] for row in result["records"]}, {"CHAR-001", "SEGMENT-001"})
        self.assertEqual(result["affected_batches"], [
            {"id": "video", "target_ids": ["video-target"]}])
        self.assertEqual(snapshots, {p: p.read_bytes() for p in snapshots})

    def test_affected_package_rejects_invalid_mapping_and_requires_shared_access(self):
        from n2d_project import affected
        from n2d_core import ConfigError
        state_path = self.root / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["artifacts"][-1]["shared_with"] = ["line-a"]
        state_path.write_text(json.dumps(state), encoding="utf-8")
        item = {"ref": ref("A-P10-OTHER-LINE-ASSETS", "other-r1", "CHAR-001", "line-b"),
                "covers_target_ids": ["target"]}
        batch = {"id": "shared", "artifact_refs": [item]}
        package = {"scope": {"project": "demo", "workline": "line-a"},
                   "ordered_batches": [batch]}
        def run():
            return affected(self.config, "line-a", "A-P10-OTHER-LINE-ASSETS", "old",
                            "0" * 64, source_workline="line-b", package=package)
        result = run()
        self.assertEqual(result["affected_batches"], [])
        self.assertIn("CROSS_WORKLINE_REFERENCE", {d["code"] for d in result["diagnostics"]})
        item["shared"] = True
        self.assertEqual(run()["affected_batches"], [{"id": "shared", "target_ids": ["target"]}])
        item["covers_target_ids"] = "target"
        with self.assertRaises(ConfigError):
            run()
        item["covers_target_ids"] = ["target"]
        package["ordered_batches"].append(batch)
        with self.assertRaises(ConfigError):
            run()

    def test_unknown_p11_shot_is_rejected(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["ordered_spans"][0]["shot_ref"] = "SHOT-MISSING"
        data["segment"]["ordered_spans"][0]["source_domain"] = "shot:SHOT-MISSING"
        data["segment"]["ordered_spans"][0]["source_interval"]["domain"] = "shot:SHOT-MISSING"
        result = validate_segment_sources(data, self.rows)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("P11_SHOT_NOT_FOUND", {x["code"] for x in result["diagnostics"]})

    def test_phase_must_map_to_the_referenced_shot(self):
        data = json.loads(json.dumps(self.segment))
        board = next(x for x in self.rows if x["kind"] == "storyboard")
        board["payload"]["phases"][0]["shot_refs"] = []
        result = validate_segment_sources(data, self.rows)
        self.assertEqual(result["status"], "ERROR")
        self.assertTrue({"UPSTREAM_STORYBOARD_MISSING_PHASE_SHOT_MAPPING",
                         "P11_PHASE_SHOT_MAPPING_MISMATCH"} & {x["code"] for x in result["diagnostics"]})

    def test_stale_storyboard_revision_is_rejected(self):
        data = json.loads(json.dumps(self.segment))
        data["source_versions"]["storyboard"] = "story-old"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("STORYBOARD_SOURCE_VERSION_MISMATCH", {x["code"] for x in result["diagnostics"]})

    def test_stale_p10_asset_revision_is_rejected(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["revision"] = "asset-old"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_STALE", {x["code"] for x in result["diagnostics"]})

    def test_p10_reference_must_not_cross_workline_without_explicit_shared_resolution(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["scope"]["workline"] = "line-b"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_NOT_FOUND", {x["code"] for x in result["diagnostics"]})


    def test_explicitly_shared_p10_asset_can_be_resolved_across_worklines(self):
        state_path = self.root / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        for artifact in state["artifacts"]:
            if artifact["artifact_id"] == "A-P10-OTHER-LINE-ASSETS":
                artifact["shared_with"] = ["line-a"]
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        _, _, rows, diagnostics = records(self.config, "line-a")
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"] = ref(
            "A-P10-OTHER-LINE-ASSETS", "other-r1", "CHAR-001", workline="line-b")
        result = validate_segment_sources(data, rows, diagnostics)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        shared = next(row for row in rows if row["id"] == "CHAR-001" and row["scope"]["workline"] == "line-b")
        self.assertEqual(shared["access"], {"requested_workline": "line-a", "shared": True})

    def test_asset_reference_without_record_id_is_rejected_when_ambiguous(self):
        data = json.loads(json.dumps(self.segment))
        del data["segment"]["reference_plan"][0]["ref"]["record_id"]
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_AMBIGUOUS", {x["code"] for x in result["diagnostics"]})

    def test_plan_placeholder_is_valid_without_media_file(self):
        result = validate_segment_sources(self.segment, self.rows)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        item = self.segment["segment"]["reference_plan"][0]
        self.assertEqual(item["status"], "planned")
        self.assertNotIn("actual_slot", item)
        self.assertNotIn("mount_evidence", item)


    def test_unknown_generation_duration_remains_partial_across_integration(self):
        data = json.loads(json.dumps(self.segment))
        del data["segment"]["planned_generation_duration_ms"]
        result = validate_segment_sources(data, self.rows)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("GENERATION_DURATION_UNSPECIFIED", {x["code"] for x in result["diagnostics"]})

    def test_reference_plan_ref_must_resolve_to_registered_plan(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan_ref"]["artifact_id"] = "missing-plan"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_NOT_FOUND", {x["code"] for x in result["diagnostics"]})

    def test_entry_and_exit_state_refs_must_resolve_to_same_p11_record(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["exit_state_ref"]["record_id"] = "OTHER-BOARD"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_NOT_FOUND", {x["code"] for x in result["diagnostics"]})


    def test_malformed_source_version_map_is_diagnostic_not_exception(self):
        data = json.loads(json.dumps(self.segment))
        data["source_versions"] = None
        result = validate_segment_sources(data, self.rows)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("STORYBOARD_SOURCE_VERSION_MISMATCH", {x["code"] for x in result["diagnostics"]})

    def test_malformed_upstream_shot_collection_is_diagnostic_not_exception(self):
        board = next(x for x in self.rows if x["kind"] == "storyboard")
        board["payload"]["shots"] = None
        result = validate_segment_sources(self.segment, self.rows)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("UPSTREAM_STORYBOARD_INVALID_COLLECTION", {x["code"] for x in result["diagnostics"]})


    def test_p10_reference_from_another_project_is_rejected(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["scope"]["project"] = "another-project"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("REFERENCE_PROJECT_MISMATCH", {x["code"] for x in result["diagnostics"]})

    def test_p11_payload_scope_must_match_indexed_scope(self):
        board = next(x for x in self.rows if x["kind"] == "storyboard")
        board["payload"]["scope"]["workline"] = "another-line"
        result = validate_segment_sources(self.segment, self.rows)
        self.assertIn("P11_RECORD_SCOPE_MISMATCH", {x["code"] for x in result["diagnostics"]})

    def test_shot_source_domain_must_match_exact_p11_shot(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["ordered_spans"][0]["source_domain"] = "shot:SHOT-OTHER"
        data["segment"]["ordered_spans"][0]["source_interval"]["domain"] = "shot:SHOT-OTHER"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("P11_SHOT_SOURCE_DOMAIN_MISMATCH", {x["code"] for x in result["diagnostics"]})


    def test_p12_can_use_an_explicitly_shared_upstream_asset_from_another_batch(self):
        shared_asset = {"id": "CHAR-003", "kind": "asset", "aliases": ["跨批次共享角色"]}
        (self.root / "shared-asset.md").write_text(
            "<!-- N2D-RECORD: CHAR-003 -->\n\n```json\n"
            + json.dumps(shared_asset, ensure_ascii=False) + "\n```\n", encoding="utf-8")
        state_path = self.root / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["artifacts"].append({
            "artifact_id": "A-P10-SHARED-CHAR", "owner_phase": "P10",
            "owner_task": "N2D-P10-T03", "path": "shared-asset.md",
            "revision": "shared-r1", "kind": "asset_supplement",
            "range": "range-02", "shared_with_ranges": ["range-01"],
            "workline": "line-a"
        })
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"] = ref(
            "A-P10-SHARED-CHAR", "shared-r1", "CHAR-003", range_id="range-02")
        _, _, rows, diagnostics = records(self.config, "line-a", "range-01")
        shared_rows = [row for row in rows if row.get("id") == "CHAR-003"]
        self.assertEqual(len(shared_rows), 1, diagnostics)
        self.assertTrue(shared_rows[0].get("access", {}).get("shared_range"))
        result = validate_segment_sources(data, rows, diagnostics)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
    def test_p12_reference_must_match_the_current_batch(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["scope"]["range"] = "range-02"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_RANGE_MISMATCH", {item["code"] for item in result["diagnostics"]})

    def test_video_check_requires_one_explicit_batch(self):
        proc = self.run_video_check(self.segment, "--config", self.config, "--workline", "line-a")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertIn("P12_RANGE_SCOPE_REQUIRED", {item["code"] for item in result["diagnostics"]})
    def test_p10_asset_content_digest_must_match_resolved_source(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["sha256"] = "0" * 64
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_STALE", {x["code"] for x in result["diagnostics"]})


    def run_video_check(self, payload, *args):
        source = self.root / "segment-input.json"
        source.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return subprocess.run([
            sys.executable, str(ROOT / "scripts/n2d.py"), "video-check",
            "--input", str(source), *map(str, args)
        ], capture_output=True, text=True, encoding="utf-8")

    def test_video_check_cli_resolves_p10_p11_sources_when_project_is_supplied(self):
        proc = self.run_video_check(self.segment, "--config", self.config, "--workline", "line-a",
                                    "--range", "range-01")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["result"]["cross_stage"]["status"], "OK")
        self.assertEqual(result["result"]["cross_stage"]["coverage"]["shots"], 1)

    def test_video_check_cli_rejects_unresolved_p11_shot(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["ordered_spans"][0]["shot_ref"] = "SHOT-MISSING"
        data["segment"]["ordered_spans"][0]["source_domain"] = "shot:SHOT-MISSING"
        data["segment"]["ordered_spans"][0]["source_interval"]["domain"] = "shot:SHOT-MISSING"
        proc = self.run_video_check(data, "--config", self.config, "--workline", "line-a", "--range", "range-01")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("P11_SHOT_NOT_FOUND", {x["code"] for x in json.loads(proc.stdout)["diagnostics"]})

    def test_video_check_cli_requires_config_and_workline_together(self):
        proc = self.run_video_check(self.segment, "--config", self.config)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(json.loads(proc.stdout)["diagnostics"][0]["code"], "MISSING_FIELD")


    def test_stale_dependency_inside_p11_source_is_not_discarded(self):
        diagnostics = [{"code": "STALE_REFERENCE", "id": "BOARD-001",
                        "ref": ref("A-P10-ASSETS", "asset-old", "CHAR-001")}]
        result = validate_segment_sources(self.segment, self.rows, diagnostics)
        self.assertIn("PROJECT_INDEX_STALE_REFERENCE", {x["code"] for x in result["diagnostics"]})
        self.assertEqual(result["status"], "ERROR")

    def test_unverified_selector_dependency_remains_partial(self):
        diagnostics = [{"code": "SELECTOR_COVERAGE_UNVERIFIED", "id": "BOARD-001",
                        "ref": {"selector": "portrait-front"}}]
        result = validate_segment_sources(self.segment, self.rows, diagnostics)
        self.assertIn("PROJECT_INDEX_SELECTOR_COVERAGE_UNVERIFIED", {x["code"] for x in result["diagnostics"]})
        self.assertEqual(result["status"], "PARTIAL")

    def test_project_query_does_not_leak_other_workline_records(self):
        other = [row for row in self.rows if row["scope"]["workline"] == "line-b"]
        self.assertEqual(other, [])


if __name__ == "__main__":
    unittest.main()
