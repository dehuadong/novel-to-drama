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
from production_project import query, records
from test_production_layout_v2 import pair, rec, ref, digest


def sound_record(record_id, kind):
    rows = {
        "voice_profile": {
            "id": record_id, "kind": kind, "speaker_id":"NARRATOR", "speaker_kind":"narrator", "character_ref": None, "voice_state":"baseline",
            "description_locator":{"heading":record_id,"block":1}, "lock_locator":{"heading":record_id,"block":1}, "audio_refs":[]
        },
        "utterance": {
            "id": record_id, "kind": kind, "script_locator": {
                "artifact_id": "script-main", "revision": "script-r1",
                "selector": "scene-01/line-02"
            }, "speaker_ref": "CHAR-A", "original_text": "请坐。",
            "source_spans": [{"start": 12, "end": 15}], "performance_locator":{"heading":record_id,"block":1}, "interval":{"domain":"segment","start_ms":0,"end_ms":1000}
        },
        "sound_event": {
            "id": record_id, "kind": kind, "source_ref": "SHOT-01",
            "space": "on-screen", "interval": {
                "domain": "segment", "start_ms": 0, "end_ms": 6000,
                "status": "planned"
            }, "material_or_timbre": "porcelain cup", "owner":"post"
        },
        "edit_link": {
            "id": record_id, "kind": kind, "from_span": "SHOT-01",
            "to_span": "SHOT-02", "cut_kind": "visual-cut",
            "sound_bridge": "room-tone-01"
        }
    }
    return rows[kind]




class P13SoundRecordIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "script.md").write_text("甲说：请坐。", encoding="utf-8")

        self.records = [
            sound_record("VOICE-001", "voice_profile"),
            sound_record("UTTERANCE-001", "utterance"),
            sound_record("SOUND-001", "sound_event"),
            sound_record("EDIT-001", "edit_link"),
        ]
        state = {'artifacts': [], 'schema_version': 2, 'production_project_id': 'synthetic-sound-project', 'script_input': {'path':'script.md','revision':'script-r1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}
        (self.root / "production-state.json").write_text(
            json.dumps(state, ensure_ascii=False), encoding="utf-8"
        )
        config = {'schema_version': 2, 'production_project_id': 'synthetic-sound-project', 'title': 'Synthetic P13 sound records', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'script-r1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}
        self.config = self.root / "production-project.json"
        self.config.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
        self.write_records(self.records)
        self.write_records([sound_record("VOICE-OTHER","voice_profile")],other=True)

    def write_records(self, rows, other=False):
        import copy
        rows=copy.deepcopy(rows)
        wl="line-b" if other else "line-a"
        aid="p13-other-line" if other else "p13-sound-source"
        rev="other-r1" if other else "p13-r1"
        def r(ident, artifact=aid):
            return {"scope":{"project":"synthetic-sound-project","workline":wl},"artifact_id":artifact,"record_id":ident,"revision":rev}
        script={"scope":{"project":"synthetic-sound-project"},"artifact_id":"script-input","record_id":"SCRIPT","revision":"script-r1","sha256":digest(self.root/"script.md")}
        items=[]
        profiles=[]
        profile_aid=aid+"-profiles"
        for row in rows:
            data={k:v for k,v in row.items() if k not in ("id","kind")}
            if row["kind"]=="voice_profile":
                data["script_ref"]=script
            if row["kind"]=="utterance":
                data.update(script_ref=script,sound_event_ref=r("SOUND-001"),voice_profile_ref=r("VOICE-001",profile_aid))
                if isinstance(data["speaker_ref"],str):
                    data["speaker_ref"]=r("VOICE-001",profile_aid)
            if row["kind"] in ("edit_link","bgm_cue"):
                data["sound_event_ref"]=r("SOUND-001")
            item=rec(row["id"],row["kind"],data)
            item["locator"]["heading"] += "｜" + row["kind"]
            (profiles if row["kind"] in ("voice_profile","soundscape") else items).append(item)
        pairs=[]
        if profiles:
            pairs.append(pair(self.root,"P13","audio_editing_plan",profile_aid,"voice-profiles.md",profiles,revision=rev,wl=wl))
        if items or not profiles:
            pairs.append(pair(self.root,"P13","audio_editing_plan",aid,"SC000001-audio.md",items,revision=rev,wl=wl))
        state_path=self.root/"production-state.json"
        state=json.loads(state_path.read_text())
        state["artifacts"]=[x for x in state["artifacts"] if x["artifact_id"] not in (aid,profile_aid)]+pairs
        state_path.write_text(json.dumps(state))


    def test_optional_cue_index_query_and_version(self):
        cue = {"id": "CUE-1", "kind": "bgm_cue", "cue_id": "CUE-1",
               "cue_version": "1", "scope_ref": {"scene": "S1"},
               "narrative_function": "收束悬念", "music_state": "exit",
               "source_layer": "P13", "relation_to_p12": "none", "time_basis": "unset",
               "cue_design_status": "planned", "audio_asset_status": "not_created",
               "review_status": "not_reviewed", "rights_status": "unknown"}
        self.write_records(self.records + [cue])
        result = query(self.config, "line-a", "bgm_cue", "CUE-1")
        row, = result["records"]
        self.assertEqual({k:row["payload"][k] for k in cue}, cue)
        self.assertEqual(row["version"]["revision"], "p13-r1")
        self.assertEqual(len(row["version"]["sha256"]), 64)
        self.assertEqual(query(self.config, "line-b", "bgm_cue")["records"], [])
        cue["rights_status"] = "verified"
        self.write_records([cue])
        with self.assertRaises(ConfigError):
            records(self.config, "line-a")

    def test_all_four_p13_record_kinds_are_indexed_with_source_versions(self):
        _, _, rows, diagnostics = records(self.config, "line-a")
        self.assertEqual(
            {row["kind"] for row in rows},
            {"voice_profile", "utterance", "sound_event", "edit_link"}
        )
        self.assertEqual(len(rows), 4)
        self.assertEqual(diagnostics, [])
        for row in rows:
            self.assertEqual(row["scope"], {
                "project": "synthetic-sound-project", "workline": "line-a"
            })
            self.assertEqual(row["source_locator"]["artifact_id"], "p13-sound-source-profiles" if row["kind"]=="voice_profile" else "p13-sound-source")
            self.assertEqual(row["version"]["revision"], "p13-r1")
            self.assertEqual(len(row["version"]["sha256"]), 64)

    def test_each_p13_kind_is_queryable_by_kind_and_id(self):
        for row in self.records:
            with self.subTest(kind=row["kind"]):
                result = query(self.config, "line-a", row["kind"], row["id"])
                self.assertEqual(len(result["records"]), 1)
                self.assertEqual(result["records"][0]["id"], row["id"])
                self.assertEqual(result["coverage"]["matched"], 1)

    def test_p13_records_do_not_leak_across_worklines(self):
        result = query(self.config, "line-a", "voice_profile")
        self.assertEqual([row["id"] for row in result["records"]], ["VOICE-001"])
        self.assertNotIn("VOICE-OTHER", {row["id"] for row in result["records"]})

    def test_unknown_p13_record_kind_is_rejected(self):
        bad = dict(self.records[0])
        bad["kind"] = "unregistered_sound_object"
        self.write_records([bad])
        with self.assertRaises(ConfigError) as caught:
            records(self.config, "line-a")
        self.assertEqual(caught.exception.code, "INVALID_RECORD")

    def test_p13_records_require_minimum_kind_specific_fields(self):
        invalid = sound_record("VOICE-BAD", "voice_profile")
        invalid.pop("character_ref")
        self.write_records([invalid])
        with self.assertRaises(ConfigError) as caught:
            records(self.config, "line-a")
        self.assertEqual(caught.exception.code, "INVALID_RECORD_STRUCTURE")

    def test_p13_required_string_fields_must_have_basic_types(self):
        invalid = sound_record("UTTERANCE-BAD", "utterance")
        invalid["speaker_ref"] = []
        self.write_records([invalid])
        with self.assertRaises(ConfigError) as caught:
            records(self.config, "line-a")
        self.assertEqual(caught.exception.code, "INVALID_RECORD_STRUCTURE")

    def test_duplicate_record_id_in_one_workline_is_rejected(self):
        duplicate = sound_record("VOICE-001", "utterance")
        self.write_records([self.records[0], duplicate])
        with self.assertRaises(ConfigError) as caught:
            records(self.config, "line-a")
        self.assertIn(caught.exception.code, ("INVALID_RECORD","DUPLICATE_RECORD"))

    def test_unindexed_p13_source_is_reported_not_treated_as_covered(self):
        self.write_records([])
        with self.assertRaises(ConfigError) as caught:
            query(self.config, "line-a", "sound_event")
        self.assertEqual(caught.exception.code,"EMPTY_RECORDS")

    def test_project_query_cli_returns_p13_sound_record(self):
        completed = subprocess.run(
            [
                sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts" / "production.py"),
                "project", "query",
                "--config", str(self.config),
                "--workline", "line-a",
                "--kind", "sound_event",
                "--id", "SOUND-001",
            ],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["status"], "OK")
        self.assertEqual(payload["result"]["records"][0]["id"], "SOUND-001")
        self.assertEqual(payload["result"]["records"][0]["source_locator"]["artifact_id"],
                         "p13-sound-source")


if __name__ == "__main__":
    unittest.main()
