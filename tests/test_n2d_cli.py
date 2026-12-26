import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    def invoke(self, *args, code=0):
        run = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), *map(str, args)],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        self.assertEqual(run.stderr, "")
        return json.loads(run.stdout)

    def test_production_lifecycle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "production-project.json"
            source = root / "input.json"
            (root / "script.txt").write_text("script", encoding="utf-8")
            source.write_text(json.dumps({"schema_version": 2, "production_project_id": "x", "title": "x",
                "production_root": ".", "scope": {"enabled_phases": ["P10","P11"], "authorization_note": "test"},
                "script_input": {"path": "script.txt", "revision": "1", "scope": "all", "external_read_only": False},
                "production_spec": {"format": "short"}, "output_paths": {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", "state_file": "production-state.json"}), encoding="utf-8")
            args = ("init", "--config", config, "--input", source)
            self.assertFalse(self.invoke(*args)["result"]["applied"])
            self.assertFalse(config.exists())
            self.assertTrue(self.invoke(*args, "--apply")["result"]["applied"])
            self.assertEqual(self.invoke(*args, "--apply", code=1)["code"], "TARGET_EXISTS")
            check = ("check", "--config", config, "--phase")
            self.assertEqual(self.invoke(*check, "P10", code=2)["status"], "PARTIAL")
            self.assertEqual(self.invoke(*check, "P11", code=2)["status"], "PARTIAL")
            self.assertEqual(self.invoke(*check, "P11", "--workline", "x", code=1)["status"], "ERROR")
            context = root / "context.json"
            context.write_text(json.dumps({"character_board": "char-8", "group_board": False, "identity_master_state": "planned", "appearance_variant": False}), encoding="utf-8")
            result = self.invoke("task", "N2D-P10-T03", "--context", context)
            self.assertEqual(result["status"], "OK")
            self.assertIn("n2d-p10-tpl-char-8", {r["id"] for r in result["result"]["resources"]})
            self.assertFalse(any("P9" in x for x in result["result"]["dependency_order"]))
            self.assertFalse((root / "00-project").exists())

    def test_task_and_missing_resource(self):
        self.assertEqual(self.invoke("task", "N2D-P0B-T03")["status"], "OK")
        self.assertEqual(self.invoke("resource", "missing", code=1)["diagnostics"][0]["code"], "RESOURCE_NOT_FOUND")

    def test_retired_legacy_layout_entrypoints_are_not_available(self):
        for args in (("legacy", "--help"),):
            result = self.invoke(*args, code=1)
            self.assertEqual(result["status"], "ERROR")
            self.assertEqual(result["diagnostics"][0]["code"], "INVALID_ARGUMENTS")
        for script in ("validate_project.py", "validate_artifacts.py"):
            self.assertFalse((ROOT / "scripts" / script).exists())
        for doc in (ROOT / "AGENTS.md", ROOT / "scripts" / "README.md"):
            text = doc.read_text(encoding="utf-8")
            self.assertNotIn("n2d.py legacy", text)
            self.assertNotIn("validate_project.py", text)
            self.assertNotIn("validate_artifacts.py", text)
        # Skill-package validation remains an active developer tool.
        self.assertTrue((ROOT / "scripts" / "validate_skills.py").is_file())

    def test_retired_project_argument_aliases_are_rejected(self):
        for args in (("project", "query", "--project", "project.json", "--workline", "line"),
                     ("video-check", "--input", "segment.json", "--project", "project.json")):
            result = self.invoke(*args, code=1)
            self.assertEqual(result["status"], "ERROR")
            self.assertEqual(result["diagnostics"][0]["code"], "INVALID_ARGUMENTS")

    def test_json_argument_errors(self):
        for args in ((), ("check",), ("config", "--part", "invalid"), ("unknown",)):
            result = self.invoke(*args, code=1)
            self.assertEqual(result.get("code") or result["diagnostics"][0]["code"], "INVALID_ARGUMENTS")
            self.assertEqual(result["status"], "ERROR")

    def test_resource_metadata(self):
        result = self.invoke("task", "N2D-P0B-T03")
        self.assertEqual(result["scope"]["phase"], "P0-B")
        self.assertEqual(result["input_versions"]["task"], "2")
        self.assertEqual([item["id"] for item in result["result"]["resources"]],
                         ["production-delivery-contract", "opening-replay", "n2d-p0b-t03"])
        self.assertEqual(result["coverage"]["resources"], 3)
        self.assertEqual(result["coverage"]["task_dependencies"], 2)
        self.assertEqual(result["result"]["dependency_order"],
                         ["N2D-P0B-T01", "N2D-P0B-T02"])
        result = self.invoke("resource", "p0b-entry")
        self.assertIn("p0b-entry", result["input_versions"]["resources"])
