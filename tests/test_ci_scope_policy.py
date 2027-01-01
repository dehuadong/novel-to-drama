import ast
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def project_path_literals(source):
    """Conservative static guard for literal repository project paths."""
    violations = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            parts = node.value.replace(chr(92), "/").split("/")
            if "projects" in parts:
                violations.append(node.lineno)
    return violations


class CIScopePolicyTests(unittest.TestCase):
    def read(self, relative_path):
        return (ROOT / relative_path).read_text(encoding="utf-8")

    def test_github_actions_only_targets_skill_and_developer_tool_changes(self):
        workflow = self.read(".github/workflows/validate.yml")
        self.assertIn('".agents/skills/**"', workflow)
        self.assertIn('"scripts/**"', workflow)
        self.assertIn('"tests/**"', workflow)
        self.assertIn('".github/workflows/**"', workflow)
        self.assertNotIn('"projects/**"', workflow)
        self.assertNotIn("validate_project.py", workflow)
        self.assertNotIn("validate_artifacts.py", workflow)
        self.assertNotIn("n2d-project-validation-reports", workflow)

    def test_skill_reference_validator_is_a_push_and_pull_request_gate(self):
        workflow = self.read(".github/workflows/validate.yml")
        self.assertIn("push:", workflow)
        self.assertIn("pull_request:", workflow)
        self.assertIn("Validate active skill-ID references and orchestrator isolation", workflow)
        self.assertIn("python scripts/validate_skill_references.py --repo .", workflow)
        self.assertLess(
            workflow.index("Validate active skill-ID references and orchestrator isolation"),
            workflow.index("Run developer-tool and skill contract tests"),
        )

    def test_developer_tests_do_not_read_real_project_directories(self):
        for path in (ROOT / "tests").rglob("*.py"):
            if path.resolve() == Path(__file__).resolve():
                continue  # Policy examples are exercised separately below.
            source = path.read_text(encoding="utf-8")
            self.assertEqual(project_path_literals(source), [], str(path))

    def test_project_path_guard_detects_literal_path_variants(self):
        for source in (
            'root = Path(__file__).resolve().parents[1] / "projects/work"',
            "root = ROOT / 'projects' / 'work'",
            'root = Path("projects/work")',
            'root = ROOT.joinpath("projects", "work")',
        ):
            self.assertTrue(project_path_literals(source), source)
        self.assertEqual(project_path_literals(
            'with tempfile.TemporaryDirectory() as tmp:\n    root = Path(tmp) / "synthetic"'), [])

    def test_project_phase_policy_explicitly_excludes_ci(self):
        policy = self.read(".agents/skills/storyboard-director/references/production-phase-validation.md")
        self.assertIn("CI 与媒体生成边界", policy)
        self.assertIn("P10—P14", policy)
        self.assertIn("不接入CI", policy)
        self.assertIn("手动辅助核验", policy)
        self.assertIn("production.py check", policy)
        self.assertNotIn("validate_project.py", policy)
        self.assertNotIn("validate_artifacts.py", policy)
        self.assertIn("CI 未运行也不构成阶段阻塞", policy)

    def test_phase_acceptance_depends_on_content_review_not_automated_checks(self):
        policy = self.read(".agents/skills/storyboard-director/references/production-phase-validation.md")
        screenplay = self.read(".agents/skills/screenplay-engine/SKILL.md")
        self.assertIn("机械检查通过不等于内容审查通过或用户验收", policy)
        self.assertIn("手动辅助核验不是阶段门禁", policy)
        # These are user decisions. The behavioral checks live with review and publication.
        for name, rights in {
            "six-stage-pipeline": ("AWAITING_USER_DECISION", "USER_ACCEPTED_QUALITY_RISK"),
            "roundtable": ("AI_ROLE_SIMULATION", "AWAITING_USER_DECISION"),
        }.items():
            self.assertIn(f"(references/{name}.md)", screenplay)
            method = self.read(f".agents/skills/screenplay-engine/references/{name}.md")
            for right in rights:
                self.assertIn(right, method)
                self.assertNotIn(right, screenplay)
        self.assertIn("(references/external-script.md)", screenplay)

    def test_screenplay_methods_do_not_require_ci(self):
        folder = ROOT / ".agents/skills/screenplay-engine"
        for path in folder.rglob("*.md"):
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"必须通过CI|CI通过后|GitHub Actions", str(path))


if __name__ == "__main__":
    unittest.main()
