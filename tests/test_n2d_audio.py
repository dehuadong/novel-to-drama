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


def add_post_line(root, artifacts, voice):
    from test_n2d_p12_integration import ref
    from test_p12_deliverable_contract import _mutate_pair, bind_fixture
    from test_production_layout_v2 import rec
    video = next(a for a in artifacts if a["artifact_id"] == "p12-segments")
    def add(doc):
        doc["records"][0]["data"]["voice_refs"]=[voice]
        doc["records"][0]["data"]["sound_refs"].append(ref("p12-segments", "segment-r1", "POST-LINE"))
        doc["records"].append(rec("POST-LINE", "sound_event", dict(owner="post", category="os",
            source_ref="SC000001-SH0001", voice_profile_ref=voice, original_text="请坐。",
            interval=dict(domain="segment", start_ms=0, end_ms=1000))))
    text = (root/video["path"]).read_text().replace("声音：室内环境声", "声音：00:00.000–00:01.000 甲内心声后期加入，本段不生成；甲声线温和低沉；室内环境声")
    _mutate_pair(root, video, add, text + "\n## POST-LINE\n\n```text\n后期内心声\n```\n")
    bind_fixture(root, dict(artifacts=artifacts))


def audio_input():
    scope = {"project": "demo", "workline": "line-a"}
    def rf(artifact_id, record_id, revision="r1"):
        return {"scope": scope, "artifact_id": artifact_id, "record_id": record_id, "revision": revision}
    voice_ref = rf("p13-source", "VOICE-A")
    script_ref = rf("script-input", "S2", "script-r1")
    return {"schema_version": 1, "scope": scope,
            "source_versions": {"p13": "r1"},
            "records": [
                record("voice_profile", "VOICE-A", {"speaker_id": "CHAR-A", "speaker_kind": "character",
                    "character_ref": rf("p10-assets", "CHAR-A"), "script_ref": script_ref,
                    "voice_state": "baseline", "description_locator": {"heading": "VOICE-A", "block": 0},
                    "lock_locator": {"heading": "VOICE-A", "block": 0}, "audio_refs": [], "timbre": "温厚"}),
                record("utterance", "UTT-1", {"sound_event_ref": rf("p13-source", "SOUND-1"),
                    "speaker_ref": voice_ref, "voice_profile_ref": voice_ref, "script_ref": script_ref,
                    "original_text": "请坐。", "interval": {"domain": "segment", "start_ms": 0, "end_ms": 1000},
                    "performance_locator": {"heading": "UTT-1", "block": 0}, "delivery": "平静",
                    "script_locator": {"scene": "S1", "line": 1}}),
                record("utterance", "UTT-2", {"sound_event_ref": rf("p13-source", "SOUND-2"),
                    "speaker_ref": voice_ref, "voice_profile_ref": voice_ref, "script_ref": script_ref,
                    "original_text": "请坐。", "interval": {"domain": "segment", "start_ms": 1200, "end_ms": 2400},
                    "performance_locator": {"heading": "UTT-2", "block": 0}, "delivery": "迟疑",
                    "script_locator": {"scene": "S2", "line": 3}}),
                record("sound_event", "SOUND-1", {"source_ref": "SHOT-1", "owner": "post",
                    "interval": {"domain": "shot:SHOT-1", "start_ms": 0, "end_ms": 6000, "status": "planned"},
                    "event_kind": "environment", "description": "室内底噪"}),
                record("sound_event", "SOUND-2", {"source_ref": "SHOT-2", "owner": "post",
                    "interval": {"domain": "shot:SHOT-2", "start_ms": 0, "end_ms": 6000, "status": "planned"},
                    "event_kind": "music", "description": "原创低弦铺底"}),
                record("edit_link", "EDIT-1", {"sound_event_ref": rf("p13-source", "SOUND-1"),
                    "from_span": "SEG-1", "to_span": "SEG-2",
                    "cut_kind": "match_cut", "sound_bridge": "环境声跨切点延续"})
            ]}

class AudioCompilerTests(unittest.TestCase):
    def test_compiles_all_explicit_record_types_and_keeps_sources(self):
        result = compile_audio(audio_input())
        self.assertEqual(result["section_order"], ["声音策略与生成/后期归属表", "逐句后期配音提示词", "后期环境、动作与特殊音效提示词", "音乐情绪曲线、BGM Cue Sheet 及提示词", "声音剪辑、声桥与混音", "声音验收及未验证事项"])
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
        self.assertEqual(result["section_order"], ["声音策略与生成/后期归属表", "逐句后期配音提示词", "后期环境、动作与特殊音效提示词", "音乐情绪曲线、BGM Cue Sheet 及提示词", "声音剪辑、声桥与混音", "声音验收及未验证事项"])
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
            "sound_event_ref": {"scope": data["scope"], "artifact_id": "p13-source", "record_id": "SOUND-1", "revision": "r1"},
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
            "sound_event_ref": {"scope": data["scope"], "artifact_id": "p13-source", "record_id": "SOUND-1", "revision": "r1"},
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



    def test_audio_sources_default_selection_does_not_leak_other_workline(self):
        from copy import deepcopy
        data = audio_input()
        other = deepcopy(data["records"][0])
        other["id"] = "VOICE-B"
        other["payload"]["id"] = "VOICE-B"
        other["scope"] = {"project": "demo", "workline": "line-b"}
        data["records"].append(other)
        result = validate_audio_sources(data, data["records"])
        self.assertNotIn("VOICE-B", {row["id"] for row in result["records"]})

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
            self.assertIn("【逐句后期配音提示词】", output.read_text(encoding="utf-8"))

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
    def test_registered_ownership_versions_windows_and_silence(self):
        from copy import deepcopy
        from production_audio import KINDS
        from production_project import records
        from test_i03_end_to_end import augment
        from test_p12_deliverable_contract import build, WL

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            augment(root, build(root))
            _, _, original, _ = records(root / "production-project.json", WL)

        def check(rows):
            data = {"schema_version": 1, "scope": {"project": "i02-demo", "workline": WL},
                    "records": [r for r in rows if r["kind"] in KINDS]}
            return validate_audio_sources(data, rows)

        for ident, field, value, code in (
                ("SE-S03", "owner", "generation", "P13_DUPLICATE_GENERATED_VOICE"),
                ("SE-S03", "owner", "unknown", "P13_EVENT_OWNER_INVALID"),
                ("SE-S03", "interval", dict(domain="segment", start_ms=7800, end_ms=10001), "P13_EVENT_OUT_OF_RANGE"),
                ("AUD-OS-1", "interval", dict(domain="unit", start_ms=7800, end_ms=9600), "P13_UTTERANCE_WINDOW_MISMATCH"),
                ("AUD-OS-1", "speaker_ref", {"record_id": "VOICE-CHAR-1"}, "P13_SPEAKER_MISMATCH"),
                ("CUE-001", "planned_in_out", dict(domain="segment", start_ms=7800, end_ms=10000), "P13_CUE_WINDOW_MISMATCH")):
            with self.subTest(code=code):
                rows = deepcopy(original)
                next(r for r in rows if r["id"] == ident)["payload"][field] = value
                self.assertIn(code, {d["code"] for d in check(rows)["diagnostics"]})

        def codes(rows):
            return {d["code"] for d in check(rows)["diagnostics"]}

        self.assertIn("P13_POST_UTTERANCE_COUNT", codes([r for r in original if r["id"] != "AUD-OS-1"]))
        rows = deepcopy(original)
        post = next(r for r in rows if r["id"] == "AUD-OS-1")["payload"]
        post["voice_profile_ref"]["revision"] = "old"
        self.assertIn("P13_UTTERANCE_VOICE_MISMATCH", codes(rows))
        rows = deepcopy(original)
        refs = next(r for r in rows if r["kind"] == "generation_segment")["payload"]["sound_refs"]
        refs[0]["scope"]["workline"] = "line-b"
        self.assertIn("P12_SOUND_REFERENCE_NOT_FOUND", codes(rows))
        refs[0]["scope"]["workline"] = WL
        refs.append(refs[0])
        self.assertIn("P13_DUPLICATE_SOUND_REFERENCE", codes(rows))
        refs.clear()
        self.assertIn("P13_UNLINKED_SEGMENT_EVENT", codes(rows))
        silent = [r for r in rows if r["kind"] in ("voice_profile", "generation_segment")]
        self.assertEqual(check(silent)["status"], "OK")
        self.assertEqual(check(silent)["coverage"]["linked_records"], 0)
        self.assertEqual(check(original)["status"], "OK")

    def test_compile_audio_resolves_p13_records_and_p12_sound_refs(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests,ref
        from test_production_layout_v2 import pair,rec,digest
        fixture=P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        root,config=fixture.root,fixture.config
        state_path=root/"production-state.json"
        state=json.loads(state_path.read_text())
        (root/"script.md").write_text("甲内心声：“请坐。”")
        script={"scope":{"project":"demo"},"artifact_id":"script-input","record_id":"SCRIPT",
            "revision":"script-r1","sha256":digest(root/"script.md")}
        voice=rec("VOICE-A","voice_profile",{"speaker_id":"甲","speaker_kind":"narrator","character_ref":None,
            "script_ref":script,"voice_state":"baseline","description_locator":{"heading":"VOICE-A","block":1},
            "lock_locator":{"heading":"VOICE-A","block":1},"audio_refs":[]})
        vr=ref("p13-voices","r1","VOICE-A")
        sr=ref("p13-audio","r3","SOUND-1")
        sound=rec("SOUND-1","sound_event",{"source_ref":"SC000001-SH0001","owner":"post",
            "interval":{"domain":"segment","start_ms":0,"end_ms":6000,"status":"planned"}})
        utterance=rec("UTT-1","utterance",{"sound_event_ref":ref("p12-segments","segment-r1","POST-LINE"),"speaker_ref":vr,"voice_profile_ref":vr,
            "script_ref":script,"original_text":"请坐。","interval":{"domain":"segment","start_ms":0,"end_ms":1000},
            "performance_locator":{"heading":"UTT-1","block":1}})
        utterance["uses"]=[sr]
        edit=rec("EDIT-1","edit_link",{"sound_event_ref":sr,"from_span":"SPAN-1","to_span":"SPAN-2","sound_bridge":"环境声延续"})
        state["artifacts"] += [pair(root,"P13","audio_editing_plan","p13-voices","voice-profiles.md",[voice],prompt_text={"VOICE-A":"甲声线温和低沉"}),
            pair(root,"P13","audio_editing_plan","p13-audio","SC000001-audio.md",[sound,utterance,edit],
                 revision="r3",prompt_text={"UTT-1":"朗读原文：请坐。","SOUND-1":"室内底噪","EDIT-1":"环境声延续"})]
        video=next(a for a in state["artifacts"] if a["artifact_id"]=="p12-segments")
        entries=json.loads((root/video["record_path"]).read_text())["records"]
        entries[0]["data"]["sound_refs"]=[sr]
        from test_n2d_p12_integration import _prompt_from_sections, segment_payload
        video_prompt=_prompt_from_sections(segment_payload())
        video.update(pair(root,"P12","generation_segments","p12-segments","SC000001-video.md",
            entries,revision="segment-r1",prompt_text={"SEG000001":video_prompt}))
        add_post_line(root,state["artifacts"],vr)
        state_path.write_text(json.dumps(state))
        def run(kind,artifact,ident):
            return subprocess.run([sys.executable,str(ROOT/".agents/skills/storyboard-director/scripts/production.py"),
                "compile",kind,"--config",str(config),"--workline","line-a","--artifact",artifact,"--record",ident],
                capture_output=True,text=True)
        for ident,text in (("SOUND-1","室内底噪"),("EDIT-1","环境声延续")):
            r=run("audio","p13-audio",ident)
            self.assertEqual(r.returncode,0,r.stdout)
            self.assertEqual(json.loads(r.stdout)["result"]["prompt"],text)
        r=run("audio","p13-audio","UTT-1")
        self.assertEqual(r.returncode,0,r.stdout)
        self.assertTrue({"UTT-1","VOICE-A","SOUND-1"} <=
            {row["record_id"] for row in json.loads(r.stdout)["input_versions"]["resolved"]})
        r=run("video","p12-segments","SEG000001")
        self.assertEqual(r.returncode,0,r.stdout)
        self.assertIn("SOUND-1",{row["record_id"] for row in json.loads(r.stdout)["input_versions"]["resolved"]})
        entries[0]["data"]["sound_refs"][0]["revision"]="stale"
        video.update(pair(root,"P12","generation_segments","p12-segments","SC000001-video.md",
            entries,revision="segment-r2",prompt_text={"SEG000001":video_prompt}))
        state_path.write_text(json.dumps(state))
        self.assertNotEqual(run("video","p12-segments","SEG000001").returncode,0)
        self.assertNotEqual(run("audio","p13-audio","SOUND-1").returncode,0)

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
            "sound_event_ref": {"scope": data["scope"], "artifact_id": "p13-source", "record_id": "SOUND-1", "revision": "r1"},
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
