import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from n2d_video import validate, compile_prompts, validate_evidence
from n2d_resources import task, resource


def prompt():
    return """【画幅风格】
沿用项目已选风格。
【场景资产】
计划引用SCENE-1，控制茶室布局。
【核心人物】
计划引用CHAR-A，控制人物身份。
【站位声明】
00:00甲坐在桌后，右手持杯。
【时间轴分镜】
00:00–00:03：甲将杯放在桌面。
00:03–00:06：甲抬眼说：“请坐。”
【音效】
杯底接触桌面时一声轻响；无配乐。
【强制禁止项】
不复制杯子，不增加对白。"""


def payload():
    return {
        "schema_version": 1,
        "scope": {"project": "demo", "workline": "line-a"},
        "input_versions": {"p10": "assets-v1", "p11": "storyboard-v1", "script": "script-v1"},
        "source_refs": {
            "p10_assets": {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "p10-assets", "revision": "assets-v1"},
            "p11_storyboard": {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "p11-storyboard", "revision": "storyboard-v1"},
            "script": {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "script", "revision": "script-v1"}
        },
        "model_contract": {"model_id": "seedance-2.5", "platform": "other-platform", "mode": "r2v",
            "evidence": [{"claim": "Seedance 2.5 multimodal reference capability",
                          "scope": "Seed official Seedance 2.5 release",
                          "source_url": "https://seed.bytedance.com/zh/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5",
                          "verified_on": "2026-12-06", "evidence_kind": "official_model"}]},
        "source_shots": [{"id": "SH001"}, {"id": "SH002"}],
        "source_phases": [{"id": "PH001"}, {"id": "PH002"}],
        "source_states": [{"id": "STATE-IN"}, {"id": "STATE-OUT"}],
        "known_assets": [
            {"id": "SCENE-1", "ref": {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "p10-assets", "revision": "assets-v1", "record_id": "SCENE-1"}},
            {"id": "CHAR-A", "ref": {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "p10-assets", "revision": "assets-v1", "record_id": "CHAR-A"}}
        ],
        "required_shot_refs": ["SH001", "SH002"],
        "segments": [{
            "id": "SEG001", "shot_refs": ["SH001", "SH002"], "phase_refs": ["PH001", "PH002"],
            "initial_state_ref": "STATE-IN", "exit_state_ref": "STATE-OUT", "edit_margin_ms": 0,
            "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 6000, "status": "planned"},
            "ordered_spans": [
                {"domain": "segment", "start_ms": 0, "end_ms": 3000, "shot_refs": ["SH001"], "phase_refs": ["PH001"]},
                {"domain": "segment", "start_ms": 3000, "end_ms": 6000, "shot_refs": ["SH002"], "phase_refs": ["PH002"]}
            ],
            "prompt": prompt(),
            "reference_plan": [
                {"logical_id": "PLAN-SCENE-1", "ref": {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "p10-assets", "revision": "assets-v1", "record_id": "SCENE-1"}, "kind": "image", "status": "planned",
                 "responsibilities": ["场景布局"], "excludes": ["人物动作"]},
                {"logical_id": "PLAN-CHAR-A", "ref": {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "p10-assets", "revision": "assets-v1", "record_id": "CHAR-A"}, "kind": "image", "status": "planned",
                 "responsibilities": ["人物身份"], "excludes": ["姿态"]}
            ],
            "audio_events": [{"domain": "segment", "start_ms": 0, "end_ms": 6000, "kind": "ambience"}],
            "dialogue_sources": [{"text": "请坐。", "speaker": "甲", "source_locator": "script:scene-1:line-2"}]
        }]
    }


class VideoPromptContractTests(unittest.TestCase):
    def test_valid_two_shots_in_one_generation_segment(self):
        result = validate(payload())
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        self.assertEqual(result["coverage"]["covered_shots"], 2)

    def test_single_shot_can_be_split_across_segments_by_phase(self):
        data = payload()
        data["source_shots"] = [{"id": "SH001"}]
        data["source_phases"] = [{"id": "PH001"}, {"id": "PH002"}]
        data["required_shot_refs"] = ["SH001"]
        first = data["segments"][0].copy()
        second = data["segments"][0].copy()
        first.update({"id": "SEG-A", "shot_refs": ["SH001"], "phase_refs": ["PH001"],
                      "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 3000, "status": "planned"},
                      "ordered_spans": [{"domain": "segment", "start_ms": 0, "end_ms": 3000, "shot_refs": ["SH001"], "phase_refs": ["PH001"]}],
                      "audio_events": [{"domain": "segment", "start_ms": 0, "end_ms": 3000, "kind": "ambience"}]})
        second.update({"id": "SEG-B", "shot_refs": ["SH001"], "phase_refs": ["PH002"],
                       "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 3000, "status": "planned"},
                       "ordered_spans": [{"domain": "segment", "start_ms": 0, "end_ms": 3000, "shot_refs": ["SH001"], "phase_refs": ["PH002"]}],
                       "audio_events": [{"domain": "segment", "start_ms": 0, "end_ms": 3000, "kind": "ambience"}]})
        data["segments"] = [first, second]
        result = validate(data)
        self.assertEqual(result["status"], "OK", result["diagnostics"])

    def test_seven_sections_required_once_and_in_order(self):
        data = payload()
        source = prompt()
        starts = [source.index(heading) for heading in (
            "【画幅风格】", "【场景资产】", "【核心人物】", "【站位声明】",
            "【时间轴分镜】", "【音效】", "【强制禁止项】")]
        headings = ("【画幅风格】", "【场景资产】", "【核心人物】", "【站位声明】",
                    "【时间轴分镜】", "【音效】", "【强制禁止项】")
        chunks = [source[starts[n]:starts[n + 1] if n + 1 < len(starts) else len(source)]
                  for n in range(len(starts))]
        data["segments"][0]["prompt"] = "\n\n".join(reversed(chunks))
        result = validate(data)
        codes = {d["code"] for d in result["diagnostics"]}
        self.assertIn("SEVEN_SECTION_ORDER", codes)

    def test_empty_required_section_is_rejected_but_explicit_none_is_valid(self):
        data = payload()
        data["segments"][0]["prompt"] = data["segments"][0]["prompt"].replace(
            "【核心人物】\n计划引用CHAR-A，控制人物身份。", "【核心人物】\n")
        self.assertIn("EMPTY_REQUIRED_SECTION", {d["code"] for d in validate(data)["diagnostics"]})
        data = payload()
        data["segments"][0]["prompt"] = data["segments"][0]["prompt"].replace(
            "计划引用CHAR-A，控制人物身份。", "本段无额外人物参考素材，人物身份沿用已确认文本设定。")
        self.assertEqual(validate(data)["status"], "OK")

    def test_empty_scene_assets_section_is_valid_if_explicit(self):
        data = payload()
        data["segments"][0]["prompt"] = prompt().replace("计划引用SCENE-1，控制茶室布局。", "本段无额外场景资产引用。")
        data["segments"][0]["reference_plan"] = data["segments"][0]["reference_plan"][1:]
        self.assertEqual(validate(data)["status"], "OK")

    def test_unfilled_template_slot_is_rejected_but_planned_reference_is_valid(self):
        data = payload()
        data["segments"][0]["prompt"] = prompt().replace("沿用项目已选风格。", "〔待填写风格〕")
        self.assertIn("UNRESOLVED_TEMPLATE_SLOT", {d["code"] for d in validate(data)["diagnostics"]})
        self.assertEqual(payload()["segments"][0]["reference_plan"][0]["status"], "planned")

    def test_dialogue_source_must_be_preserved(self):
        data = payload()
        data["segments"][0]["prompt"] = data["segments"][0]["prompt"].replace("请坐。", "坐下。")
        self.assertIn("DIALOGUE_NOT_PRESERVED", {d["code"] for d in validate(data)["diagnostics"]})

    def test_visual_timeline_must_begin_at_local_zero(self):
        data = payload()
        data["segments"][0]["ordered_spans"][0]["start_ms"] = 500
        self.assertIn("TIMELINE_MUST_START_AT_ZERO", {d["code"] for d in validate(data)["diagnostics"]})

    def test_dialogue_occurrence_and_parenthetical_must_not_modify_quoted_words(self):
        data = payload()
        data["segments"][0]["prompt"] += "\\n重复对白：“请坐。”"
        self.assertIn("DIALOGUE_OCCURRENCE_MISMATCH", {d["code"] for d in validate(data)["diagnostics"]})
        data = payload()
        data["segments"][0]["dialogue_sources"][0]["delivery_note"] = "（短暂停顿后轻声）"
        data["segments"][0]["prompt"] = data["segments"][0]["prompt"].replace(
            "请坐。", "（短暂停顿后轻声）请坐。")
        self.assertIn("DIALOGUE_DELIVERY_NOTE_INSIDE_TEXT", {d["code"] for d in validate(data)["diagnostics"]})

    def test_visual_timeline_must_be_ordered_but_audio_can_overlap(self):
        data = payload()
        data["segments"][0]["ordered_spans"][1]["start_ms"] = 2000
        codes = {d["code"] for d in validate(data)["diagnostics"]}
        self.assertIn("TIMELINE_OVERLAP_OR_REORDER", codes)
        data = payload()
        data["segments"][0]["audio_events"] = [
            {"domain": "segment", "start_ms": 0, "end_ms": 4000, "kind": "dialogue"},
            {"domain": "segment", "start_ms": 2000, "end_ms": 6000, "kind": "ambience"}]
        self.assertEqual(validate(data)["status"], "OK")

    def test_story_and_edit_time_domains_remain_separate(self):
        data = payload()
        data["segments"][0]["story_interval"] = {"domain": "story", "start_ms": 12000, "end_ms": 18000, "status": "planned"}
        data["segments"][0]["edit_interval"] = {"domain": "edit", "start_ms": 45000, "end_ms": 51000, "status": "estimated"}
        self.assertEqual(validate(data)["status"], "OK")
        data["segments"][0]["edit_interval"]["domain"] = "segment"
        self.assertIn("INVALID_TIME_DOMAIN", {d["code"] for d in validate(data)["diagnostics"]})

    def test_coverage_gap_is_not_passed(self):
        data = payload()
        data["segments"][0]["shot_refs"] = ["SH001"]
        result = validate(data)
        self.assertIn("SHOT_COVERAGE_GAP", {d["code"] for d in result["diagnostics"]})

    def test_seedance_platform_specific_duration_and_reference_limits(self):
        data = payload()
        data["model_contract"]["platform"] = "BytePlus ModelArk"
        data["segments"][0]["local_interval"]["end_ms"] = 31000
        data["segments"][0]["ordered_spans"][1]["end_ms"] = 31000
        data["segments"][0]["reference_plan"] = [
            {"logical_id": f"IMG-{i}", "kind": "image", "status": "planned"} for i in range(31)]
        codes = {d["code"] for d in validate(data)["diagnostics"]}
        self.assertIn("BYTEPLUS_DURATION_OUT_OF_RANGE", codes)
        self.assertIn("SEEDANCE_REFERENCE_COUNT_EXCEEDED", codes)

    def test_seed_official_reference_count_limit_and_runway_character_limit_are_scoped(self):
        data = payload()
        data["model_contract"]["platform"] = "Seed official"
        data["segments"][0]["reference_plan"] = [
            {"logical_id": f"IMG-{i}", "kind": "image", "status": "planned", "responsibilities": ["身份参考"]}
            for i in range(31)]
        self.assertIn("SEEDANCE_REFERENCE_COUNT_EXCEEDED", {d["code"] for d in validate(data)["diagnostics"]})
        data = payload()
        data["model_contract"]["platform"] = "Runway"
        data["segments"][0]["prompt"] += "x" * 15001
        self.assertIn("RUNWAY_PROMPT_LENGTH_EXCEEDED", {d["code"] for d in validate(data)["diagnostics"]})
        data = payload()
        data["model_contract"]["platform"] = "other-platform"
        data["segments"][0]["prompt"] += "x" * 16000
        self.assertNotIn("RUNWAY_PROMPT_LENGTH_EXCEEDED", {d["code"] for d in validate(data)["diagnostics"]})

    def test_other_platform_does_not_inherit_byteplus_limits(self):
        data = payload()
        data["model_contract"]["platform"] = "unknown-platform"
        data["segments"][0]["local_end_ms"] = 31000
        data["segments"][0]["ordered_spans"][1]["end_ms"] = 31000
        self.assertNotIn("BYTEPLUS_DURATION_OUT_OF_RANGE", {d["code"] for d in validate(data)["diagnostics"]})

    def test_p10_p11_script_versions_and_model_evidence_are_required(self):
        data = payload()
        del data["input_versions"]["p11"]
        data["model_contract"]["evidence"] = []
        codes = {d["code"] for d in validate(data)["diagnostics"]}
        self.assertIn("MISSING_INPUT_VERSION", codes)
        self.assertIn("MISSING_MODEL_EVIDENCE", codes)

    def test_reference_plan_must_be_explicit_even_when_no_assets_are_needed(self):
        data = payload()
        del data["segments"][0]["reference_plan"]
        self.assertIn("MISSING_REFERENCE_PLAN", {d["code"] for d in validate(data)["diagnostics"]})
        data["segments"][0]["reference_plan"] = []
        self.assertEqual(validate(data)["status"], "OK")

    def test_unregistered_non_seedance_model_is_partial_not_assumed_supported(self):
        data = payload()
        data["model_contract"] = {"model_id": "other-model", "platform": "unknown-entry", "mode": "text-to-video"}
        result = validate(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("MISSING_MODEL_EVIDENCE", {d["code"] for d in result["warnings"]})

    def test_non_r2v_mode_requires_explicit_selection(self):
        data = payload()
        data["model_contract"]["mode"] = "first_last_frame"
        self.assertIn("UNCONFIRMED_MODEL_MODE", {d["code"] for d in validate(data)["diagnostics"]})
        data["model_contract"]["mode_selection"] = "user_confirmed"
        self.assertNotIn("UNCONFIRMED_MODEL_MODE", {d["code"] for d in validate(data)["diagnostics"]})

    def test_asset_plan_rejects_cross_workline_and_stale_version(self):
        data = payload()
        data["known_assets"][0]["ref"]["scope"]["workline"] = "line-b"
        data["segments"][0]["reference_plan"][1]["ref"]["revision"] = "old-version"
        codes = {d["code"] for d in validate(data)["diagnostics"]}
        self.assertIn("CROSS_SCOPE_REF", codes)
        self.assertIn("ASSET_REF_MISMATCH", codes)

    def test_compile_returns_text_only_prompt_and_does_not_generate_media(self):
        result = compile_prompts(payload())
        self.assertEqual(len(result), 1)
        self.assertIn("【画幅风格】", result[0]["prompt"])

    def test_evidence_record_requires_scope_and_source(self):
        evidence = {"claim": "4–30秒", "scope": "BytePlus ModelArk Seedance 2.5", "source_url": "https://docs.byteplus.com/zh-CN/docs/modelark/seedance-2-5", "verified_on": "2026-12-06", "evidence_kind": "official_platform"}
        self.assertEqual(validate_evidence(evidence)["status"], "OK")
        del evidence["scope"]
        with self.assertRaises(Exception):
            validate_evidence(evidence)

    def test_five_task_routing_and_conditional_resources(self):
        t1 = task("N2D-P12-T01", context={"model": "seedance-2.5"})
        ids = {r["id"] for r in t1["resources"]}
        self.assertTrue({"n2d-p12-m01", "n2d-p12-m02", "n2d-p12-adapter-seedance25"} <= ids)
        t2 = task("N2D-P12-T02", context={"previsualization": True})
        self.assertIn("n2d-p12-m04", {r["id"] for r in t2["resources"]})
        self.assertEqual(len([task_id for task_id in ("N2D-P12-T01","N2D-P12-T02","N2D-P12-T03","N2D-P12-T04","N2D-P12-T05") if task(task_id)["phase"]=="P12"]), 5)

    def test_all_eight_modules_and_unique_seven_section_template_extract(self):
        for i in range(1, 9):
            result = resource(f"n2d-p12-m{i:02d}")
            self.assertIn(f"N2D-P12-M{i:02d}", result["content"])
            self.assertGreater(len(result["content"]), 200)
        template = resource("n2d-p12-tpl-video-7")
        self.assertEqual(template["content"].count("【画幅风格】"), 1)
        self.assertEqual(template["content"].count("【强制禁止项】"), 1)

    def test_cli_validate_and_compile(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "video.json"
            source.write_text(json.dumps(payload(), ensure_ascii=False), encoding="utf-8")
            validate_run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "video", "validate", "--input", str(source)], capture_output=True, text=True)
            self.assertEqual(validate_run.returncode, 0, validate_run.stdout + validate_run.stderr)
            self.assertEqual(json.loads(validate_run.stdout)["status"], "OK")
            compile_run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "video", "--input", str(source)], capture_output=True, text=True)
            self.assertEqual(compile_run.returncode, 0, compile_run.stdout + compile_run.stderr)
            self.assertEqual(len(json.loads(compile_run.stdout)["result"]["segments"]), 1)
            text_run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "video",
                "--input", str(source), "--format", "text"], capture_output=True, text=True)
            self.assertEqual(text_run.returncode, 0, text_run.stderr)
            self.assertTrue(text_run.stdout.startswith("【画幅风格】"))
            output = Path(directory) / "compiled.md"
            write_run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "video",
                "--input", str(source), "--output", str(output)], capture_output=True, text=True)
            self.assertEqual(write_run.returncode, 0, write_run.stdout + write_run.stderr)
            self.assertIn("【画幅风格】", output.read_text(encoding="utf-8"))
            overwrite = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "video",
                "--input", str(source), "--output", str(source)], capture_output=True, text=True)
            self.assertNotEqual(overwrite.returncode, 0)
            self.assertTrue(source.exists())

    def test_project_query_isolates_registered_video_prompt_worklines(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "项目配置.json"
            config.write_text(json.dumps({"schema_version": 1, "project_id": "demo", "title": "Demo", "root": ".",
                "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.md", "revision": "script-v1"}}}), encoding="utf-8")
            (root / "script.md").write_text("剧本输入", encoding="utf-8")
            records = []
            for line in ("line-a", "line-b"):
                rid = "video-" + line
                payload = {"id": rid, "kind": "video_prompt", "schema_version": 1,
                           "scope": {"project": "demo", "workline": line},
                           "segments": [], "source_refs": []}
                path_name = rid + ".md"
                (root / path_name).write_text("<!-- N2D-RECORD: " + rid + " -->\n\n\x60\x60\x60json\n" +
                    json.dumps(payload, ensure_ascii=False) + "\n\x60\x60\x60\n", encoding="utf-8")
                records.append({"artifact_id": rid, "path": path_name, "revision": "1",
                                "kind": "video_prompt", "workline": line})
            (root / "state.json").write_text(json.dumps({"project_id": "demo", "part": "production",
                "artifacts": records}), encoding="utf-8")
            proc = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "project", "query",
                "--config", str(config), "--workline", "line-a", "--kind", "video_prompt", "--id", "video-line-a"],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            result = json.loads(proc.stdout)
            self.assertEqual([row["id"] for row in result["result"]["records"]], ["video-line-a"])
            self.assertEqual(result["scope"], {"project": "demo", "workline": "line-a"})

    def test_previsualization_compiler_supports_all_five_p11_panel_purposes(self):
        previs = (ROOT / ".agents/skills/shot-prompt-design/references/storyboard-previsualization.md").read_text(encoding="utf-8")
        for purpose in ("production", "story_deduction", "manual_previs", "line_art", "action_previs"):
            self.assertIn(purpose, previs)

    def test_p13_p14_interfaces_consume_generation_segments_not_old_one_shot_contract(self):
        p13 = (ROOT / ".agents/skills/audio-editing-design/SKILL.md").read_text(encoding="utf-8")
        p14 = (ROOT / ".agents/skills/ai-production-prompt-development/SKILL.md").read_text(encoding="utf-8")
        p14_review = (ROOT / ".agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md").read_text(encoding="utf-8")
        self.assertIn("P12生成段提示词", p13)
        self.assertIn("生成段视频提示词", p14)
        self.assertIn("按生成段检查", p14_review)
        self.assertIn("N2D-P12-M08", p14)
        self.assertIn("计划素材占位合法", p14)
        self.assertNotIn("逐镜视频提示词", p14)

    def test_missing_required_state_and_model_fields_are_rejected(self):
        data = payload()
        del data["segments"][0]["initial_state_ref"]
        del data["model_contract"]["platform"]
        codes = {d["code"] for d in validate(data)["diagnostics"]}
        self.assertIn("UNRESOLVED_INITIAL_STATE_REF", codes)
        self.assertIn("MISSING_MODEL_CONTRACT_FIELD", codes)

    def test_legacy_string_asset_reference_is_not_accepted_as_r06_ref(self):
        data = payload()
        ref = data["segments"][0]["reference_plan"][0]
        del ref["ref"]
        ref["asset_ref"] = "SCENE-1"
        ref["asset_version"] = "assets-v1"
        codes = {d["code"] for d in validate(data)["diagnostics"]}
        self.assertIn("LEGACY_ASSET_REF_SHAPE", codes)
        self.assertIn("UNRESOLVED_REFERENCE_PLAN_SOURCE", codes)

    def test_source_artifact_ref_revision_must_match_input_version(self):
        data = payload()
        data["source_refs"]["p11_storyboard"]["revision"] = "old-storyboard"
        self.assertIn("SOURCE_REF_VERSION_MISMATCH", {d["code"] for d in validate(data)["diagnostics"]})

    def test_same_asset_can_have_multiple_representations_and_responsibilities(self):
        data = payload()
        second = data["segments"][0]["reference_plan"][1]
        second["ref"] = {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "p10-assets",
                         "revision": "assets-v1", "record_id": "SCENE-1", "selector": "reverse-angle"}
        second["representation"] = "reverse-angle"
        second["responsibilities"] = ["空间反打角度"]
        self.assertEqual(validate(data)["status"], "OK")

    def test_local_segment_slot_is_independent_of_global_asset_number(self):
        data = payload()
        data["segments"][0]["reference_plan"][0]["global_asset_number"] = 10
        data["segments"][0]["reference_plan"][0]["segment_slot"] = 1
        data["segments"][0]["reference_plan"][1]["global_asset_number"] = 1
        data["segments"][0]["reference_plan"][1]["segment_slot"] = 10
        self.assertEqual(validate(data)["status"], "OK")
        data["segments"][0]["reference_plan"][1]["segment_slot"] = 1
        self.assertIn("INVALID_OR_DUPLICATE_SEGMENT_SLOT", {d["code"] for d in validate(data)["diagnostics"]})

    def test_planned_reference_never_claims_actual_platform_slot(self):
        data = payload()
        data["segments"][0]["reference_plan"][0]["actual_slot"] = "@image1"
        self.assertIn("FABRICATED_ACTUAL_SLOT", {d["code"] for d in validate(data)["diagnostics"]})
        data["segments"][0]["reference_plan"][0]["status"] = "mounted"
        data["segments"][0]["reference_plan"][0]["mount_evidence"] = "user confirmed platform upload"
        self.assertNotIn("FABRICATED_ACTUAL_SLOT", {d["code"] for d in validate(data)["diagnostics"]})

    def test_parenthetical_breath_note_is_separate_from_original_dialogue(self):
        data = payload()
        data["segments"][0]["dialogue_sources"][0]["delivery_note"] = "（短暂停顿后轻声）"
        data["segments"][0]["prompt"] = data["segments"][0]["prompt"].replace("甲抬眼说：“请坐。”", "甲抬眼（短暂停顿后轻声）说：“请坐。”")
        self.assertEqual(validate(data)["status"], "OK")
        data["segments"][0]["dialogue_sources"][0]["delivery_note"] = "（未写入提示词）"
        self.assertIn("DIALOGUE_DELIVERY_NOTE_MISSING", {d["code"] for d in validate(data)["diagnostics"]})

    def test_unknown_capability_is_partial_not_pass_and_does_not_block_text_compilation(self):
        data = payload()
        data["model_contract"]["evidence"].append({"claim": "某第三方入口的可选参数",
            "scope": "unconfirmed platform entry", "source_url": "https://example.com/unknown",
            "verified_on": "2026-12-07", "evidence_kind": "unverified"})
        result = validate(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("UNVERIFIED_MODEL_CAPABILITY", {d["code"] for d in result["warnings"]})
        self.assertEqual(len(compile_prompts(data)), 1)

    def test_planned_previous_segment_tail_frame_is_valid_without_actual_file(self):
        data = payload()
        data["segments"][0]["reference_plan"].append({
            "logical_id": "PLAN-PREVIOUS-TAIL", "kind": "image", "status": "planned",
            "responsibilities": ["作为当前段起始连续性的可选全能参考关键帧"], "excludes": ["专用首帧模式"],
            "origin": "previous-segment-tail", "actual_slot": None
        })
        self.assertEqual(validate(data)["status"], "OK")

    def test_explicit_no_reference_assets_is_not_a_missing_asset_error(self):
        data = payload()
        data["segments"][0]["reference_plan"] = []
        data["segments"][0]["prompt"] = data["segments"][0]["prompt"].replace(
            "计划引用SCENE-1，控制茶室布局。", "本段无额外参考素材。").replace(
            "计划引用CHAR-A，控制人物身份。", "人物身份沿用已确认文本设定，本段无额外参考素材。")
        self.assertEqual(validate(data)["status"], "OK")

    def test_edit_margin_zero_is_valid_and_negative_margin_is_rejected(self):
        data = payload()
        data["segments"][0]["edit_margin_ms"] = 0
        self.assertEqual(validate(data)["status"], "OK")
        data["segments"][0]["edit_margin_ms"] = -1
        self.assertIn("INVALID_EDIT_MARGIN", {d["code"] for d in validate(data)["diagnostics"]})

    def test_legacy_internal_cut_notes_do_not_auto_split_a_generation_segment(self):
        data = payload()
        data["segments"][0]["legacy_cut_notes"] = ["旧稿同一段落含有内部切镜描述，仅作为复核提示"]
        result = validate(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("LEGACY_INTERNAL_CUT_REVIEW", {d["code"] for d in result["warnings"]})
        self.assertEqual(len(compile_prompts(data)), 1)

    def test_unverified_model_capability_is_partial_in_cli(self):
        data = payload()
        data["model_contract"]["evidence"].append({"claim": "unconfirmed feature",
            "scope": "unconfirmed platform entry", "source_url": "https://example.com/unknown",
            "verified_on": "2026-12-07", "evidence_kind": "unverified"})
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "partial.json"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "video", "validate", "--input", str(source)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
            self.assertEqual(json.loads(run.stdout)["status"], "PARTIAL")
            compile_run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "compile", "video", "--input", str(source)],
                                         capture_output=True, text=True)
            self.assertEqual(compile_run.returncode, 2, compile_run.stdout + compile_run.stderr)
            self.assertEqual(len(json.loads(compile_run.stdout)["result"]["segments"]), 1)

    def test_diagnostics_follow_r06_structured_shape_and_include_input_versions(self):
        data = payload()
        data["segments"][0]["shot_refs"] = ["UNKNOWN"]
        result = validate(data)
        diagnostic = result["diagnostics"][0]
        for field in ("code", "scope", "ref", "location", "impact", "detail"):
            self.assertIn(field, diagnostic)
        self.assertEqual(diagnostic["scope"], data["scope"])

    def test_malformed_prompt_value_returns_structured_error_without_exception(self):
        data = payload()
        data["segments"][0]["prompt"] = None
        result = validate(data)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("MISSING_PROMPT", {d["code"] for d in result["diagnostics"]})

    def test_parse_failure_is_not_reported_as_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bad.json"
            source.write_text("{broken", encoding="utf-8")
            run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "video", "validate", "--input", str(source)], capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual(json.loads(run.stdout)["status"], "ERROR")


if __name__ == "__main__":
    unittest.main()
