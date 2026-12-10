import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from n2d_core import ConfigError, initialize, load_config
from n2d_project import query
from n2d_workflow import (
    confirm_phase, register_artifact, resume_task, set_task_status,
    submit_phase, suspend_task, workflow_status,
)


class WorkflowStateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = self.root / "任意配置名.json"
        self.script = self.root / "script.md"
        self.script.write_text("剧本输入", encoding="utf-8")
        self.data = {
            "schema_version": 1, "project_id": "workflow-test", "title": "Workflow test",
            "root": ".", "parts": {"production": {
                "state_path": "control/production-state.json",
                "output_paths": {"assets": "../must-not-be-used"}
            }},
            "inputs": {"script_ref": {"path": "script.md", "revision": "r1"},
                       "workline": "line-a", "scope": "range-01"}
        }
        initialize(self.config, self.data, apply=True)

    def state(self):
        data, root = load_config(self.config)
        return json.loads((root / data["parts"]["production"]["state_path"]).read_text(encoding="utf-8"))

    def write_asset_source(self, relative_path, record_id, payload=None):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = payload or {"id": record_id, "kind": "asset"}
        path.write_text("\n".join([
            f"<!-- N2D-RECORD: {record_id} -->", "", "```json",
            json.dumps(payload, ensure_ascii=False), "```", ""
        ]), encoding="utf-8")
        return path

    def write_storyboard_source(self, relative_path, board_id="BOARD-001", uses=None):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "id": board_id, "kind": "storyboard", "schema_version": 1,
            "scope": {"project": "workflow-test", "workline": "line-a"},
            "uses": uses or [],
            "scenes": [{"id": "SCENE-001"}],
            "beats": [{"id": "BEAT-001", "scene_ref": "SCENE-001",
                       "script_refs": ["script:scene:001"], "narrative_function": "advance"}],
            "actions": [],
            "shots": [{"id": "SHOT-001", "scene_ref": "SCENE-001", "beat_refs": ["BEAT-001"],
                       "camera": {"world_direction": "toward-door"}, "state_event_refs": []}],
            "phases": [{"id": "PHASE-001", "shot_refs": ["SHOT-001"]}],
            "instances": [], "state_events": [],
            "panels": [{"id": "PANEL-001", "source_refs": [{"kind": "shot", "id": "SHOT-001"}],
                        "selection_kind": "production"}]
        }
        path.write_text("\n".join([f"<!-- N2D-RECORD: {board_id} -->", "", "```json",
                                    json.dumps(payload, ensure_ascii=False), "```", ""]),
                        encoding="utf-8")
        return path, payload

    def complete_tasks(self, phase):
        for number in range(1, 6):
            set_task_status(self.config, f"N2D-{phase}-T{number:02d}", "completed")

    def test_p0_drops_phase_output_paths_and_creates_workflow_state(self):
        stored = json.loads(self.config.read_text(encoding="utf-8"))
        self.assertNotIn("output_paths", stored["parts"]["production"])
        state = self.state()
        self.assertEqual(state["workflow"], {"tasks": {}, "suspensions": [], "phase_handoffs": {}})
        self.assertFalse((self.root / "must-not-be-used").exists())

    def test_local_recovery_confirmation_is_version_bound(self):
        from n2d_workflow import confirm_recovery_artifacts
        aid = "A-P10-RECOVERY"
        task = "N2D-P12-T03"
        owner = "N2D-P10-T03"
        target = self.root / "recovery.md"
        set_task_status(self.config, task, "in_progress")
        suspend_task(self.config, task, owner, "missing asset", "local review", "segment",
                     recovery_refs=[aid])
        target.write_text('<!-- N2D-RECORD: CHAR-R -->\n\n```json\n{"id":"CHAR-R","kind":"asset"}\n```\n', encoding="utf-8")
        register_artifact(self.config, aid, "P10", "recovery.md", "r1", "asset_supplement",
                          "line-a", owner_task=owner, range_id="range-01")
        set_task_status(self.config, owner, "completed")
        with self.assertRaises(Exception) as caught:
            resume_task(self.config, task, True)
        self.assertEqual(caught.exception.code, "RECOVERY_ARTIFACT_NOT_ACCEPTED")
        confirm_recovery_artifacts(self.config, task, "用户确认指定资产r1")
        target.write_text(target.read_text(encoding="utf-8") + "\nupdated\n", encoding="utf-8")
        register_artifact(self.config, aid, "P10", "recovery.md", "r2", "asset_supplement",
                          "line-a", owner_task=owner, range_id="range-01")
        with self.assertRaises(Exception) as caught:
            resume_task(self.config, task, True)
        self.assertEqual(caught.exception.code, "RECOVERY_ARTIFACT_NOT_ACCEPTED")
        confirm_recovery_artifacts(self.config, task, "用户确认指定资产r2")
        resume_task(self.config, task, True)
        self.assertNotIn("P10::line-a::range-01", self.state()["workflow"]["phase_handoffs"])
        self.assertEqual(self.state()["artifacts"][0]["status"], "draft")

    def test_shared_owner_recovery(self):
        from n2d_workflow import confirm_recovery_artifacts
        aid, task, owner = "A-P10-SHARED", "N2D-P12-T03", "N2D-P10-T03"
        self.write_asset_source("shared.md", "CHAR-SHARED")
        register_artifact(self.config, aid, "P10", "shared.md", "r1", "asset_supplement",
                          "line-b", owner_task=owner, range_id="range-01", shared_with=["line-a"])
        set_task_status(self.config, task, "in_progress")
        with self.assertRaises(ConfigError) as caught:
            suspend_task(self.config, task, owner, "asset", "review", "segment",
                         recovery_refs=[aid], recovery_workline="line-c")
        self.assertEqual(caught.exception.code, "RECOVERY_TARGET_NOT_SHARED_IN_SCOPE")
        suspend_task(self.config, task, owner, "asset", "review", "segment",
                     recovery_refs=[aid], recovery_workline="line-b", require_local_confirmation=True)
        set_task_status(self.config, owner, "completed")
        with self.assertRaises(ConfigError) as caught:
            resume_task(self.config, task, True)
        self.assertEqual(caught.exception.code, "RECOVERY_TASK_NOT_COMPLETED")
        set_task_status(self.config, owner, "completed", workline="line-b")
        confirm_recovery_artifacts(self.config, task, "shared asset confirmed")
        result = resume_task(self.config, task, True)
        self.assertEqual(result["result"]["workline"], "line-a")
        self.assertEqual(result["result"]["resume_locator"], "segment")
        suspend_task(self.config, task, owner, "asset", "review", "segment",
                     recovery_refs=[aid], recovery_workline="line-b", require_local_confirmation=True)
        set_task_status(self.config, owner, "completed", workline="line-b")
        confirm_recovery_artifacts(self.config, task, "shared asset confirmed")
        register_artifact(self.config, aid, "P10", "shared.md", "r2", "asset_supplement",
                          "line-b", owner_task=owner, range_id="range-01", shared_with=[])
        for operation in (lambda: confirm_recovery_artifacts(self.config, task, "revoked"),
                          lambda: resume_task(self.config, task, True)):
            with self.assertRaises(ConfigError) as caught:
                operation()
            self.assertEqual(caught.exception.code, "RECOVERY_TARGET_NOT_SHARED_IN_SCOPE")

    def test_recovery_target_scope_isolation(self):
        from n2d_workflow import confirm_recovery_artifacts
        task, owner = "N2D-P12-T03", "N2D-P10-T03"
        for aid, line in (("A-P10-TARGET", "line-a"), ("A-P10-OTHER", "line-a"), ("A-P10-FOREIGN", "line-b")):
            self.write_asset_source(aid + ".md", aid)
            register_artifact(self.config, aid, "P10", aid + ".md", "r1",
                              "asset_supplement", line, owner_task=owner, range_id="range-01")
        set_task_status(self.config, task, "in_progress")
        suspend_task(self.config, task, owner, "asset", "review", "segment", recovery_refs=["A-P10-TARGET"])
        set_task_status(self.config, owner, "completed")
        self.write_asset_source("A-P10-OTHER.md", "A-P10-OTHER", {"id": "A-P10-OTHER", "kind": "asset", "aliases": ["changed"]})
        self.write_asset_source("A-P10-FOREIGN.md", "A-P10-FOREIGN", {"id": "A-P10-FOREIGN", "kind": "asset", "aliases": ["changed"]})
        confirm_recovery_artifacts(self.config, task, "确认目标资产")
        resume_task(self.config, task, True)
        set_task_status(self.config, task, "in_progress")
        suspend_task(self.config, task, owner, "asset", "review", "segment", recovery_refs=["A-P10-FOREIGN"])
        with self.assertRaises(ConfigError) as caught:
            resume_task(self.config, task, True)
        self.assertEqual(caught.exception.code, "RECOVERY_TASK_COMPLETION_STALE")
        set_task_status(self.config, owner, "completed")
        with self.assertRaises(ConfigError) as caught:
            confirm_recovery_artifacts(self.config, task, "wrong scope")
        self.assertEqual(caught.exception.code, "RECOVERY_TARGET_NOT_REGISTERED_IN_SCOPE")
        with self.assertRaises(ConfigError) as caught:
            resume_task(self.config, task, True)
        self.assertEqual(caught.exception.code, "RECOVERY_TARGET_NOT_REGISTERED_IN_SCOPE")

    def test_professional_review_is_version_bound(self):
        from n2d_workflow import confirm_recovery_artifacts
        aid, task, owner = "A-P10-REVIEW", "N2D-P12-T03", "N2D-P10-T03"
        set_task_status(self.config, task, "in_progress")
        suspend_task(self.config, task, owner, "asset", "review", "segment", recovery_refs=[aid])
        self.write_asset_source("review-asset.md", "CHAR-REVIEW")
        register_artifact(self.config, aid, "P10", "review-asset.md", "r1", "asset_supplement",
                          "line-a", owner_task=owner, range_id="range-01")
        set_task_status(self.config, owner, "completed")
        confirm_recovery_artifacts(self.config, task, "professional review", review_only=True)
        register_artifact(self.config, aid, "P10", "review-asset.md", "r2", "asset_supplement",
                          "line-a", owner_task=owner, range_id="range-01")
        with self.assertRaises(ConfigError) as caught:
            resume_task(self.config, task, True)
        self.assertEqual(caught.exception.code, "RECOVERY_ARTIFACT_NOT_ACCEPTED")
        confirm_recovery_artifacts(self.config, task, "updated professional review", review_only=True)
        resume_task(self.config, task, True)
        self.assertNotIn("P10::line-a::range-01", self.state()["workflow"]["phase_handoffs"])

    def test_required_local_confirmation_even_for_accepted_version(self):
        from n2d_workflow import confirm_recovery_artifacts
        aid, task, owner = "A-P10-CONFIRM", "N2D-P12-T03", "N2D-P10-T03"
        self.write_asset_source("confirm.md", "CHAR-CONFIRM")
        register_artifact(self.config, aid, "P10", "confirm.md", "r1", "asset_supplement",
                          "line-a", owner_task=owner, range_id="range-01")
        self.complete_tasks("P10")
        (self.root / "review.md").write_text("review", encoding="utf-8")
        submit_phase(self.config, "P10", "review.md", [aid])
        confirm_phase(self.config, "P10", "accepted", "previous acceptance")
        set_task_status(self.config, task, "in_progress")
        suspend_task(self.config, task, owner, "review", "explicit confirmation", "segment",
                     recovery_refs=[aid], require_local_confirmation=True)
        set_task_status(self.config, owner, "completed")
        with self.assertRaises(ConfigError) as caught:
            resume_task(self.config, task, True)
        self.assertEqual(caught.exception.code, "RECOVERY_LOCAL_CONFIRMATION_REQUIRED")
        confirm_recovery_artifacts(self.config, task, "professional review only", review_only=True)
        with self.assertRaises(ConfigError) as caught:
            resume_task(self.config, task, True)
        self.assertEqual(caught.exception.code, "RECOVERY_LOCAL_CONFIRMATION_REQUIRED")
        confirm_recovery_artifacts(self.config, task, "current explicit confirmation")
        resume_task(self.config, task, True)
        self.assertEqual(self.state()["workflow"]["phase_handoffs"]["P10::line-a::range-01"]["status"], "accepted")

    def test_recovery_cycle_and_status_bypass(self):
        set_task_status(self.config, "N2D-P12-T03", "in_progress")
        set_task_status(self.config, "N2D-P11-T03", "in_progress")
        set_task_status(self.config, "N2D-P10-T03", "in_progress")
        suspend_task(self.config, "N2D-P12-T03", "N2D-P11-T03", "director", "review", "segment")
        suspend_task(self.config, "N2D-P11-T03", "N2D-P10-T03", "asset", "review", "shot")
        with self.assertRaises(Exception) as caught:
            suspend_task(self.config, "N2D-P10-T03", "N2D-P12-T03", "cycle", "review", "asset")
        self.assertEqual(caught.exception.code, "RECOVERY_TASK_CYCLE")
        with self.assertRaises(Exception) as caught:
            set_task_status(self.config, "N2D-P12-T03", "completed")
        self.assertEqual(caught.exception.code, "TASK_RESUME_REQUIRED")
        set_task_status(self.config, "N2D-P10-T03", "completed")
        resume_task(self.config, "N2D-P11-T03", True)
        set_task_status(self.config, "N2D-P11-T03", "completed")
        resume_task(self.config, "N2D-P12-T03", True)

    def test_task_suspend_and_resume_requires_explicit_condition(self):
        set_task_status(self.config, "N2D-P12-T03", "in_progress")
        suspended = suspend_task(self.config, "N2D-P12-T03", "N2D-P10-T03",
                                 "人物服饰资产需修订", "P10资产审查完成", "P12生成段03/镜头C03的提示词段落")
        self.assertEqual(suspended["result"]["status"], "suspended")
        with self.assertRaises(Exception):
            resume_task(self.config, "N2D-P12-T03", False)
        with self.assertRaises(Exception) as caught:
            resume_task(self.config, "N2D-P12-T03", True)
        self.assertEqual(caught.exception.code, "RECOVERY_TASK_NOT_COMPLETED")
        set_task_status(self.config, "N2D-P10-T03", "in_progress")
        set_task_status(self.config, "N2D-P10-T03", "completed")
        resumed = resume_task(self.config, "N2D-P12-T03", True, "P10新版本已审查")
        self.assertEqual(resumed["result"]["status"], "in_progress")
        self.assertEqual(resumed["result"]["resume_locator"], "P12生成段03/镜头C03的提示词段落")
        status = workflow_status(self.config)
        self.assertEqual(status["tasks"]["N2D-P12-T03::line-a::range-01"]["status"], "in_progress")
        self.assertEqual(status["tasks"]["N2D-P12-T03::line-a::range-01"]["workline"], "line-a")
        self.assertEqual(status["suspensions"][0]["status"], "resumed")
        self.assertEqual(status["suspensions"][0]["range"], "range-01")
        self.assertEqual(status["default_scope"], {"workline": "line-a", "range": "range-01"})

    def test_task_state_rejects_non_production_tasks(self):
        with self.assertRaises(Exception):
            set_task_status(self.config, "N2D-P09-T03", "in_progress")

    def test_p12_artifact_registration_requires_exact_owner_task_and_range(self):
        source = self.root / "p12-segments.md"
        source.write_text('<!-- N2D-RECORD: SEG-001 -->\n\n```json\n'
                          '{"id":"SEG-001","kind":"generation_segment"}\n```\n', encoding="utf-8")
        with self.assertRaises(Exception) as caught:
            register_artifact(self.config, "A-P12-SEGMENTS", "P12", "p12-segments.md",
                              "r1", "generation_segments", "line-a",
                              owner_task="N2D-P12-T03")
        self.assertEqual(caught.exception.code, "P12_ARTIFACT_OWNER_AND_RANGE_REQUIRED")
        with self.assertRaises(Exception) as caught:
            register_artifact(self.config, "A-P12-SEGMENTS", "P12", "p12-segments.md",
                              "r1", "generation_segments", "line-a",
                              owner_task="N2D-P12-T02", range_id="range-01")
        self.assertEqual(caught.exception.code, "P12_ARTIFACT_OWNER_AND_RANGE_REQUIRED")

    def test_phase_submit_requires_all_registered_tasks_complete(self):
        report = self.root / "reports" / "P10-review.md"
        report.parent.mkdir()
        report.write_text("阶段报告", encoding="utf-8")
        self.write_asset_source("custom-assets/character.md", "CHAR-005")
        register_artifact(self.config, "A-P10-CHAR-005", "P10", "custom-assets/character.md",
                          "r1", "asset_supplement", "line-a", owner_task="N2D-P10-T04", range_id="range-01")
        self.complete_tasks("P10")
        # A completed batch must not satisfy the task keys of the whole workline.
        with self.assertRaises(Exception) as incomplete:
            submit_phase(self.config, "P10", "reports/P10-review.md", ["A-P10-CHAR-005"],
                         workline="line-a", range_id="all")
        self.assertEqual(incomplete.exception.code, "PHASE_TASKS_INCOMPLETE")
        self.assertNotIn("P10::line-a::all", self.state()["workflow"]["phase_handoffs"])
        submit_phase(self.config, "P10", "reports/P10-review.md", ["A-P10-CHAR-005"],
                     workline="line-a", range_id="range-01")
        confirm_phase(self.config, "P10", "accepted", "仅确认当前批次",
                      workline="line-a", range_id="range-01")
        self.assertNotIn("P10::line-a::all", self.state()["workflow"]["phase_handoffs"])

    def test_phase_confirmation_does_not_advance_phase(self):
        report = self.root / "reports" / "P10-review.md"
        report.parent.mkdir()
        report.write_text("阶段报告", encoding="utf-8")
        asset = self.root / "custom-assets" / "character.md"
        asset.parent.mkdir(parents=True)
        asset.write_text("\n".join(["<!-- N2D-RECORD: CHAR-001 -->", "", "```json",
            '{"id":"CHAR-001","kind":"asset"}', "```", ""]), encoding="utf-8")
        register_artifact(self.config, "A-P10-CHAR-001", "P10", "custom-assets/character.md",
                          "r1", "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-01")
        self.complete_tasks("P10")
        submit_phase(self.config, "P10", "reports/P10-review.md", ["A-P10-CHAR-001"])
        with self.assertRaises(Exception):
            confirm_phase(self.config, "P11", "accepted", "错误阶段")
        confirmed = confirm_phase(self.config, "P10", "accepted", "用户确认P10阶段验收")
        self.assertEqual(confirmed["result"]["advanced"], False)
        state = self.state()
        self.assertEqual(state["current_phase"], "P10")
        self.assertEqual(state["workflow"]["phase_handoffs"]["P10::line-a::range-01"]["status"], "accepted")


    def test_p13_not_applicable_requires_explicit_user_confirmation(self):
        report = self.root / "reports" / "P13-not-applicable.md"
        report.parent.mkdir()
        report.write_text("本项目不启用独立声音剪辑阶段", encoding="utf-8")
        submit_phase(self.config, "P13", "reports/P13-not-applicable.md")
        result = confirm_phase(self.config, "P13", "not_applicable", "用户确认本项目不启用P13")
        self.assertEqual(result["result"]["status"], "not_applicable")
        self.assertFalse(result["result"]["advanced"])
        state = self.state()
        self.assertEqual(state["current_phase"], "P10")
        self.assertEqual(state["workflow"]["phase_handoffs"]["P13::line-a::range-01"]["status"],
                         "not_applicable")

    def test_only_p13_can_be_confirmed_not_applicable(self):
        with self.assertRaises(Exception):
            confirm_phase(self.config, "P10", "not_applicable", "跳过P10")


    def test_phase_confirmation_rejects_changed_report_or_artifact(self):
        report = self.root / "reports" / "P10-review.md"
        artifact = self.root / "custom-assets" / "character.md"
        report.parent.mkdir()
        artifact.parent.mkdir()
        report.write_text("报告v1", encoding="utf-8")
        artifact.write_text("\n".join(["<!-- N2D-RECORD: CHAR-003 -->", "", "```json",
            '{"id":"CHAR-003","kind":"asset"}', "```", ""]), encoding="utf-8")
        register_artifact(self.config, "A-P10-CHAR-003", "P10", "custom-assets/character.md",
                          "r1", "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-01")
        self.complete_tasks("P10")
        submit_phase(self.config, "P10", "reports/P10-review.md", ["A-P10-CHAR-003"])
        artifact.write_text("资产v2", encoding="utf-8")
        with self.assertRaises(Exception):
            confirm_phase(self.config, "P10", "accepted", "用户确认")


    def test_accepted_phase_can_be_resubmitted_for_new_artifact_revision(self):
        report = self.root / "reports" / "P10-review.md"
        artifact = self.root / "custom-assets" / "character.md"
        report.parent.mkdir()
        artifact.parent.mkdir()
        report.write_text("报告v1", encoding="utf-8")
        artifact.write_text("\n".join(["<!-- N2D-RECORD: CHAR-004 -->", "", "```json",
            '{"id":"CHAR-004","kind":"asset"}', "```", ""]), encoding="utf-8")
        register_artifact(self.config, "A-P10-CHAR-004", "P10", "custom-assets/character.md",
                          "r1", "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-01")
        self.complete_tasks("P10")
        submit_phase(self.config, "P10", "reports/P10-review.md", ["A-P10-CHAR-004"])
        confirm_phase(self.config, "P10", "accepted", "用户确认v1")
        artifact.write_text("\n".join(["<!-- N2D-RECORD: CHAR-004 -->", "", "```json",
            '{"id":"CHAR-004","kind":"asset","aliases":["更新"]}', "```", ""]), encoding="utf-8")
        report.write_text("报告v2", encoding="utf-8")
        register_artifact(self.config, "A-P10-CHAR-004", "P10", "custom-assets/character.md",
                          "r2", "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-01")
        invalidated = self.state()["workflow"]["phase_handoffs"]["P10::line-a::range-01"]
        self.assertEqual(invalidated["status"], "needs_revalidation")
        self.assertEqual(invalidated["acceptance_history"][0]["artifact_versions"][0]["revision"], "r1")
        submitted = submit_phase(self.config, "P10", "reports/P10-review.md", ["A-P10-CHAR-004"])
        self.assertEqual(submitted["result"]["status"], "awaiting_user_confirmation")
        history = submitted["result"]["acceptance_history"]
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["status"], "accepted")
        self.assertEqual(history[0]["confirmation_note"], "用户确认v1")
        self.assertEqual(history[0]["artifact_versions"][0]["revision"], "r1")
        self.assertEqual(submitted["result"]["artifact_versions"][0]["revision"], "r2")
        self.assertEqual(self.state()["artifacts"][0]["status"], "ready_for_review")
        repeated = submit_phase(self.config, "P10", "reports/P10-review.md", ["A-P10-CHAR-004"])
        self.assertEqual(repeated["result"]["acceptance_history"], history)
        confirm_phase(self.config, "P10", "accepted", "用户确认v2")
        self.assertEqual(self.state()["workflow"]["phase_handoffs"]["P10::line-a::range-01"]["acceptance_history"], history)

    def test_phase_requires_report_and_explicit_decision(self):
        with self.assertRaises(Exception):
            submit_phase(self.config, "P10", "reports/not-created.md")
        with self.assertRaises(Exception):
            confirm_phase(self.config, "P10", "accepted", "没有提交阶段报告")

    def test_artifact_registration_uses_actual_stage_owned_path(self):
        self.write_asset_source("custom-assets/人物/角色母版.md", "CHAR-001",
                                {"id": "CHAR-001", "kind": "asset", "aliases": ["主角"]})
        result = register_artifact(self.config, "A-P10-CHAR-001", "P10",
                                   "custom-assets/人物/角色母版.md", "r1",
                                   "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-01")
        self.assertEqual(result["result"]["operation"], "registered")
        self.assertEqual(result["result"]["index_validation"]["record_count"], 1)
        self.assertEqual(result["result"]["index_validation"]["record_ids"], ["CHAR-001"])
        found = query(self.config, "line-a", "asset", "CHAR-001", range_id="range-01")
        self.assertEqual(len(found["records"]), 1)
        self.assertEqual(found["records"][0]["source_locator"]["path"],
                         "custom-assets/人物/角色母版.md")
        self.assertEqual(found["records"][0]["source_locator"]["owner_phase"], "P10")


    def test_artifact_registration_supports_shared_workline_paths(self):
        self.write_asset_source("custom-assets/shared-character.md", "CHAR-002")
        register_artifact(self.config, "A-P10-CHAR-002", "P10",
                          "custom-assets/shared-character.md", "r1",
                          "asset_supplement", "another-line", ["line-a"],
                          owner_task="N2D-P10-T04", range_id="range-01")
        found = query(self.config, "line-a", "asset", "CHAR-002", range_id="range-01")
        self.assertEqual(len(found["records"]), 1)
        self.assertTrue(found["records"][0]["access"]["shared"])

    def test_missing_registered_source_is_not_reported_as_no_match(self):
        state_path = self.root / "control" / "production-state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["artifacts"].append({
            "artifact_id": "A-P11-MISSING-001", "owner_phase": "P11",
            "path": "custom-storyboards/missing.md", "revision": "r1",
            "kind": "storyboard", "workline": "line-a"
        })
        state_path.write_text(json.dumps(state), encoding="utf-8")
        result = query(self.config, "line-a", "storyboard")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertIn("ARTIFACT_SOURCE_MISSING", codes)
        self.assertNotIn("NO_INDEXED_MATCH", codes)
        self.assertNotIn("NO_REGISTERED_ARTIFACTS", codes)


    def test_query_distinguishes_unindexed_unreadable_and_confirmed_absence(self):
        path = "custom-assets/character.md"
        self.write_asset_source(path, "CHAR-099")
        register_artifact(self.config, "A-P10-QUERY", "P10", path, "r1",
                          "asset_inventory", "line-a", owner_task="N2D-P10-T01", range_id="all")
        def codes():
            return {d["code"] for d in query(self.config, "line-a", "asset", "ABSENT",
                                             range_id="range-01")["diagnostics"]}
        self.assertIn("NO_INDEXED_MATCH", codes())
        (self.root / path).write_bytes(b"\xff")
        self.assertIn("ARTIFACT_SOURCE_UNREADABLE", codes())
        self.assertNotIn("NO_INDEXED_MATCH", codes())
        (self.root / path).write_text("No record anchors", encoding="utf-8")
        self.assertIn("UNINDEXED_SOURCE", codes())
        self.assertNotIn("NO_INDEXED_MATCH", codes())

    def test_unregistered_sources_do_not_claim_confirmed_no_match(self):
        result = query(self.config, "line-a", "asset", "missing")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertIn("NO_REGISTERED_ARTIFACTS", codes)
        self.assertNotIn("NO_INDEXED_MATCH", codes)


    def test_task_state_isolated_by_workline_and_range(self):
        set_task_status(self.config, "N2D-P12-T03", "in_progress", workline="line-a", range_id="range-01")
        set_task_status(self.config, "N2D-P12-T03", "blocked", workline="line-b", range_id="range-02")
        tasks = workflow_status(self.config)["tasks"]
        self.assertEqual(tasks["N2D-P12-T03::line-a::range-01"]["status"], "in_progress")
        self.assertEqual(tasks["N2D-P12-T03::line-b::range-02"]["status"], "blocked")



    def test_p11_storyboard_registration_requires_t04_and_batch_range(self):
        self.write_storyboard_source("custom-storyboards/board.md")
        with self.assertRaises(ConfigError) as caught:
            register_artifact(self.config, "A-P11-BOARD-001", "P11", "custom-storyboards/board.md",
                              "r1", "storyboard", "line-a")
        self.assertEqual(caught.exception.code, "P11_STORYBOARD_OWNER_AND_RANGE_REQUIRED")

    def test_p11_storyboard_registration_validates_structure_and_exposes_source(self):
        self.write_storyboard_source("my-storyboards/episode-01.md")
        registered = register_artifact(self.config, "A-P11-BOARD-001", "P11",
                                       "my-storyboards/episode-01.md", "r1", "storyboard", "line-a",
                                       owner_task="N2D-P11-T04", range_id="episode-01")
        self.assertEqual(registered["result"]["storyboard_validation"]["record_count"], 1)
        found = query(self.config, "line-a", "storyboard", "BOARD-001", range_id="episode-01")
        self.assertEqual(len(found["records"]), 1)
        row = found["records"][0]
        self.assertEqual(row["source_locator"]["owner_phase"], "P11")
        self.assertEqual(row["source_locator"]["owner_task"], "N2D-P11-T04")
        self.assertEqual(row["source_locator"]["path"], "my-storyboards/episode-01.md")
        self.assertEqual(row["payload"]["panels"][0]["source_refs"][0],
                         {"kind": "shot", "id": "SHOT-001"})

    def test_p11_storyboard_requires_p10_asset_refs_and_reports_missing_asset(self):
        uses = [{"scope": {"project": "workflow-test", "workline": "line-a", "range": "all"},
                 "artifact_id": "A-P10-MISSING", "record_id": "CHAR-MISSING", "revision": "r1"}]
        self.write_storyboard_source("my-storyboards/episode-02.md", uses=uses)
        register_artifact(self.config, "A-P11-BOARD-002", "P11", "my-storyboards/episode-02.md",
                          "r1", "storyboard", "line-a", owner_task="N2D-P11-T04", range_id="episode-02")
        result = query(self.config, "line-a", "storyboard", "BOARD-001", range_id="episode-02")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertIn("P11_ASSET_REFERENCE_UNRESOLVED", codes)

    def test_p11_storyboard_uses_registered_p10_asset_canonical_ref(self):
        self.write_asset_source("assets/character.md", "CHAR-020")
        asset = register_artifact(self.config, "A-P10-CHAR-020", "P10", "assets/character.md", "r1",
                                  "asset_inventory", "line-a", owner_task="N2D-P10-T01", range_id="all")
        asset_entry = asset["result"]
        uses = [{"scope": {"project": "workflow-test", "workline": "line-a", "range": "all"},
                 "artifact_id": asset_entry["artifact_id"], "record_id": "CHAR-020",
                 "revision": asset_entry["revision"], "sha256": asset_entry["sha256"]}]
        self.write_storyboard_source("my-storyboards/episode-03.md", uses=uses)
        register_artifact(self.config, "A-P11-BOARD-003", "P11", "my-storyboards/episode-03.md",
                          "r1", "storyboard", "line-a", owner_task="N2D-P11-T04", range_id="episode-03")
        result = query(self.config, "line-a", "storyboard", "BOARD-001", range_id="episode-03")
        codes = {item["code"] for item in result["diagnostics"]}
        self.assertNotIn("P11_ASSET_REFERENCE_UNRESOLVED", codes)
        self.assertNotIn("P11_ASSET_REFERENCE_NOT_P10", codes)
        self.assertNotIn("STALE_REFERENCE", codes)

    def test_p10_asset_registration_requires_phase_task_and_batch_range(self):
        self.write_asset_source("custom-assets/unscoped.md", "CHAR-010")
        with self.assertRaises(ConfigError) as caught:
            register_artifact(self.config, "A-P10-CHAR-010", "P10", "custom-assets/unscoped.md",
                              "r1", "asset_supplement", "line-a")
        self.assertEqual(caught.exception.code, "P10_ASSET_OWNER_AND_RANGE_REQUIRED")

    def test_p10_asset_registration_rejects_unindexed_or_wrong_record_kind(self):
        plain = self.root / "custom-assets" / "plain.md"
        plain.parent.mkdir()
        plain.write_text("# 只是提示词正文，没有结构化资产记录", encoding="utf-8")
        with self.assertRaises(ConfigError) as caught:
            register_artifact(self.config, "A-P10-PLAIN", "P10", "custom-assets/plain.md",
                              "r1", "asset_supplement", "line-a",
                              owner_task="N2D-P10-T04", range_id="range-01")
        self.assertEqual(caught.exception.code, "P10_ASSET_SOURCE_UNINDEXED")
        self.write_asset_source("custom-assets/storyboard.md", "PANEL-01",
                                {"id": "PANEL-01", "kind": "storyboard"})
        with self.assertRaises(ConfigError) as caught:
            register_artifact(self.config, "A-P10-STORYBOARD", "P10", "custom-assets/storyboard.md",
                              "r1", "asset_supplement", "line-a",
                              owner_task="N2D-P10-T04", range_id="range-01")
        self.assertEqual(caught.exception.code, "P10_ASSET_RECORD_INVALID")

    def test_p10_asset_revision_must_advance_when_content_changes(self):
        path = "custom-assets/versioned.md"
        self.write_asset_source(path, "CHAR-011")
        register_artifact(self.config, "A-P10-VERSIONED", "P10", path, "r1",
                          "asset_supplement", "line-a", owner_task="N2D-P10-T03",
                          range_id="range-01")
        self.write_asset_source(path, "CHAR-011",
                                {"id": "CHAR-011", "kind": "asset", "aliases": ["新别名"]})
        with self.assertRaises(ConfigError) as caught:
            register_artifact(self.config, "A-P10-VERSIONED", "P10", path, "r1",
                              "asset_supplement", "line-a", owner_task="N2D-P10-T03",
                              range_id="range-01")
        self.assertEqual(caught.exception.code, "ARTIFACT_REVISION_NOT_ADVANCED")

    def test_p10_asset_queries_are_batch_scoped_and_explicitly_shared(self):
        self.write_asset_source("custom-assets/range-01.md", "CHAR-012")
        self.write_asset_source("custom-assets/range-02.md", "CHAR-013")
        self.write_asset_source("custom-assets/shared.md", "CHAR-014")
        register_artifact(self.config, "A-P10-RANGE-01", "P10", "custom-assets/range-01.md", "r1",
                          "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-01",
                          shared_with_ranges=["range-02"])
        register_artifact(self.config, "A-P10-RANGE-02", "P10", "custom-assets/range-02.md", "r1",
                          "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-02")
        register_artifact(self.config, "A-P10-SHARED", "P10", "custom-assets/shared.md", "r1",
                          "asset_inventory", "line-a", owner_task="N2D-P10-T01", range_id="all")
        one = query(self.config, "line-a", "asset", range_id="range-01")
        two = query(self.config, "line-a", "asset", range_id="range-02")
        self.assertEqual({row["id"] for row in one["records"]}, {"CHAR-012", "CHAR-014"})
        self.assertEqual({row["id"] for row in two["records"]}, {"CHAR-012", "CHAR-013", "CHAR-014"})
        self.assertNotIn("RANGE_SCOPE_REQUIRED", {item["code"] for item in two["diagnostics"]})
        all_ranges = query(self.config, "line-a", "asset", range_id="*")
        self.assertEqual({row["id"] for row in all_ranges["records"]},
                         {"CHAR-012", "CHAR-013", "CHAR-014"})
        unscoped = query(self.config, "line-a", "asset")
        self.assertIn("RANGE_SCOPE_REQUIRED", {item["code"] for item in unscoped["diagnostics"]})


    def test_p10_asset_path_move_preserves_identity_and_accepted_content_version(self):
        source = "custom-assets/original.md"
        moved = "project-specific/P10/renamed.md"
        self.write_asset_source(source, "CHAR-015")
        register_artifact(self.config, "A-P10-MOVE", "P10", source, "r1",
                          "asset_inventory", "line-a", owner_task="N2D-P10-T01", range_id="all")
        state = self.state()
        state["artifacts"][0]["status"] = "accepted"
        data, root = load_config(self.config)
        target = root / data["parts"]["production"]["state_path"]
        target.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        (self.root / moved).parent.mkdir(parents=True)
        (self.root / source).replace(self.root / moved)
        updated = register_artifact(self.config, "A-P10-MOVE", "P10", moved, "r1",
                                    "asset_inventory", "line-a", owner_task="N2D-P10-T01", range_id="all")
        self.assertEqual(updated["result"]["status"], "accepted")
        self.assertEqual(updated["result"]["artifact_id"], "A-P10-MOVE")
        self.assertEqual(updated["result"]["path"], moved)

    def test_p10_artifact_scope_and_kind_are_immutable_for_existing_id(self):
        self.write_asset_source("custom-assets/scope.md", "CHAR-016")
        register_artifact(self.config, "A-P10-SCOPE", "P10", "custom-assets/scope.md", "r1",
                          "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-01")
        with self.assertRaises(ConfigError) as caught:
            register_artifact(self.config, "A-P10-SCOPE", "P10", "custom-assets/scope.md", "r1",
                              "asset_supplement", "line-a", owner_task="N2D-P10-T03", range_id="range-02")
        self.assertEqual(caught.exception.code, "ARTIFACT_SCOPE_IMMUTABLE")


    def test_p10_archive_cli_registers_and_queries_custom_paths(self):
        import subprocess
        self.write_asset_source("my-own-assets/character-source.md", "CHAR-017",
                                {"id": "CHAR-017", "kind": "asset", "aliases": ["自定义路径角色"]})
        register = subprocess.run([
            sys.executable, str(ROOT / "scripts/n2d.py"), "workflow", "artifact-register",
            "--config", str(self.config), "--artifact-id", "A-P10-CLI-017",
            "--owner-phase", "P10", "--owner-task", "N2D-P10-T03",
            "--path", "my-own-assets/character-source.md", "--revision", "r1",
            "--kind", "asset_supplement", "--workline", "line-a", "--range", "range-01"
        ], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(register.returncode, 0, register.stdout + register.stderr)
        registered = json.loads(register.stdout)
        self.assertEqual(registered["result"]["result"]["index_validation"]["record_count"], 1)
        query_result = subprocess.run([
            sys.executable, str(ROOT / "scripts/n2d.py"), "project", "query",
            "--config", str(self.config), "--workline", "line-a", "--range", "range-01",
            "--kind", "asset", "--id", "CHAR-017"
        ], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(query_result.returncode, 0, query_result.stdout + query_result.stderr)
        payload = json.loads(query_result.stdout)
        self.assertEqual(payload["result"]["records"][0]["source_locator"]["path"],
                         "my-own-assets/character-source.md")

    def test_cli_exposes_workflow_status(self):
        import subprocess
        completed = subprocess.run(
            [sys.executable, str(ROOT / "scripts/n2d.py"), "workflow", "status",
             "--config", str(self.config)],
            capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["result"]["current_phase"], "P10")



    def test_p13_audio_registration_requires_task_and_range(self):
        source = self.root / "audio" / "voice.md"
        source.parent.mkdir(parents=True)
        payload = {"id": "VOICE-001", "kind": "voice_profile", "character_ref": "CHAR-001"}
        source.write_text("\n".join([
            "<!-- N2D-RECORD: VOICE-001 -->", "", "```json",
            json.dumps(payload, ensure_ascii=False), "```", ""
        ]), encoding="utf-8")
        with self.assertRaises(Exception) as caught:
            register_artifact(self.config, "A-P13-VOICE", "P13", "audio/voice.md",
                              "r1", "audio_editing_plan", "line-a",
                              owner_task="N2D-P13-T01")
        self.assertEqual(caught.exception.code, "P13_ARTIFACT_OWNER_AND_RANGE_REQUIRED")
        with self.assertRaises(Exception) as caught:
            register_artifact(self.config, "A-P13-VOICE", "P13", "audio/voice.md",
                              "r1", "audio_editing_plan", "line-a",
                              owner_task="N2D-P13-T05", range_id="range-01")
        self.assertEqual(caught.exception.code, "TASK_NOT_FOUND")
        registered = register_artifact(
            self.config, "A-P13-VOICE", "P13", "audio/voice.md", "r1",
            "audio_editing_plan", "line-a", owner_task="N2D-P13-T01", range_id="range-01")
        self.assertEqual(registered["result"]["owner_task"], "N2D-P13-T01")
        indexed = query(self.config, "line-a", "voice_profile", "VOICE-001", range_id="range-01")
        self.assertEqual(len(indexed["records"]), 1)

    def test_p14_package_registration_requires_final_delivery_task_and_range(self):
        package = self.root / "delivery" / "package.md"
        package.parent.mkdir(parents=True)
        package.write_text("# 独立执行稿\n", encoding="utf-8")
        with self.assertRaises(Exception) as caught:
            register_artifact(self.config, "A-P14-PACKAGE", "P14", "delivery/package.md",
                              "r1", "production_prompt_package", "line-a",
                              owner_task="N2D-P14-T04", range_id="range-01")
        self.assertEqual(caught.exception.code, "P14_PACKAGE_OWNER_AND_RANGE_REQUIRED")
        with self.assertRaises(Exception) as caught:
            register_artifact(self.config, "A-P14-PACKAGE", "P14", "delivery/package.md",
                              "r1", "production_prompt_package", "line-a",
                              owner_task="N2D-P14-T05")
        self.assertEqual(caught.exception.code, "P14_ARTIFACT_OWNER_AND_RANGE_REQUIRED")
        registered = register_artifact(
            self.config, "A-P14-PACKAGE", "P14", "delivery/package.md", "r1",
            "production_prompt_package", "line-a", owner_task="N2D-P14-T05", range_id="range-01")
        self.assertEqual(registered["result"]["kind"], "production_prompt_package")

    def test_enabled_p13_handoff_requires_accepted_p12_and_scoped_audio_source(self):
        source = self.root / "audio" / "voice.md"
        source.parent.mkdir(parents=True)
        payload = {"id": "VOICE-002", "kind": "voice_profile", "character_ref": "CHAR-001"}
        source.write_text("\n".join([
            "<!-- N2D-RECORD: VOICE-002 -->", "", "```json",
            json.dumps(payload, ensure_ascii=False), "```", ""
        ]), encoding="utf-8")
        register_artifact(self.config, "A-P13-VOICE-002", "P13", "audio/voice.md", "r1",
                          "audio_editing_plan", "line-a", owner_task="N2D-P13-T01",
                          range_id="range-01")
        for number in range(1, 5):
            set_task_status(self.config, f"N2D-P13-T{number:02d}", "completed")
        report = self.root / "reports" / "P13-review.md"
        report.parent.mkdir()
        report.write_text("P13声音设计交付报告", encoding="utf-8")
        with self.assertRaises(Exception) as caught:
            submit_phase(self.config, "P13", "reports/P13-review.md", ["A-P13-VOICE-002"])
        self.assertEqual(caught.exception.code, "P13_UPSTREAM_P12_NOT_ACCEPTED")

    def test_p14_handoff_requires_accepted_upstream_phases(self):
        package = self.root / "delivery" / "package.md"
        package.parent.mkdir(parents=True)
        package.write_text("# 最终执行稿\n", encoding="utf-8")
        register_artifact(self.config, "A-P14-PACKAGE-GATE", "P14", "delivery/package.md",
                          "r1", "production_prompt_package", "line-a",
                          owner_task="N2D-P14-T05", range_id="range-01")
        for number in range(1, 6):
            set_task_status(self.config, f"N2D-P14-T{number:02d}", "completed")
        report = self.root / "reports" / "P14-review.md"
        report.parent.mkdir()
        report.write_text("P14最终交付报告", encoding="utf-8")
        with self.assertRaises(Exception) as caught:
            submit_phase(self.config, "P14", "reports/P14-review.md", ["A-P14-PACKAGE-GATE"])
        self.assertEqual(caught.exception.code, "P14_UPSTREAM_HANDOFF_NOT_ACCEPTED")

    def test_p14_task_registry_contains_all_five_delivery_tasks(self):
        from n2d_validation import TASKS
        self.assertEqual(TASKS["P14"], [f"N2D-P14-T{number:02d}" for number in range(1, 6)])

if __name__ == "__main__":
    unittest.main()
