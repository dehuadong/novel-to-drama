import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / ".agents/skills/storyboard-director/scripts/production_runtime.py"


class ProductionRuntimeReferenceTests(unittest.TestCase):
    def test_registered_modules_load_without_sys_path_mutation(self):
        code = r"""
import importlib.util
import json
import sys
from pathlib import Path
runtime_path = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("runtime_under_test", runtime_path)
runtime = importlib.util.module_from_spec(spec)
sys.modules["production_runtime"] = runtime
spec.loader.exec_module(runtime)
before = list(sys.path)
runtime.load_registered_modules()
assert sys.path == before, "runtime resolver must not mutate sys.path"
expected = {
    "production_state": "storyboard-director",
    "production_video": "shot-prompt-design",
    "production_audio": "audio-editing-design",
    "production_package": "ai-production-prompt-development",
    "production_templates": "visual-asset-prompt-design",
    "production_preview": "storyboard-development",
    "n2d_style_library": "visual-asset-prompt-design",
}
root = runtime.repository_root()
for module_name, skill_id in expected.items():
    module = sys.modules[module_name]
    module_path = Path(module.__file__).resolve()
    assert module_path == (runtime.skills_dir() / skill_id / "scripts" / Path(module.__file__).name).resolve(), module_path
print(json.dumps({"loaded": sorted(expected), "sys_path_unchanged": True}))
"""
        result = subprocess.run(
            [sys.executable, "-c", code, str(RUNTIME)],
            cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["sys_path_unchanged"])
        self.assertIn("n2d_style_library", report["loaded"])

    def test_production_cli_style_list_uses_registered_style_module(self):
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        result = subprocess.run(
            [sys.executable, str(cli), "style", "list"],
            cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "OK")
        self.assertTrue(report["result"])

    def test_unknown_module_fails_explicitly(self):
        code = r"""
import importlib.util
import sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("runtime_under_test", Path(sys.argv[1]))
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)
try:
    runtime.load_registered_module("unregistered_module")
except RuntimeError as exc:
    assert str(exc).startswith("UNKNOWN_RUNTIME_MODULE:")
else:
    raise AssertionError("unknown module must fail")
"""
        result = subprocess.run(
            [sys.executable, "-c", code, str(RUNTIME)],
            cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_registered_skill_fails_without_fallback(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skills = root / ".agents" / "skills"
            skills.mkdir(parents=True)
            shutil.copytree(ROOT / ".agents/skills/storyboard-director",
                            skills / "storyboard-director")
            runtime_path = skills / "storyboard-director/scripts/production_runtime.py"
            code = r"""
import importlib.util
import sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("runtime_under_test", Path(sys.argv[1]))
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)
try:
    runtime.load_registered_module("production_video")
except RuntimeError as exc:
    assert str(exc).startswith("SKILL_NOT_FOUND: shot-prompt-design"), str(exc)
else:
    raise AssertionError("missing skill must not fall back")
"""
            result = subprocess.run(
                [sys.executable, "-c", code, str(runtime_path)],
                cwd=root, text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


    def test_preloaded_module_from_another_skill_is_rejected(self):
        code = r"""
import importlib.util
import sys
import types
from pathlib import Path
spec = importlib.util.spec_from_file_location("runtime_under_test", Path(sys.argv[1]))
runtime = importlib.util.module_from_spec(spec)
sys.modules["production_runtime"] = runtime
spec.loader.exec_module(runtime)
spoofed = types.ModuleType("production_video")
spoofed.__file__ = "/tmp/unrelated/production_video.py"
sys.modules["production_video"] = spoofed
try:
    runtime.load_registered_module("production_video")
except RuntimeError as exc:
    assert str(exc).startswith("RUNTIME_MODULE_IDENTITY_CONFLICT:"), str(exc)
else:
    raise AssertionError("a module preloaded from another location must not be reused")
"""
        result = subprocess.run(
            [sys.executable, "-c", code, str(RUNTIME)],
            cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_registered_path_escape_is_rejected(self):
        code = r"""
import importlib.util
import sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("runtime_under_test", Path(sys.argv[1]))
runtime = importlib.util.module_from_spec(spec)
sys.modules["production_runtime"] = runtime
spec.loader.exec_module(runtime)
runtime._REGISTERED_MODULES["production_video"] = ("shot-prompt-design", "../outside.py")
try:
    runtime.load_registered_module("production_video")
except RuntimeError as exc:
    assert str(exc).startswith("RUNTIME_MODULE_PATH_ESCAPE:"), str(exc)
else:
    raise AssertionError("a path outside the owning scripts directory must be rejected")
"""
        result = subprocess.run(
            [sys.executable, "-c", code, str(RUNTIME)],
            cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_custom_skills_dir_loads_modules_and_resolves_registered_resources(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "custom-repo"
            skills = repo / "skills"
            skills.mkdir(parents=True)
            (repo / ".git").mkdir()
            required = (
                "storyboard-director", "visual-asset-prompt-design", "storyboard-development",
                "shot-prompt-design", "audio-editing-design", "ai-production-prompt-development",
                "acting-performance-design", "cinematography-design", "scene-blocking-design",
                "editing-and-transition-design", "realistic-combat-design",
                "martial-combat-design", "fantasy-combat-design", "director-narrative-design",
            )
            for skill_id in required:
                shutil.copytree(ROOT / ".agents" / "skills" / skill_id, skills / skill_id)
            cli = skills / "storyboard-director" / "scripts" / "production.py"
            result = subprocess.run(
                [sys.executable, str(cli), "resource", "n2d-p11-world-state-contract"],
                cwd=repo, text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["status"], "OK")
            self.assertIn("N2D-P11-WORLD-STATE-CONTRACT", payload["result"]["content"])
            result = subprocess.run(
                [sys.executable, str(cli), "resource", "n2d-p11-dir-m10"],
                cwd=repo, text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout)["result"]["content"],
                             (skills / "director-narrative-design/references/narrative-review-and-cases.md").read_text(encoding="utf-8"))



    def test_production_execution_documents_are_independent_and_portable(self):
        skills = ROOT / ".agents" / "skills"
        registry = json.loads((skills / "storyboard-director/references/resource-registry.json").read_text(encoding="utf-8"))
        owners = {entry["path"].split("/")[0] for entry in registry["resources"]}
        violations = []
        for owner in sorted(owners):
            for path in (skills / owner).rglob("*.md"):
                for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    if re.search(r"(?<![A-Za-z0-9])P[1-9](?![A-Za-z0-9])|\.agents[/\\]skills", line):
                        violations.append(f"{path.relative_to(skills)}:{number}: {line}")
        self.assertFalse(violations, "\n".join(violations))

    def test_detached_installation_and_unrelated_working_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            skills = base / "installed packages"
            project = base / "production project"
            cwd = base / "unrelated"
            project.mkdir()
            cwd.mkdir()
            source = ROOT / ".agents" / "skills"
            registry = json.loads((source / "storyboard-director/references/resource-registry.json").read_text(encoding="utf-8"))
            owners = {entry["path"].split("/")[0] for entry in registry["resources"]}
            for owner in owners:
                shutil.copytree(source / owner, skills / owner)
            cli = skills / "storyboard-director/scripts/production.py"
            env = dict(os.environ, N2D_REPOSITORY_ROOT=str(project))
            for args in (["resource", "n2d-p11-dir-m10"], ["resource", "n2d-p11-world-state-contract"], ["style", "list"]):
                with self.subTest(args=args):
                    result = subprocess.run([sys.executable, str(cli), *args], cwd=cwd,
                                            env=env, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(json.loads(result.stdout)["status"], "OK")


if __name__ == "__main__":
    unittest.main()
