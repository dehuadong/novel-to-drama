"""Current skill-package validation tests; no legacy project layout dependency."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
from production_resources import index
from skill_validation import validate_skills


P11_HORIZONTAL_ENTRY_ANCHORS = {
    "acting-performance-design": "N2D-ENTRY-P11-ACT",
    "cinematography-design": "N2D-ENTRY-P11-CAM",
    "scene-blocking-design": "N2D-ENTRY-P11-BLOCK",
    "editing-and-transition-design": "N2D-ENTRY-P11-EDIT",
    "fight-scene-director": "N2D-ENTRY-P11-FIGHT",
    "visual-effects-design": "N2D-ENTRY-P11-VFX",
    "director-narrative-design": "N2D-ENTRY-P11-DIR",
}


def write_horizontal_skill_fixture(root: Path, missing=None):
    for slug, anchor in P11_HORIZONTAL_ENTRY_ANCHORS.items():
        skill = root / ".agents/skills" / slug
        skill.mkdir(parents=True, exist_ok=True)
        marker = "" if slug == missing else f"<!-- {anchor} -->\n"
        (skill / "SKILL.md").write_text(
            f"---\nname: {slug}\ndescription: horizontal test skill\n---\n{marker}",
            encoding="utf-8",
        )
    vertical = root / ".agents/skills/storyboard-development"
    vertical.mkdir(parents=True, exist_ok=True)
    (vertical / "SKILL.md").write_text(
        "---\nname: storyboard-development\ndescription: vertical P11 test skill\n---\n"
        "<!-- N2D-ENTRY-P11 -->\n",
        encoding="utf-8",
    )


class SkillValidationTests(unittest.TestCase):
    def test_phase_entry_resolves_once_in_the_registered_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_horizontal_skill_fixture(root)
            base = root / ".agents/skills"
            registry = base / "storyboard-director/references/resource-registry.json"
            registry.parent.mkdir(parents=True)
            row = dict(anchor="N2D-ENTRY-P11", heading="分镜", path="storyboard-development/SKILL.md")

            def check(rows, body):
                registry.write_text(json.dumps({"resources": rows}), encoding="utf-8")
                (base / row["path"]).write_text(
                    "---\nname: storyboard-development\ndescription: test\n---\n" + body,
                    encoding="utf-8")
                phase, = [c for c in validate_skills(root).checks if c.check_id == "SKILLS.PHASE_ENTRY"]
                return phase.status

            text = "# 分镜\n整场委托\n"
            self.assertEqual(check([], "# N2D-ENTRY-P11｜分镜\n整场委托\n"), "passed")
            self.assertEqual(check([row], text + "```md\n# 分镜\n```\n"), "passed")
            for rows, body in (([], text), ([row, row], text), ([row], text * 2),
                               ([dict(row, path="visual-effects-design/SKILL.md")], text),
                               ([row], text + "<!-- N2D-ENTRY-P11 -->\n")):
                self.assertEqual(check(rows, body), "failed")

    def test_skills_validator_detects_wrong_skill_name_and_missing_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / ".agents/skills/story-mining"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: wrong-name\ndescription: demo skill\n---\n", encoding="utf-8")
            report = validate_skills(root)
            failed = {c.check_id for c in report.checks if c.status == "failed"}
            self.assertIn("SKILLS.NAME.MATCH", failed)
            self.assertIn("SKILLS.PHASE_ENTRY", failed)

    def test_skills_validator_checks_all_horizontal_specialist_entries_without_changing_vertical_p11(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_horizontal_skill_fixture(root)
            report = validate_skills(root)
            specialist = [c for c in report.checks if c.check_id == "SKILLS.SPECIALIST_ENTRY"]
            self.assertEqual(len(P11_HORIZONTAL_ENTRY_ANCHORS), len(specialist))
            self.assertTrue(all(c.status == "passed" for c in specialist), report.markdown())
            vertical = [
                c for c in report.checks
                if c.check_id == "SKILLS.PHASE_ENTRY"
                and c.subject.endswith("storyboard-development/SKILL.md")
            ]
            self.assertEqual(1, len(vertical))
            self.assertEqual("passed", vertical[0].status)
            # The active task registry, not the retired Validator task table,
            # is the source of the vertical P11 chain.
            registered = index(ROOT,
                               "task-definitions.json", "tasks")
            vertical_tasks = [key for key in registered
                              if re.fullmatch(r"N2D-P11-T\d{2}", key)]
            self.assertEqual(
                [f"N2D-P11-T{i:02d}" for i in range(1, 7)],
                vertical_tasks,
            )

    def test_skills_validator_rejects_each_missing_horizontal_specialist_entry_independently(self):
        for missing_slug, missing_anchor in P11_HORIZONTAL_ENTRY_ANCHORS.items():
            with self.subTest(skill=missing_slug, anchor=missing_anchor):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    write_horizontal_skill_fixture(root, missing=missing_slug)
                    report = validate_skills(root)
                    specialist = [c for c in report.checks if c.check_id == "SKILLS.SPECIALIST_ENTRY"]
                    failed = [c for c in specialist if c.status == "failed"]
                    self.assertEqual(1, len(failed), report.markdown())
                    self.assertTrue(failed[0].subject.endswith(f"{missing_slug}/SKILL.md"))
                    self.assertIn(missing_anchor, failed[0].message)
                    self.assertEqual(len(P11_HORIZONTAL_ENTRY_ANCHORS) - 1, sum(c.status == "passed" for c in specialist))

    def test_skills_validator_rejects_duplicate_horizontal_specialist_entry_globally(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_horizontal_skill_fixture(root)
            duplicate = root / ".agents/skills/unrelated/references/duplicate.md"
            duplicate.parent.mkdir(parents=True)
            duplicate.write_text(
                f"<!-- {P11_HORIZONTAL_ENTRY_ANCHORS['acting-performance-design']} -->\n",
                encoding="utf-8",
            )
            report = validate_skills(root)
            failed = [
                c for c in report.checks
                if c.check_id == "SKILLS.SPECIALIST_ENTRY"
                and c.subject.endswith("acting-performance-design/SKILL.md")
                and c.status == "failed"
            ]
            self.assertEqual(1, len(failed))
            self.assertIn("未保持全技能树唯一", failed[0].message)

    def test_skills_validator_checks_frontmatter_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / ".agents/skills/demo"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: demo\ndescription: demo skill\n---\n[ref](references.md)\n", encoding="utf-8")
            (skill / "references.md").write_text("# ref\n", encoding="utf-8")
            report = validate_skills(root)
            self.assertEqual(report.errors, 0, report.markdown())

    def test_skill_anchor_references_do_not_count_as_duplicate_definitions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / ".agents/skills/original-work-research"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: original-work-research\ndescription: demo\n---\n"
                "### N2D-P1-T06：校勘\n"
                "T07 depends on N2D-P1-T06 and routes to N2D-P1-T07.\n",
                encoding="utf-8")
            report = validate_skills(root)
            duplicate_checks = [c for c in report.checks if c.check_id == "SKILLS.TASK_ANCHOR.UNIQUE"]
            self.assertEqual(1, len(duplicate_checks))
            self.assertEqual("passed", duplicate_checks[0].status)

    def test_skills_validator_accepts_explicit_custom_skills_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / "extension-packs"
            skill = skills / "story-mining"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\\nname: story-mining\\ndescription: custom directory fixture\\n---\\n"
                "<!-- N2D-ENTRY-P3 -->\\n<!-- N2D-ENTRY-P4 -->\\n",
                encoding="utf-8",
            )
            report = validate_skills(root, skills)
            self.assertFalse(any(c.check_id == "SKILLS.ROOT" and c.status == "failed" for c in report.checks))
            self.assertTrue(any(c.check_id == "SKILLS.ROOT" and c.status == "passed" for c in report.checks))


if __name__ == "__main__":
    unittest.main()
