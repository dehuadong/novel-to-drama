import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DramaRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / "drama"
        shutil.copytree(ROOT / ".agents/skills/drama-director", self.skill)
        self.cli = self.skill / "scripts/drama.py"
        self.project = self.root / "project"
        self.config = self.project / "screenplay-project.json"
        self.state = self.project / "screenplay-state.json"
        self.input = self.root / "input.json"
        self.data = {"schema_version": 1, "screenplay_project_id": "demo", "title": "Demo",
                     "project_root": ".", "scope": {"enabled_phases": ["P1", "P9"]},
                     "inputs": {}, "output_paths": {"P9": "screenplay"},
                     "state_file": "screenplay-state.json"}
        self.input.write_text(json.dumps(self.data))

    def run_cli(self, action, *args, success=True):
        result = subprocess.run([sys.executable, str(self.cli), action, "--config",
                                 str(self.config), *args], cwd=self.root,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_isolated_dry_run_apply_state_recovery(self):
        self.run_cli("init", "--input", str(self.input))
        self.assertFalse(self.project.exists())
        self.run_cli("init", "--input", str(self.input), "--apply")
        initial = self.run_cli("state")["result"]
        self.assertEqual([x["phase"] for x in initial["phases"]], ["P1", "P9"])
        self.assertEqual(self.run_cli("recover")["result"]["configuration"], self.data)
        self.assertEqual(self.run_cli("init", "--input", str(self.input), "--apply",
                                      success=False)["code"], "TARGET_EXISTS")
        self.assertEqual(json.loads(self.state.read_text()), initial)

    def test_reject_cross_scope_and_paths(self):
        for field, value in [("scope", {"enabled_phases": ["P10"]}),
                             ("output_paths", {"P9": "../escape"}),
                             ("parts", {"production": {}})]:
            self.input.write_text(json.dumps({**self.data, field: value}))
            self.run_cli("init", "--input", str(self.input), success=False)
            self.assertFalse(self.project.exists())

    def test_update_state_dry_run_and_apply(self):
        self.run_cli("init", "--input", str(self.input), "--apply")
        state = json.loads(self.state.read_text())
        state["phases"][0]["lifecycle"] = "in_progress"
        self.input.write_text(json.dumps(state))
        self.run_cli("update-state", "--input", str(self.input))
        self.assertEqual(json.loads(self.state.read_text())["phases"][0]["lifecycle"], "pending")
        self.run_cli("update-state", "--input", str(self.input), "--apply")
        self.assertEqual(json.loads(self.state.read_text()), state)

    def test_protect_existing_state(self):
        self.project.mkdir()
        self.state.write_text("preserve")
        self.run_cli("init", "--input", str(self.input), "--apply", success=False)
        self.assertEqual(self.state.read_text(), "preserve")
        self.assertFalse(self.config.exists())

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
        spec = importlib.util.spec_from_file_location("drama_runtime_case", self.cli)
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

    def test_accepted_drama_phase_requires_artifact_refs(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("drama_state_guard", self.cli)
        runtime = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runtime)
        data = {"screenplay_project_id": "demo", "scope": {"enabled_phases": ["P1"]}}
        state = {"schema_version": 1, "screenplay_project_id": "demo",
                 "phases": [{"phase": "P1", "lifecycle": "accepted", "review_status": "accepted"}]}
        with self.assertRaises(runtime.Error) as error:
            runtime.checked_state(data, state)
        self.assertEqual(error.exception.code, "ACCEPTED_WITHOUT_ARTIFACTS")
        state["phases"][0]["artifact_refs"] = ["artifact-1"]
        self.assertEqual(runtime.checked_state(data, state)["phases"][0]["phase"], "P1")

    def test_accepted_drama_phase_change_requires_fresh_user_reopen_decision(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("drama_reopen_guard", self.cli)
        runtime = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runtime)
        before = {"phase": "P1", "lifecycle": "accepted", "review_status": "accepted",
                  "artifact_refs": ["artifact-1"]}
        after = {"phase": "P1", "lifecycle": "in_progress", "review_status": "not_started",
                 "artifact_refs": ["artifact-1"]}
        old = {"schema_version": 1, "screenplay_project_id": "demo", "phases": [before], "decisions": []}
        new = {"schema_version": 1, "screenplay_project_id": "demo", "phases": [after], "decisions": []}
        with self.assertRaises(runtime.Error) as error:
            runtime.authorize_accepted_changes(old, new)
        self.assertEqual(error.exception.code, "ACCEPTED_STATE_CHANGED")
        decision = {"decision_id": "D-REOPEN-P1", "key": "reopen_P1",
                    "value": {"phase": "P1", "from": before, "to": after},
                    "scope": {"project": "demo", "phase": "P1"}, "source": "user",
                    "evidence": "用户明确要求重开 P1", "decided_at": "2026-12-20T00:00:00Z",
                    "revision": "1"}
        new["decisions"] = [decision]
        runtime.checked_state({"screenplay_project_id": "demo", "scope": {"enabled_phases": ["P1"]}}, new)
        runtime.authorize_accepted_changes(old, new)
        invalid = {"schema_version": 1, "screenplay_project_id": "demo", "phases": [after],
                   "decisions": [dict(decision, source="agent")]}
        with self.assertRaises(runtime.Error) as error:
            runtime.checked_state({"screenplay_project_id": "demo", "scope": {"enabled_phases": ["P1"]}}, invalid)
        self.assertEqual(error.exception.code, "DECISION_SOURCE_NOT_USER")

    def test_accepted_phase_requires_real_artifacts_and_user_acceptance_gate(self):
        self.run_cli("init", "--input", str(self.input), "--apply")
        artifact = self.project / "artifacts" / "P1.md"
        artifact.parent.mkdir()
        artifact.write_text("P1 verified text", encoding="utf-8")
        state = json.loads(self.state.read_text(encoding="utf-8"))
        phase = state["phases"][0]
        phase.update(lifecycle="accepted", review_status="accepted", revision="r1",
                     artifact_refs=["artifacts/P1.md"], blockers=[])
        self.input.write_text(json.dumps(state), encoding="utf-8")
        missing = self.run_cli("update-state", "--input", str(self.input), "--apply", success=False)
        self.assertEqual(missing["code"], "ACCEPTANCE_GATE_FAILED")
        self.assertEqual(json.loads(self.state.read_text())["phases"][0]["lifecycle"], "pending")
        decision = {"decision_id": "D-ACCEPT-P1", "key": "accept_P1",
                    "value": {"phase": "P1", "revision": "r1", "artifact_refs": ["artifacts/P1.md"]},
                    "scope": {"project": "demo", "phase": "P1"}, "source": "user",
                    "evidence": "用户确认 P1 验收通过", "decided_at": "2026-12-20T00:00:00Z", "revision": "1"}
        state["decisions"] = [decision]
        self.input.write_text(json.dumps(state), encoding="utf-8")
        applied = self.run_cli("update-state", "--input", str(self.input), "--apply")
        self.assertEqual(applied["result"]["state"]["phases"][0]["lifecycle"], "accepted")
        checked = self.run_cli("check", "--phase", "P1")
        self.assertEqual(checked["result"]["gates"][0]["status"], "PASS")
        artifact.write_text("", encoding="utf-8")
        broken = self.run_cli("check", "--phase", "P1", success=False)
        self.assertEqual(broken["status"], "ERROR")
        codes = [c.get("diagnostic", {}).get("code") for c in broken["result"]["gates"][0]["checks"]]
        self.assertIn("ACCEPTED_ARTIFACT_MISSING", codes)

    def test_acceptance_decision_is_bound_to_current_revision_and_artifacts(self):
        self.run_cli("init", "--input", str(self.input), "--apply")
        artifact = self.project / "artifacts" / "P1.md"
        artifact.parent.mkdir()
        artifact.write_text("P1 verified text", encoding="utf-8")
        state = json.loads(self.state.read_text(encoding="utf-8"))
        phase = state["phases"][0]
        phase.update(lifecycle="accepted", review_status="accepted", revision="r2",
                     artifact_refs=["artifacts/P1.md"], blockers=[])
        state["decisions"] = [{"decision_id": "D-ACCEPT-P1", "key": "accept_P1",
            "value": {"phase": "P1", "revision": "r1", "artifact_refs": ["artifacts/P1.md"]},
            "scope": {"project": "demo", "phase": "P1"}, "source": "user",
            "evidence": "用户确认 P1 验收通过", "decided_at": "2026-12-20T00:00:00Z", "revision": "1"}]
        self.input.write_text(json.dumps(state), encoding="utf-8")
        rejected = self.run_cli("update-state", "--input", str(self.input), "--apply", success=False)
        self.assertEqual(rejected["code"], "ACCEPTANCE_GATE_FAILED")
