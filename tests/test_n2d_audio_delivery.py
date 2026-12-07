import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from n2d_audio import compile_audio
from n2d_core import ConfigError
from n2d_delivery import compile_package
from n2d_preview import compile_preview
from n2d_compile import compile_prompt


def envelope(record_id, kind, payload, artifact_id="audio", workline="A", revision="1", digest="a" * 64):
    return {
        "id": record_id, "kind": kind,
        "scope": {"project": "demo", "workline": workline},
        "source_locator": {"artifact_id": artifact_id, "path": artifact_id + ".md", "line": 1},
        "version": {"revision": revision, "sha256": digest},
        "payload": {"id": record_id, "kind": kind, **payload},
    }


def audio_input():
    scope = {"project": "demo", "workline": "A"}
    return {
        "schema_version": 1, "scope": scope, "source_diagnostics": [],
        "records": [
            envelope("VP-1", "voice_profile", {
                "character_ref": "CHAR-A", "timbre": "清晰、温和", "range": "中音",
                "articulation": "自然", "breath": "平稳", "pace": "依语义调整",
            }),
            envelope("U-1", "utterance", {
                "script_locator": {"scope": {"project": "demo", "workline": "A"}, "artifact_id": "script", "revision": "script-v1", "selector": "scene-1/line-1"},
                "speaker_ref": "CHAR-A", "original_text": "请坐。", "addressee": "乙",
                "delivery": "克制、自然", "voice_ref": "VP-1", "mode": "independent_post",
                "source_spans": [{"selector": "scene-1/line-1"}],
                "planned_intervals": [{"domain": "edit", "start_ms": 1000, "end_ms": 2500, "status": "planned"}],
            }),
            envelope("SE-1", "sound_event", {
                "kind": "foley", "source_ref": "cup/table", "space": "桌边",
                "listener_perspective": "室内近距离", "material_or_timbre": "瓷杯轻触木桌",
                "mode": "independent_post",
                "interval": {"domain": "edit", "start_ms": 2800, "end_ms": 3100, "status": "planned"},
            }),
            envelope("EL-1", "edit_link", {
                "from_span": "U-1", "to_span": "SE-1", "cut_kind": "同镜动作衔接",
                "sound_bridge": "无额外声桥", "rationale": "保留动作与接触声同步",
            }),
        ],
    }


def package_input():
    scope = {"project": "demo", "workline": "A"}
    source = envelope("AS-1", "asset", {"aliases": ["人物"]}, artifact_id="asset", digest="b" * 64)
    ref = {"scope": scope, "artifact_id": "asset", "revision": "1", "sha256": "b" * 64, "record_id": "AS-1"}
    return {
        "schema_version": 1, "scope": scope, "compiler_version": "i06-02-test", "source_diagnostics": [],
        "baseline_refs": [ref], "artifact_refs": [ref], "review_refs": [],
        "source_records": [source],
        "expected_targets": ["segment-01", "segment-02"],
        "ordered_batches": [
            {"id": "batch-01", "target_ids": ["segment-01"]},
            {"id": "batch-02", "target_ids": ["segment-02"]},
        ],
        "coverage": [
            {"target_id": "segment-01", "artifact_ref": ref},
            {"target_id": "segment-02", "artifact_ref": ref},
        ],
        "execution_drafts": [
            {"target_id": "segment-01", "batch_id": "batch-01", "source_refs": [ref], "prompt": "第一段独立执行提示词。"},
            {"target_id": "segment-02", "batch_id": "batch-02", "source_refs": [ref], "prompt": "第二段独立执行提示词。"},
        ],
    }


def storyboard_source():
    scope = {"project": "demo", "workline": "A"}
    panel = {"id": "PN-1", "source_refs": [{"kind": "shot", "id": "SH-1"}],
             "selection_kind": "manual_previs", "projection_ref": {"kind": "shot", "id": "SH-1"},
             "creates_cut": False}
    return {
        "schema_version": 1, "scope": scope,
        "scenes": [{"id": "SC-1"}],
        "beats": [{"id": "BT-1", "scene_ref": "SC-1", "script_refs": ["SCRIPT-1"],
                   "narrative_function": "人物入座"}],
        "shots": [{"id": "SH-1", "scene_ref": "SC-1", "beat_refs": ["BT-1"], "camera": {}}],
        "phases": [], "instances": [], "state_events": [], "actions": [], "panels": [panel],
    }


class AudioCompilerTests(unittest.TestCase):
    def test_audio_compiles_original_dialogue_and_parallel_plan(self):
        result = compile_audio(audio_input())
        self.assertIn("请坐。", result["prompt"])
        self.assertIn("不是音频生成结果", result["prompt"])
        self.assertEqual(result["coverage"]["utterances"], 1)
        self.assertEqual(result["coverage"]["sound_events"], 1)
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
        self.assertEqual(result["recording_status"], "NOT_CLAIMED")
        self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")

    def test_audio_rejects_p12_generated_internal_duplicate(self):
        data = audio_input()
        data["records"][-2]["payload"]["mode"] = "generated_internal"
        with self.assertRaises(ConfigError) as raised:
            compile_audio(data)
        self.assertEqual(raised.exception.code, "P12_SOUND_FACT_DUPLICATED")

    def test_audio_unknown_interval_does_not_invent_time(self):
        data = audio_input()
        data["records"][2]["payload"]["interval"] = {"domain": "edit", "status": "unknown"}
        result = compile_audio(data)
        self.assertIn("unknown", result["prompt"])

    def test_repeated_original_dialogue_with_distinct_source_spans_is_not_deduplicated(self):
        data = audio_input()
        duplicate = envelope("U-2", "utterance", {
            "script_locator": {"scope": {"project": "demo", "workline": "A"},
                "artifact_id": "script", "revision": "script-v1", "selector": "scene-2/line-4"},
            "speaker_ref": "CHAR-A", "original_text": "请坐。",
            "source_spans": [{"selector": "scene-2/line-4"}],
        })
        data["records"].append(duplicate)
        result = compile_audio(data)
        self.assertEqual(result["coverage"]["utterances"], 2)
        self.assertEqual(result["prompt"].count("原对白（逐字保留）：请坐。"), 2)

    def test_actual_interval_requires_evidence(self):
        data = audio_input()
        data["records"][2]["payload"]["interval"] = {
            "domain": "edit", "start_ms": 2800, "end_ms": 3100, "status": "actual"}
        with self.assertRaises(ConfigError) as raised:
            compile_audio(data)
        self.assertEqual(raised.exception.code, "ACTUAL_INTERVAL_REQUIRES_EVIDENCE")

    def test_audio_requires_exact_script_source_locator(self):
        data = audio_input()
        data["records"][1]["payload"]["script_locator"] = "somewhere"
        with self.assertRaises(ConfigError) as raised:
            compile_audio(data)
        self.assertEqual(raised.exception.code, "INVALID_SCRIPT_LOCATOR")


class DeliveryCompilerTests(unittest.TestCase):
    def test_package_compiles_ordered_batches_and_separate_acceptance(self):
        result = compile_package(package_input())
        self.assertEqual(result["batch_order"], ["batch-01", "batch-02"])
        self.assertIn("第一段独立执行提示词。", result["prompt"])
        self.assertIn("第二段独立执行提示词。", result["prompt"])
        self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
        self.assertEqual(result["review_evidence"], "NOT_PROVIDED")

    def test_package_review_refs_are_not_treated_as_verified_evidence(self):
        data = package_input()
        data["review_refs"] = [data["artifact_refs"][0]]
        result = compile_package(data)
        self.assertEqual(result["review_evidence"], "REFERENCED_UNVERIFIED")
        self.assertIn("引用存在不等于证据内容已核验", result["prompt"])

    def test_package_without_source_diagnostics_is_partial(self):
        data = package_input()
        del data["source_diagnostics"]
        result = compile_package(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["source_index_status"], "UNVERIFIED")

    def test_package_rejects_stale_source_diagnostics(self):
        data = package_input()
        data["source_diagnostics"] = [{"code": "STALE_REFERENCE"}]
        with self.assertRaises(ConfigError) as raised:
            compile_package(data)
        self.assertEqual(raised.exception.code, "SOURCE_RECORDS_NOT_CLEAN")

    def test_package_rejects_missing_batch(self):
        data = package_input()
        data["ordered_batches"][1]["target_ids"] = []
        with self.assertRaises(ConfigError) as raised:
            compile_package(data)
        self.assertEqual(raised.exception.code, "EMPTY_BATCH")

    def test_package_rejects_duplicate_target(self):
        data = package_input()
        data["ordered_batches"][1]["target_ids"] = ["segment-01"]
        with self.assertRaises(ConfigError) as raised:
            compile_package(data)
        self.assertEqual(raised.exception.code, "DUPLICATE_BATCH_TARGET")

    def test_package_rejects_stale_reference(self):
        data = package_input()
        data["coverage"][0]["artifact_ref"]["revision"] = "old"
        with self.assertRaises(ConfigError) as raised:
            compile_package(data)
        self.assertEqual(raised.exception.code, "STALE_REFERENCE")

    def test_package_draft_must_match_declared_batch(self):
        data = package_input()
        data["execution_drafts"][0]["batch_id"] = "batch-02"
        with self.assertRaises(ConfigError) as raised:
            compile_package(data)
        self.assertEqual(raised.exception.code, "DRAFT_BATCH_MISMATCH")

    def test_package_rejects_cross_workline_reference(self):
        data = package_input()
        data["coverage"][0]["artifact_ref"]["scope"]["workline"] = "B"
        with self.assertRaises(ConfigError) as raised:
            compile_package(data)
        self.assertEqual(raised.exception.code, "REFERENCE_SCOPE_MISMATCH")


class PreviewCompilerTests(unittest.TestCase):
    def test_preview_preserves_panel_mapping_without_creating_cut(self):
        result = compile_preview({
            "schema_version": 1, "scope": {"project": "demo", "workline": "A"},
            "storyboard": storyboard_source(),
            "panels": [{
                "id": "PN-1", "selection_kind": "manual_previs",
                "source_refs": [{"kind": "shot", "id": "SH-1"}],
                "previs_prompt": "人物位于门内，视线朝向门外，检查遮挡与站位。", "creates_cut": False,
            }],
        })
        self.assertIn("不代表切镜", result["prompt"])
        self.assertIn("人物位于门内", result["prompt"])
        self.assertEqual(result["coverage"]["source_mappings"], 1)
        self.assertEqual(result["mapping_status"], "VERIFIED")
        self.assertEqual(result["status"], "OK")

    def test_preview_without_source_storyboard_is_partial(self):
        result = compile_preview({
            "schema_version": 1, "scope": {"project": "demo", "workline": "A"},
            "panels": [{"id": "PN-1", "selection_kind": "manual_previs",
                        "source_refs": [{"kind": "shot", "id": "SH-1"}],
                        "previs_prompt": "人物位于门内。"}],
        })
        self.assertEqual(result["mapping_status"], "UNVERIFIED")
        self.assertEqual(result["status"], "PARTIAL")

    def test_preview_rejects_panel_boundary_as_cut(self):
        with self.assertRaises(ConfigError) as raised:
            compile_preview({
                "schema_version": 1, "scope": {"project": "demo", "workline": "A"},
                "panels": [{"id": "PN-1", "selection_kind": "production",
                            "source_refs": [{"kind": "shot", "id": "SH-1"}],
                            "previs_prompt": "单格画面", "creates_cut": True}],
            })
        self.assertEqual(raised.exception.code, "PANEL_BOUNDARY_IS_NOT_CUT")


class UnifiedCompileTests(unittest.TestCase):
    def test_image_adapter_uses_existing_p10_template_compiler(self):
        from n2d_templates import compile_template
        template = compile_template("CHAR-4")
        values = {slot["name"]: "合成测试内容" for slot in template["slots"] if slot["required"]}
        result = compile_prompt("image", {"template_id": "CHAR-4", "values": values})
        self.assertIn("prompt", result)
        self.assertEqual(result["template_id"], "CHAR-4")
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")

    def test_compile_failure_does_not_overwrite_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "package.json"
            output = root / "published.txt"
            data = package_input()
            data["coverage"][0]["artifact_ref"]["revision"] = "stale"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            output.write_text("previous-valid-output", encoding="utf-8")
            run = subprocess.run([sys.executable, str(SCRIPTS / "n2d.py"), "compile", "package",
                                  "--input", str(source), "--output", str(output)],
                                 capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
            self.assertEqual(output.read_text(encoding="utf-8"), "previous-valid-output")

    def test_cli_compile_image_preview_and_package(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cli = SCRIPTS / "n2d.py"
            from n2d_templates import compile_template
            template = compile_template("CHAR-4")
            image_input = root / "image.json"
            image_input.write_text(json.dumps({"template_id": "CHAR-4",
                "values": {slot["name"]: "合成测试内容" for slot in template["slots"] if slot["required"]}},
                ensure_ascii=False), encoding="utf-8")
            image_run = subprocess.run([sys.executable, str(cli), "compile", "image", "--input", str(image_input)],
                                       capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(image_run.returncode, 0, image_run.stdout + image_run.stderr)
            self.assertEqual(json.loads(image_run.stdout)["operation"], "compile.image")

            preview_input = root / "preview.json"
            preview_input.write_text(json.dumps({
                "schema_version": 1, "scope": {"project": "demo", "workline": "A"},
                "storyboard": storyboard_source(),
                "panels": [{"id": "PN-1", "selection_kind": "manual_previs",
                    "source_refs": [{"kind": "shot", "id": "SH-1"}],
                    "previs_prompt": "检查门内人物站位、视线和空间遮挡。"}]}, ensure_ascii=False), encoding="utf-8")
            preview_run = subprocess.run([sys.executable, str(cli), "compile", "preview", "--input", str(preview_input)],
                                         capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(preview_run.returncode, 0, preview_run.stdout + preview_run.stderr)
            self.assertEqual(json.loads(preview_run.stdout)["operation"], "compile.preview")

            package_file = root / "package.json"
            package_file.write_text(json.dumps(package_input(), ensure_ascii=False), encoding="utf-8")
            package_run = subprocess.run([sys.executable, str(cli), "compile", "package", "--input", str(package_file)],
                                         capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(package_run.returncode, 0, package_run.stdout + package_run.stderr)
            package_result = json.loads(package_run.stdout)
            self.assertEqual(package_result["operation"], "compile.package")
            self.assertEqual(package_result["result"]["acceptance_status"], "NOT_ACCEPTED")

    def test_cli_compile_audio_json_and_text(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "audio.json"
            source.write_text(json.dumps(audio_input(), ensure_ascii=False), encoding="utf-8")
            cli = SCRIPTS / "n2d.py"
            run = subprocess.run([sys.executable, str(cli), "compile", "audio", "--input", str(source)],
                                 capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            result = json.loads(run.stdout)
            self.assertEqual(result["operation"], "compile.audio")
            self.assertEqual(result["result"]["recording_status"], "NOT_CLAIMED")
            text_run = subprocess.run([sys.executable, str(cli), "compile", "audio", "--input", str(source), "--format", "text"],
                                      capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(text_run.returncode, 0, text_run.stdout + text_run.stderr)
            self.assertIn("请坐。", text_run.stdout)



class ProjectAudioRecordTests(unittest.TestCase):
    def test_project_records_detect_only_explicit_derived_from_cycles(self):
        from n2d_project import records
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scope = {"project": "demo", "workline": "A"}
            def ref(record_id):
                return {"scope": scope, "artifact_id": "p13", "revision": "1", "record_id": record_id}
            entries = [
                {"id": "VP-A", "kind": "voice_profile", "relations": [{"role": "derived_from", "to": ref("VP-B")}]},
                {"id": "VP-B", "kind": "voice_profile", "relations": [{"role": "derived_from", "to": ref("VP-A")}]},
            ]
            blocks = ["<!-- N2D-RECORD: " + row["id"] + " -->\\n\\n\\x60\\x60\\x60json\\n" +
                      json.dumps(row) + "\\n\\x60\\x60\\x60" for row in entries]
            (root / "audio.md").write_text("\\n".join(blocks), encoding="utf-8")
            (root / "state.json").write_text(json.dumps({"project_id": "demo", "part": "production",
                "artifacts": [{"artifact_id": "p13", "path": "audio.md", "revision": "1",
                               "kind": "audio_editing_plan", "workline": "A"}]}), encoding="utf-8")
            config = root / "config.json"
            config.write_text(json.dumps({"schema_version": 1, "project_id": "demo", "title": "Demo", "root": ".",
                "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.md", "revision": "1"}}}), encoding="utf-8")
            _, _, indexed, diagnostics = records(config, "A")
            self.assertEqual(len(indexed), 2)
            self.assertIn("DEPENDENCY_CYCLE", [item["code"] for item in diagnostics])

    def test_project_query_indexes_p13_records_and_affected_follows_source_ref(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "项目配置.json"
            (root / "script.md").write_text("甲说：请坐。", encoding="utf-8")
            p12_path = root / "p12.md"
            p12_payload = {"id": "P12-SE-1", "kind": "sound_event", "event_type": "cup_contact"}
            p12_path.write_text("<!-- N2D-RECORD: P12-SE-1 -->\\n\\n\\x60\\x60\\x60json\\n" +
                                json.dumps(p12_payload, ensure_ascii=False) + "\\n\\x60\\x60\\x60\\n", encoding="utf-8")
            digest = hashlib.sha256(p12_path.read_bytes()).hexdigest()
            p13_records = [
                {"id": "VP-1", "kind": "voice_profile", "character_ref": "CHAR-A", "timbre": "温和"},
                {"id": "U-1", "kind": "utterance", "script_locator": {
                    "scope": {"project": "demo", "workline": "A"}, "artifact_id": "script",
                    "revision": "script-v1", "selector": "scene-1/line-1"},
                 "speaker_ref": "CHAR-A", "original_text": "请坐。", "source_spans": [{"selector": "scene-1/line-1"}]},
                {"id": "SE-1", "kind": "sound_event", "mode": "independent_post", "uses": [{
                    "scope": {"project": "demo", "workline": "A"}, "artifact_id": "p12", "revision": "1",
                    "sha256": digest, "record_id": "P12-SE-1"}]},
                {"id": "EL-1", "kind": "edit_link", "from_span": "U-1", "to_span": "SE-1"},
            ]
            blocks = []
            for record in p13_records:
                blocks.append("<!-- N2D-RECORD: " + record["id"] + " -->\\n\\n\\x60\\x60\\x60json\\n" +
                              json.dumps(record, ensure_ascii=False) + "\\n\\x60\\x60\\x60\\n")
            (root / "audio.md").write_text("\\n".join(blocks), encoding="utf-8")
            (root / "state.json").write_text(json.dumps({
                "project_id": "demo", "part": "production", "artifacts": [
                    {"artifact_id": "p12", "path": "p12.md", "revision": "1", "kind": "generation_segments", "workline": "A"},
                    {"artifact_id": "p13", "path": "audio.md", "revision": "1", "kind": "audio_editing_plan", "workline": "A"},
                ]}), encoding="utf-8")
            config.write_text(json.dumps({
                "schema_version": 1, "project_id": "demo", "title": "Demo", "root": ".",
                "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.md", "revision": "script-v1"}},
            }), encoding="utf-8")
            cli = SCRIPTS / "n2d.py"
            query = subprocess.run([sys.executable, str(cli), "project", "query", "--config", str(config),
                                    "--workline", "A", "--kind", "utterance"],
                                   capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(query.returncode, 0, query.stdout + query.stderr)
            self.assertEqual([r["id"] for r in json.loads(query.stdout)["result"]["records"]], ["U-1"])
            change = root / "change.json"
            change.write_text(json.dumps({"artifact_id": "p12", "revision": "0", "sha256": "0" * 64,
                                           "record_id": "P12-SE-1", "scope": {"project": "demo", "workline": "A"}}),
                              encoding="utf-8")
            affected = subprocess.run([sys.executable, str(cli), "project", "affected", "--config", str(config),
                                       "--workline", "A", "--input", str(change)],
                                      capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(affected.returncode, 2, affected.stdout + affected.stderr)
            ids = {r["id"] for r in json.loads(affected.stdout)["result"]["records"]}
            self.assertEqual(ids, {"P12-SE-1", "SE-1"})
\n\nif __name__ == "__main__":
    unittest.main()
