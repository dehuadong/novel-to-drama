import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = ROOT / "scripts/validate_skill_references.py"
SPEC = importlib.util.spec_from_file_location("validate_skill_references", VALIDATOR_PATH)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class SkillReferenceContractTests(unittest.TestCase):
    def test_repository_active_references_and_orchestrator_isolation(self):
        errors = VALIDATOR.validate_repository(ROOT)
        self.assertEqual(errors, [], "\n".join(errors))

    def test_logical_cross_skill_reference_requires_existing_target_and_unique_anchor(self):
        known = {"drama-director", "storyboard-director", "cinematography-design"}
        source = "cinematography-design/references/camera-core.md#N2D-P11-CAM-M01"
        def read_target(skill, filename):
            if (skill, filename) == ("cinematography-design", "camera-core.md"):
                return "<!-- N2D-P11-CAM-M01 -->\n# Camera core"
            return None
        self.assertEqual(VALIDATOR.inspect_reference_text(
            "storyboard-director", "fixture.md", source, known, read_target
        ), [])

    def test_same_skill_reference_project_artifact_and_physical_registry_path_are_legal(self):
        known = {"storyboard-director", "visual-asset-prompt-design"}
        text = (
            "storyboard-director/references/production-workflow-anchors.md#N2D-P10-M01\n"
            "artifact: 06-production-prompts/characters/main.md"
        )
        errors = VALIDATOR.inspect_reference_text(
            "storyboard-director", "fixture.md", text, known,
            lambda skill, filename: "<!-- N2D-P10-M01 -->" if filename == "production-workflow-anchors.md" else None,
        )
        self.assertEqual(errors, [])
        self.assertEqual(VALIDATOR.validate_resource_registry_paths(ROOT), [])

    def test_same_skill_reference_matrix_reads_registered_target(self):
        owner = "storyboard-director"
        filename = "p0-production-contract.md"
        anchor = "N2D-PRODUCTION-DELIVERY-CONTRACT"
        source = ROOT / ".agents" / "skills" / owner / "references" / filename
        for prefix in ("", owner + "/"):
            for template in ("{}", "先读{}后复核"):
                for name, key, code in (
                    (filename, anchor, None),
                    (filename, anchor[:-1] + "X", "REFERENCE_ANCHOR_COUNT_0"),
                    ("p0-production-contracx.md", anchor, "MISSING_REFERENCE_TARGET"),
                ):
                    ref = f"references/{name}#{key}"
                    with self.subTest(prefix=prefix, template=template, ref=ref):
                        calls = []

                        def read_target(skill, file):
                            calls.append((skill, file))
                            return source.read_text(encoding="utf-8") if file == filename else None

                        errors = VALIDATOR.inspect_reference_text(
                            owner, "SKILL.md", "说明\n" + template.format(prefix + ref), {owner}, read_target
                        )
                        self.assertEqual(calls, [(owner, name)])
                        target = f"{owner}/references/{name}" + (f"#{key}" if name == filename else "")
                        self.assertEqual(errors, [f"SKILL.md:2: {code}: {target}"] if code else [])

    def test_unqualified_paths_stay_local_among_mixed_references(self):
        calls = []

        def read_target(skill, filename):
            calls.append((skill, filename))
            if filename == "missing.md":
                return None
            return "# REMOTE" if skill == "other" else "# LOCAL"

        text = (
            "读`references/a.md`，再读other/references/a.md#REMOTE和references/a.md#REMOTE。"
            "另见 references/missing.md。\n"
            "项目 06-production-prompts/characters/references/a.md、references/ 目录、references/a.mdx、"
            "references/a.md.json、references/a.md/child、short-drama-director/references/a.md"
        )
        errors = VALIDATOR.inspect_reference_text("local", "SKILL.md", text, {"local", "other"}, read_target)
        self.assertEqual(calls, [("local", "a.md"), ("other", "a.md"), ("local", "a.md"), ("local", "missing.md")])
        self.assertEqual(errors, [
            "SKILL.md:1: REFERENCE_ANCHOR_COUNT_0: local/references/a.md#REMOTE",
            "SKILL.md:1: MISSING_REFERENCE_TARGET: local/references/missing.md",
        ])

    def test_qualified_paths_do_not_fall_back_to_source_skill(self):
        for path, code in (
            ("unknown/references/a.md#A", "UNKNOWN_SKILL_ID"),
            ("other/references/a.md", "CROSS_SKILL_ANCHOR_REQUIRED"),
            ("../other/references/a.md#A", "CROSS_SKILL_RELATIVE_PATH"),
            (".agents/skills/other/references/a.md#A", "CROSS_SKILL_PHYSICAL_PATH"),
        ):
            with self.subTest(path=path):
                calls = []

                def read_target(skill, filename):
                    calls.append((skill, filename))
                    return "# A"

                errors = VALIDATOR.inspect_reference_text("local", "SKILL.md", path, {"local", "other"}, read_target)
                self.assertEqual(calls, [("other", "a.md")] if code == "CROSS_SKILL_ANCHOR_REQUIRED" else [])
                self.assertEqual(len(errors), 1)
                self.assertIn(f"SKILL.md:1: {code}:", errors[0])

    def test_relocated_repository_and_cli_recheck_after_repair(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "repo"
            skills = repo / "extensions"
            skill = skills / "local"
            (skill / "references").mkdir(parents=True)
            entry = skill / "SKILL.md"
            target = skill / "references" / "rules.md"
            header = "---\nname: local\n---\n"
            command = [sys.executable, str(VALIDATOR_PATH), "--repo", str(repo), "--skills-dir", str(skills)]
            for source in (entry, skill / "references" / "method.md"):
                entry.write_text(header, encoding="utf-8")
                prefix = header if source == entry else ""
                source.write_text(prefix + "查references/rules.md#RULE再继续", encoding="utf-8")
                location = f"{source.relative_to(repo).as_posix()}:{len(prefix.splitlines()) + 1}"
                for body, code in (
                    ("# RULE", None),
                    ("# OTHER", "REFERENCE_ANCHOR_COUNT_0"),
                    (None, "MISSING_REFERENCE_TARGET"),
                    ("# RULE\n# RULE", "REFERENCE_ANCHOR_COUNT_2"),
                    ("# RULE", None),
                ):
                    with self.subTest(source=source, body=body):
                        if body is None:
                            target.unlink()
                        else:
                            target.write_text(body, encoding="utf-8")
                        ref = "local/references/rules.md" + ("#RULE" if body else "")
                        expected = [f"{location}: {code}: {ref}"] if code else []
                        self.assertEqual(VALIDATOR.validate_repository(repo, skills), expected)
                        result = subprocess.run(command, cwd=temp, capture_output=True, text=True)
                        self.assertEqual(result.returncode, int(bool(code)), result.stdout + result.stderr)
                        self.assertEqual(result.stdout.splitlines()[:-1], expected)

    def test_negative_fixtures_report_each_boundary_with_source_line(self):
        fixtures = json.loads((ROOT / "tests/fixtures/skill_reference_policy_cases.json").read_text(encoding="utf-8"))
        known = set(fixtures["known_skills"])
        for case in fixtures["negative"]:
            with self.subTest(case=case["name"]):
                errors = VALIDATOR.inspect_reference_text(
                    case["source_skill"], case["source_path"], case["text"], known,
                    lambda skill, filename: None,
                )
                self.assertTrue(
                    any(case["expected_code"] in error and f":{case['line']}:" in error for error in errors),
                    f"expected {case['expected_code']} at line {case['line']}, got {errors}",
                )

    def test_missing_target_and_duplicate_anchor_are_distinct_failures(self):
        known = {"storyboard-director", "cinematography-design"}
        text = (
            "cinematography-design/references/missing.md#N2D-P11-CAM-M01\n"
            "cinematography-design/references/camera-core.md#N2D-P11-CAM-M01"
        )
        def read_target(skill, filename):
            if filename == "camera-core.md":
                return "<!-- N2D-P11-CAM-M01 -->\n<!-- N2D-P11-CAM-M01 -->"
            return None
        errors = VALIDATOR.inspect_reference_text(
            "storyboard-director", "fixture.md", text, known, read_target
        )
        self.assertTrue(any("MISSING_REFERENCE_TARGET" in error for error in errors))
        self.assertTrue(any("REFERENCE_ANCHOR_COUNT_2" in error for error in errors))

    def test_a_b_runtime_dependency_and_global_sys_path_mutation_are_rejected(self):
        errors = VALIDATOR.inspect_orchestrator_script(
            "drama-director", "fixture.py",
            'module_path = ".agents/skills/storyboard-director/scripts/production.py"\nsys.path.insert(0, "../storyboard-director/scripts")',
        )
        self.assertTrue(any("CROSS_ORCHESTRATOR_RUNTIME_DEPENDENCY" in e and ":1:" in e for e in errors))
        self.assertTrue(any("GLOBAL_SYS_PATH_MUTATION" in e and ":2:" in e for e in errors))
        reverse = VALIDATOR.inspect_orchestrator_script(
            "storyboard-director", "fixture_b.py",
            'controller_path = ".agents/skills/drama-director/scripts/drama.py"',
        )
        self.assertTrue(any("CROSS_ORCHESTRATOR_RUNTIME_DEPENDENCY" in e for e in reverse))

    def test_registry_physical_paths_reject_missing_files_and_root_escape(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            refs = root / ".agents/skills/example-skill/references"
            refs.mkdir(parents=True)
            (root / ".agents/skills/example-skill/SKILL.md").write_text(
                "---\nname: example-skill\ndescription: fixture\n---\n", encoding="utf-8"
            )
            (refs / "resource-registry.json").write_text(
                json.dumps({"resources": [
                    {"id": "missing", "path": "example-skill/references/missing.md"},
                    {"id": "escape", "path": "example-skill/../outside.md"}
                ]}),
                encoding="utf-8",
            )
            errors = VALIDATOR.validate_resource_registry_paths(root)
            self.assertTrue(any("MISSING_RESOURCE_REGISTRY_PATH" in e and "resource[0]" in e for e in errors))
            self.assertTrue(any("RESOURCE_REGISTRY_PATH_ESCAPE" in e and "resource[1]" in e for e in errors))

    def test_retired_orchestrator_directory_and_registry_paths_are_absent(self):
        legacy = ROOT / ".agents" / "skills" / "ancient-text-to-drama"
        self.assertFalse(legacy.exists(), "retired orchestrator directory must not remain")
        for registry in (ROOT / ".agents" / "skills").glob("*/references/resource-registry.json"):
            payload = json.loads(registry.read_text(encoding="utf-8"))
            for resource in payload.get("resources", []):
                self.assertNotIn("ancient-text-to-drama", resource.get("path", ""), str(registry))

    def test_validator_cli_returns_actionable_source_location(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR_PATH), "--repo", str(ROOT)],
            cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("active skill IDs", result.stdout)

    def test_reference_validator_accepts_custom_skills_dir(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "fixture-repo"
            repo.mkdir()
            skills = repo / "extensions" / "skill-packs"
            skills.parent.mkdir()
            shutil.copytree(ROOT / ".agents" / "skills", skills)
            errors = VALIDATOR.validate_repository(repo, skills)
            self.assertEqual(errors, [], "\\n".join(errors))

    def test_continuity_required_methods_use_full_path_anchors(self):
        path = ROOT / ".agents/skills/editing-and-transition-design/references/continuity-and-boundaries.md"
        text = path.read_text(encoding="utf-8")
        refs = {
            "storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07": "分镜与世界状态",
            "shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02": "生成段规划与时间预算",
            "shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06": "跨段连续性与剪辑意图映射",
            "editing-and-transition-design/references/core.md#N2D-P11-EDIT-M01": "剪辑策略、导演授权与切点设计",
            "editing-and-transition-design/references/editing-templates-and-review.md#N2D-P11-EDIT-M06": "剪辑模板、诊断、修订与复验",
            "shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-TPL-BOUNDARY": "段缝边界",
        }
        for ref, title in refs.items():
            with self.subTest(ref=ref):
                self.assertIn(ref, text)
                self.assertIn(title, text)
        self.assertNotIn("并读取 N2D-P11-M07、N2D-P12-M02 和 N2D-P12-M06", text)
        errors = VALIDATOR.validate_repository(ROOT)
        self.assertEqual(errors, [], "\n".join(errors))


if __name__ == "__main__":
    unittest.main()
