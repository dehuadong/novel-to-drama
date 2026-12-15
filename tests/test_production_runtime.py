import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProductionRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / "production"
        shutil.copytree(ROOT / ".agents/skills/storyboard-director", self.skill)
        self.cli = self.skill / "scripts/production_state.py"
        self.project = self.root / "project"
        self.config = self.project / "production-project.json"
        self.state = self.project / "production-state.json"
        self.input = self.root / "input.json"
        self.script = self.root / "script.txt"
        self.script.write_text("Script", encoding="utf-8")
        self.data = {"schema_version": 1, "production_project_id": "demo", "title": "Demo",
                     "production_root": ".", "scope": {"enabled_phases": ["P10", "P14"]},
                     "script_input": {"path": str(self.script), "revision": "v1", "scope": "all",
                                      "external_read_only": True,
                                      "sha256": hashlib.sha256(self.script.read_bytes()).hexdigest()},
                     "production_spec": {}, "output_paths": {"P10": "assets"},
                     "state_file": "production-state.json"}
        self.input.write_text(json.dumps(self.data))

    def run_cli(self, action, *args, success=True):
        result = subprocess.run([sys.executable, str(self.cli), action, "--config",
                                 str(self.config), *args], cwd=self.root,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_independent_init_and_external_readonly_script(self):
        self.run_cli("init", "--input", str(self.input))
        self.assertFalse(self.project.exists())
        self.run_cli("init", "--input", str(self.input), "--apply")
        state = self.run_cli("state")["result"]
        self.assertEqual([x["phase"] for x in state["phases"]], ["P10", "P14"])
        self.assertTrue(state["script_input"]["read_only"])
        self.assertEqual(self.script.read_text(), "Script")
        self.assertEqual(self.run_cli("recover")["result"]["configuration"], self.data)
        self.assertEqual(self.run_cli("init", "--input", str(self.input), "--apply",
                                      success=False)["code"], "TARGET_EXISTS")

    def test_reject_unauthorized_script_and_cross_scope(self):
        self.data["script_input"]["external_read_only"] = False
        self.input.write_text(json.dumps(self.data))
        self.assertEqual(self.run_cli("init", "--input", str(self.input),
                                      success=False)["code"], "EXTERNAL_INPUT_NOT_AUTHORIZED")
        self.data["script_input"]["external_read_only"] = True
        self.data["scope"]["enabled_phases"] = ["P9"]
        self.input.write_text(json.dumps(self.data))
        self.run_cli("init", "--input", str(self.input), success=False)
        self.assertFalse(self.project.exists())

    def test_reject_changed_script(self):
        self.script.write_text("changed")
        self.assertEqual(self.run_cli("init", "--input", str(self.input),
                                      success=False)["code"], "SCRIPT_CHANGED")

    def test_update_state(self):
        self.run_cli("init", "--input", str(self.input), "--apply")
        state = json.loads(self.state.read_text())
        state["phases"][0]["lifecycle"] = "in_progress"
        self.input.write_text(json.dumps(state))
        self.run_cli("update-state", "--input", str(self.input))
        self.assertEqual(json.loads(self.state.read_text())["phases"][0]["lifecycle"], "pending")
        self.run_cli("update-state", "--input", str(self.input), "--apply")
        self.assertEqual(json.loads(self.state.read_text()), state)

    def test_independent_state_registration_and_recovery_contract(self):
        self.data["scope"]["workline"] = "line-a"
        self.input.write_text(json.dumps(self.data))
        self.run_cli("init", "--input", str(self.input), "--apply")
        state = json.loads(self.state.read_text())
        self.assertEqual(state["current_phase"], "P10")
        self.assertEqual(state["range"], "all")
        self.assertEqual(state["workline"], "line-a")
        self.assertEqual(state["artifacts"], [])
        self.assertEqual(state["open_questions"], [])
        state.update(current_task="N2D-P10-T03", status="in_progress",
                     open_questions=["source review"],
                     artifacts=[{"artifact_id": "assets", "workline": "line-a",
                                 "path": "assets.md", "revision": "r1", "version": "v1",
                                 "kind": "asset_inventory", "phase_anchor": "N2D-P10",
                                 "shared_with": ["line-b"], "depends_on": ["source",
                                     {"artifact_id": "source", "version": "v1"}]}])
        self.input.write_text(json.dumps(state))
        self.run_cli("update-state", "--input", str(self.input), "--apply")
        self.assertEqual(self.run_cli("recover")["result"]["state"], state)
        for change in ({"current_phase": "P9"}, {"current_task": "N2D-P11-T03"},
                       {"screenplay_project_id": "other"}, {"workline": "line-b"},
                       {"range": "another"}, {"artifacts": [{"artifact_id": "broken"}]},
                       {"open_questions": [{}]},
                       {"artifacts": [dict(state["artifacts"][0], path="../outside.md")]},
                       {"artifacts": [dict(state["artifacts"][0], path="production-state.json")]}):
            self.input.write_text(json.dumps(dict(state, **change)))
            self.run_cli("update-state", "--input", str(self.input), "--apply", success=False)
            self.assertEqual(json.loads(self.state.read_text()), state)

    def test_registry_uses_production_only(self):
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production_state.py"
        for task, code in (("N2D-P0B-T05", 0), ("N2D-P0-T05", 1), ("N2D-P6-T01", 1)):
            result = subprocess.run([sys.executable, str(cli), "task", task], cwd=self.root,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            if code == 0:
                self.assertEqual(payload["result"]["id"], task)
                self.assertNotIn("ancient-text-to-drama", result.stdout)
            else:
                self.assertEqual(payload["code"], "TASK_NOT_FOUND")

    def test_full_production_entry_without_a_or_legacy(self):
        repo = self.root / "isolated"
        original = ROOT / ".agents/skills"
        skills = repo / ".agents/skills"
        skills.mkdir(parents=True)
        (repo / ".git").mkdir()
        for name in ("storyboard-director", "visual-asset-prompt-design", "storyboard-development",
                     "shot-prompt-design", "audio-editing-design", "ai-production-prompt-development",
                     "acting-performance-design", "cinematography-design", "scene-blocking-design",
                     "editing-and-transition-design", "realistic-combat-design",
                     "martial-combat-design", "fantasy-combat-design"):
            shutil.copytree(original / name, skills / name)
        cli = skills / "storyboard-director/scripts/production.py"
        def invoke(*args, code=0):
            result = subprocess.run([sys.executable, str(cli), *map(str,args)], cwd=self.root,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            return json.loads(result.stdout)
        invoke("init", "--config", self.config, "--input", self.input, "--apply")
        self.assertEqual(invoke("project", "context", "--config", self.config, "--workline", "line-a", code=2)
                         ["result"]["script"]["content"], "Script")
        self.assertEqual(invoke("template", "PROP-1")["status"], "OK")
        invoke("task", "N2D-P0B-T05")
        p10_context = self.root / "p10-context.json"
        p10_context.write_text(json.dumps({"continuity_review": False}), encoding="utf-8")
        p10 = invoke("task", "N2D-P10-T01", "--context", p10_context)
        self.assertEqual(p10["result"]["id"], "N2D-P10-T01")
        self.assertFalse((repo / "project" / "screenplay-project.json").exists())
        self.assertFalse((repo / "project" / "screenplay-state.json").exists())
        invoke("task", "N2D-P6-T01", code=1)
        self.assertFalse((skills / "drama-director").exists())
        self.assertFalse((skills / "ancient-text-to-drama").exists())
        self.assertFalse((repo / "scripts").exists())

    def test_concurrent_initialization(self):
        command = [sys.executable, str(self.cli), "init", "--config", str(self.config),
                   "--input", str(self.input), "--apply"]
        first = subprocess.Popen(command, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        second = subprocess.Popen(command, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        first.communicate()
        second.communicate()
        self.assertEqual(sorted([first.returncode, second.returncode]), [0, 1])
        self.assertTrue(self.config.is_file())
        self.assertTrue(self.state.is_file())

    def test_symlink_escape(self):
        self.project.mkdir()
        outside = self.root / "outside.json"
        outside.write_text("unchanged")
        self.state.symlink_to(outside)
        self.run_cli("init", "--input", str(self.input), "--apply", success=False)
        self.assertEqual(outside.read_text(), "unchanged")
        self.assertFalse(self.config.exists())

    def test_failed_configuration_write_rolls_back(self):
        import importlib.util
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location("production_runtime_case", self.cli)
        runtime = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runtime)
        original = runtime.atomic
        def fail_config(path, data, **kwargs):
            if path == self.config:
                raise OSError("injected failure")
            return original(path, data, **kwargs)
        with patch.object(runtime, "atomic", side_effect=fail_config):
            with self.assertRaises(OSError):
                runtime.initialize(self.config, self.data, apply=True)
        self.assertFalse(self.project.exists())
        self.assertFalse(self.state.exists())
        self.assertFalse(self.config.exists())
