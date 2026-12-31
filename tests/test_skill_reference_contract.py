import importlib.util
import json
import re
import subprocess
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = ROOT / "scripts/validate_skill_references.py"
SPEC = importlib.util.spec_from_file_location("validate_skill_references", VALIDATOR_PATH)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class SkillReferenceContractTests(unittest.TestCase):
    def test_retired_paths_do_not_match_production_or_historical_source_names(self):
        for sample in ("drama-director/scripts/drama.py", "N2D-P0A-T01", "N2D-ENTRY-P9",
                       "p9-editorial-pipeline.md", "screenplay-state.schema.json"):
            self.assertRegex(sample, VALIDATOR.RETIRED_REFERENCE)
        for sample in ("short-drama-director", "N2D-P1[0-4]", "N2D-P0B-T05", "N2D-ENTRY-P10"):
            self.assertNotRegex(sample, VALIDATOR.RETIRED_REFERENCE)

    def test_p10_task_and_method_names_in_context(self):
        package = ROOT / ".agents/skills/visual-asset-prompt-design"
        short = re.compile(r"(?<![A-Za-z0-9_-])(?:P1[0-4]-)?[TM][0-9]{2}(?![A-Za-z0-9_-])")
        for bad in ("回T02选型", "由P10-T04出稿", "N2D-P10-T04/T05", "查M01。"):
            self.assertRegex(bad, short)
        self.assertNotRegex("回N2D-P10-T02选型，查N2D-P10-M01，<SKILLS_DIR>", short)
        for path in package.rglob("*.md"):
            with self.subTest(path=path):
                self.assertNotRegex(path.read_text(encoding="utf-8"), short)

    def test_p10_entry_resolves_actual_task_owners(self):
        root = ROOT / ".agents/skills"
        owner = "visual-asset-prompt-design"
        entry = (root / owner / "SKILL.md").read_text(encoding="utf-8")
        target = "storyboard-development"
        spatial = (root / target / "SKILL.md").read_text(encoding="utf-8")
        anchor = "N2D-P11-T02"
        link = f"{target}/SKILL.md#{anchor}"
        self.assertIn(link, entry)
        self.assertNotIn(owner + "/SKILL.md#N2D-P10-", entry)
        for number in range(1, 6):
            self.assertEqual(VALIDATOR.anchor_count(entry, f"N2D-P10-T0{number}"), 1)
        registry = json.loads((root / "storyboard-director/references/resource-registry.json").read_bytes())
        row, = [r for r in registry["resources"] if r.get("anchor") == anchor]
        self.assertEqual(row["path"], f"{target}/SKILL.md")
        heading = row["heading"]
        for source, body, expected in (
            (entry.replace(link, anchor), spatial, False),
            (entry.replace(link, f"{owner}/SKILL.md#{anchor}"), entry, False),
            (entry, spatial + "\n### " + anchor, False),
            (entry, spatial.replace(heading, "错误标题"), False),
            (entry, spatial + "\n### " + heading, False),
            (entry, spatial, True),
        ):
            found = (link in source and VALIDATOR.natural_heading_count(body, heading) == 1
                     and VALIDATOR.anchor_count(body, anchor) == 0)
            self.assertEqual(found, expected)

    def test_shared_style_resolves_image_delivery_at_owner_only(self):
        root = ROOT / ".agents/skills"
        owner = "visual-asset-prompt-design"
        consumer = "shot-prompt-design"
        source = (root / owner / "references/style-library-translation.md").read_text(encoding="utf-8")
        ref = owner + "/references/image-prompt-delivery.md#N2D-P10-M07"
        self.assertIn(ref, source)

        def read_target(skill, filename):
            path = root / skill / "references" / filename
            return path.read_text(encoding="utf-8") if path.is_file() else None

        for skill in (consumer, owner):
            errors = VALIDATOR.inspect_reference_text(
                consumer, "style-library-translation.md", ref.replace(owner, skill),
                {owner, consumer}, read_target)
            self.assertEqual(bool(errors), skill != owner, errors)

    def test_repository_active_references_and_orchestrator_isolation(self):
        errors = VALIDATOR.validate_repository(ROOT)
        self.assertEqual(errors, [], "\n".join(errors))

    def test_logical_cross_skill_reference_requires_existing_target_and_unique_anchor(self):
        known = {"screenplay-engine", "storyboard-director", "cinematography-design"}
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
            "screenplay-engine", "fixture.py",
            'module_path = ".agents/skills/storyboard-director/scripts/production.py"\nsys.path.insert(0, "../storyboard-director/scripts")',
        )
        self.assertTrue(any("CROSS_ORCHESTRATOR_RUNTIME_DEPENDENCY" in e and ":1:" in e for e in errors))
        self.assertTrue(any("GLOBAL_SYS_PATH_MUTATION" in e and ":2:" in e for e in errors))
        reverse = VALIDATOR.inspect_orchestrator_script(
            "storyboard-director", "fixture_b.py",
            'controller_path = ".agents/skills/screenplay-engine/scripts/screenplay.py"',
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
            [sys.executable, str(VALIDATOR_PATH), "--repo", str(ROOT), "--structure-only"],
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

    def test_edit_methods_resolve_on_their_actual_routes(self):
        scripts = ROOT / ".agents/skills/storyboard-director/scripts"
        with patch.object(sys, "path", [str(scripts), *sys.path]):
            from production_resources import authority_method, index
            from production_state import ConfigError, _snapshot
        registry = index(ROOT, "resource-registry.json", "resources")
        tasks = index(ROOT, "task-definitions.json", "tasks")
        owner = "editing-and-transition-design"
        for n in range(1, 4):
            tid = f"N2D-P11-EDIT-T0{n}"
            for i, key in enumerate((None, "shot_assembly", "transition_design",
                                     "continuity_boundary", "audiovisual_editing", None), 1):
                rid = f"n2d-p11-edit-m0{i}"
                filename = ("core", "shot-assembly-and-rhythm", "transition-library",
                            "continuity-and-boundaries", "audiovisual-editing",
                            "editing-templates-and-review")[i - 1]
                path = f"{owner}/references/{filename}.md"
                ctx = {key: True} if key else {}
                args = tasks, registry, owner, tid, path, rid.upper()
                result = authority_method(*args, root=ROOT, contexts=[ctx])
                self.assertEqual(result["resource"], rid)
                content = (ROOT / ".agents/skills" / path).read_text(encoding="utf-8")
                self.assertEqual(result["size"], len(content))
                self.assertEqual(result["revision"], _snapshot(content))
                self.assertEqual(result["definition_version"], tasks[tid]["definition_version"])
                self.assertEqual(result["source"], "conditional" if key else "required")
                if key:
                    with self.assertRaises(ConfigError) as error:
                        authority_method(*args, root=ROOT, contexts=[{}])
                    self.assertEqual(error.exception.code, "CONDITION_NOT_MET")
                for bad_owner, bad_path, code in (
                    ("storyboard-development", path, "TASK_OWNER_MISMATCH"),
                    (owner, path + ".md", "METHOD_LOCATION_MISMATCH"),
                ):
                    with self.assertRaises(ConfigError) as error:
                        authority_method(tasks, registry, bad_owner, tid, bad_path,
                                         rid.upper(), root=ROOT, contexts=[ctx])
                    self.assertEqual(error.exception.code, code)
        errors = VALIDATOR.validate_repository(ROOT)
        self.assertEqual(errors, [], "\n".join(errors))



class RuntimeAuditTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.skills = self.base / "extensions"
        self.owner = self.skills / "example"
        self.refs = self.owner / "references"
        self.refs.mkdir(parents=True)
        self.entry = self.owner / "SKILL.md"
        self.entry.write_text("---\nname: example\n---\n", encoding="utf-8")

    def audit(self, baseline=None):
        return list(VALIDATOR.audit_runtime(self.skills, baseline))

    def test_original_model_instruction_and_fixed_copy(self):
        # Preserve the historical regression even after the method is repaired.
        method = self.refs / "model-adapters.md"
        method.write_text("\n" * 55 + "按实际入口核对，详见 docs/model-guides/README.md。", encoding="utf-8")
        self.assertEqual(VALIDATOR.validate_repository(self.base, self.skills), [])
        self.assertEqual(self.audit(), [("ERROR", "example/references/model-adapters.md:56: "
                                         "DEVELOPMENT_DEPENDENCY: docs/model-guides/README.md")])
        method.write_text("前插新增末帧接源首帧，后延新增首帧接源尾帧。", encoding="utf-8")
        self.assertEqual(self.audit(), [])

    def test_default_cli_blocks_errors_and_distinguishes_review(self):
        cmd = [sys.executable, str(VALIDATOR_PATH), "--repo", str(self.base),
               "--skills-dir", str(self.skills)]
        for line, status, expected in (
            ("详见 docs/model-guides/README.md", 1, "example/SKILL.md:4: DEVELOPMENT_DEPENDENCY"),
            ("另见指南。", 2, "REVIEW_GUIDE"),
            ("前插新增末帧接源首帧。", 0, "PASS: active skill IDs"),
        ):
            self.entry.write_text("---\nname: example\n---\n" + line, encoding="utf-8")
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, status, result.stdout + result.stderr)
            self.assertIn(expected, result.stdout)

    def test_installed_command_and_embedded_template(self):
        scripts = self.owner / "scripts"
        scripts.mkdir()
        command = scripts / "run.py"
        command.write_text("print(1)", encoding="utf-8")
        self.entry.write_text("执行 python <SKILLS_DIR>/example/scripts/run.py", encoding="utf-8")
        self.assertEqual(self.audit(), [])
        command.unlink()
        self.assertIn("SCRIPT_TARGET_INVALID", str(self.audit()))
        template = self.refs / "template.json"
        template.write_text('{"source_note":"docs/source.md", "template":"docs/runtime.md"}', encoding="utf-8")
        self.assertIn("docs/runtime.md", str(self.audit()))
        self.assertNotIn("docs/source.md", str(self.audit()))

    def test_paths_commands_metadata_and_ambiguous_instruction(self):
        for example in (
            r"必读 ..\..\docs\design.md", "详见 ../docs/x.md", "[方法](../../docs/x.md#section)",
            "```sh\npython scripts/validate.py\n```", '{"template": "tests/sample.md"}',
            "读取 C:\\repo\\docs\\guide.md", "查阅 docs%2Fdesign.md", "运行 python ../../scripts/check.py",
            "来源：登记说明。必须读取 docs/guide.md", "延长方法见开发目录 docs/guide.md",
        ):
            with self.subTest(example=example):
                self.entry.write_text(example, encoding="utf-8")
                self.assertIn("DEVELOPMENT_DEPENDENCY", str(self.audit()))
        for example in ("台词：去查阅 docs/guide.md", "用户指定：读取 docs/剧本.md", "示例路径：docs/file.md",
                        "来源：https://example.org/docs/info.md", "读取用户明确指定的 docs/input.md",
                        "项目自定义路径 docs/input.md", "禁止读取 docs/research.md",
                        "普通路径 docs/example.md", "source_note: docs/info.md"):
            with self.subTest(example=example):
                self.entry.write_text(example, encoding="utf-8")
                self.assertEqual(self.audit(), [])
        self.entry.write_text("另见指南。", encoding="utf-8")
        self.assertEqual(self.audit()[0][0], "REVIEW")

    def test_snapshot_distinguishes_changed_and_new_violations(self):
        import shutil
        old = self.base / "old"
        self.entry.write_text("详见 docs/a.md\n", encoding="utf-8")
        shutil.copytree(self.skills, old)
        self.entry.write_text("详见 docs/a.md\n必读 docs/b.md", encoding="utf-8")
        self.assertEqual([state for state, _ in self.audit(old)], ["EXISTING_ERROR", "ERROR"])
        self.entry.write_text("必读 docs/a.md", encoding="utf-8")
        self.assertEqual(self.audit(old)[0][0], "ERROR")
        with self.assertRaises(ValueError):
            self.audit(self.skills)

    def test_change_gate_uses_real_parent_and_fails_new_violations(self):
        import os
        import shutil
        repo = self.base / "repo"
        repo.mkdir()
        entry = repo / ".agents/skills/example/SKILL.md"
        shutil.copytree(self.skills, entry.parents[1])
        entry.write_text("---\nname: example\n---\n详见 docs/a.md\n", encoding="utf-8")

        def git(*args):
            return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()

        git("init", "-q")
        git("add", ".agents/skills")
        git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
        sha = git("rev-parse", "HEAD")
        event = self.base / "event.json"
        env = dict(os.environ, GITHUB_ACTIONS="true", GITHUB_WORKSPACE=str(repo), GITHUB_EVENT_PATH=str(event))
        for data, extra, status, expected in (
            ({"before": sha}, "", 0, "EXISTING_ERROR"),
            ({"pull_request": {"base": {"sha": sha}}}, "读取 docs/new.md", 1, "docs/new.md"),
            ({"before": sha}, "另见指南。", 2, "REVIEW_GUIDE"),
            ({"before": "0" * 40}, "", 1, "DEVELOPMENT_DEPENDENCY"),
        ):
            event.write_text(json.dumps(data), encoding="utf-8")
            entry.write_text(git("show", "HEAD:.agents/skills/example/SKILL.md") + "\n" + extra, encoding="utf-8")
            result = subprocess.run([sys.executable, str(VALIDATOR_PATH)], env=env, cwd=repo,
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, status, result.stdout + result.stderr)
            self.assertIn(expected, result.stdout)

    def test_read_sites_and_dynamic_fallback(self):
        script = self.owner / "read.py"
        for line, code in (
            ('open("tests/fixture.json")', "RUNTIME_READ_ESCAPE"),
            ('Path(r"..\\docs\\a.md").read_text()', "RUNTIME_READ_ESCAPE"),
            ('p = Path(__file__).parents[2] / "docs" / "x.md"\np.read_bytes()', "RUNTIME_READ_ESCAPE"),
            ('(Path(__file__).parent / "missing.md").read_text()', "RUNTIME_READ_MISSING"),
            ('open(fallback)', "REVIEW_DYNAMIC_READ"),
            ('fallback = root / "docs" / name\nfallback.read_text()', "REVIEW_DYNAMIC_READ"),
        ):
            with self.subTest(line=line):
                script.write_text(line, encoding="utf-8")
                self.assertIn(code, str(self.audit()))
        script.write_text('source_note = "docs/info.md"\nopen(project_input)\n'
                          '(Path(__file__).parent / "SKILL.md").read_text()', encoding="utf-8")
        self.assertEqual(self.audit(), [])

    def test_local_links_registry_anchor_and_resolved_escape(self):
        method = self.refs / "method.md"
        method.write_text("# N2D-A", encoding="utf-8")
        self.entry.write_text("---\nname: example\n---\n[方法](references/method.md#N2D-B)", encoding="utf-8")
        self.assertIn("LINK_ANCHOR_INVALID", str(self.audit()))
        registry = self.refs / "resource-registry.json"
        item = {"id": "method", "path": r"example\references\method.md", "anchor": "N2D-B"}
        def check():
            registry.write_text(json.dumps({"resources": [item]}), encoding="utf-8")
            return VALIDATOR.validate_resource_registry_paths(self.base, self.skills)
        self.assertIn("RESOURCE_ANCHOR_INVALID", str(check()))
        item["anchor"] = "N2D-A"
        self.assertEqual(check(), [])
        item["path"] = r"example\..\other\references\method.md"
        self.assertIn("RESOURCE_REGISTRY_PATH_ESCAPE", str(check()))
        item["path"] = "example/references/method.md"
        outside = method.rename(self.base / "outside.md")
        try:
            method.symlink_to(outside)
        except OSError as exc:
            self.skipTest(str(exc))
        self.assertIn("RESOURCE_REGISTRY_PATH_ESCAPE", str(check()))
        self.assertIn("LINK_ESCAPE", str(self.audit()))

    def test_capabilities_use_typed_bounds_units_scope_and_evidence(self):
        import copy
        spec = importlib.util.spec_from_file_location("skill_validation", ROOT / "scripts/skill_validation.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        self.addCleanup(sys.modules.pop, spec.name)
        spec.loader.exec_module(module)
        path = ROOT / ".agents/skills/storyboard-director/references/resource-registry.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        table = module.capability_table(data)
        self.assertEqual(list(module.check_capability_table(data, table)), [])
        self.assertIn("|max_text_characters|未给|≤ 15000|字符|", table)
        self.assertIn("user_confirmed", table)
        comparison = self.base / "model.md"
        args = ["--repo", str(ROOT), "--report-dir", str(self.base / "reports")]
        self.assertEqual(module.skills_cli(args), 0)
        comparison.write_text(table, encoding="utf-8")
        args.extend(["--capability-table", str(comparison)])
        self.assertEqual(module.skills_cli(args), 0)
        comparison.write_text(table.replace("≤ 15000", "< 15000"), encoding="utf-8")
        self.assertEqual(module.skills_cli(args), 1)
        for old, new in (("≤", "<"), ("秒", "毫秒"), ("字符", "字节"), ("未给", "≥ 0"),
                         ("seedance25", "other"), ("user_confirmed", "unknown"), ("15000", "15001")):
            with self.subTest(old=old):
                self.assertTrue(list(module.check_capability_table(data, table.replace(old, new))))
        changed = copy.deepcopy(data)
        model = next(m for m in changed["model_capabilities"] if m["model_key"] == "seedance25")
        for value in (15001, None, 0):
            model["max_text_characters"] = value
            self.assertTrue(list(module.check_capability_table(changed, table)))
        zero = module.capability_table(changed)
        model["max_text_characters"] = None
        unknown = module.capability_table(changed)
        del model["max_text_characters"]
        self.assertEqual(len({zero, unknown, module.capability_table(changed)}), 3)
        for invalid in (False, -1, "15000", 15000.0):
            model["max_text_characters"] = invalid
            with self.assertRaises(ValueError):
                module.capability_table(changed)


if __name__ == "__main__":
    unittest.main()
