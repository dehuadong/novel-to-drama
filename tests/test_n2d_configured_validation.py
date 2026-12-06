import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from n2d_core import initialize
from n2d_validation import validate_configured, legacy_view


class ConfiguredValidationTests(unittest.TestCase):
    def test_production_without_frontend(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / "script.txt"
            script.write_text("script")
            config = root / "custom.json"
            data = {"schema_version": 1, "project_id": "x", "title": "x", "root": ".",
                    "parts": {"production": {"state_path": "production.json"}},
                    "inputs": {"script_ref": {"path": "script.txt", "revision": "1"},
                               "scope": "all", "production_requirements": {"format": "short"},
                               "authorization": True}}
            initialize(config, data, apply=True)
            result = validate_configured(config, "production", "P10")
            self.assertTrue(all(c["status"] == "PASS" for c in result["checks"]))
            self.assertFalse((root / "00-project").exists())
            result = validate_configured(config, "production", "P11", "one")
            self.assertIn("FAIL", [c["status"] for c in result["checks"]])

    def test_legacy_actual_records(self):
        root = Path(__file__).resolve().parents[1] / "projects/san-sui-ping-yao"
        path = root / "00-project/artifact-manifest.json"
        before = path.read_bytes()
        expected = [a for a in json.loads(before)["artifacts"]
                    if a["phase_anchor"] in {f"N2D-P{i}" for i in range(10, 15)}]
        view = legacy_view(root, "production")
        self.assertEqual(view["artifacts"], expected)
        self.assertEqual(path.read_bytes(), before)

    def test_complete_production_upstream_without_p9(self):
        from n2d_validation import PROMPT_OUTPUTS
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "script.txt").write_text("script")
            config = root / "custom.json"
            data = {"schema_version": 1, "project_id": "x", "title": "x", "root": ".",
                    "parts": {"production": {"state_path": "production.json"}},
                    "inputs": {"script_ref": {"path": "script.txt", "revision": "1"},
                               "scope": "all", "production_requirements": {"format": "short"},
                               "authorization": True}}
            initialize(config, data, apply=True)
            state_path = root / "production.json"
            state = json.loads(state_path.read_text())
            for number in range(10, 14):
                phase = f"P{number}"
                (root / (phase + ".md")).write_text("prompt")
                state["artifacts"].append({"artifact_id": phase, "phase_anchor": "N2D-" + phase,
                    "artifact_type": PROMPT_OUTPUTS[phase], "status": "accepted",
                    "version": "1", "workline": "one", "path": phase + ".md",
                    "depends_on": [] if number == 10 else [{"artifact_id": f"P{number-1}", "version": "1"}]})
            state_path.write_text(json.dumps(state))
            result = validate_configured(config, "production", "P14", "one")
            self.assertTrue(all(c["status"] == "PASS" for c in result["checks"]))
            self.assertFalse((root / "00-project").exists())
            state["artifacts"][1]["depends_on"] = ["P10"]
            state_path.write_text(json.dumps(state))
            result = validate_configured(config, "production", "P14", "one")
            self.assertIn("UNVERIFIED", [c["status"] for c in result["checks"]])
            state["artifacts"][1]["depends_on"] = [{"artifact_id": "P10", "version": "wrong"}]
            state_path.write_text(json.dumps(state))
            result = validate_configured(config, "production", "P14", "one")
            self.assertIn("FAIL", [c["status"] for c in result["checks"]])
