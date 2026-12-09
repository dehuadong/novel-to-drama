import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from n2d_project import audit_artifacts


def write_record(root, relative, rows):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    blocks = []
    for row in rows:
        blocks.extend([f"<!-- N2D-RECORD: {row['id']} -->", "", "```json",
                       json.dumps(row, ensure_ascii=False), "```", ""])
    path.write_text("\n".join(blocks), encoding="utf-8")
    return path


def storyboard_record():
    return {
        "id": "BOARD-01", "kind": "storyboard", "schema_version": 1,
        "scope": {"project": "audit-demo", "workline": "line-a"}, "uses": [],
        "scenes": [{"id": "SC-01"}],
        "beats": [{"id": "BEAT-01", "scene_ref": "SC-01", "script_refs": ["script:scene:1"],
                   "narrative_function": "建立场景", "decision": "hold", "action_refs": ["ACT-01"]}],
        "actions": [{"id": "ACT-01"}],
        "shots": [{"id": "SHOT-01", "scene_ref": "SC-01", "beat_refs": ["BEAT-01"],
                   "edit_order": 1, "planned_duration": 2.0,
                   "camera": {"world_direction": "toward-door",
                              "screen_left_right": "subject-on-screen-left", "distance": None},
                   "state_event_refs": []}],
        "phases": [{"id": "PH-01", "action_ref": "ACT-01", "shot_refs": ["SHOT-01"],
                    "interval": {"start_ms": 0, "end_ms": 1200}}],
        "instances": [], "state_events": [],
        "panels": [{"id": "PANEL-01", "source_refs": [{"kind": "shot", "id": "SHOT-01"}],
                    "selection_kind": "production", "instant_or_phase": "PH-01",
                    "projection_ref": {"kind": "shot", "id": "SHOT-01"}, "creates_cut": False}]
    }


class ArtifactAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "script.md").write_text("第一场。", encoding="utf-8")
        self.config = self.root / "project-config.json"
        self.config.write_text(json.dumps({
            "schema_version": 1, "project_id": "audit-demo", "title": "Audit Demo", "root": ".",
            "parts": {"production": {"state_path": "runtime/workflow-state.json"}},
            "inputs": {"script_ref": {"path": "script.md", "revision": "script-r1"}}
        }, ensure_ascii=False), encoding="utf-8")
        self.artifacts = []
        self.add_artifact("A-P10-ASSETS", "P10", "N2D-P10-T03", "asset_inventory",
                          "visual/custom/assets.md", [{"id": "ASSET-01", "kind": "asset", "aliases": ["玉佩"]}])
        self.add_artifact("A-P11-BOARD", "P11", "N2D-P11-T04", "storyboard",
                          "director/reel/board.md", [storyboard_record()])
        self.add_artifact("A-P12-REFS", "P12", "N2D-P12-T02", "reference_plan",
                          "video/links/reference-plan.md", [{"id": "REF-01", "kind": "reference_plan", "uses": []}])
        self.add_artifact("A-P12-SEGMENTS", "P12", "N2D-P12-T03", "generation_segments",
                          "video/cut/segments.md", [{"id": "SEG-01", "kind": "generation_segment"}])
        self.add_artifact("A-P13-AUDIO", "P13", "N2D-P13-T01", "audio_editing_plan",
                          "sound/post/voice.md", [{"id": "VOICE-01", "kind": "voice_profile",
                                                   "character_ref": "CHAR-01"}])
        self.add_artifact("A-P14-PACKAGE", "P14", "N2D-P14-T05", "production_prompt_package",
                          "delivery/final/execution.md", "# Final execution package\n")
        state = self.root / "runtime/workflow-state.json"
        state.parent.mkdir(parents=True)
        state.write_text(json.dumps({"schema_version": 1, "project_id": "audit-demo",
                                     "part": "production", "artifacts": self.artifacts},
                                    ensure_ascii=False), encoding="utf-8")

    def add_artifact(self, artifact_id, phase, task, kind, relative, rows_or_text):
        if isinstance(rows_or_text, list):
            path = write_record(self.root, relative, rows_or_text)
        else:
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rows_or_text, encoding="utf-8")
        self.artifacts.append({
            "artifact_id": artifact_id, "owner_phase": phase, "owner_task": task,
            "path": relative, "revision": "r1", "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "kind": kind, "workline": "line-a", "range": "range-01",
            "shared_with": [], "shared_with_ranges": [], "status": "draft"
        })

    def save_state(self):
        state = self.root / "runtime/workflow-state.json"
        state.write_text(json.dumps({"schema_version": 1, "project_id": "audit-demo",
                                     "part": "production", "artifacts": self.artifacts},
                                    ensure_ascii=False), encoding="utf-8")

    def test_empty_scope_is_unverified_not_a_pass(self):
        self.artifacts.clear()
        self.save_state()
        result = audit_artifacts(self.config, "line-a", "range-01")
        self.assertEqual(result["coverage"]["registered_artifacts"], 0)
        self.assertIn("NO_REGISTERED_ARTIFACTS_IN_SCOPE",
                      {item["code"] for item in result["diagnostics"]})

    def test_audit_recognizes_custom_paths_and_all_five_phase_owners(self):
        result = audit_artifacts(self.config, "line-a", "range-01")
        self.assertEqual(result["coverage"]["registered_artifacts"], 6)
        self.assertEqual(result["coverage"]["phases"], ["P10", "P11", "P12", "P13", "P14"])
        self.assertEqual(result["diagnostics"], [])

    def test_audit_detects_owner_task_mismatch_digest_drift_and_missing_source(self):
        self.artifacts[0]["owner_task"] = "N2D-P10-T02"
        self.artifacts[1]["sha256"] = "0" * 64
        self.artifacts[2]["path"] = "missing/reference-plan.md"
        self.save_state()
        result = audit_artifacts(self.config, "line-a", "range-01")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertIn("ARTIFACT_TASK_OWNER_MISMATCH", codes)
        self.assertIn("ARTIFACT_DIGEST_MISMATCH", codes)
        self.assertIn("ARTIFACT_SOURCE_MISSING", codes)

    def test_scoped_audit_reports_missing_workline_and_range_instead_of_hiding_entry(self):
        self.artifacts[0].pop("workline")
        self.artifacts[0].pop("range")
        self.save_state()
        result = audit_artifacts(self.config, "line-a", "range-01")
        missing = {(item.get("artifact_id"), item.get("field"))
                   for item in result["diagnostics"] if item["code"] == "ARTIFACT_METADATA_MISSING"}
        self.assertIn(("A-P10-ASSETS", "workline"), missing)
        self.assertIn("ARTIFACT_RANGE_UNVERIFIED",
                      {item["code"] for item in result["diagnostics"]})

    def test_audit_reports_malformed_sharing_metadata_without_crashing(self):
        self.artifacts[0]["shared_with"] = None
        self.artifacts[0]["shared_with_ranges"] = ["", 12]
        self.save_state()
        result = audit_artifacts(self.config, "line-a", "range-01")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertIn("INVALID_SHARED_SCOPE", codes)
        self.assertIn("INVALID_SHARED_RANGE_SCOPE", codes)

    def test_audit_detects_duplicate_ids_and_phase_kind_mismatch(self):
        self.artifacts[1]["artifact_id"] = self.artifacts[0]["artifact_id"]
        self.artifacts[2]["owner_phase"] = "P13"
        self.save_state()
        result = audit_artifacts(self.config, "line-a", "range-01")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertIn("DUPLICATE_ARTIFACT_ID", codes)
        self.assertIn("ARTIFACT_OWNER_ID_MISMATCH", codes)
        self.assertIn("ARTIFACT_KIND_OWNER_MISMATCH", codes)

    def test_audit_marks_unindexed_phase_sources(self):
        segment_path = self.root / "video/cut/segments.md"
        write_record(self.root, "video/cut/segments.md",
                     [{"id": "SEG-01", "kind": "reference_plan", "uses": []}])
        # Keep the original registration digest to verify that both the content
        # digest and the declared record kind are independently checked.
        self.save_state()
        result = audit_artifacts(self.config, "line-a", "range-01")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertIn("ARTIFACT_DIGEST_MISMATCH", codes)
        self.assertIn("ARTIFACT_INDEX_DIAGNOSTIC", codes)

    def test_audit_is_read_only_and_exposed_by_project_cli(self):
        state = self.root / "runtime/workflow-state.json"
        before = state.read_bytes()
        run = subprocess.run([
            sys.executable, str(ROOT / "scripts/n2d.py"), "project", "audit",
            "--config", str(self.config), "--workline", "line-a", "--range", "range-01"
        ], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        envelope = json.loads(run.stdout)
        self.assertEqual(envelope["status"], "OK")
        self.assertEqual(envelope["coverage"]["registered_artifacts"], 6)
        self.assertEqual(state.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
