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
                "editing-and-transition-design", "fight-scene-director",
                "visual-effects-design", "director-narrative-design",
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
            row = payload["result"]
            self.assertEqual(row["anchor"], "N2D-P11-WORLD-STATE-CONTRACT")
            self.assertEqual(row["path"], "storyboard-development/references/world-state-contract.md")
            self.assertEqual(row["content"], (skills / row["path"]).read_text(encoding="utf-8"))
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



# Run only installed code in a fresh interpreter. Reject even caught attempts
# to open an old checkout. This is a regression probe, not an OS sandbox.
PROBE = r"""
import json, os, runpy, sys, sysconfig
from pathlib import Path
base = Path.cwd().parent
stdlib = Path(sysconfig.get_path("stdlib")).resolve()
def guard(event, args):
    if event not in ("open", "os.listdir", "os.scandir") or not isinstance(args[0], (str, bytes)):
        return
    path = Path(os.fsdecode(args[0])).resolve()
    if path.is_relative_to(base) or path.is_relative_to(stdlib):
        return
    print("UNDECLARED_READ", path, file=sys.stderr, flush=True)
    os._exit(95)
sys.addaudithook(guard)
mode, script = sys.argv[1:3]
sys.argv = sys.argv[2:]
sys.path.insert(0, str(Path(script).parent))
if mode == "cli":
    runpy.run_path(script, run_name="__main__")
elif mode == "direct":
    import production_runtime
    production_runtime.load_registered_modules()
    import production_resources as resources
    from production_state import schema, Error
    for kind in ("project", "state"):
        try:
            schema({}, kind)
        except Error as exc:
            assert exc.code == "SCHEMA_INVALID"
        else:
            raise AssertionError("empty document unexpectedly valid: " + kind)
    task = resources.task(sys.argv[2], context=json.loads(Path(sys.argv[4]).read_text()))
    print(json.dumps(task))
elif mode == "review":
    skill = base / "installed/ai-screenplay-development"
    entry = (skill / "SKILL.md").read_text(encoding="utf-8")
    task = entry.split("#### N2D-P9-T07")[1].split("#### ")[0]
    for file in ("screenplay-writing.md", "p9-editorial-pipeline.md"):
        assert "references/" + file in entry
        body = (skill / "references" / file).read_text(encoding="utf-8")
        assert body.strip()
    for number, rule in (("06", "SIMULATED_REVIEW"), ("07", "BLOCKER")):
        anchor = "N2D-EXEC-P9-T" + number
        assert anchor in task and body.count("<!-- " + anchor + " ") == 1
        section = body.split("<!-- " + anchor + " ")[1].split("<!--")[0]
        assert rule in section and "独立" in section
    # Synthetic editorial finding, no simulated approval or automatic semantic verdict.
    draft = Path(sys.argv[1]).read_text(encoding="utf-8")
    assert "绝不交信" in draft and ("立刻交信" in draft or "马上交信" in draft)
    print(json.dumps({"blockers": ["动机矛盾", "SIMULATED_REVIEW"], "revision": "r1"}))
"""


class DetachedMethodTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.cwd = self.base / "unrelated"
        self.cwd.mkdir()
        self.skills = self.base / "installed"
        self.source = ROOT / ".agents/skills"

    def install(self, owners):
        for owner in owners:
            shutil.copytree(self.source / owner, self.skills / owner,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    def invoke(self, mode, *args, failure=None):
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ}
        env["N2D_REPOSITORY_ROOT"] = str(self.base)
        env.update(TMPDIR=str(self.cwd), TMP=str(self.cwd), TEMP=str(self.cwd))
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", "-c", PROBE,
                               mode, *args], cwd=self.cwd, env=env, capture_output=True,
                              encoding="utf-8", timeout=30)
        if failure:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(failure, proc.stdout + proc.stderr)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout[:400])
        return json.loads(proc.stdout)

    def test_dynamic_fallback_cannot_reach_original_checkout(self):
        script = self.cwd / "fallback.py"
        script.write_text("from pathlib import Path\nimport sys\n"
                          "try: (Path(sys.argv[1]) / 'AGENTS.md').read_bytes()\n"
                          "except OSError: pass\n", encoding="utf-8")
        self.invoke("cli", script, ROOT, failure="UNDECLARED_READ")

    def test_screenplay_revision_and_gate_consume_finding(self):
        self.install(["drama-director", "ai-screenplay-development"])
        cli = self.skills / "drama-director/scripts/drama.py"
        external = self.base / "custom input.md"
        external.write_text("甲：绝不交信。\n下一场，甲无故立刻交信。", encoding="utf-8")
        config = self.cwd / "screenplay-project.json"
        data = {"schema_version": 1, "screenplay_project_id": "test", "title": "信",
                "project_root": ".", "state_file": "screenplay-state.json",
                "scope": {"enabled_phases": ["P9"]}, "output_paths": {},
                "inputs": {"existing_screenplay": {"path": str(external), "read_only": True,
                                                   "revision": "r1"}}}
        request = self.cwd / "input.json"
        request.write_text(json.dumps(data), encoding="utf-8")
        self.invoke("cli", cli, "init", "--config", config, "--input", request, "--apply")
        args = ("review", cli, external)
        finding = self.invoke(*args)
        method = self.skills / "ai-screenplay-development/references/p9-editorial-pipeline.md"
        backup = method.rename(self.base / "removed")
        self.invoke(*args, failure=method.name)
        backup.rename(method)
        self.assertEqual(self.invoke(*args), finding)
        draft = self.cwd / "revision.md"
        draft.write_text(external.read_text(encoding="utf-8").replace("立刻", "马上"), encoding="utf-8")
        self.assertEqual(self.invoke("review", cli, draft), finding)
        state = json.loads((self.cwd / data["state_file"]).read_text(encoding="utf-8"))
        state["phases"][0].update(finding, artifact_refs=[draft.name], lifecycle="blocked",
                                  review_status="changes_requested")
        request.write_text(json.dumps(state), encoding="utf-8")
        self.invoke("cli", cli, "update-state", "--config", config, "--input", request, "--apply")
        self.invoke("cli", cli, "check", "--config", config, "--phase", "P9",
                    failure="PHASE_BLOCKERS_PRESENT")
        self.assertEqual(external.read_text(encoding="utf-8"), "甲：绝不交信。\n下一场，甲无故立刻交信。")

    def test_production_task_assembly_and_capacity_recovery(self):
        registry = self.source / "storyboard-director/references/resource-registry.json"
        entries = json.loads(registry.read_text(encoding="utf-8"))["resources"]
        self.install({item["path"].split("/")[0] for item in entries})
        director = self.skills / "storyboard-director"
        definitions = json.loads((director / "references/task-definitions.json").read_text(encoding="utf-8"))
        tasks = {item["id"]: item for item in definitions["tasks"]}
        context = self.cwd / "context.json"
        cli = director / "scripts/production.py"
        for number in range(1, 6):
            key = f"N2D-P12-T{number:02}"
            choices = tasks[key].get("context_choices", {})
            data = {field: values[0] for field, values in choices.items()}
            data.update(model_adapter="seedance25", video_requirements={"prompt_characters": 15000})
            context.write_text(json.dumps(data), encoding="utf-8")
            args = (cli, "task", key, "--context", context)
            direct = self.invoke("direct", *args)
            result = self.invoke("cli", *args)["result"]
            self.assertEqual(result["resources"], direct["resources"])
            self.assertEqual(result["capacity_match"], direct["capacity_match"])
            if number in (3, 5):
                template = next(r["content"] for r in result["resources"] if r["anchor"] == "N2D-P12-M05")
                block = template.split("```text", 1)[1].split("```", 1)[0]
                titles = re.findall(r"^【(.+?)】", block, re.M)
                self.assertEqual(len(titles), 9)
                self.assertIn("时间轴分镜", titles)
            methods = [r for r in result["resources"] if r["anchor"] == "N2D-P12-M01"]
            self.assertEqual(len(methods), 1)
            method = self.skills / methods[0]["path"]
            self.assertIn("15000", methods[0]["content"])
            check = next(c for c in result["capacity_match"]["checks"] if c["field"] == "max_text_characters")
            self.assertEqual((check["status"], check["limit"]), ("satisfied", 15000))
        backup = method.rename(self.base / "removed")
        for mode in ("direct", "cli"):
            self.invoke(mode, *args, failure=method.name)
        backup.rename(method)
        original = method.read_bytes()
        method.write_bytes(original.replace(b"N2D-P12-M01", b"N2D-WRONG", 1))
        self.invoke("cli", *args, failure="ANCHOR_MISSING")
        method.write_bytes(original)
        self.assertEqual(self.invoke("cli", *args)["result"]["resources"], direct["resources"])
        data["video_requirements"]["prompt_characters"] += 1
        context.write_text(json.dumps(data), encoding="utf-8")
        over = self.invoke("cli", *args)["result"]
        self.assertEqual(over["capacity_match"]["status"], "unmet")
        self.assertIn("N2D-P12-M08", {item["anchor"] for item in over["resources"]})


if __name__ == "__main__":
    unittest.main()
