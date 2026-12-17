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
from production_state import ConfigError
from production_audio import compile_audio, validate_audio, validate_audio_sources
from production_compile import compile_prompt


def record(kind, ident, payload):
    return {"id": ident, "kind": kind, "scope": {"project": "demo", "workline": "line-a"},
            "source_locator": {"artifact_id": "p13-source", "path": "audio.md", "line": 1},
            "version": {"revision": "r1", "sha256": "abc"},
            "payload": {"id": ident, "kind": kind, **payload}}


def audio_input():
    return {"schema_version": 1, "scope": {"project": "demo", "workline": "line-a"},
            "source_versions": {"p13": "r1"},
            "records": [
                record("voice_profile", "VOICE-A", {"character_ref": "CHAR-A", "timbre": "温厚"}),
                record("utterance", "UTT-1", {"script_locator": {"scene": "S1", "line": 1},
                    "speaker_ref": "CHAR-A", "original_text": "请坐。", "delivery": "平静"}),
                record("utterance", "UTT-2", {"script_locator": {"scene": "S2", "line": 3},
                    "speaker_ref": "CHAR-A", "original_text": "请坐。", "delivery": "迟疑"}),
                record("sound_event", "SOUND-1", {"source_ref": "SHOT-1",
                    "interval": {"domain": "shot:SHOT-1", "start_ms": 0, "end_ms": 6000, "status": "planned"},
                    "event_kind": "environment", "description": "室内底噪"}),
                record("sound_event", "SOUND-2", {"source_ref": "SHOT-2",
                    "interval": {"domain": "shot:SHOT-2", "start_ms": 0, "end_ms": 6000, "status": "planned"},
                    "event_kind": "music", "description": "原创低弦铺底"}),
                record("edit_link", "EDIT-1", {"from_span": "SEG-1", "to_span": "SEG-2",
                    "cut_kind": "match_cut", "sound_bridge": "环境声跨切点延续"})
            ]}


class AudioCompilerTests(unittest.TestCase):
    def test_compiles_all_explicit_record_types_and_keeps_sources(self):
        result = compile_audio(audio_input())
        self.assertEqual(result["section_order"], ["声音基准", "逐句配音", "声音事件", "剪辑关系"])
        self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
        self.assertEqual(len(result["source_records"]), 6)
        self.assertIn("环境声跨切点延续", result["prompt"])

    def test_duplicate_dialogue_text_is_not_deduplicated(self):
        result = compile_audio(audio_input())
        self.assertEqual(result["prompt"].count("原对白：请坐。"), 2)
        self.assertIn("S2", result["prompt"])

    def test_parallel_sound_events_are_not_summed_into_duration(self):
        result = compile_audio(audio_input())
        self.assertNotIn("总时长", result["prompt"])
        self.assertIn("shot:SHOT-1", result["prompt"])
        self.assertIn("shot:SHOT-2", result["prompt"])

    def test_empty_sound_plan_is_valid_and_does_not_claim_silence(self):
        data = audio_input()
        data["records"] = []
        result = compile_audio(data)
        self.assertEqual(result["section_order"], [])
        self.assertIn("不据此推断无声", result["prompt"])

    def test_missing_required_utterance_field_fails(self):
        data = audio_input()
        del data["records"][1]["payload"]["original_text"]
        with self.assertRaises(Exception) as caught:
            compile_audio(data)
        self.assertEqual(caught.exception.code, "AUDIO_STRUCTURE_INVALID")

    def test_invalid_boolean_interval_fails(self):
        data = audio_input()
        data["records"][3]["payload"]["interval"]["start_ms"] = False
        self.assertEqual(validate_audio(data)["status"], "ERROR")

    def test_duplicate_record_id_in_same_workline_fails(self):
        data = audio_input()
        data["records"].append(data["records"][0])
        self.assertEqual(validate_audio(data)["status"], "ERROR")

    def test_cue_p12_pinned_reference(self):
        from production_audio import validate_audio_sources
        data = audio_input()
        ref = {"scope": data["scope"], "artifact_id": "p12-source",
               "record_id": "SEG-1", "revision": "r2", "sha256": "a" * 64,
               "selector": "/music/0"}
        cue = record("bgm_cue", "CUE-1", {
            "cue_id": "CUE-1", "cue_version": "1", "scope_ref": {"scene": "S1"},
            "narrative_function": "收束悬念", "music_state": "exit", "source_layer": "P13",
            "relation_to_p12": "replace", "p12_audio_refs": [ref],
            "relation_basis": {"reason": "避让对白", "range": "S1", "approval": "设计确认"},
            "time_basis": "unset", "cue_design_status": "planned",
            "audio_asset_status": "not_created", "review_status": "not_reviewed",
            "rights_status": "unknown"})
        data["records"].append(cue)
        segment = {"id": "SEG-1", "kind": "generation_segment", "scope": data["scope"],
                   "source_locator": {"artifact_id": "p12-source"},
                   "version": {"revision": "r2", "sha256": "a" * 64},
                   "payload": {"music": [{"id": "M1"}]}}
        indexed = data["records"] + [segment]
        self.assertEqual(validate_audio_sources(data, indexed)["status"], "OK")
        for field, bad in (("revision", "stale"), ("selector", "/music/9")):
            old = ref[field]
            ref[field] = bad
            self.assertIn("CUE_P12_REFERENCE_UNRESOLVED",
                          {d["code"] for d in validate_audio_sources(data, indexed)["diagnostics"]})
            ref[field] = old

    def test_optional_cue_and_independent_evidence_states(self):
        data = audio_input()
        cue = record("bgm_cue", "CUE-1", {
            "cue_id": "CUE-1", "cue_version": "1", "scope_ref": {"scene": "S1"},
            "narrative_function": "门外动静前收束", "music_state": "exit",
            "source_layer": "P13", "relation_to_p12": "none", "time_basis": "estimated",
            "cue_design_status": "approved", "audio_asset_status": "not_created",
            "review_status": "text_reviewed", "rights_status": "unknown",
            "original_music_prompt": "稀疏木质打击，无人声。"})
        data["records"].append(cue)
        self.assertEqual(validate_audio(data)["status"], "OK")
        self.assertIn("稀疏木质打击，无人声。", compile_audio(data)["prompt"])
        self.assertEqual(compile_audio(data)["semantic_status"], "NEEDS_REVIEW")
        for field, value in (("review_status", "audio_reviewed"),
                             ("rights_status", "verified"), ("time_basis", "actual"),
                             ("relation_to_p12", "replace")):
            original = cue["payload"][field]
            cue["payload"][field] = value
            self.assertEqual(validate_audio(data)["status"], "ERROR")
            cue["payload"][field] = original
        data["records"].pop()
        self.assertNotIn("配乐设计", compile_audio(data)["section_order"])

    def test_explicit_schema_and_scope_diagnostics(self):
        for version in (None, True, "1", 1.0, 2):
            data = audio_input()
            data["schema_version"] = version
            self.assertEqual(validate_audio(data)["diagnostics"][0]["code"], "INVALID_SCHEMA_VERSION")
        data = audio_input()
        del data["schema_version"]
        self.assertEqual(validate_audio(data)["diagnostics"][0]["code"], "INVALID_SCHEMA_VERSION")
        for scope in (None, [], "line-a", {}, {"project": "demo", "workline": 1}):
            for record_scope in (False, True):
                data = audio_input()
                target = data["records"][0] if record_scope else data
                target["scope"] = scope
                result = validate_audio(data)
                self.assertEqual(result["status"], "ERROR")
                self.assertIn("INVALID_SCOPE", {d["code"] for d in result["diagnostics"]})
                with self.assertRaises(ConfigError) as error:
                    compile_audio(data)
                self.assertEqual(error.exception.code, "AUDIO_STRUCTURE_INVALID")
        data = audio_input()
        data["records"][0]["id"] = []
        self.assertIn("INVALID_RECORD_ID", {d["code"] for d in validate_audio(data)["diagnostics"]})
        self.assertEqual(validate_audio(audio_input())["status"], "OK")

    def test_unknown_schema_scope_and_record_shapes_are_rejected(self):
        data = audio_input()
        data["scope"]["workline"] = ""
        self.assertEqual(validate_audio(data)["status"], "ERROR")
        data = audio_input()
        data["records"][0]["payload"]["kind"] = "utterance"
        self.assertEqual(validate_audio(data)["status"], "ERROR")

    def test_shared_compiler_dispatches_audio(self):
        self.assertEqual(compile_prompt("audio", audio_input())["semantic_status"], "NEEDS_REVIEW")


class AudioCLITests(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), *map(str, args)],
                              input=stdin, capture_output=True, text=True, encoding="utf-8")

    def test_audio_stdin_json_envelope(self):
        result = self.run_cli("compile", "audio", "--input", "-", stdin=json.dumps(audio_input(), ensure_ascii=False))
        self.assertEqual(result.returncode, 0, result.stderr)
        envelope = json.loads(result.stdout)
        self.assertEqual(envelope["operation"], "compile.audio")
        self.assertEqual(envelope["result"]["semantic_status"], "NEEDS_REVIEW")
        self.assertEqual(envelope["coverage"]["utterance"], 2)

    def test_audio_text_output_and_atomic_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "in.json", Path(tmp) / "out.txt"
            source.write_text(json.dumps(audio_input(), ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "audio", "--input", source, "--output", output, "--format", "text")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("【逐句配音】", output.read_text(encoding="utf-8"))

    def test_audio_refuses_input_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "in.json"
            source.write_text(json.dumps(audio_input(), ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "audio", "--input", source, "--output", source)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "OUTPUT_OVERWRITES_INPUT")

    def test_audio_rejects_duplicate_json_keys(self):
        result = self.run_cli("compile", "audio", "--input", "-", stdin='{"schema_version":1,"schema_version":1}')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "DUPLICATE_JSON_KEY")

    def test_audio_failed_compile_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "in.json", Path(tmp) / "out.txt"
            data = audio_input()
            del data["records"][1]["payload"]["original_text"]
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            output.write_text("previous valid output", encoding="utf-8")
            result = self.run_cli("compile", "audio", "--input", source, "--output", output, "--format", "text")
            self.assertEqual(result.returncode, 1)
            self.assertEqual(output.read_text(encoding="utf-8"), "previous valid output")


class AudioProjectIntegrationTests(unittest.TestCase):
    def test_compile_audio_resolves_p13_records_and_p12_sound_refs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p13_rows = [
                record("voice_profile", "VOICE-A", {"character_ref": "CHAR-A", "timbre": "温厚"}),
                record("utterance", "UTT-1", {"script_locator": {"scene": "S1", "line": 1},
                       "speaker_ref": "CHAR-A", "original_text": "请坐。", "delivery": "平静"}),
                record("sound_event", "SOUND-1", {"source_ref": "SHOT-1",
                       "interval": {"domain": "shot:SHOT-1", "start_ms": 0, "end_ms": 6000,
                                    "status": "planned"},
                       "event_kind": "environment", "description": "室内底噪"}),
                record("edit_link", "EDIT-1", {"from_span": "SEG-1", "to_span": "SEG-2",
                       "sound_bridge": "环境声延续"})
            ]
            audio_lines = []
            for row in p13_rows:
                audio_lines.extend([f"<!-- N2D-RECORD: {row['id']} -->", "", "```json",
                                    json.dumps(row["payload"], ensure_ascii=False), "```", ""])
            (root / "audio.md").write_text("\n".join(audio_lines), encoding="utf-8")
            segment = {"id": "SEG-1", "kind": "generation_segment",
                       "segment": {"sound_refs": [{"scope": {"project": "demo", "workline": "line-a"},
                                       "artifact_id": "p13-audio", "revision": "r3"}]}}
            (root / "segments.md").write_text(
                "<!-- N2D-RECORD: SEG-1 -->\n\n```json\n"
                + json.dumps(segment, ensure_ascii=False) + "\n```\n",
                encoding="utf-8")
            (root / "production-state.json").write_text(json.dumps({'schema_version': 2, 'current_phase': 'P10', 'status': 'pending', 'open_questions': [], 'artifacts': [{'artifact_id': 'p13-audio', 'kind': 'audio_editing_plan', 'path': 'audio.md', 'revision': 'r3', 'workline': 'line-a'}, {'artifact_id': 'p12-segments', 'kind': 'generation_segments', 'path': 'segments.md', 'revision': 'r2', 'workline': 'line-a'}], 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'script-r1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all'}), encoding="utf-8")
            (root / "script.md").write_text("合成声音场景", encoding="utf-8")
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'demo', 'title': 'Demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'script-r1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}), encoding="utf-8")
            request = {"schema_version": 1,
                       "scope": {"project": "demo", "workline": "line-a"},
                       "records": []}
            source = root / "audio-request.json"
            source.write_text(json.dumps(request, ensure_ascii=False), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "compile", "audio",
                 "--input", str(source), "--config", str(config), "--workline", "line-a"],
                capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            envelope = json.loads(result.stdout)
            self.assertEqual(envelope["status"], "OK")
            self.assertEqual(envelope["result"]["cross_stage"]["coverage"]["records"], 4)
            self.assertEqual(envelope["result"]["cross_stage"]["coverage"]["p12_segments"], 1)
            self.assertEqual(len(envelope["input_versions"]["resolved"]), 5)
            self.assertEqual({row["artifact_id"] for row in envelope["input_versions"]["resolved"]},
                             {"p12-segments", "p13-audio"})
            self.assertIn("室内底噪", envelope["result"]["prompt"])
            self.assertIn("环境声延续", envelope["result"]["prompt"])

    def test_p12_record_reference_selects_only_the_referenced_p13_record(self):
        data = audio_input()
        indexed = data["records"]
        segment = {"id": "SEG-1", "kind": "generation_segment",
                   "scope": data["scope"], "payload": {"segment": {"sound_refs": [{
                       "scope": data["scope"], "artifact_id": "p13-source",
                       "revision": "r1", "record_id": "SOUND-1"}]}}}
        result = validate_audio_sources(data, indexed + [segment])
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        self.assertEqual([row["id"] for row in result["records"]], ["SOUND-1"])
        cue = record("bgm_cue", "CUE-1", {
            "cue_id": "CUE-1", "cue_version": "1", "scope_ref": {"scene": "S1"},
            "narrative_function": "场末收束", "music_state": "exit",
            "source_layer": "P13", "relation_to_p12": "none", "time_basis": "unset",
            "cue_design_status": "planned", "audio_asset_status": "not_created",
            "review_status": "not_reviewed", "rights_status": "unknown"})
        indexed.append(cue)
        result = validate_audio_sources(data, indexed + [segment])
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        self.assertEqual([row["id"] for row in result["records"]], ["SOUND-1", "CUE-1"])

    def test_audio_source_reference_revision_mismatch_is_rejected(self):
        data = audio_input()
        indexed = data["records"]
        segment = {"id": "SEG-1", "kind": "generation_segment",
                   "scope": data["scope"], "payload": {"segment": {"sound_refs": [
                       {"scope": data["scope"], "artifact_id": "p13-source", "revision": "stale"}]}}}
        result = validate_audio_sources(data, indexed + [segment])
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("P12_SOUND_REFERENCE_STALE", {d["code"] for d in result["diagnostics"]})


if __name__ == "__main__":
    unittest.main()
