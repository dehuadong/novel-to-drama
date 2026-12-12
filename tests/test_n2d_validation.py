import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from n2d_validation import TASKS, Validator, validate_skills




P11_HORIZONTAL_ENTRY_ANCHORS = {
    "acting-performance-design": "N2D-ENTRY-P11-ACT",
    "cinematography-design": "N2D-ENTRY-P11-CAM",
    "scene-blocking-design": "N2D-ENTRY-P11-BLOCK",
    "editing-and-transition-design": "N2D-ENTRY-P11-EDIT",
    "realistic-combat-design": "N2D-ENTRY-P11-REAL",
    "martial-combat-design": "N2D-ENTRY-P11-MARTIAL",
    "fantasy-combat-design": "N2D-ENTRY-P11-FANTASY",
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

def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


class ProjectValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "00-project").mkdir()
        table = "# workflow state\n\n| Phase | 状态 | 输入 | 产物 |\n|---|---|---|---|\n"
        table += "".join(f"| N2D-P{i} | {('accepted' if i == 0 else 'pending')} | — | — |\n" for i in range(15))
        (self.root / "00-project/workflow-state.md").write_text(table, encoding="utf-8")
        phases = {f"P{i}": {"status": "pending", "auto_validation_status": "not_run", "content_review_status": "not_started"} for i in range(15)}
        phases["P0"] = {"status": "accepted", "auto_validation_status": "passed", "content_review_status": "accepted", "review_conclusion": "通过", "reviewer": "author", "accepted_at": "2026-12-01"}
        write_json(self.root / "00-project/project-manifest.json", {
            "schema_version": "1.0.0", "project_id": "TEST-001", "work_title": "测试作品",
            "work_version": "unknown", "project_root": ".", "workflow_state": "00-project/workflow-state.md",
            "artifact_manifest": "00-project/artifact-manifest.json", "source_manifest": "00-project/source-manifest.json",
            "task_log": "00-project/task-log.json", "created_at": "2026-12-01", "updated_at": "2026-12-01", "phases": phases
        })
        write_json(self.root / "00-project/artifact-manifest.json", {"artifacts": [{
            "artifact_id": "A-P0-001", "artifact_type": "project_brief", "phase_anchor": "N2D-P0",
            "path": "00-project/project-brief.md", "version": "1.0", "status": "accepted",
            "source_refs": [], "depends_on": [], "updated_at": "2026-12-01"
        }]})
        write_json(self.root / "00-project/source-manifest.json", {"sources": []})
        write_json(self.root / "00-project/task-log.json", {"tasks": [
            {"task_anchor": f"N2D-P0-T{i:02d}", "status": "completed", "evidence": ["artifact:A-P0-001"]}
            for i in range(1, 6)
        ]})
        (self.root / "00-project/project-brief.md").write_text(
            "<!-- N2D-PHASE: N2D-P0 | artifact: 00-project/project-brief.md | status: accepted -->\n# Brief\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_p0_passes(self):
        report = Validator(self.root, "P0", "all").run()
        self.assertEqual(report.errors, 0, report.markdown())

    def test_unaccepted_upstream_blocks_phase(self):
        p = self.root / "00-project/project-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["phases"]["P1"] = {"status": "in_progress", "auto_validation_status": "not_run", "content_review_status": "not_started"}
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P1", "project").run()
        self.assertTrue(any(c.check_id == "P1.GATE.P0" and c.status == "passed" for c in report.checks))

    def test_missing_task_is_error(self):
        p = self.root / "00-project/task-log.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["tasks"].pop()
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P0", "project").run()
        self.assertTrue(any("TASK.UNIQUE.N2D-P0-T05" in c.check_id and c.status == "failed" for c in report.checks))

    def test_artifact_path_traversal_rejected(self):
        p = self.root / "00-project/artifact-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["artifacts"][0]["path"] = "../../outside.md"
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P0", "artifacts").run()
        self.assertTrue(any(c.check_id == "PATH.OUTSIDE_ROOT" for c in report.checks))

    def test_artifact_marker_phase_must_match_manifest(self):
        p = self.root / "00-project/artifact-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["artifacts"][0]["phase_anchor"] = "N2D-P0"
        (self.root / "00-project/project-brief.md").write_text("<!-- N2D-PHASE: N2D-P1 | artifact: 00-project/project-brief.md | status: accepted -->", encoding="utf-8")
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P0", "artifacts").run()
        self.assertTrue(any(c.check_id == "P0.ARTIFACT.MARKER" and c.status == "failed" for c in report.checks))

    def test_unregistered_source_reference_rejected(self):
        p = self.root / "00-project/artifact-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["artifacts"][0]["source_refs"] = ["SRC-MISSING"]
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P0", "artifacts").run()
        self.assertTrue(any(c.check_id == "P0.SOURCE_REF" and c.status == "failed" for c in report.checks))

    def test_accepted_requires_review_evidence(self):
        p = self.root / "00-project/project-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["phases"]["P0"].pop("reviewer")
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P0", "project").run()
        self.assertTrue(any(c.check_id == "P0.ACCEPTED.EVIDENCE" and c.status == "failed" for c in report.checks))

    def test_missing_dependency_rejected(self):
        p = self.root / "00-project/artifact-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["artifacts"][0]["depends_on"] = [{"artifact_id": "NO-SUCH", "version": "1"}]
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P0", "artifacts").run()
        self.assertTrue(any(c.check_id == "P0.DEPENDENCY" and c.status == "failed" for c in report.checks))

    def test_workflow_state_manifest_mismatch_rejected(self):
        p = self.root / "00-project/workflow-state.md"
        p.write_text("| Phase | 状态 |\n|---|---|\n| N2D-P0 | in_progress |\n", encoding="utf-8")
        report = Validator(self.root, "P0", "project").run()
        self.assertTrue(any(c.check_id == "P0.WORKFLOW_SYNC" and c.status == "failed" for c in report.checks))

    def test_p5_requires_accepted_p4_artifact(self):
        p = self.root / "00-project/artifact-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        p4 = dict(data["artifacts"][0])
        p4.update({"artifact_id": "A-P4-001", "artifact_type": "story_dossier", "phase_anchor": "N2D-P4", "status": "ready_for_review", "path": "00-project/project-brief.md"})
        p5 = dict(data["artifacts"][0])
        p5.update({"artifact_id": "A-P5-001", "artifact_type": "adaptation_dossier", "phase_anchor": "N2D-P5", "path": "00-project/project-brief.md", "depends_on": [{"artifact_id": "A-P4-001", "version": "1.0"}]})
        data["artifacts"] = [p4, p5]
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P5", "artifacts").run()
        self.assertTrue(any(c.check_id == "P5.P4.ACCEPTED_GATE" and c.status == "failed" for c in report.checks))

    def test_entry_checkpoint_does_not_require_future_task_completion(self):
        report = Validator(self.root, "P1", "project", "entry").run()
        self.assertEqual(report.errors, 0, report.markdown())

    def test_p4_story_dossier_requires_core_story_sections(self):
        p = self.root / "00-project/artifact-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        item = dict(data["artifacts"][0])
        item.update({"artifact_id": "A-P4-001", "artifact_type": "story_dossier", "phase_anchor": "N2D-P4", "status": "ready_for_review", "path": "00-project/p4-story.md"})
        data["artifacts"] = [item]
        p.write_text(json.dumps(data), encoding="utf-8")
        (self.root / "00-project/p4-story.md").write_text(
            """<!-- N2D-PHASE: N2D-P4 | artifact: 00-project/p4-story.md | status: ready_for_review -->
# Story
## 故事背景
## 人物及关系
## 完整故事梗概（按事件因果）
""",
            encoding="utf-8")
        report = Validator(self.root, "P4", "artifacts").run()
        self.assertTrue(any(c.check_id == "P4.STORY_DOSSIER.SECTIONS" and c.status == "failed" for c in report.checks))

    def test_p4_story_dossier_accepts_existing_dossier_section_layout(self):
        p = self.root / "00-project/artifact-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        item = dict(data["artifacts"][0])
        item.update({"artifact_id": "A-P4-002", "artifact_type": "independent_story_dossier", "phase_anchor": "N2D-P4", "status": "ready_for_review", "path": "00-project/p4-story.md"})
        data["artifacts"] = [item]
        p.write_text(json.dumps(data), encoding="utf-8")
        (self.root / "00-project/p4-story.md").write_text(
            """<!-- N2D-PHASE: N2D-P4 | artifact: 00-project/p4-story.md | status: ready_for_review -->
# Story
## 故事背景
## 人物及关系
## 完整故事梗概（按事件因果）
## 关键情节与原文定位
## 奇幻元素与规则边界
## 关联故事
""",
            encoding="utf-8")
        report = Validator(self.root, "P4", "artifacts").run()
        self.assertFalse(any(c.check_id == "P4.STORY_DOSSIER.SECTIONS" and c.status == "failed" for c in report.checks))

    def test_p4_execution_log_is_not_required_to_have_story_sections(self):
        p = self.root / "00-project/artifact-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        item = dict(data["artifacts"][0])
        item.update({"artifact_id": "A-P4-LOG", "artifact_type": "phase_execution_log", "phase_anchor": "N2D-P4", "status": "in_progress", "path": "00-project/p4-log.md"})
        data["artifacts"] = [item]
        p.write_text(json.dumps(data), encoding="utf-8")
        (self.root / "00-project/p4-log.md").write_text(
            "<!-- N2D-PHASE: N2D-P4 | artifact: 00-project/p4-log.md | status: in_progress -->\n# P4 execution log\n", encoding="utf-8")
        report = Validator(self.root, "P4", "artifacts").run()
        self.assertFalse(any(c.check_id == "P4.STORY_DOSSIER.SECTIONS" for c in report.checks))

    def test_phase_entry_requires_registered_upstream_artifact(self):
        report = Validator(self.root, "P4", "project", "entry").run()
        self.assertTrue(any(c.check_id == "P4.INPUT.P3.story_index" and c.status == "failed" for c in report.checks))

    def test_blocked_phase_requires_blocker_record(self):
        p = self.root / "00-project/project-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["phases"]["P1"] = {"status": "blocked", "auto_validation_status": "not_run", "content_review_status": "not_started"}
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P1", "project", "entry").run()
        self.assertTrue(any(c.check_id == "P1.BLOCKED.EVIDENCE" and c.status == "failed" for c in report.checks))

    def test_waiver_requires_approval_record(self):
        p = self.root / "00-project/project-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["phases"]["P1"] = {"status": "in_progress", "auto_validation_status": "waived", "content_review_status": "not_started"}
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P1", "project", "entry").run()
        self.assertTrue(any(c.check_id == "P1.WAIVER.EVIDENCE" and c.status == "failed" for c in report.checks))

    def test_skills_validator_detects_wrong_skill_name_and_missing_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / ".agents/skills/ancient-text-to-drama"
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
            self.assertEqual(
                [f"N2D-P11-T{i:02d}" for i in range(1, 6)],
                TASKS["P11"],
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
                    self.assertEqual(6, sum(c.status == "passed" for c in specialist))

    def test_skills_validator_rejects_duplicate_horizontal_specialist_entry_globally(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_horizontal_skill_fixture(root)
            duplicate = root / ".agents/skills/unrelated/references/duplicate.md"
            duplicate.parent.mkdir(parents=True)
            duplicate.write_text(
                f"<!-- {P11_HORIZONTAL_ENTRY_ANCHORS['acting-performance-design']} -->\\n",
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


    def test_p1_primary_working_text_bundle_accepts_unidentified_witness(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text_dir = root / "01-original-research/digital-witnesses/wuguo"
            text_dir.mkdir(parents=True)
            txt = text_dir / "第一回全文WUGUO.txt"
            txt.write_text("第一回 正文内容", encoding="utf-8")
            readme = text_dir / "README.md"
            readme_rel = readme.relative_to(root).as_posix()
            txt_rel = txt.relative_to(root).as_posix()
            readme.write_text(f"# 主工作文本索引\n\n{txt_rel}\n", encoding="utf-8")
            v = Validator(root, "P1", "all")
            v.artifacts = {"artifacts": [
                {"artifact_id": "A-BUNDLE", "artifact_type": "primary_working_text_bundle", "phase_anchor": "N2D-P1",
                 "path": readme_rel, "status": "ready_for_review", "coverage_status": "partial",
                 "expected_units": 40, "working_text_units": 1, "missing_units": ["第02—40回"],
                 "coverage_approval": {"approved_by": "author", "approved_at": "2026-12-01", "scope": "单回文本包验收测试"}},
                {"artifact_id": "A-CH01", "artifact_type": "working_text_chapter", "phase_anchor": "N2D-P1",
                 "path": txt_rel, "status": "ready_for_review"},
                {"artifact_id": "A-SOURCES", "artifact_type": "source_register", "phase_anchor": "N2D-P1",
                 "path": "source-register.md", "status": "ready_for_review"}
            ]}
            (root / "source-register.md").write_text("来源身份：unidentified digital witness", encoding="utf-8")
            v.validate_original_text_bundle()
            failed = [x for x in v.report.checks if x.status == "failed"]
            self.assertEqual([], failed, [x.message for x in failed])

    def test_p1_original_text_bundle_requires_real_indexed_txt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text_dir = root / "01-original-research/original-text/edition-a"
            text_dir.mkdir(parents=True)
            txt = text_dir / "chapter-01.txt"
            txt.write_text("第一回 正文内容", encoding="utf-8")
            readme = text_dir / "README.md"
            rel = txt.relative_to(root).as_posix()
            readme.write_text(f"# 原著正文索引\n\n{rel}\n", encoding="utf-8")
            v = Validator(root, "P1", "all")
            v.artifacts = {"artifacts": [
                {"artifact_id": "A-P1-TEXT", "artifact_type": "original_text_bundle", "phase_anchor": "N2D-P1",
                 "path": readme.relative_to(root).as_posix(), "status": "ready_for_review",
                 "coverage_status": "partial", "expected_units": 2, "transcribed_units": 1,
                 "missing_units": ["第02回"], "coverage_approval": {"approved_by": "author", "approved_at": "2026-12-01", "scope": "仅研究已取得的第一回"}},
                {"artifact_id": "A-P1-CH01", "artifact_type": "original_text_chapter", "phase_anchor": "N2D-P1",
                 "path": rel, "status": "ready_for_review"},
                {"artifact_id": "A-P1-SOURCES", "artifact_type": "source_register", "phase_anchor": "N2D-P1",
                 "path": "source-register.md", "status": "ready_for_review"}
            ]}
            (root / "source-register.md").write_text("sources", encoding="utf-8")
            v.validate_original_text_bundle()
            failed = [x for x in v.report.checks if x.status == "failed"]
            self.assertEqual([], failed, [x.message for x in failed])

    def test_p1_text_derivatives_do_not_inflate_chapter_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text_dir = root / "01-original-research/original-text/edition-a"
            source_dir = text_dir / "source-text"
            normalized_dir = text_dir / "normalized"
            translation_dir = text_dir / "modern-translation"
            for directory in (source_dir, normalized_dir, translation_dir):
                directory.mkdir(parents=True)
            source = source_dir / "chapter-01.txt"
            normalized = normalized_dir / "chapter-01.txt"
            translation = translation_dir / "chapter-01.txt"
            source.write_text("原始来源转录：繁體古文", encoding="utf-8")
            normalized.write_text("规范阅读文本：简体古文。", encoding="utf-8")
            translation.write_text("现代汉语译文。", encoding="utf-8")
            readme = text_dir / "README.md"
            paths = [p.relative_to(root).as_posix() for p in (source, normalized, translation)]
            readme_rel = readme.relative_to(root).as_posix()
            source_register = root / "source-register.md"
            readme.write_text(
                f"<!-- N2D-PHASE: N2D-P1 | artifact: {readme_rel} | status: ready_for_review -->\n"
                "# 原著正文索引\n\n" + "\n".join(paths) + "\n", encoding="utf-8")
            source_register.write_text(
                f"<!-- N2D-PHASE: N2D-P1 | artifact: source-register.md | status: ready_for_review -->\n来源登记", encoding="utf-8")
            v = Validator(root, "P1", "all")
            v.sources = {"sources": []}
            common = {"phase_anchor": "N2D-P1", "status": "ready_for_review",
                      "version": "v1", "source_refs": [], "depends_on": [], "updated_at": "2026-12-01"}
            v.artifacts = {"artifacts": [
                dict(common, artifact_id="A-BUNDLE", artifact_type="original_text_bundle", path=readme_rel,
                     coverage_status="complete", expected_units=1, transcribed_units=1, missing_units=[]),
                dict(common, artifact_id="A-CH01", artifact_type="original_text_chapter", path=paths[0]),
                dict(common, artifact_id="A-NORMALIZED", artifact_type="text_derivative", derivative_kind="normalized", path=paths[1]),
                dict(common, artifact_id="A-TRANSLATION", artifact_type="text_derivative", derivative_kind="modern_translation", path=paths[2]),
                dict(common, artifact_id="A-SOURCES", artifact_type="source_register", path="source-register.md")
            ]}
            v.validate_original_text_bundle()
            v.validate_artifacts()
            failed = [x for x in v.report.checks if x.status == "failed"]
            self.assertEqual([], failed, [x.message for x in failed])

    def test_p1_original_text_bundle_rejects_empty_or_unindexed_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text_dir = root / "original-text"
            text_dir.mkdir()
            txt = text_dir / "chapter-01.txt"
            txt.write_text("", encoding="utf-8")
            readme = text_dir / "README.md"
            readme.write_text("# Index\n", encoding="utf-8")
            v = Validator(root, "P1", "all")
            v.artifacts = {"artifacts": [
                {"artifact_id": "A-BUNDLE", "artifact_type": "original_text_bundle", "phase_anchor": "N2D-P1",
                 "path": "original-text/README.md", "status": "ready_for_review",
                 "coverage_status": "partial", "expected_units": 2, "transcribed_units": 1,
                 "missing_units": ["第02回"], "coverage_approval": {"approved_by": "author", "approved_at": "2026-12-01", "scope": "仅研究已取得的第一回"}},
                {"artifact_id": "A-CH01", "artifact_type": "original_text_chapter", "phase_anchor": "N2D-P1",
                 "path": "original-text/chapter-01.txt", "status": "ready_for_review"},
                {"artifact_id": "A-SRC", "artifact_type": "source_register", "phase_anchor": "N2D-P1",
                 "path": "source-register.md", "status": "ready_for_review"}
            ]}
            (root / "source-register.md").write_text("sources", encoding="utf-8")
            v.validate_original_text_bundle()
            failed = {x.check_id for x in v.report.checks if x.status == "failed"}
            self.assertIn("P1.ORIGINAL_TEXT_FILES.NONEMPTY", failed)
            self.assertIn("P1.ORIGINAL_TEXT_FILES.INDEXED", failed)

    def test_p2_entry_requires_p1_original_text_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "00-project").mkdir()
            (root / "00-project/workflow-state.md").write_text(
                "| Phase | 状态 |\n|---|---|\n| N2D-P1 | accepted |\n| N2D-P2 | pending |\n", encoding="utf-8")
            (root / "00-project/project-manifest.json").write_text(json.dumps({
                "schema_version": "1.0.0", "project_id": "TEST-P2", "work_title": "测试",
                "work_version": "v1", "project_root": ".", "workflow_state": "00-project/workflow-state.md",
                "artifact_manifest": "00-project/artifact-manifest.json", "source_manifest": "00-project/source-manifest.json",
                "task_log": "00-project/task-log.json", "created_at": "2026-12-01", "updated_at": "2026-12-01",
                "phases": {
                    "P1": {"status": "accepted", "auto_validation_status": "passed", "content_review_status": "accepted",
                           "review_conclusion": "正文包已验收", "reviewer": "author", "accepted_at": "2026-12-01",
                           "acceptance_gates": {"research_baseline": {"source_register_waiver": {
                               "status": "waived", "waiver_reason": "用户明确不制作独立来源登记",
                               "waiver_approved_by": "user", "waived_at": "2026-12-01"}}}},
                    "P2": {"status": "pending", "auto_validation_status": "not_run", "content_review_status": "not_started"}
                }
            }), encoding="utf-8")
            (root / "00-project/artifact-manifest.json").write_text(json.dumps({"artifacts": [
                {"artifact_id": "A-SOURCE", "artifact_type": "source_register", "phase_anchor": "N2D-P1",
                 "path": "source-register.md", "status": "accepted"},
            ]}), encoding="utf-8")
            (root / "00-project/source-manifest.json").write_text(json.dumps({"sources": []}), encoding="utf-8")
            (root / "00-project/task-log.json").write_text(json.dumps({"tasks": []}), encoding="utf-8")
            (root / "source-register.md").write_text("sources", encoding="utf-8")
            report = Validator(root, "P2", "project", "entry").run()
            self.assertFalse(any(x.check_id == "P2.INPUT.P1.source_register" for x in report.checks))
            self.assertTrue(any(x.check_id == "P2.INPUT.P1.edited_text_bundle" and x.status == "failed" for x in report.checks))


    def test_p1_edited_text_candidate_validates_full_text_and_chapters(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "01-original-research/authoritative-text/test-edition"
            chapters = package / "chapters"
            chapters.mkdir(parents=True)
            texts = ["## 第一回\n正文甲", "## 第二回\n正文乙"]
            rels = []
            for i, body in enumerate(texts, 1):
                path = chapters / f"第{i}回.txt"
                path.write_text(body, encoding="utf-8")
                rels.append(path.relative_to(root).as_posix())
            full = package / "全本.txt"
            full.write_text("\n\n".join(texts), encoding="utf-8")
            full_rel = full.relative_to(root).as_posix()
            readme = package / "README.md"
            readme.write_text("\n".join(rels + [full_rel]), encoding="utf-8")
            v = Validator(root, "P1", "all", "candidate")
            v.artifacts = {"artifacts": [
                {"artifact_id": "A-BUNDLE", "artifact_type": "edited_text_bundle", "phase_anchor": "N2D-P1",
                 "path": readme.relative_to(root).as_posix(), "status": "in_progress", "edition_id": "TEST-EDITION",
                 "version": "0.1.0", "expected_units": 2, "chapters_dir": "chapters", "full_text_path": full_rel,
                 "base_source_refs": ["SRC-001"]},
                *[{"artifact_id": f"A-CH{i}", "artifact_type": "edited_text_chapter", "phase_anchor": "N2D-P1", "path": rel} for i, rel in enumerate(rels, 1)],
                {"artifact_id": "A-FULL", "artifact_type": "edited_text_full_text", "phase_anchor": "N2D-P1", "path": full_rel}
            ]}
            v.validate_edited_text_bundle(require_ready=False)
            failed = [x for x in v.report.checks if x.status == "failed"]
            self.assertEqual([], failed, [x.message for x in failed])

    def test_p1_edited_text_candidate_detects_full_text_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "edition"
            chapters = package / "chapters"
            chapters.mkdir(parents=True)
            chapter = chapters / "第一回.txt"
            chapter.write_text("正文", encoding="utf-8")
            full = package / "全本.txt"
            full.write_text("不一致", encoding="utf-8")
            readme = package / "README.md"
            readme.write_text("edition/chapters/第一回.txt\nedition/全本.txt", encoding="utf-8")
            v = Validator(root, "P1", "all", "candidate")
            v.artifacts = {"artifacts": [
                {"artifact_id": "A-BUNDLE", "artifact_type": "edited_text_bundle", "phase_anchor": "N2D-P1",
                 "path": "edition/README.md", "status": "in_progress", "edition_id": "TEST", "version": "0.1",
                 "expected_units": 1, "chapters_dir": "chapters", "full_text_path": "edition/全本.txt", "base_source_refs": ["SRC-001"]},
                {"artifact_id": "A-CH1", "artifact_type": "edited_text_chapter", "phase_anchor": "N2D-P1", "path": "edition/chapters/第一回.txt"},
                {"artifact_id": "A-FULL", "artifact_type": "edited_text_full_text", "phase_anchor": "N2D-P1", "path": "edition/全本.txt"}
            ]}
            v.validate_edited_text_bundle(require_ready=False)
            self.assertTrue(any(x.check_id == "P1.EDITED_TEXT.FULL_MATCH" and x.status == "failed" for x in v.report.checks))
    def test_p1_cannot_be_accepted_without_frozen_edition(self):
        p = self.root / "00-project/project-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["phases"]["P1"] = {
            "status": "accepted", "auto_validation_status": "passed", "content_review_status": "accepted",
            "review_conclusion": "通过", "reviewer": "author", "accepted_at": "2026-12-01",
            "acceptance_gates": {
                "research_baseline": {"status": "accepted"},
                "formal_edition": {"status": "pending"}
            }
        }
        p.write_text(json.dumps(data), encoding="utf-8")
        report = Validator(self.root, "P1", "project").run()
        self.assertTrue(any(c.check_id == "P1.ACCEPTED.FROZEN_EDITION" and c.status == "failed" for c in report.checks))

    def test_p1_accepts_user_approved_source_register_waiver(self):
        p = self.root / "00-project/project-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["phases"]["P1"] = {
            "status": "accepted", "auto_validation_status": "passed", "content_review_status": "accepted",
            "review_conclusion": "通过", "reviewer": "user", "accepted_at": "2026-12-03",
            "acceptance_gates": {
                "research_baseline": {
                    "status": "accepted",
                    "source_register_waiver": {
                        "status": "waived", "waiver_reason": "用户明确要求不制作独立来源登记交付物；实际使用来源按需在正文研究记录中引用。",
                        "waiver_approved_by": "user", "waived_at": "2026-12-03"
                    }
                },
                "formal_edition": {"status": "accepted"}
            }
        }
        p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        wf = self.root / "00-project/workflow-state.md"
        wf.write_text(wf.read_text(encoding="utf-8").replace("| N2D-P1 | pending |", "| N2D-P1 | accepted |"), encoding="utf-8")
        write_json(self.root / "00-project/artifact-manifest.json", {"artifacts": [
            {"artifact_id": "A-P1-WUGUO", "artifact_type": "original_text_bundle", "phase_anchor": "N2D-P1",
             "path": "00-project/project-brief.md", "version": "1.0", "status": "accepted",
             "source_refs": [], "depends_on": [], "updated_at": "2026-12-03"},
            {"artifact_id": "A-P1-EDITION", "artifact_type": "edited_text_bundle", "phase_anchor": "N2D-P1",
             "path": "00-project/project-brief.md", "version": "0.1.3", "status": "accepted",
             "edition_id": "TEST-EDITION", "frozen": True, "frozen_at": "2026-12-03", "freeze_sha256": "a" * 64,
             "source_refs": [], "depends_on": [], "updated_at": "2026-12-03"}
        ]})
        v = Validator(self.root, "P1", "project")
        v.load()
        v.validate_phases()
        check = next(c for c in v.report.checks if c.check_id == "P1.ACCEPTED.FROZEN_EDITION")
        self.assertEqual("passed", check.status, check.message)

    def test_p2_entry_rejects_accepted_but_unfrozen_edited_text(self):
        p = self.root / "00-project/project-manifest.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["phases"]["P1"] = {
            "status": "accepted", "auto_validation_status": "passed", "content_review_status": "accepted",
            "review_conclusion": "通过", "reviewer": "author", "accepted_at": "2026-12-01",
            "acceptance_gates": {
                "research_baseline": {"status": "accepted"},
                "formal_edition": {"status": "accepted"}
            }
        }
        data["phases"]["P2"] = {"status": "pending", "auto_validation_status": "not_run", "content_review_status": "not_started"}
        p.write_text(json.dumps(data), encoding="utf-8")
        a = self.root / "00-project/artifact-manifest.json"
        artifacts = [
            {"artifact_id": "A-P1-SOURCE", "artifact_type": "source_register", "phase_anchor": "N2D-P1",
             "path": "00-project/project-brief.md", "version": "1.0", "status": "accepted",
             "source_refs": [], "depends_on": [], "updated_at": "2026-12-01"},
            {"artifact_id": "A-P1-EDITION", "artifact_type": "edited_text_bundle", "phase_anchor": "N2D-P1",
             "path": "00-project/project-brief.md", "version": "1.0", "edition_id": "EDITION-1", "frozen": False,
             "source_refs": [], "depends_on": [], "updated_at": "2026-12-01"}
        ]
        write_json(a, {"artifacts": artifacts})
        report = Validator(self.root, "P2", "project", "entry").run()
        self.assertTrue(any(c.check_id == "P2.INPUT.P1.edited_text_bundle" and c.status == "failed" for c in report.checks))

    def test_p1_review_requires_edition_apparatus_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "edition"
            chapters = package / "chapters"
            chapters.mkdir(parents=True)
            (chapters / "第一回.txt").write_text("正文", encoding="utf-8")
            (package / "全本.txt").write_text("正文", encoding="utf-8")
            (package / "README.md").write_text(
                "edition/chapters/第一回.txt\nedition/全本.txt\n",
                encoding="utf-8")
            v = Validator(root, "P1", "all", "delivery")
            v.artifacts = {"artifacts": [
                {"artifact_id": "A-BUNDLE", "artifact_type": "edited_text_bundle", "phase_anchor": "N2D-P1",
                 "path": "edition/README.md", "status": "ready_for_review", "edition_id": "TEST", "version": "1.0",
                 "expected_units": 1, "chapters_dir": "chapters", "full_text_path": "edition/全本.txt", "base_source_refs": ["SRC-001"],
                 "chapter_order": ["第一回.txt"]},
                {"artifact_id": "A-CH1", "artifact_type": "edited_text_chapter", "phase_anchor": "N2D-P1", "path": "edition/chapters/第一回.txt"},
                {"artifact_id": "A-FULL", "artifact_type": "edited_text_full_text", "phase_anchor": "N2D-P1", "path": "edition/全本.txt"}
            ]}
            v.validate_edited_text_bundle(require_ready=True)
            self.assertTrue(any(c.check_id == "P1.EDITED_TEXT.APPARATUS_FILES" and c.status == "failed" for c in v.report.checks))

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

class P11TaskLogContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.validator = Validator(self.root, "P11", "project", "entry")
        self.validator.manifest = {"phases": {"P11": {"status": "pending"}}}

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self):
        return [
            {"task_anchor": f"N2D-P11-T{i:02d}", "status": "not_started", "evidence": []}
            for i in range(1, 6)
        ]

    def test_p11_validator_requires_exactly_five_vertical_tasks(self):
        self.assertEqual(
            [f"N2D-P11-T{i:02d}" for i in range(1, 6)],
            TASKS["P11"],
        )

    def test_p11_t05_present_with_valid_state_passes(self):
        self.validator.tasks = {"tasks": self.rows()}
        self.validator.validate_tasks()
        self.assertEqual([], [c for c in self.validator.report.checks if c.status == "failed"])

    def test_p11_missing_t05_is_rejected(self):
        self.validator.tasks = {"tasks": self.rows()[:4]}
        self.validator.validate_tasks()
        self.assertTrue(any(
            c.check_id == "P11.TASK.UNIQUE.N2D-P11-T05" and c.status == "failed"
            for c in self.validator.report.checks
        ))

    def test_p11_duplicate_t05_is_rejected(self):
        rows = self.rows()
        rows.append(dict(rows[-1]))
        self.validator.tasks = {"tasks": rows}
        self.validator.validate_tasks()
        self.assertTrue(any(
            c.check_id == "P11.TASK.UNIQUE.N2D-P11-T05" and c.status == "failed"
            for c in self.validator.report.checks
        ))

    def test_completed_t05_requires_evidence(self):
        rows = self.rows()
        rows[-1]["status"] = "completed"
        self.validator.tasks = {"tasks": rows}
        self.validator.validate_tasks()
        self.assertTrue(any(
            c.check_id == "P11.TASK.EVIDENCE.N2D-P11-T05" and c.status == "failed"
            for c in self.validator.report.checks
        ))

    def test_horizontal_specialist_tasks_are_not_vertical_requirements(self):
        self.assertEqual(5, len(TASKS["P11"]))
        self.assertFalse(any("-ACT-" in task for task in TASKS["P11"]))
        rows = self.rows()
        rows.append({"task_anchor": "N2D-P11-ACT-T01", "status": "not_started", "evidence": []})
        self.validator.tasks = {"tasks": rows}
        self.validator.validate_tasks()
        self.assertEqual([], [c for c in self.validator.report.checks if c.status == "failed"])

    def test_project_template_has_each_vertical_p11_task_once(self):
        template_path = ROOT / "project-template/00-project/task-log.json"
        data = json.loads(template_path.read_text(encoding="utf-8"))
        anchors = [row.get("task_anchor") for row in data["tasks"]]
        for task in TASKS["P11"]:
            self.assertEqual(1, anchors.count(task), task)
        self.assertFalse(any(
            isinstance(anchor, str) and anchor.startswith("N2D-P11-") and "-ACT-" in anchor
            for anchor in anchors
        ))


class PromptPhaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.v = Validator(self.root, "P10", "all", "entry")
        self.v.manifest = {"phases": {"P9": {"status": "accepted"}, "P10": {"status": "pending", "authorization": "user", "input_artifacts": ["A-P9"]}}}
        (self.root / "script.md").write_text("正式剧本", encoding="utf-8")
        self.v.artifacts = {"artifacts": [{"artifact_id": "A-P9", "artifact_type": "screenplay", "phase_anchor": "N2D-P9", "path": "script.md", "status": "accepted", "version": "1"}]}

    def tearDown(self):
        self.tmp.cleanup()

    def test_p10_entry_valid(self):
        self.v.validate_phase_inputs()
        self.assertEqual(self.v.report.errors, 0)

    def test_p10_missing_authorization(self):
        self.v.manifest["phases"]["P10"].pop("authorization")
        self.v.validate_phase_inputs()
        self.assertTrue(any(c.check_id == "P10.AUTHORIZED_INPUTS" and c.status == "failed" for c in self.v.report.checks))

    def test_p10_missing_script(self):
        (self.root / "script.md").unlink()
        self.v.validate_phase_inputs()
        self.assertGreater(self.v.report.errors, 0)

    def test_p11_missing_accepted_asset_library(self):
        self.v.phase = "P11"
        self.v.validate_phase_inputs()
        self.assertTrue(any(c.check_id == "P11.INPUT.P10" and c.status == "failed" for c in self.v.report.checks))

    def test_p10_delivery_requires_core_output(self):
        self.v.checkpoint = "delivery"
        self.v.validate_prompt_delivery()
        self.assertTrue(any(c.check_id == "P10.OUTPUT.REQUIRED" and c.status == "failed" for c in self.v.report.checks))

    def test_p10_delivery_requires_completed_tasks(self):
        self.v.checkpoint = "delivery"
        self.v.tasks = {"tasks": [{"task_anchor": f"N2D-P10-T{i:02d}", "status": "pending"} for i in range(1, 6)]}
        self.v.validate_tasks()
        self.assertEqual(5, self.v.report.errors)

    def test_p10_marker_and_dependency(self):
        a = {"artifact_id": "A-P10", "artifact_type": "visual_asset_prompt_library", "phase_anchor": "N2D-P10", "path": "assets.md", "status": "ready_for_review", "version": "1", "source_refs": [], "depends_on": [{"artifact_id": "A-P9", "version": "1"}], "updated_at": "2026-12-05"}
        self.v.artifacts["artifacts"].append(a)
        (self.root / "assets.md").write_text("<!-- N2D-PHASE: N2D-P10 | artifact: assets.md | status: ready_for_review -->\n# Assets", encoding="utf-8")
        self.v.validate_prompt_delivery()
        self.v.validate_artifacts()
        self.assertEqual(0, self.v.report.errors, self.v.report.markdown())
        a["depends_on"][0]["version"] = "old"
        self.v.validate_artifacts()
        self.assertTrue(any(c.check_id == "P10.DEPENDENCY.VERSION" and c.status == "failed" for c in self.v.report.checks))


if __name__ == "__main__":
    unittest.main()
