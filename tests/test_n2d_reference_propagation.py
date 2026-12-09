import json
import tempfile
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from n2d_project import affected_worklines, affected
from n2d_workflow import register_artifact
import hashlib


class ReferencePropagationTests(unittest.TestCase):
    def test_shared_asset_only_propagates_through_explicit_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = root / "config.json"
            (root / "script.md").write_text("scene", encoding="utf-8")
            config.write_text(json.dumps({
                "schema_version": 1, "project_id": "demo", "title": "demo", "root": ".",
                "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.md", "revision": "r1"}}
            }), encoding="utf-8")
            artifacts = []
            def add(aid, phase, task, kind, line, row, shared=()):
                path = root / (aid + ".md")
                path.write_text("<!-- N2D-RECORD: " + row["id"] + " -->\n\n```json\n"
                                + json.dumps(row) + "\n```\n", encoding="utf-8")
                artifacts.append({"artifact_id": aid, "owner_phase": phase, "owner_task": task,
                                  "kind": kind, "workline": line, "range": "all",
                                  "revision": "r2", "path": path.name, "shared_with": list(shared)})
            def ref(aid, rid, line):
                return {"scope": {"project": "demo", "workline": line},
                        "artifact_id": aid, "record_id": rid, "revision": "r1"}
            add("A-P10-ASSET", "P10", "N2D-P10-T03", "asset_inventory", "a",
                {"id": "ASSET", "kind": "asset"}, ["b", "c"])
            add("A-P11-BOARD", "P11", "N2D-P11-T04", "storyboard", "b",
                {"id": "BOARD", "kind": "storyboard", "uses": [ref("A-P10-ASSET", "ASSET", "a")]}, ["d"])
            add("A-P12-SEG", "P12", "N2D-P12-T03", "generation_segments", "b",
                {"id": "SEG", "kind": "generation_segment",
                 "entry_state_ref": ref("A-P11-BOARD", "BOARD", "b")})
            add("A-P12-OTHER", "P12", "N2D-P12-T03", "generation_segments", "c",
                {"id": "OTHER", "kind": "generation_segment"})
            add("A-P13-AUDIO", "P13", "N2D-P13-T03", "audio_editing_plan", "b",
                {"id": "SOUND", "kind": "sound_event", "source_ref": "SEG",
                 "interval": {"domain": "segment", "start_ms": 0, "end_ms": 1000},
                 "relations": [{"role": "build_dependency", "to": ref("A-P12-SEG", "SEG", "b")}]})
            add("A-P13-OTHER", "P13", "N2D-P13-T03", "audio_editing_plan", "b",
                {"id": "OTHER-SOUND", "kind": "sound_event", "source_ref": "SEG",
                 "interval": {"domain": "segment", "start_ms": 0, "end_ms": 1000},
                 "relations": [{"role": "fact_reference", "to": ref("A-P12-SEG", "SEG", "b")}]})
            add("A-P12-INDIRECT", "P12", "N2D-P12-T03", "generation_segments", "d",
                {"id": "INDIRECT", "kind": "generation_segment",
                 "entry_state_ref": ref("A-P11-BOARD", "BOARD", "b")})
            state = root / "state.json"
            state.write_text(json.dumps({"project_id": "demo", "part": "production",
                                         "artifacts": artifacts}), encoding="utf-8")
            before = state.read_bytes()
            result = affected_worklines(config, "A-P10-ASSET", "r1", "0" * 64)
            scopes = {s["scope"]["workline"]: s for s in result["scopes"]}
            self.assertEqual({r["id"] for r in scopes["b"]["records"]}, {"ASSET", "BOARD", "SEG", "SOUND"})
            self.assertEqual({r["id"] for r in scopes["c"]["records"]}, {"ASSET"})
            self.assertTrue(any(d["code"] == "STALE_REFERENCE" and d.get("id") == "SEG"
                                for d in scopes["b"]["diagnostics"]))
            package = {"scope": {"project": "demo", "workline": "b", "range": "all"},
                       "ordered_batches": [{"id": "delivery", "artifact_refs": [
                           {"ref": ref("A-P12-SEG", "SEG", "b"), "covers_target_ids": ["video"]},
                           {"ref": ref("A-P13-AUDIO", "SOUND", "b"), "covers_target_ids": ["audio"]}]}]}
            impact = affected(config, "b", "A-P10-ASSET", "r1", "0" * 64,
                              package=package, range_id="all")
            self.assertEqual(impact["affected_batches"], [{"id": "delivery", "target_ids": ["audio", "video"]}])
            self.assertEqual({r["record_id"] for r in impact["review_candidates"]}, {"BOARD", "SEG", "SOUND"})
            self.assertTrue(all(r["status"] == "needs_revalidation" for r in impact["review_candidates"]))
            self.assertEqual(scopes["c"]["review_candidates"], [])
            self.assertEqual({r["record_id"] for r in scopes["d"]["review_candidates"]}, {"INDIRECT"})
            self.assertEqual(state.read_bytes(), before)
            for item in artifacts:
                item["status"] = "accepted"
                item["sha256"] = hashlib.sha256((root / item["path"]).read_bytes()).hexdigest()
            state.write_text(json.dumps({"project_id": "demo", "part": "production",
                                         "artifacts": artifacts}), encoding="utf-8")
            register_artifact(config, "A-P12-SEG", "P12", "A-P12-SEG.md", "r3",
                              "generation_segments", "b", owner_task="N2D-P12-T03", range_id="all")
            statuses = {a["artifact_id"]: a["status"] for a in json.loads(state.read_text())["artifacts"]}
            self.assertEqual(statuses["A-P12-SEG"], "draft")
            self.assertEqual(statuses["A-P13-AUDIO"], "needs_revalidation")
            self.assertEqual(statuses["A-P13-OTHER"], "accepted")
            self.assertEqual(statuses["A-P12-OTHER"], "accepted")
            current = json.loads(state.read_text())
            for item in current["artifacts"]:
                if item["artifact_id"] == "A-P13-AUDIO":
                    item["status"] = "accepted"
            state.write_text(json.dumps(current), encoding="utf-8")
            (root / "A-P12-SEG.md").write_text("<!-- N2D-RECORD: NEW-SEG -->\n\n```json\n" + json.dumps({"id": "NEW-SEG", "kind": "generation_segment"}) + "\n```\n", encoding="utf-8")
            register_artifact(config, "A-P12-SEG", "P12", "A-P12-SEG.md", "r4",
                              "generation_segments", "b", owner_task="N2D-P12-T03", range_id="all")
            statuses = {a["artifact_id"]: a["status"] for a in json.loads(state.read_text())["artifacts"]}
            self.assertEqual(statuses["A-P13-AUDIO"], "needs_revalidation")
            self.assertEqual(statuses["A-P13-OTHER"], "accepted")


if __name__ == "__main__":
    unittest.main()
