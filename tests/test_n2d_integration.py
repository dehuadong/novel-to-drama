"""Synthetic end-to-end acceptance for the shared P10-P14 production index."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_record(root, filename, artifact_id, artifact_kind, revision, rows):
    lines = []
    for row in rows:
        lines.extend([f"<!-- N2D-RECORD: {row['id']} -->", "", "```json",
                      json.dumps(row, ensure_ascii=False), "```", ""])
    (root / filename).write_text("\n".join(lines), encoding="utf-8")
    return {"artifact_id": artifact_id, "kind": artifact_kind, "path": filename,
            "revision": revision, "workline": "line-a"}


def indexed_row(ident, kind, **payload):
    return {"id": ident, "kind": kind, **payload}


class ProductionPipelineE2ETests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8")

    def test_script_to_p14_package_through_shared_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "script.md").write_text("第一场：甲在茶室放下瓷杯，说：请坐。", encoding="utf-8")
            config = root / "任意名称-config.json"
            init_input = root / "p0-init.json"
            init_input.write_text(json.dumps({
                "schema_version": 1, "project_id": "demo", "title": "Synthetic pipeline",
                "root": ".", "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.md", "revision": "script-r1"},
                           "scope": "all", "production_requirements": {"format": "prompt"},
                           "authorization": True}
            }, ensure_ascii=False), encoding="utf-8")
            initialized = self.run_cli("init", "--config", config, "--root", root,
                                       "--input", init_input, "--apply")
            self.assertEqual(initialized.returncode, 0, initialized.stdout + initialized.stderr)
            self.assertTrue((root / "state.json").is_file())
            self.assertTrue(config.is_file())
            self.assertFalse((root / "00-project").exists())

            asset = indexed_row("A1", "asset", aliases=["瓷杯"], scene_refs=["S1"])
            character = indexed_row("CHAR-A", "asset", aliases=["甲"], scene_refs=["S1"])
            space = indexed_row("SPACE-A", "asset", aliases=["茶室"], scene_refs=["S1"])
            storyboard = indexed_row(
                "SB1", "storyboard", schema_version=1,
                scope={"project": "demo", "workline": "line-a"},
                scenes=[{"id": "S1"}],
                beats=[{"id": "B1", "scene_ref": "S1", "script_refs": ["script:scene:1"],
                        "narrative_function": "推动人物接待", "decision": "hold", "action_refs": ["ACT1"]}],
                actions=[{"id": "ACT1"}],
                shots=[
                    {"id": "SHOT1", "scene_ref": "S1", "beat_refs": ["B1"], "edit_order": 1,
                     "planned_duration": 3.0, "camera": {"world_direction": "toward-door",
                     "screen_left_right": "subject-on-screen-left", "distance": None}, "state_event_refs": []},
                    {"id": "SHOT2", "scene_ref": "S1", "beat_refs": ["B1"], "edit_order": 2,
                     "planned_duration": 3.0, "camera": {"world_direction": "toward-door",
                     "screen_left_right": "subject-on-screen-left", "distance": None}, "state_event_refs": []}
                ],
                phases=[{"id": "PH1", "action_ref": "ACT1", "shot_refs": ["SHOT1"],
                         "interval": {"start_ms": 0, "end_ms": 1200}}],
                instances=[], state_events=[], panels=[
                    {"id": "PANEL1", "selection_kind": "production", "source_refs": [{"kind": "shot", "id": "SHOT1"}]},
                    {"id": "PANEL2", "selection_kind": "production", "source_refs": [{"kind": "shot", "id": "SHOT2"}]}
                ]
            )
            reference_plan = indexed_row("RP1", "reference_plan",
                                          scope={"project": "demo", "workline": "line-a", "range": "all"},
                                          uses=[])
            p13 = [
                indexed_row("VOICE1", "voice_profile", character_ref="CHAR-A", timbre="温厚"),
                indexed_row("UTT1", "utterance", script_locator={"scene": "S1", "line": 1},
                            speaker_ref="CHAR-A", original_text="请坐。", delivery="平静"),
                indexed_row("SOUND1", "sound_event", source_ref="SHOT1",
                            interval={"domain": "segment", "start_ms": 0, "end_ms": 6000,
                                      "status": "planned"},
                            event_kind="environment", description="室内环境底噪"),
                indexed_row("EDIT1", "edit_link", from_span="SHOT1", to_span="SHOT2",
                            sound_bridge="室内环境声连续")
            ]
            p12_segment = indexed_row(
                "SEG1", "generation_segment",
                sound_refs=[{"scope": {"project": "demo", "workline": "line-a"},
                             "artifact_id": "A-P13-AUDIO", "revision": "r5"}]
            )
            artifacts = [
                write_record(root, "assets.md", "A-P10-ASSETS", "asset_inventory", "r1", [asset, character, space]),
                write_record(root, "storyboard.md", "A-P11-BOARD", "storyboard", "r2", [storyboard]),
                write_record(root, "reference-plan.md", "A-P12-REFERENCE", "reference_plan", "r3", [reference_plan]),
                write_record(root, "segments.md", "A-P12-SEGMENTS", "generation_segments", "r4", [p12_segment]),
                write_record(root, "audio.md", "A-P13-AUDIO", "audio_editing_plan", "r5", p13)
            ]
            artifacts[0].update({"owner_phase": "P10", "owner_task": "N2D-P10-T01", "range": "all"})
            artifacts[1].update({"owner_phase": "P11", "owner_task": "N2D-P11-T04", "range": "all"})
            artifacts[2].update({"owner_phase": "P12", "owner_task": "N2D-P12-T02", "range": "all"})
            artifacts[3].update({"owner_phase": "P12", "owner_task": "N2D-P12-T03", "range": "all"})
            artifacts[4].update({"owner_phase": "P13", "owner_task": "N2D-P13-T04", "range": "all"})
            state_path = root / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state.update({"current_phase": "P14", "status": "pending",
                          "open_questions": [], "artifacts": artifacts})
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

            protected = {p: p.read_bytes() for p in [config, state_path, root / "script.md",
                         *[root / a["path"] for a in artifacts]]}
            def compile_request(kind, data):
                request = root / (kind + "-request.json")
                request.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                extra = ["--range", "all"] if kind in ("preview", "video", "package") else []
                run = self.run_cli("compile", kind, "--input", request,
                                   "--config", config, "--workline", "line-a", *extra)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                return json.loads(run.stdout)["result"]["prompt"]

            sys.path.insert(0, str(ROOT / "scripts"))
            from n2d_templates import compile_template
            slots = compile_template("PROP-1")["slots"]
            values = {slot["name"]: "素瓷杯，真实瓷质" for slot in slots if slot["required"]}
            image_prompt = compile_request("image", {
                "schema_version": 1, "scope": {"project": "demo", "workline": "line-a"},
                "template_id": "PROP-1", "values": values})
            preview_prompt = compile_request("preview", {
                "schema_version": 1, "scope": {"project": "demo", "workline": "line-a", "range": "all"},
                "storyboard_ref": {"scope": {"project": "demo", "workline": "line-a", "range": "all"},
                                   "artifact_id": "A-P11-BOARD", "revision": "r2", "record_id": "SB1"},
                "source_versions": {"storyboard": "r2"},
                "page_header": {"rows": 1, "columns": 2, "reading_order": "从左到右",
                                "page_aspect": "2:1", "panel_aspect": "1:1"},
                "shared_constraints": "真人写实，茶室木桌，甲与素瓷杯。",
                "ordered_panels": [{"panel_id": "PANEL1", "cell": 1, "text": "中景，甲将杯放在木桌上。"},
                                   {"panel_id": "PANEL2", "cell": 2, "text": "同轴近景，甲抬眼说话。"}],
                "continuity_constraints": "保持人物身份与瓷杯落点。",
                "negative_constraints": "不增加人物。"})
            # P12 consumes the registered P10/P11 records and preserves seven-section prompt order.
            p12 = {
                "schema_version": 1, "scope": {"project": "demo", "workline": "line-a", "range": "all"},
                "source_versions": {"storyboard": "r2"},
                "segment": {
                    "id": "SEG1", "model_key": "happywan", "planned_generation_duration_ms": 6000,
                    "entry_state_ref": {"scope": {"project": "demo", "workline": "line-a", "range": "all"},
                                        "artifact_id": "A-P11-BOARD", "revision": "r2", "record_id": "SB1"},
                    "exit_state_ref": {"scope": {"project": "demo", "workline": "line-a", "range": "all"},
                                       "artifact_id": "A-P11-BOARD", "revision": "r2", "record_id": "SB1"},
                    "reference_plan_ref": {"scope": {"project": "demo", "workline": "line-a", "range": "all"},
                                           "artifact_id": "A-P12-REFERENCE", "revision": "r3", "record_id": "RP1"},
                    "ordered_spans": [
                        {"shot_ref": "SHOT1", "source_domain": "shot:SHOT1",
                         "source_interval": {"domain": "shot:SHOT1", "start_ms": 0, "end_ms": 3000},
                         "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 3000},
                         "phase_refs": ["PH1"]},
                        {"shot_ref": "SHOT2", "source_domain": "shot:SHOT2",
                         "source_interval": {"domain": "shot:SHOT2", "start_ms": 0, "end_ms": 3000},
                         "local_interval": {"domain": "segment", "start_ms": 3000, "end_ms": 6000},
                         "phase_refs": []}
                    ],
                    "reference_plan": [{
                        "logical_id": "CHAR", "ref": {"scope": {"project": "demo", "workline": "line-a", "range": "all"},
                        "artifact_id": "A-P10-ASSETS", "revision": "r1", "record_id": "CHAR-A"},
                        "representation": "character", "media_type": "image", "necessity": "required",
                        "roles": [{"target": "identity", "controls": ["appearance"]}], "status": "planned"
                    }, {
                        "logical_id": "SPACE", "ref": {"scope": {"project": "demo", "workline": "line-a", "range": "all"},
                        "artifact_id": "A-P10-ASSETS", "revision": "r1", "record_id": "SPACE-A"},
                        "representation": "scene", "media_type": "image", "necessity": "required",
                        "roles": [{"target": "layout", "controls": ["geometry"]}], "status": "planned"
                    }],
                    "reference_bindings": [{"segment_id": "SEG1", "logical_id": "CHAR",
                                            "local_token": "@图1", "order": 0},
                                           {"segment_id": "SEG1", "logical_id": "SPACE",
                                            "local_token": "@图2", "order": 1}],
                    "sound_refs": [{"scope": {"project": "demo", "workline": "line-a", "range": "all"},
                                    "artifact_id": "A-P13-AUDIO", "revision": "r5"}]
                },
                "sections": {
                    "画幅风格": "9:16，真人写实，低饱和自然侧光，真实皮肤与木质纹理。",
                    "场景资产": "@图2约束茶室固定布局及木桌位置，本段道具为一只素瓷杯，零秒由甲右手持有；窗光从桌左侧照入。",
                    "核心人物": "@图1约束甲的外观与服装，保持身份一致；自然低声。",
                    "站位声明": "甲坐在木桌后，身体朝桌前，右手持杯，视线落在桌面。",
                    "时间轴分镜": "0–3秒：桌前中景固定机位，甲缓慢将杯放在桌面，手指松开；杯底接触木桌时发出轻响。\n3–6秒：切至同轴近景，甲抬眼望向桌前画外听者，平静说“请坐。”，说完保持自然呼吸。",
                    "音效": "全段轻微室内环境声，无配乐。",
                    "强制禁止项": "不改变人物身份、木桌位置及既定光源方向，不复制瓷杯或使其在放下后无故移位；不增加额外对白或人物。"
                },
                "declared_tokens": ["@图1", "@图2"]
            }
            p12_file = root / "p12-request.json"
            p12_file.write_text(json.dumps(p12, ensure_ascii=False), encoding="utf-8")
            video = self.run_cli("compile", "video", "--input", p12_file,
                                 "--config", config, "--workline", "line-a", "--range", "all")
            self.assertEqual(video.returncode, 0, video.stdout + video.stderr)
            video_envelope = json.loads(video.stdout)
            self.assertEqual(video_envelope["status"], "OK")
            self.assertEqual(video_envelope["result"]["cross_stage"]["coverage"]["shots"], 2)
            self.assertEqual(video_envelope["result"]["cross_stage"]["coverage"]["assets"], 2)
            self.assertEqual(video_envelope["result"]["section_order"],
                             ["画幅风格", "场景资产", "核心人物", "站位声明",
                              "时间轴分镜", "音效", "强制禁止项"])

            video_prompt = video_envelope["result"]["prompt"]
            self.assertEqual(video_prompt.count("请坐。"), 1)
            self.assertEqual(video_prompt.count("轻响"), 1)
            self.assertIn("无配乐", video_prompt)
            self.assertIn("@图1", video_prompt)
            self.assertIn("@图2", video_prompt)

            # P13 consumes the indexed P12 sound_refs; audio facts remain P13-owned.
            audio_request = root / "audio-request.json"
            audio_request.write_text(json.dumps({
                "schema_version": 1, "scope": {"project": "demo", "workline": "line-a"},
                "records": []
            }, ensure_ascii=False), encoding="utf-8")
            audio = self.run_cli("compile", "audio", "--input", audio_request,
                                 "--config", config, "--workline", "line-a")
            self.assertEqual(audio.returncode, 0, audio.stdout + audio.stderr)
            audio_envelope = json.loads(audio.stdout)
            self.assertEqual(audio_envelope["status"], "OK")
            self.assertEqual(audio_envelope["result"]["cross_stage"]["coverage"]["records"], 4)
            self.assertEqual(audio_envelope["result"]["cross_stage"]["coverage"]["p12_segments"], 1)
            self.assertIn("请坐。", audio_envelope["result"]["prompt"])
            self.assertIn("室内环境底噪", audio_envelope["result"]["prompt"])

            # P14 is a read-only delivery view over the same indexed facts, not another manifest.
            script_ref = {"scope": {"project": "demo"}, "artifact_id": "script-input",
                          "revision": "script-r1", "record_id": "SCRIPT", "selector": "/text",
                          "sha256": digest(root / "script.md")}
            catalog_refs = [
                ("script", "scene-target", script_ref, "剧本：第一场甲在茶室放下瓷杯，说请坐。"),
                ("asset", "asset-target", {"scope": {"project": "demo", "workline": "line-a"},
                 "artifact_id": "A-P10-ASSETS", "revision": "r1", "record_id": "A1",
                 "selector": "/id", "sha256": digest(root / "assets.md")}, image_prompt),
                ("storyboard", "shot-target", {"scope": {"project": "demo", "workline": "line-a"},
                 "artifact_id": "A-P11-BOARD", "revision": "r2", "record_id": "SB1",
                 "selector": "/panels", "sha256": digest(root / "storyboard.md")}, preview_prompt),
                ("segment", "segment-target", {"scope": {"project": "demo", "workline": "line-a"},
                 "artifact_id": "A-P12-SEGMENTS", "revision": "r4", "record_id": "SEG1",
                 "selector": "/id", "sha256": digest(root / "segments.md")}, "P12生成段：\n" + video_prompt),
                ("voice", "voice-target", {"scope": {"project": "demo", "workline": "line-a"},
                 "artifact_id": "A-P13-AUDIO", "revision": "r5", "record_id": "VOICE1",
                 "selector": "/character_ref", "sha256": digest(root / "audio.md")}, audio_envelope["result"]["prompt"]),
                ("dialogue", "dialogue-target", {"scope": {"project": "demo", "workline": "line-a"},
                 "artifact_id": "A-P13-AUDIO", "revision": "r5", "record_id": "UTT1",
                 "selector": "/original_text", "sha256": digest(root / "audio.md")}, "P13逐句配音：请坐。"),
                ("sound", "sound-target", {"scope": {"project": "demo", "workline": "line-a"},
                 "artifact_id": "A-P13-AUDIO", "revision": "r5", "record_id": "SOUND1",
                 "selector": "/description", "sha256": digest(root / "audio.md")}, "P13声音事件。"),
                ("edit", "edit-target", {"scope": {"project": "demo", "workline": "line-a"},
                 "artifact_id": "A-P13-AUDIO", "revision": "r5", "record_id": "EDIT1",
                 "selector": "/sound_bridge", "sha256": digest(root / "audio.md")}, "P13剪辑关系。")
            ]
            expected_targets, batches = [], []
            for kind, target, ref_value, text in catalog_refs:
                expected_targets.append({"id": target, "kind": kind, "status": "planned"})
                batches.append({"id": "batch-" + kind, "target_ids": [target],
                                "artifact_refs": [{"covers_target_ids": [target], "ref": ref_value,
                                                   "execution_text": text}]})
            package_request = root / "package-request.json"
            package_request.write_text(json.dumps({
                "schema_version": 1, "scope": {"project": "demo", "workline": "line-a"},
                "expected_targets": expected_targets, "ordered_batches": batches
            }, ensure_ascii=False), encoding="utf-8")
            index = self.run_cli("project", "context", "--config", config, "--workline", "line-a", "--range", "all")
            self.assertEqual(index.returncode, 0, index.stdout + index.stderr)
            indexed_count = len(json.loads(index.stdout)["result"]["records"])
            self.assertGreater(indexed_count, 1, index.stdout)
            package = self.run_cli("compile", "package", "--input", package_request,
                                   "--config", config, "--workline", "line-a", "--range", "all")
            self.assertEqual(package.returncode, 0, package.stdout + package.stderr)
            package_envelope = json.loads(package.stdout)
            self.assertEqual(package_envelope["status"], "OK")
            self.assertEqual(package_envelope["coverage"]["targets"], 8)
            self.assertEqual(package_envelope["coverage"]["covered"], 8)
            self.assertEqual(package_envelope["coverage"]["missing"], 0)
            self.assertEqual(package_envelope["coverage"]["unmapped"], 0)
            self.assertEqual(len(package_envelope["input_versions"]["resolved"]), 8, package_envelope["input_versions"]["resolved"])
            self.assertNotIn("A-P12-REFERENCE", {
                row["artifact_id"] for row in package_envelope["input_versions"]["resolved"]
            })
            self.assertIn("第一场甲在茶室", package_envelope["result"]["prompt"])
            self.assertIn(video_prompt, package_envelope["result"]["prompt"])
            self.assertIn("P13声音事件", package_envelope["result"]["prompt"])
            for prompt in (image_prompt, preview_prompt, audio_envelope["result"]["prompt"]):
                self.assertIn(prompt, package_envelope["result"]["prompt"])
            for path, original in protected.items():
                self.assertEqual(path.read_bytes(), original, str(path))
            self.assertEqual(package_envelope["result"]["semantic_status"], "NEEDS_REVIEW")
            self.assertEqual(package_envelope["result"]["acceptance_status"], "NOT_ACCEPTED")


if __name__ == "__main__":
    unittest.main()
