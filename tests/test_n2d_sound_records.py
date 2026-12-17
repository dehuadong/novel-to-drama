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


def sound_record(record_id, kind):
    rows = {
        "voice_profile": {
            "id": record_id, "kind": kind, "character_ref": "CHAR-A",
            "timbre": "warm", "pace": "measured"
        },
        "utterance": {
            "id": record_id, "kind": kind, "script_locator": {
                "artifact_id": "script-main", "revision": "script-r1",
                "selector": "scene-01/line-02"
            }, "speaker_ref": "CHAR-A", "original_text": "请坐。",
            "source_spans": [{"start": 12, "end": 15}]
        },
        "sound_event": {
            "id": record_id, "kind": kind, "source_ref": "SHOT-01",
            "space": "on-screen", "interval": {
                "domain": "segment", "start_ms": 0, "end_ms": 6000,
                "status": "planned"
            }, "material_or_timbre": "porcelain cup"
        },
        "edit_link": {
            "id": record_id, "kind": kind, "from_span": "SHOT-01",
            "to_span": "SHOT-02", "cut_kind": "visual-cut",
            "sound_bridge": "room-tone-01"
        }
    }
    return rows[kind]


def write_records(path, rows):
    blocks = []
    for row in rows:
        blocks.append(
            "<!-- N2D-RECORD: " + row["id"] + " -->\n\n"
            + "```json\n" + json.dumps(row, ensure_ascii=False) + "\n```\n"
        )
    path.write_text("\n".join(blocks), encoding="utf-8")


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
        write_records(self.root / "p13-sound.md", self.records)
        write_records(self.root / "other-line.md", [
            sound_record("VOICE-OTHER", "voice_profile")
        ])
        state = {'artifacts': [{'artifact_id': 'p13-sound-source', 'path': 'p13-sound.md', 'revision': 'p13-r1', 'kind': 'audio_editing_plan', 'workline': 'line-a'}, {'artifact_id': 'p13-other-line', 'path': 'other-line.md', 'revision': 'other-r1', 'kind': 'audio_editing_plan', 'workline': 'line-b'}], 'schema_version': 2, 'production_project_id': 'synthetic-sound-project', 'script_input': {'path':'script.md','revision':'script-r1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}
        (self.root / "production-state.json").write_text(
            json.dumps(state, ensure_ascii=False), encoding="utf-8"
        )
        config = {'schema_version': 2, 'production_project_id': 'synthetic-sound-project', 'title': 'Synthetic P13 sound records', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'script-r1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}
        self.config = self.root / "production-project.json"
        self.config.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")

    def test_optional_cue_index_query_and_version(self):
        cue = {"id": "CUE-1", "kind": "bgm_cue", "cue_id": "CUE-1",
               "cue_version": "1", "scope_ref": {"scene": "S1"},
               "narrative_function": "收束悬念", "music_state": "exit",
               "source_layer": "P13", "relation_to_p12": "none", "time_basis": "unset",
               "cue_design_status": "planned", "audio_asset_status": "not_created",
               "review_status": "not_reviewed", "rights_status": "unknown"}
        write_records(self.root / "p13-sound.md", self.records + [cue])
        result = query(self.config, "line-a", "bgm_cue", "CUE-1")
        row, = result["records"]
        self.assertEqual(row["payload"], cue)
        self.assertEqual(row["version"]["revision"], "p13-r1")
        self.assertEqual(len(row["version"]["sha256"]), 64)
        self.assertEqual(query(self.config, "line-b", "bgm_cue")["records"], [])
        cue["rights_status"] = "verified"
        write_records(self.root / "p13-sound.md", [cue])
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
            self.assertEqual(row["source_locator"]["artifact_id"], "p13-sound-source")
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
        write_records(self.root / "p13-sound.md", [bad])
        with self.assertRaises(ConfigError) as caught:
            records(self.config, "line-a")
        self.assertEqual(caught.exception.code, "INVALID_RECORD")

    def test_p13_records_require_minimum_kind_specific_fields(self):
        invalid = sound_record("VOICE-BAD", "voice_profile")
        invalid.pop("character_ref")
        write_records(self.root / "p13-sound.md", [invalid])
        with self.assertRaises(ConfigError) as caught:
            records(self.config, "line-a")
        self.assertEqual(caught.exception.code, "INVALID_RECORD")

    def test_p13_required_string_fields_must_have_basic_types(self):
        invalid = sound_record("UTTERANCE-BAD", "utterance")
        invalid["speaker_ref"] = []
        write_records(self.root / "p13-sound.md", [invalid])
        with self.assertRaises(ConfigError) as caught:
            records(self.config, "line-a")
        self.assertEqual(caught.exception.code, "INVALID_RECORD")

    def test_duplicate_record_id_in_one_workline_is_rejected(self):
        duplicate = sound_record("VOICE-001", "utterance")
        write_records(self.root / "p13-sound.md", [self.records[0], duplicate])
        with self.assertRaises(ConfigError) as caught:
            records(self.config, "line-a")
        self.assertEqual(caught.exception.code, "DUPLICATE_RECORD")

    def test_unindexed_p13_source_is_reported_not_treated_as_covered(self):
        write_records(self.root / "p13-sound.md", [])
        result = query(self.config, "line-a", "sound_event")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertIn("UNINDEXED_SOURCE", codes)
        self.assertIn("NO_INDEXED_RECORDS", codes)
        self.assertEqual(result["coverage"]["matched"], 0)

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
