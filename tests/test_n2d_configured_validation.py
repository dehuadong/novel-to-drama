import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from n2d_core import initialize
from n2d_validation import validate_configured


class ConfiguredValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "script.txt").write_text("script", encoding="utf-8")
        self.config = self.root / "custom.json"
        data = {"schema_version": 1, "project_id": "x", "title": "x", "root": ".",
                "parts": {"production": {"state_path": "production.json"}},
                "inputs": {"script_ref": {"path": "script.txt", "revision": "1"},
                           "scope": "all", "workline": "one",
                           "production_requirements": {"format": "short"},
                           "authorization": True}}
        initialize(self.config, data, apply=True)
        self.state_path = self.root / "production.json"

    def read_state(self):
        return json.loads(self.state_path.read_text(encoding="utf-8"))

    def write_state(self, state):
        self.state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

    def accept_phase(self, state, phase):
        artifact_id = f"A-{phase}-OUTPUT-001"
        artifact_path = f"{phase}-output.md"
        report_path = f"{phase}-report.md"
        (self.root / artifact_path).write_text(f"{phase} output", encoding="utf-8")
        (self.root / report_path).write_text(f"{phase} report", encoding="utf-8")
        artifact_file = self.root / artifact_path
        report_file = self.root / report_path
        state["artifacts"].append({
            "artifact_id": artifact_id, "owner_phase": phase, "path": artifact_path,
            "revision": "1", "kind": "phase_output", "workline": "one",
            "shared_with": [], "status": "accepted"
        })
        task_refs = []
        task_count = 4 if phase == "P13" else 5
        for number in range(1, task_count + 1):
            task_id = f"N2D-{phase}-T{number:02d}"
            task_refs.append(task_id)
            state["workflow"]["tasks"][f"{task_id}::one::all"] = {
                "task_id": task_id, "workline": "one", "range": "all", "status": "completed"
            }
        state["workflow"]["phase_handoffs"][f"{phase}::one::all"] = {
            "phase": phase, "status": "accepted", "workline": "one", "range": "all",
            "report_path": report_path, "report_sha256": hashlib.sha256(report_file.read_bytes()).hexdigest(),
            "artifact_refs": [artifact_id],
            "artifact_versions": [{"artifact_id": artifact_id, "revision": "1",
                                   "sha256": hashlib.sha256(artifact_file.read_bytes()).hexdigest()}],
            "task_refs": task_refs
        }

    def test_production_without_frontend_and_requires_user_handoff(self):
        result = validate_configured(self.config, "production", "P10")
        self.assertTrue(all(c["status"] == "PASS" for c in result["checks"]))
        result = validate_configured(self.config, "production", "P11", "one")
        self.assertIn("FAIL", [c["status"] for c in result["checks"]])
        self.assertIn("USER_HANDOFF_P10", [c["id"] for c in result["checks"]])
        self.assertFalse((self.root / "00-project").exists())

    def test_complete_production_handoffs_without_p9(self):
        state = self.read_state()
        for phase in ("P10", "P11", "P12", "P13"):
            self.accept_phase(state, phase)
        self.write_state(state)
        result = validate_configured(self.config, "production", "P14", "one")
        self.assertTrue(all(c["status"] == "PASS" for c in result["checks"]), result["checks"])
        self.assertFalse((self.root / "00-project").exists())

    def test_p13_can_be_user_confirmed_not_applicable(self):
        state = self.read_state()
        for phase in ("P10", "P11", "P12"):
            self.accept_phase(state, phase)
        report = self.root / "P13-not-applicable.md"
        report.write_text("本项目不启用独立P13声音剪辑阶段", encoding="utf-8")
        state["workflow"]["phase_handoffs"]["P13::one::all"] = {
            "phase": "P13", "status": "not_applicable", "workline": "one", "range": "all",
            "report_path": "P13-not-applicable.md",
            "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
            "artifact_refs": [], "artifact_versions": [], "task_refs": []
        }
        self.write_state(state)
        result = validate_configured(self.config, "production", "P14", "one")
        self.assertTrue(all(c["status"] == "PASS" for c in result["checks"]), result["checks"])

    def test_handoff_requires_existing_report_and_accepted_artifact_version(self):
        state = self.read_state()
        for phase in ("P10", "P11", "P12", "P13"):
            self.accept_phase(state, phase)
        state["workflow"]["phase_handoffs"]["P11::one::all"]["report_path"] = "missing-report.md"
        self.write_state(state)
        result = validate_configured(self.config, "production", "P14", "one")
        failed = [c for c in result["checks"] if c["id"] == "USER_HANDOFF_P11"]
        self.assertEqual(len(failed), 1)
        self.assertEqual(failed[0]["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
