import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    def invoke(self, *args, code=0):
        run = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), *map(str, args)],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        self.assertEqual(run.stderr, "")
        return json.loads(run.stdout)

    def test_production_lifecycle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "自定义.json"
            source = root / "input.json"
            (root / "script.txt").write_text("script", encoding="utf-8")
            source.write_text(json.dumps({"schema_version": 1, "project_id": "x", "title": "x", "root": ".",
                "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.txt", "revision": "1"}, "scope": "all",
                           "production_requirements": {"format": "short"}, "authorization": True}}), encoding="utf-8")
            args = ("init", "--config", config, "--root", root, "--input", source)
            self.assertFalse(self.invoke(*args)["result"]["applied"])
            self.assertFalse(config.exists())
            self.assertTrue(self.invoke(*args, "--apply")["result"]["applied"])
            self.assertEqual(self.invoke(*args, "--apply", code=1)["diagnostics"][0]["code"], "CONFIG_EXISTS")
            check = ("check", "--config", config, "--part", "production", "--phase")
            self.assertEqual(self.invoke(*check, "P10")["status"], "OK")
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
        self.assertEqual(self.invoke("task", "N2D-P0-T03")["status"], "OK")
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
            self.assertEqual(result["diagnostics"][0]["code"], "INVALID_ARGUMENTS")
            self.assertEqual(result["status"], "ERROR")

    def test_resource_metadata(self):
        result = self.invoke("task", "N2D-P0-T03")
        self.assertEqual(result["scope"]["phase"], "P0")
        self.assertEqual(result["input_versions"]["task"], "2")
        self.assertEqual([item["id"] for item in result["result"]["resources"]],
                         ["n2d-p0-t03", "workflow-anchors"])
        self.assertEqual(result["coverage"]["resources"], 2)
        self.assertEqual(result["coverage"]["task_dependencies"], 2)
        self.assertEqual(result["result"]["dependency_order"],
                         ["N2D-P0-T01", "N2D-P0-T02"])
        result = self.invoke("resource", "p0-entry")
        self.assertIn("p0-entry", result["input_versions"]["resources"])
