import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_state import initialize
from production_validation import validate_configured


class ConfiguredValidationTests(unittest.TestCase):
    def test_production_without_frontend(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / "script.txt"
            script.write_text("script")
            config = root / "production-project.json"
            data = {'schema_version': 2, 'production_project_id': 'x', 'title': 'x', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14'], 'authorization_note':'test authorization'}, 'script_input': {'path':'script.txt','revision':'1','scope':'all','external_read_only':False}, 'production_spec': {'format': 'short'}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}
            initialize(config, data, apply=True)
            result = validate_configured(config, "production", "P10")
            self.assertTrue(all(c["status"] == "PASS" for c in result["checks"]))
            self.assertFalse((root / "00-project").exists())
            result = validate_configured(config, "production", "P11", "one")
            self.assertIn("FAIL", [c["status"] for c in result["checks"]])

    def test_complete_production_upstream_without_p9(self):
        from production_validation import PROMPT_OUTPUTS
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "script.txt").write_text("script")
            config = root / "production-project.json"
            data = {'schema_version': 2, 'production_project_id': 'x', 'title': 'x', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14'], 'authorization_note':'test authorization'}, 'script_input': {'path':'script.txt','revision':'1','scope':'all','external_read_only':False}, 'production_spec': {'format': 'short'}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}
            initialize(config, data, apply=True)
            state_path = root / "production-state.json"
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
