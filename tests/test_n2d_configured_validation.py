import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_state import initialize
from production_validation import validate_configured


class ConfiguredValidationTests(unittest.TestCase):
    def test_production_without_frontend(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / "script.txt"
            script.write_text("script")
            config = root / "production-project.json"
            data = {'schema_version': 2, 'production_project_id': 'x', 'title': 'x', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14'], 'authorization_note':'test authorization'}, 'script_input': {'path':'script.txt','revision':'1','scope':'all','external_read_only':False}, 'production_spec': {'format': 'short'}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}
            initialize(config, data, apply=True)
            result = validate_configured(config, "production", "P10")
            by_id = {c["id"]: c for c in result["checks"]}
            for check_id in ("SCOPE", "PRODUCTION_REQUIREMENTS", "AUTHORIZATION"):
                self.assertEqual(by_id[check_id]["status"], "UNVERIFIED")
                self.assertEqual(by_id[check_id]["diagnostic"]["code"], "USER_DECISION_RECORD_REQUIRED")
            self.assertEqual(by_id["P10_WORKLINE"]["status"], "UNVERIFIED")
            self.assertTrue(all(c["status"] == "PASS" for c in result["checks"]
                                if c["id"] not in ("SCOPE", "PRODUCTION_REQUIREMENTS", "AUTHORIZATION", "P10_WORKLINE")))
            from test_production_acceptance_gates_728 import user_decision
            state_file = root / data["state_file"]
            state = json.loads(state_file.read_text())
            state["open_questions"] = []
            state["decisions"] = [user_decision("spec", "production_requirements",
                                                data["production_spec"], {"project": "x"})]
            state_file.write_text(json.dumps(state))
            result = validate_configured(config, "production", "P10")
            requirement = next(c for c in result["checks"] if c["id"] == "PRODUCTION_REQUIREMENTS")
            self.assertEqual(requirement["status"], "UNVERIFIED")
            self.assertEqual(requirement["diagnostic"]["missing"], ["aspect_ratio", "medium"])
            self.assertFalse((root / "00-project").exists())
            result = validate_configured(config, "production", "P11", "one")
            self.assertIn("FAIL", [c["status"] for c in result["checks"]])

    def test_complete_production_upstream_without_p9(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests,ref
        from test_production_layout_v2 import pair,rec,digest
        fixture=P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        root,config=fixture.root,fixture.config
        data=json.loads(config.read_text())
        data["scope"].update(authorization_note="test authorization")
        data["production_spec"]={"format":"short","aspect_ratio":"9:16","medium":"live_action","video_model":{"model_key":"happywan","source":"confirmed",
                                                                "decision_id":"D-VIDEO-MODEL"}}
        config.write_text(json.dumps(data))
        state_path=root/"production-state.json"
        state=json.loads(state_path.read_text())
        state["decisions"] = [
            {"decision_id": "D-SCOPE", "key": "scope", "value": data["script_input"]["scope"],
             "scope": {"project": "demo"}, "source": "user", "evidence": "用户确认剧本范围",
             "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
            {"decision_id": "D-REQ", "key": "production_requirements", "value": data["production_spec"],
             "scope": {"project": "demo"}, "source": "user", "evidence": "用户确认制作规格",
             "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
            {"decision_id": "D-AUTH", "key": "authorization", "value": data["scope"]["authorization_note"],
             "scope": {"project": "demo"}, "source": "user", "evidence": "用户授权说明",
             "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
            {"decision_id": "D-VIDEO-MODEL", "key": "video_model",
             "value": {"model_key": "happywan", "source": "confirmed"},
             "scope": {"project": "demo", "phase": "P12"}, "source": "user",
             "evidence": "用户确认使用 happywan", "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
            {"decision_id": "D-STORYBOARD", "key": "storyboard_artifact", "value": False,
             "scope": {"project": "demo", "phase": "P11", "workline": "line-a"}, "source": "user",
             "evidence": "用户确认本工作线只交文字", "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
        ]
        state["artifacts"]=[a for a in state["artifacts"] if a["workline"]=="line-a"]
        script_ref={"scope":{"project":"demo"},"artifact_id":"script-input","record_id":"SCRIPT",
            "revision":"script-r1","sha256":digest(root/"script.md")}
        sr=ref("p10-style","r1","STYLE-FIXTURE")
        state["artifacts"].extend([
            pair(root,"P13","audio_editing_plan","voices","voice-profiles.md",[rec("SOUNDSCAPE","soundscape",{
                "style_ref":sr,"palette_locator":{"heading":"SOUNDSCAPE","block":1}})]),
            pair(root,"P13","audio_editing_plan","audio","SC000001-audio.md",[rec("SOUND","sound_event",{
                "owner":"post","source_ref":"SC000001-SH0001","interval":{"domain":"segment","start_ms":0,"end_ms":1000}})])])
        for p in state["phases"]:
            if p["phase"]!="P14":
                p.update(lifecycle="accepted",review_status="accepted")
        state_path.write_text(json.dumps(state))
        result=validate_configured(config,"production","P14","line-a")
        by_id={c["id"]:c for c in result["checks"]}
        for upstream in ("INPUT_P10","INPUT_P11","INPUT_P12","INPUT_P13"):
            self.assertEqual(by_id[upstream]["status"], "PASS", by_id[upstream])
            self.assertTrue(by_id[upstream]["recomputed"])
        user_checks = {"SCOPE", "PRODUCTION_REQUIREMENTS", "AUTHORIZATION"}
        for check_id in user_checks:
            self.assertEqual(by_id[check_id]["status"], "PASS")
        self.assertEqual(by_id["P14_DELIVERY_FILES"]["status"], "UNVERIFIED")
        self.assertIn("delivery.md", by_id["P14_DELIVERY_FILES"]["diagnostic"]["detail"])
        self.assertEqual(by_id["P14_DELIVERY_PACKAGE"]["status"], "UNVERIFIED")
        self.assertEqual(by_id["P14_DELIVERY_PACKAGE"]["diagnostic"]["code"], "NO_DELIVERY_MANIFESTS")
        self.assertTrue(all(c["status"]=="PASS" for c in result["checks"]
                            if not c["id"].startswith("INPUT_") and c["id"] not in user_checks
                            and c["id"] not in ("P14_DELIVERY_PACKAGE", "P14_DELIVERY_FILES")),result)
        self.assertFalse((root/"00-project").exists())
        # Same registered machine record supplies selector and version checks.
        board=next(a for a in state["artifacts"] if a["artifact_id"]=="p11-storyboard")
        entries=json.loads((root/board["record_path"]).read_text())["records"]
        entries[0]["uses"]=[dict(sr,selector="style")]
        board.update(pair(root,"P11","storyboard","p11-storyboard","SC000001.md",entries,revision="story-r2"))
        state_path.write_text(json.dumps(state))
        result=validate_configured(config,"production","P14","line-a")
        self.assertIn("UNVERIFIED",[c["status"] for c in result["checks"]])
        entries[0]["uses"][0]["revision"]="wrong"
        board.update(pair(root,"P11","storyboard","p11-storyboard","SC000001.md",entries,revision="story-r2"))
        state_path.write_text(json.dumps(state))
        result=validate_configured(config,"production","P14","line-a")
        self.assertIn("FAIL",[c["status"] for c in result["checks"]])

    def test_p12_check_requires_confirmed_model_and_satisfied_capacity(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        from test_production_layout_v2 import digest
        fixture = P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        root, config = fixture.root, fixture.config
        data = json.loads(config.read_text())
        data["scope"].update(authorization_note="test authorization")
        data["production_spec"].update(format="short")
        config.write_text(json.dumps(data))
        result = validate_configured(config, "production", "P12", "line-a")
        by_id = {c["id"]: c for c in result["checks"] if c["id"].startswith("VIDEO_")}
        self.assertEqual(by_id["VIDEO_MODEL_CONFIRMED"]["status"], "FAIL")
        # The fixture segment carries an explicit happywan key: its numeric capacity
        # is checked, while the missing project-level model confirmation still fails.
        self.assertEqual(by_id["VIDEO_CAPACITY"]["status"], "PASS")
        self.assertEqual(by_id["VIDEO_CAPACITY"]["capacity_match"]["status"], "satisfied")
        fixture.configure_video_model("happywan", "confirmed")
        result = validate_configured(config, "production", "P12", "line-a")
        by_id = {c["id"]: c for c in result["checks"] if c["id"].startswith("VIDEO_")}
        self.assertEqual(by_id["VIDEO_MODEL_CONFIRMED"]["status"], "PASS")
        self.assertEqual(by_id["VIDEO_CAPACITY"]["status"], "PASS")
        self.assertEqual(by_id["VIDEO_CAPACITY"]["capacity_match"]["status"], "satisfied")
        state_path = root / "production-state.json"
        state = json.loads(state_path.read_text())
        artifact = next(a for a in state["artifacts"] if a["artifact_id"] == "p12-segments")
        record_path = root / artifact["record_path"]
        obj = json.loads(record_path.read_text())
        segment = next(r for r in obj["records"] if r["kind"] == "generation_segment")
        segment["data"]["planned_generation_duration_ms"] = 46000
        record_path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
        artifact["record_sha256"] = digest(record_path)
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        result = validate_configured(config, "production", "P12", "line-a")
        capacity = next(c for c in result["checks"] if c["id"] == "VIDEO_CAPACITY")
        self.assertEqual(capacity["status"], "FAIL")
        self.assertEqual(capacity["diagnostic"]["code"], "MODEL_DURATION_EXCEEDED")

    def test_script_digest_in_state_blocks_same_revision_change(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        from production_state import ConfigError
        fixture = P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        state_path = fixture.root / "production-state.json"
        state = json.loads(state_path.read_text())
        state["script_input"]["sha256"] = __import__("hashlib").sha256(
            (fixture.root / "script.md").read_bytes()).hexdigest()
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        (fixture.root / "script.md").write_text("脚本内容已变。", encoding="utf-8")
        with self.assertRaises(ConfigError) as error:
            validate_configured(fixture.config, "production", "P10")
        self.assertEqual(error.exception.code, "SCRIPT_CHANGED")

    def test_accepted_lifecycle_requires_accepted_review_status(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        from production_state import ConfigError
        fixture = P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        sp = fixture.root / "production-state.json"
        state = json.loads(sp.read_text())
        phase = next(p for p in state["phases"] if p["phase"] == "P10")
        phase["lifecycle"] = "accepted"
        phase["review_status"] = "not_started"
        sp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(ConfigError) as error:
            validate_configured(fixture.config, "production", "P10")
        self.assertEqual(error.exception.code, "ACCEPTED_REVIEW_STATUS_MISMATCH")

    def test_accepted_phase_requires_registered_artifacts(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        from production_state import ConfigError
        fixture = P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        sp = fixture.root / "production-state.json"
        state = json.loads(sp.read_text())
        phase = next(p for p in state["phases"] if p["phase"] == "P10")
        phase.update(lifecycle="accepted", review_status="accepted")
        state["artifacts"] = []
        sp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(ConfigError) as error:
            validate_configured(fixture.config, "production", "P10")
        self.assertEqual(error.exception.code, "ACCEPTED_WITHOUT_ARTIFACTS")

    def test_historical_dependency_is_not_silently_skipped(self):
        from production_validation import dependency_checks
        checks = dependency_checks([{"artifact_id": "A", "workline": "w",
                                     "depends_on": [{"artifact_id": "B", "historical": True}]}], "w", {})
        self.assertEqual(checks[0]["status"], "UNVERIFIED")
        self.assertEqual(checks[0]["reason"], "HISTORICAL_DEPENDENCY_NOT_RECHECKED")

    def test_decision_records_validate_user_source_and_unique_ids(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        from production_state import ConfigError
        fixture = P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        sp = fixture.root / "production-state.json"
        state = json.loads(sp.read_text())
        valid = {"decision_id": "D-1", "key": "storyboard_artifact", "value": True,
                 "scope": {"project": "demo", "workline": "line-a"},
                 "source": "user", "evidence": "用户原话：本场只做文字分镜",
                 "decided_at": "2026-12-20T00:00:00Z", "revision": "1"}
        state["decisions"] = [valid]
        sp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        self.assertIn("checks", validate_configured(fixture.config, "production", "P10"))
        state["decisions"][0]["source"] = "agent"
        sp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(ConfigError) as error:
            validate_configured(fixture.config, "production", "P10")
        self.assertEqual(error.exception.code, "DECISION_SOURCE_NOT_USER")
        state["decisions"] = [dict(valid, source="user"), dict(valid, source="user")]
        sp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(ConfigError) as error:
            validate_configured(fixture.config, "production", "P10")
        self.assertEqual(error.exception.code, "DECISION_ID_DUPLICATE")

    def test_user_decision_records_unlock_scope_requirements_authorization(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        fixture = P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        config = json.loads(fixture.config.read_text())
        config["scope"]["authorization_note"] = "test authorization"
        config["production_spec"] = {"format": "short", "medium": "animation_2d", "aspect_ratio": "16:9"}
        fixture.config.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
        sp = fixture.root / "production-state.json"
        state = json.loads(sp.read_text())
        values = {"scope": config["script_input"]["scope"],
                  "production_requirements": config["production_spec"],
                  "authorization": config["scope"]["authorization_note"]}
        state["decisions"] = [
            {"decision_id": "D-" + key, "key": key, "value": value,
             "scope": {"project": config["production_project_id"]}, "source": "user",
             "evidence": "用户原文：" + key, "decided_at": "2026-12-20T00:00:00Z", "revision": "1"}
            for key, value in values.items()]
        sp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        result = validate_configured(fixture.config, "production", "P10")
        by_id = {c["id"]: c for c in result["checks"]}
        for check_id in ("SCOPE", "PRODUCTION_REQUIREMENTS", "AUTHORIZATION"):
            self.assertEqual(by_id[check_id]["status"], "PASS", by_id[check_id])


class AcceptedReopenContractTests(unittest.TestCase):
    def test_accepted_phase_change_requires_fresh_user_reopen_decision(self):
        from copy import deepcopy
        from production_state import authorize_accepted_changes, Error
        before = {"phase": "P10", "lifecycle": "accepted", "review_status": "accepted"}
        after = dict(before, lifecycle="in_progress", review_status="not_started")
        old = {"production_project_id": "demo", "phases": [before], "decisions": []}
        new = {"production_project_id": "demo", "phases": [after], "decisions": []}
        with self.assertRaises(Error) as error:
            authorize_accepted_changes(old, new)
        self.assertEqual(error.exception.code, "ACCEPTED_STATE_CHANGED")
        decision = {"decision_id": "D-REOPEN-P10", "key": "reopen_P10",
                    "value": {"phase": "P10", "from": before, "to": after},
                    "scope": {"project": "demo", "phase": "P10"}, "source": "user",
                    "evidence": "用户明确要求撤回并重开本阶段", "decided_at": "2026-12-20T00:00:00Z",
                    "revision": "1"}
        new["decisions"] = [decision]
        authorize_accepted_changes(old, new)
        reused_new = deepcopy(new)
        reused_new["phases"] = [dict(after, lifecycle="blocked")]
        reused_new["decisions"][0]["value"]["to"] = reused_new["phases"][0]
        self.assertEqual(authorize_accepted_changes(old, reused_new), reused_new)
        old["decisions"] = [decision]
        old_with_reused = {"production_project_id": "demo", "phases": [before],
                           "decisions": [decision]}
        reused_new["decisions"] = [deepcopy(decision)]
        with self.assertRaises(Error) as error:
            authorize_accepted_changes(old_with_reused, reused_new)
        self.assertEqual(error.exception.code, "ACCEPTED_STATE_CHANGED")
        deleted = {"production_project_id": "demo", "phases": [], "decisions": [decision]}
        with self.assertRaises(Error):
            authorize_accepted_changes(old, deleted)

    def test_reopen_is_bound_to_frozen_scope_and_cannot_rewrite_history(self):
        from production_state import authorize_accepted_changes, Error
        from test_production_acceptance_gates_728 import user_decision

        before = dict(phase="P10", lifecycle="accepted", review_status="accepted", revision="r1")
        after = dict(before, lifecycle="in_progress", review_status="not_started")
        old = dict(production_project_id="demo", workline="a", phases=[before], decisions=[])
        scope = dict(project="demo", phase="P10", workline="a", revision="r1")
        value = {"phase": "P10", "from": before, "to": after}
        grant = user_decision("R", "reopen_P10", value, scope)
        withdrawal = user_decision("W", "reopen_P10", None, scope, "2026-12-21T00:00:00Z")
        new = dict(old, phases=[after], decisions=[grant])
        for decisions in ([], [grant, withdrawal], [dict(grant, source="agent")],
                          [dict(grant, value={**value, "from": after})],
                          [dict(grant, value={**value, "to": before})],
                          [dict(grant, scope=dict(scope, project="other"))],
                          [dict(grant, scope=dict(scope, phase="P11"))],
                          [dict(grant, scope=dict(scope, workline="b"))],
                          [dict(grant, scope=dict(scope, revision="r0"))],
                          [dict(grant, scope={"project": "demo", "phase": "P10"})]):
            with self.subTest(decisions=decisions), self.assertRaises(Error):
                authorize_accepted_changes(old, dict(new, decisions=decisions))
        unrelated = dict(withdrawal, scope=dict(scope, workline="b"))
        authorize_accepted_changes(old, dict(new, decisions=[grant, unrelated]))
        authorize_accepted_changes(new, dict(new, decisions=[grant, withdrawal]))
        with self.assertRaises(Error):
            authorize_accepted_changes(dict(old, decisions=[grant, withdrawal]), new)
        with self.assertRaises(Error):
            authorize_accepted_changes(new, dict(new, decisions=[]))
        replacement = dict(before, revision="r2")
        with self.assertRaises(Error):
            authorize_accepted_changes(old, dict(old, phases=[replacement], decisions=[
                dict(grant, value={**value, "to": replacement})]))
