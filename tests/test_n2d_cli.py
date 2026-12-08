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
            context.write_text(json.dumps({"character_board": "char-8", "group_board": False, "identity_master_state": "planned"}), encoding="utf-8")
            result = self.invoke("task", "N2D-P10-T03", "--context", context)
            self.assertEqual(result["status"], "OK")
            self.assertIn("n2d-p10-tpl-char-8", {r["id"] for r in result["result"]["resources"]})
            self.assertFalse(any("P9" in x for x in result["result"]["dependency_order"]))
            self.assertFalse((root / "00-project").exists())

    def test_task_and_missing_resource(self):
        self.assertEqual(self.invoke("task", "N2D-P0-T03")["status"], "OK")
        self.assertEqual(self.invoke("resource", "missing", code=1)["diagnostics"][0]["code"], "RESOURCE_NOT_FOUND")

    def test_legacy_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "00-project"
            project.mkdir()
            manifest = {
                "project_id": "synthetic-legacy",
                "artifact_manifest": "00-project/artifact-manifest.json",
                "task_log": "00-project/task-log.json",
                "phases": {f"P{i}": {"status": "pending"} for i in range(1, 15)}
            }
            artifacts = [
                {"artifact_id": f"artifact-p{i}", "phase_anchor": f"N2D-P{i}",
                 "version": "v1", "path": f"outputs/p{i}.md"}
                for i in range(9, 15)
            ]
            tasks = [{"task_anchor": f"N2D-P{i}-T01", "status": "pending"}
                     for i in range(9, 15)]
            (project / "project-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            (project / "artifact-manifest.json").write_text(
                json.dumps({"artifacts": artifacts}), encoding="utf-8")
            (project / "task-log.json").write_text(json.dumps({"tasks": tasks}), encoding="utf-8")
            before = {path.name: path.read_bytes() for path in project.iterdir()}
            result = self.invoke("legacy", "--project", root, "--part", "production", code=2)
            self.assertEqual(result["coverage"]["artifacts"], 5)
            self.assertEqual(result["coverage"]["total_artifacts"], 6)
            self.assertEqual(result["coverage"]["tasks"], 5)
            self.assertEqual({a["phase_anchor"] for a in result["result"]["artifacts"]},
                             {f"N2D-P{i}" for i in range(10, 15)})
            self.assertTrue(result["result"]["read_only"])
            self.assertEqual(before, {path.name: path.read_bytes() for path in project.iterdir()})

    def test_legacy_cli_entrypoints_remain_available(self):
        for script in ("validate_project.py", "validate_artifacts.py", "validate_skills.py"):
            with self.subTest(script=script):
                run = subprocess.run([sys.executable, str(ROOT / "scripts" / script), "--help"],
                                     capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertIn("usage:", run.stdout.lower())
        project = subprocess.run([sys.executable, str(ROOT / "scripts/validate_project.py"), "--help"],
                                 capture_output=True, text=True, encoding="utf-8")
        self.assertIn("--project", project.stdout)
        self.assertIn("--phase", project.stdout)

    def test_json_argument_errors(self):
        for args in ((), ("check",), ("config", "--part", "invalid"), ("unknown",)):
            result = self.invoke(*args, code=1)
            self.assertEqual(result["diagnostics"][0]["code"], "INVALID_ARGUMENTS")
            self.assertEqual(result["status"], "ERROR")

    def test_resource_metadata(self):
        result = self.invoke("task", "N2D-P0-T03")
        self.assertEqual(result["scope"]["phase"], "P0")
        self.assertEqual(result["input_versions"]["task"], "2")
        self.assertEqual(result["coverage"]["resources"], len(result["result"]["resources"]))
        self.assertEqual(result["coverage"]["task_dependencies"], 2)
        result = self.invoke("resource", "p0-entry")
        self.assertIn("p0-entry", result["input_versions"]["resources"])
