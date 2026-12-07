import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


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

    def test_developer_tests_do_not_read_real_project_directories(self):
        forbidden_root_join = 'ROOT / "' + "projects/"
        forbidden_path_join = 'ROOT / Path("' + "projects/"
        for path in (ROOT / "tests").rglob("*.py"):
            source = path.read_text(encoding="utf-8")
            self.assertNotIn(forbidden_root_join, source, str(path))
            self.assertNotIn(forbidden_path_join, source, str(path))

    def test_project_phase_policy_explicitly_excludes_ci(self):
        policy = self.read(".agents/skills/ancient-text-to-drama/references/phase-validation-spec.md")
        self.assertIn("CI与创作阶段核验的边界", policy)
        self.assertIn("P0—P14", policy)
        self.assertIn("不接入CI", policy)
        self.assertIn("手动运行", policy)
        self.assertIn("CI未运行也不构成阶段阻塞", policy)

    def test_phase_acceptance_depends_on_content_review_not_automated_checks(self):
        workflow = self.read(".agents/skills/ancient-text-to-drama/references/workflow-anchors.md")
        skill = self.read(".agents/skills/ancient-text-to-drama/SKILL.md")
        self.assertIn("项目辅助核验结果不决定阶段是否", workflow)
        self.assertIn("不作为阶段门禁", workflow)
        self.assertIn("内容审查通过", skill)
        self.assertIn("不作为CI或阶段门禁", skill)

    def test_other_phase_skills_do_not_make_ci_or_automatic_checks_a_gate(self):
        screenplay = self.read(".agents/skills/ai-screenplay-development/SKILL.md")
        adaptation = self.read(".agents/skills/drama-adaptation-development/SKILL.md")
        research = self.read(".agents/skills/original-work-research/SKILL.md")
        self.assertIn("不属于CI或阶段必需门禁", "".join(screenplay.split()))
        self.assertIn("尚未完成内容审查", adaptation)
        self.assertIn("不以CI作为验收门禁", research)


if __name__ == "__main__":
    unittest.main()
