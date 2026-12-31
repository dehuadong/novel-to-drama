import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_production_layout_v2 import pair, rec, ref, CATEGORIES

ROOT = Path(__file__).resolve().parents[1]


class ProductionRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / "production"
        shutil.copytree(ROOT / ".agents/skills/storyboard-director", self.skill)
        self.cli = self.skill / "scripts/production_state.py"
        self.project = self.root / "project"
        self.config = self.project / "production-project.json"
        self.state = self.project / "production-state.json"
        self.input = self.root / "input.json"
        self.staging = self.root / "staging"
        self.staging.mkdir()
        self.script = self.root / "script.txt"
        self.script.write_text("Script", encoding="utf-8")
        self.data = {"schema_version": 2, "production_project_id": "demo", "title": "Demo",
                     "production_root": ".", "scope": {"enabled_phases": ["P10", "P14"]},
                     "script_input": {"path": str(self.script), "revision": "v1", "scope": "all",
                                      "external_read_only": True,
                                      "sha256": hashlib.sha256(self.script.read_bytes()).hexdigest()},
                     "production_spec": {}, "output_paths": {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records",
                     "state_file": "production-state.json"}
        self.input.write_text(json.dumps(self.data))

    def run_cli(self, action, *args, success=True):
        result = subprocess.run([sys.executable, str(self.cli), action, "--config",
                                 str(self.config), *args], cwd=self.root,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def answer(self, key, value, ident=None):
        from test_production_acceptance_gates_728 import user_decision
        return user_decision(ident or key, key, value, {"project": "demo"})

    def test_p0b_partial_then_confirm_and_recover(self):
        self.data["production_spec"] = {"target_platform": "old", "episode_duration": 30}
        self.input.write_text(json.dumps(self.data))
        answers = self.root / "answers.json"
        first = [self.answer("scope", "all"), self.answer("authorization", "approve"),
                 self.answer("production_requirements", {"aspect_ratio": "9:16"})]
        answers.write_text(json.dumps(first))
        args = ["--input", str(self.input), "--decisions", str(answers)]
        plan = self.run_cli("init", *args)["result"]
        self.assertFalse(self.project.exists())
        self.assertEqual(plan["initial_state"]["open_questions"], ["P0-B:medium"])
        self.assertEqual(plan["configuration"]["production_spec"],
                         {"aspect_ratio": "9:16", "planning_contract": "director_segments_v1"})
        self.assertEqual(self.run_cli("init", *args, "--apply", success=False)["code"], "PREVIEW_REQUIRED")
        self.run_cli("init", *args, "--preview-id", plan["preview_id"], "--apply")
        self.assertEqual(json.loads(self.state.read_text())["decisions"], first)
        args = ["--complete-spec", "--input", str(answers)]
        def supplement(medium):
            extra = [self.answer("production_requirements", {"medium": medium}, "second")]
            answers.write_text(json.dumps(extra))
            return extra
        supplement("animation_2d")
        token = self.run_cli("update-state", *args)["result"]["preview_id"]
        extra = supplement("live_action")
        self.assertEqual(self.run_cli("update-state", *args, "--apply", "--preview-id", token,
                                      success=False)["code"], "PREVIEW_CHANGED")
        self.assertEqual(self.run_cli("recover")["result"]["readiness"]["unconfirmed_spec"], ["medium"])
        token = self.run_cli("update-state", *args)["result"]["preview_id"]
        self.run_cli("update-state", *args, "--apply", "--preview-id", token)
        before = [p.read_bytes() for p in (self.config, self.state, self.script)]
        recovered = self.run_cli("recover")["result"]
        self.assertEqual(recovered["readiness"]["status"], "READY")
        self.assertEqual(recovered["state"]["decisions"], first + extra)
        self.assertEqual(recovered["state"]["open_questions"], [])
        self.assertEqual(before, [p.read_bytes() for p in (self.config, self.state, self.script)])

    def test_p0b_no_inference_and_invalid_spec(self):
        from test_production_acceptance_gates_728 import production
        from production_state import Error, initialize
        for key, invalid in (("aspect_ratio", ["0:1", "-1:2", "1:0", "", 9, [], None]),
                             ("medium", ["film", 1, {}, None])):
            for value in invalid:
                with self.subTest(value=value), self.assertRaises(Error):
                    initialize(self.config, dict(self.data, production_spec={key: value}))
        for medium in ("animation_2d", "animation_3d", "hybrid", "live_action"):
            record = self.answer("production_requirements", {"medium": medium})
            facts = initialize(self.config, self.data, decisions=[record])["readiness"]
            self.assertEqual(facts["unconfirmed_spec"], ["aspect_ratio"])
            self.assertEqual(facts["confirmed_spec"], {"medium": medium})
        self.assertFalse(self.project.exists())

    def test_p0b_project_evidence_and_withdrawal(self):
        from test_production_acceptance_gates_728 import production
        from production_state import initialize
        from production_decisions import project_readiness
        spec = {"medium": "live-action", "aspect_ratio": "16:9", "platform": "legacy"}
        data = dict(self.data, production_spec=spec)
        records = [self.answer("scope", "all"), self.answer("authorization", "approved")]
        self.assertEqual(initialize(self.config, data, decisions=records)["readiness"]["unconfirmed_spec"],
                         ["aspect_ratio", "medium"])
        records.append(self.answer("production_requirements", dict(spec, aspect_ratio="1920:1080",
                                                                   video_model={"id": "legacy"})))
        plan = initialize(self.config, data, decisions=records)
        self.assertEqual(plan["readiness"]["status"], "READY")
        state = plan["initial_state"]
        data["scope"]["authorization_note"] = "approved"
        self.assertEqual(project_readiness(data, state, "P10")["status"], "READY")
        revoke = self.answer("production_requirements", {"medium": None}, "withdraw")
        revoke["scope"]["workline"] = "local"
        revoke["decided_at"] = "2026-12-21T00:00:00Z"
        state["decisions"].append(revoke)
        self.assertEqual(project_readiness(data, state, "P10", "local")["unconfirmed_spec"], ["medium"])
        self.assertEqual(project_readiness(data, state, "P10", "other")["status"], "READY")

    def test_p0b_changed_script_and_completion_rollback(self):
        from unittest.mock import patch
        from test_production_acceptance_gates_728 import production
        import production_state as runtime
        del self.data["script_input"]["sha256"]
        token = runtime.initialize(self.config, self.data)["preview_id"]
        self.script.write_text("revised")
        with self.assertRaises(runtime.Error):
            runtime.initialize(self.config, self.data, True, preview_id=token)
        self.assertFalse(self.project.exists())
        runtime.initialize(self.config, self.data, True)
        before = [p.read_bytes() for p in (self.config, self.state)]
        records = [self.answer("production_requirements", {"medium": "hybrid"})]
        plan = runtime.complete_spec(self.config, records, False, None)
        write = runtime.atomic
        def fail_config(path, *args, **kwargs):
            if path == self.config:
                raise OSError("config write failed")
            write(path, *args, **kwargs)
        with patch.object(runtime, "atomic", fail_config), self.assertRaises(OSError):
            runtime.complete_spec(self.config, records, True, plan["preview_id"])
        self.assertEqual(before, [p.read_bytes() for p in (self.config, self.state)])

    def test_independent_init_and_external_readonly_script(self):
        self.run_cli("init", "--input", str(self.input))
        self.assertFalse(self.project.exists())
        self.run_cli("init", "--input", str(self.input), "--apply")
        state = self.run_cli("state")["result"]
        self.assertEqual([x["phase"] for x in state["phases"]], ["P10", "P14"])
        self.assertTrue(state["script_input"]["read_only"])
        self.assertEqual(self.script.read_text(), "Script")
        self.assertEqual(self.run_cli("recover")["result"]["configuration"],
                         dict(self.data, production_spec={"planning_contract": "director_segments_v1"}))
        self.assertEqual(self.run_cli("init", "--input", str(self.input), "--apply",
                                      success=False)["code"], "TARGET_EXISTS")

    def test_reject_unauthorized_script_and_cross_scope(self):
        self.data["script_input"]["external_read_only"] = False
        self.input.write_text(json.dumps(self.data))
        self.assertEqual(self.run_cli("init", "--input", str(self.input),
                                      success=False)["code"], "EXTERNAL_INPUT_NOT_AUTHORIZED")
        self.data["script_input"]["external_read_only"] = True
        self.data["scope"]["enabled_phases"] = ["P9"]
        self.input.write_text(json.dumps(self.data))
        self.run_cli("init", "--input", str(self.input), success=False)
        self.assertFalse(self.project.exists())

    def test_reject_changed_script(self):
        self.script.write_text("changed")
        self.assertEqual(self.run_cli("init", "--input", str(self.input),
                                      success=False)["code"], "SCRIPT_CHANGED")

    def test_update_state(self):
        self.run_cli("init", "--input", str(self.input), "--apply")
        state = json.loads(self.state.read_text())
        state["phases"][0]["lifecycle"] = "in_progress"
        self.input.write_text(json.dumps(state))
        self.run_cli("update-state", "--input", str(self.input))
        self.assertEqual(json.loads(self.state.read_text())["phases"][0]["lifecycle"], "pending")
        self.run_cli("update-state", "--input", str(self.input), "--apply")
        self.assertEqual(json.loads(self.state.read_text()), state)

    def test_independent_state_registration_and_recovery_contract(self):
        self.data["scope"]["workline"] = "line-a"
        self.input.write_text(json.dumps(self.data))
        self.run_cli("init", "--input", str(self.input), "--apply")
        state = json.loads(self.state.read_text())
        self.assertEqual(state["current_phase"], "P10")
        self.assertEqual(state["range"], "all")
        self.assertEqual(state["workline"], "line-a")
        self.assertEqual(state["artifacts"], [])
        self.assertEqual(state["open_questions"], ["P0-B:scope", "P0-B:authorization",
                                                   "P0-B:aspect_ratio", "P0-B:medium"])
        inventory = rec("INV", "inventory", {"unit_ids": [], "scene_ids": [],
            "asset_ids": [], "category_counts": dict.fromkeys(CATEGORIES, 0), "image_figures": [], "white_block_checks": []})
        artifact = pair(self.staging, "P10", "asset_inventory", "assets", "inventory.md", [inventory])
        artifact["shared_with"] = ["line-b"]
        state.update(current_task="N2D-P10-T03", status="in_progress",
                     open_questions=["source review"], artifacts=[artifact])
        self.publish(state)
        self.assertEqual(self.run_cli("recover")["result"]["state"], state)
        for change in ({"current_phase": "P9"}, {"current_task": "N2D-P11-T03"},
                       {"screenplay_project_id": "other"}, {"workline": "line-b"},
                       {"range": "another"}, {"artifacts": [{"artifact_id": "broken"}]},
                       {"open_questions": [{}]},
                       {"artifacts": [dict(state["artifacts"][0], path="../outside.md")]},
                       {"artifacts": [dict(state["artifacts"][0], path="production-state.json")]}):
            self.input.write_text(json.dumps(dict(state, **change)))
            self.run_cli("update-state", "--input", str(self.input), "--apply", success=False)
            self.assertEqual(json.loads(self.state.read_text()), state)

    def test_registry_uses_production_only(self):
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production_state.py"
        for task, code in (("N2D-P0B-T05", 0), ("N2D-P0-T05", 1), ("N2D-P6-T01", 1)):
            result = subprocess.run([sys.executable, str(cli), "task", task], cwd=self.root,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            if code == 0:
                self.assertEqual(payload["result"]["id"], task)
                self.assertNotIn("ancient-text-to-drama", result.stdout)
            else:
                self.assertEqual(payload["code"], "TASK_NOT_FOUND")

    def test_full_production_entry_without_a_or_legacy(self):
        repo = self.root / "isolated"
        original = ROOT / ".agents/skills"
        skills = repo / ".agents/skills"
        skills.mkdir(parents=True)
        (repo / ".git").mkdir()
        for name in ("storyboard-director", "visual-asset-prompt-design", "storyboard-development",
                     "shot-prompt-design", "audio-editing-design", "ai-production-prompt-development",
                     "acting-performance-design", "cinematography-design", "scene-blocking-design",
                     "editing-and-transition-design", "fight-scene-director",
                     "visual-effects-design", "director-narrative-design"):
            shutil.copytree(original / name, skills / name)
        cli = skills / "storyboard-director/scripts/production.py"
        def invoke(*args, code=0):
            result = subprocess.run([sys.executable, str(cli), *map(str,args)], cwd=self.root,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            return json.loads(result.stdout)
        invoke("init", "--config", self.config, "--input", self.input, "--apply")
        self.assertEqual(invoke("project", "context", "--config", self.config, "--workline", "line-a", code=2)
                         ["result"]["script"]["content"], "Script")
        self.assertEqual(invoke("template", "PROP-1")["status"], "OK")
        invoke("task", "N2D-P0B-T05")
        p10_context = self.root / "p10-context.json"
        p10_context.write_text(json.dumps({"continuity_review": False}), encoding="utf-8")
        p10 = invoke("task", "N2D-P10-T01", "--context", p10_context)
        self.assertEqual(p10["result"]["id"], "N2D-P10-T01")
        self.assertFalse((repo / "project" / "screenplay-project.json").exists())
        self.assertFalse((repo / "project" / "screenplay-state.json").exists())
        invoke("task", "N2D-P6-T01", code=1)
        task = invoke("task", "N2D-P0B-T01")["result"]
        entry, = [item for item in task["resources"] if item["id"] == "n2d-p0b-t01"]
        package = (cli.parents[1] / "SKILL.md").read_text(encoding="utf-8")
        section = package[package.index("### N2D-P0B-T01"):package.index("### N2D-P0B-T02")]
        self.assertEqual(entry["content"].strip(), section.strip())
        source_request = self.root / "sources.json"
        source_request.write_text(json.dumps(dict(scope="all", revision="v1", sources=[
            dict(path=str(self.script), unit="film", revision="v1")])), encoding="utf-8")
        inspected = invoke("script", "inspect", "--input", source_request)["result"]
        self.assertEqual(inspected["units"], [dict(unit="film", text="Script")])
        self.assertFalse((skills / "screenplay-engine").exists())
        self.assertFalse((skills / "drama-director").exists())
        self.assertFalse((skills / "ancient-text-to-drama").exists())
        self.assertFalse((repo / "scripts").exists())

    def horizontal_setup(self):
        self.cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        self.data["scope"] = {"enabled_phases": ["P11", "P12"], "workline": "line-a"}
        self.input.write_text(json.dumps(self.data))
        self.run_cli("init", "--input", str(self.input), "--apply")
        state = json.loads(self.state.read_text())
        state.update(current_task="N2D-P11-T05", status="in_progress",
                     open_questions=["unrelated decision"])
        # A board and a distinct production panel are actual registered evidence.
        state["artifacts"] = [self.board_pair(), pair(self.staging, "P11", "storyboard_panels",
            "review", "panels/SC000001/production.md", [
                rec("PANEL", "panel", {"panel_id":"PANEL", "shot_ref":"SC000001-SH0001",
                    "phase_refs":[], "purpose":"design evidence", "shot_size":"wide",
                    "selection_kind":"production",
                    "source_refs":[{"kind":"shot","id":"SC000001-SH0001"}]}),
                rec("COVERAGE", "panel_coverage", {"selection_kind":"production",
                    "scope_refs":[{"kind":"shot","id":"SC000001-SH0001"}],
                    "basis":"测试确认范围", "decision_ref":"测试用户确认"})])]
        self.publish(state)
        return state

    def publish(self, state, *, success=True):
        self.input.write_text(json.dumps(state))
        return self.run_cli("update-state", "--input", str(self.input), "--staging-dir", str(self.staging),
                            "--apply", success=success)

    def board_pair(self, revision="r1", text="board"):
        data={"scene_id":"SC000001", "ordered_shots":[{"shot_id":"SC000001-SH0001",
            "duration_budget_ms":1000, "phase_ids":[], "locator":{"heading":"BOARD","block":1},
            "professional_refs":[], "camera":{"shot_size":"wide","equivalent_focal_mm":35,"angle":"eye",
            "movement":"static","purpose":"show space"}, "sound_refs":[]}],
            "entry_state":{}, "state_events":[], "exit_state":{}, "style_ref":{},
            "white_block_check":{"required":False,"trigger_codes":[],"evidence_locator":{"heading":"BOARD","block":0}}}
        return pair(self.staging,"P11","storyboard","board","SC000001.md",[rec("BOARD","storyboard",data)],
                    revision=revision,prompt_text={"BOARD":text})

    def horizontal_ref(self, ident, revision=None):
        state = json.loads(self.state.read_text())
        a = next(a for a in state["artifacts"] if a["artifact_id"] == ident)
        return {"artifact_id": ident, "revision": revision or a["revision"], "sha256": a["sha256"]}

    def board_path(self):
        return self.project / "P11-storyboards/line-a/SC000001.md"

    def horizontal_request(self, task, mode, instance="case-1", **extra):
        definitions = json.loads((ROOT / ".agents/skills/storyboard-director/references/task-definitions.json").read_text())
        version = next((t["definition_version"] for t in definitions["tasks"] if t["id"] == task), "1")
        return dict({"instance_id": instance, "task_id": task, "mode": mode,
                     "project": "demo", "workline": "line-a", "range": "all",
                     "locator": "scene-1/shot-2", "origin_locator": "scene-1/shot-1",
                     "completed_boundary": "scene-1/start", "return_condition": "original criteria reviewed",
                     "authorization": "fixture user request", "script_revision": "v1",
                     "script_sha256": self.data["script_input"]["sha256"],
                     "definition_version": version, "context": {},
                     "source_refs": [self.horizontal_ref("board")]}, **extra)

    def horizontal_action(self, action, request, *, success=True, apply=True):
        before = self.state.read_bytes()
        self.input.write_text(json.dumps(request))
        args = ["--horizontal-action", action, "--input", str(self.input)]
        if apply:
            args.append("--apply")
        reply = self.run_cli("update-state", *args, success=success)
        if not success or not apply:
            self.assertEqual(self.state.read_bytes(), before)
        return reply

    def horizontal_context(self):
        return self.run_cli("recover")["result"]["horizontal_context"]

    def register_review_evidence(self, ident, *, success=True, **changes):
        item = self.horizontal_context()
        payload = {k: item[k] for k in ("instance_id", "task_id", "definition_version", "mode",
                   "range", "script_revision", "script_sha256", "source_refs")}
        payload.update(target_locator=item["locator"], findings=[], conclusion="fixture reviewed")
        payload.update(changes)
        kind=payload.pop("kind", "professional_review")
        state = json.loads(self.state.read_text())
        old=next((a for a in state["artifacts"] if a["artifact_id"]=="reviews"),None)
        prior=[] if old is None else json.loads((self.project/old["record_path"]).read_text())["records"]
        records=prior+[rec(ident, kind, payload)]
        # pair generates identical existing headings/prose, and then the new chapter.
        a=pair(self.staging,"P11","professional_review","reviews","reviews/SC000001.md",records,
               revision="r"+str(len(records)))
        state["artifacts"]=[item for item in state["artifacts"] if item["artifact_id"]!="reviews"]+[a]
        self.publish(state,success=success)
        return self.horizontal_ref("reviews") if success else None

    def test_review_guidance_distinguishes_record_target_and_finding_locations(self):
        origin = self.horizontal_setup()
        context = {"cross_professional_review": True}
        req = self.horizontal_request("N2D-P11-CAM-T02", "diagnosis", context=context)
        self.input.write_text(json.dumps(context))
        result = self.run_cli("task", req["task_id"], "--context", str(self.input),
                              "--workline", "line-a")["result"]
        texts = {r["id"]: r["content"] for r in result["resources"]}
        self.assertNotIn("n2d-p11-professional-review-evidence", texts)
        self.input.write_text(json.dumps({}))
        single = self.run_cli("task", req["task_id"], "--context", str(self.input),
                              "--workline", "line-a")["result"]
        single_texts = {r["id"]: r["content"] for r in single["resources"]}
        self.assertNotIn("n2d-p11-professional-review-contract", single_texts)
        evidence = single_texts["n2d-p11-professional-review-evidence"]
        for requirement in ("审查章节", "被审位置", "问题位置", "不得重复", "旧版", "reviews/<SC>.md"):
            self.assertIn(requirement, evidence)
        self.assertEqual(texts["n2d-p11-professional-review-contract"].count(evidence), 1)
        for field in ("data.target_locator", "findings", "scene_unit_map", "origin_locator"):
            self.assertIn(field, evidence)
        self.assertNotIn(r"\n", evidence)

        self.horizontal_action("start", req)
        active = self.horizontal_context()
        self.assertEqual(active["origin"]["locator"], req["origin_locator"])
        self.assertNotEqual(active["locator"], req["origin_locator"])
        before = self.state.read_bytes(), self.board_path().read_bytes()
        payload = {k: req[k] for k in ("instance_id", "task_id", "definition_version", "mode",
                                       "range", "script_revision", "script_sha256", "source_refs")}
        finding = dict(locator="shot-2/frame", criterion="visibility", evidence="board",
                       finding="occluded", responsibility="cinematography-design")
        payload.update(findings=[finding], conclusion="reviewed")
        for fields, code in (
            ({}, "INVALID_RECORD_STRUCTURE"),
            ({"locator": req["locator"]}, "INVALID_RECORD_STRUCTURE"),
            ({"locator": req["locator"], "target_locator": req["locator"]}, "DUPLICATED_RECORD_PAYLOAD"),
        ):
            with self.subTest(fields=fields):
                state = json.loads(self.state.read_text())
                record = rec("REV", "professional_review", dict(payload, **fields))
                artifact = pair(self.staging, "P11", "professional_review", "reviews",
                                "reviews/SC000001.md", [record])
                state["artifacts"].append(artifact)
                self.assertEqual(self.publish(state, success=False)["code"], code)
                self.assertEqual((self.state.read_bytes(), self.board_path().read_bytes()), before)
                for key in ("path", "record_path"):
                    self.assertFalse((self.project / artifact[key]).exists())

        ref = self.register_review_evidence("REV", findings=[finding])
        result = self.run_cli("project", "query", "--kind", "professional_review",
                              "--id", "REV", "--workline", req["workline"])["result"]
        row, = result["records"]
        self.assertEqual(row["source_locator"]["locator"]["heading"], "REV")
        self.assertEqual(row["payload"]["target_locator"], req["locator"])
        self.assertEqual(row["payload"]["findings"], [finding])
        self.horizontal_action("complete", {"instance_id": req["instance_id"],
                                            "reviewed": True, "evidence": [ref]})
        restored = json.loads(self.state.read_text())
        self.assertEqual(restored["artifacts"].pop()["artifact_id"], "reviews")
        self.assertEqual(restored, origin)
        self.assertEqual(self.board_path().read_bytes(), before[1])

    def test_block_diagnosis_and_review_accept_absent_false_and_true_collaboration_context(self):
        self.horizontal_setup()
        for task_id, mode in (("N2D-P11-BLOCK-T02", "diagnosis"),
                              ("N2D-P11-BLOCK-T03", "review")):
            for index, context in enumerate(({}, {"cross_professional_review": False},
                                             {"cross_professional_review": True})):
                with self.subTest(task=task_id, context=context):
                    instance = f"block-review-{task_id[-3:]}-{index}"
                    request = self.horizontal_request(task_id, mode, instance, context=context)
                    self.horizontal_action("start", request)
                    evidence = self.register_review_evidence(instance + "-evidence")
                    self.horizontal_action("complete", {
                        "instance_id": instance, "reviewed": True, "evidence": [evidence],
                    })
                    self.assertEqual(json.loads(self.state.read_text())["current_task"], "N2D-P11-T05")

    def test_block_review_locations_survive_failed_registration_and_retry(self):
        finding = dict(locator="SC000001-SH0001/交接", criterion="接稳之后才能松手",
                       evidence="来客尚未接触信封", finding="原手提前松开", responsibility="scene-blocking-design")
        self._check_review_locations("N2D-P11-BLOCK-T02", "N2D-P11-BLOCK-T03",
                                     {"prop_interaction": True, "spatial_continuity": True}, finding)

    def test_block_initial_design_uses_script_without_old_shot(self):
        definitions = json.loads((self.skill / "references/task-definitions.json").read_text())
        tid = "N2D-P11-BLOCK-T01"
        version = next(t["definition_version"] for t in definitions["tasks"] if t["id"] == tid)
        self._start_script_design(tid, version, {"spatial_layout": True})

    def test_camera_review_locations_survive_failed_registration_and_retry(self):
        finding = dict(locator="SC000001-SH0001/交接", criterion="双方手位同时可辨",
                       evidence="前肩挡住接信手", finding="交接不可见", responsibility="cinematography-design")
        self._check_review_locations("N2D-P11-CAM-T02", "N2D-P11-CAM-T03",
                                     {"camera_geometry": True, "composition_and_framing": True}, finding)

    def test_director_review_locations_survive_failed_registration_and_retry(self):
        keys = ("perspective", "audience_information", "dramatic_beats", "audience_tension",
                "narrative_time_space", "visual_rhetoric", "genre_medium", "vo_os")
        context = dict.fromkeys(keys, False)
        context["audience_information"] = True
        finding = dict(locator="SC000001-SH0001/封口", criterion="揭示顺序", evidence="封口可辨",
                       finding="提前揭示", responsibility="director-narrative-design")
        self._check_review_locations("N2D-P11-DIR-T02", "N2D-P11-DIR-T03", context, finding)

    def test_act_review_locations_survive_failed_registration_and_retry(self):
        finding = dict(locator="SC000001-SH0001/停笔", criterion="听者反应时点", evidence="尚未听清名字",
                       finding="无依据提前认人", responsibility="acting-performance-design")
        self._check_review_locations("N2D-P11-ACT-T02", "N2D-P11-ACT-T03",
                                     {"dialogue_or_listening": True, "character_profile": True}, finding)

    def _check_review_locations(self, diagnosis_task, review_task, context, finding):
        # Build the candidate directly. The success helper supplies target_locator itself.
        origin = self.horizontal_setup()
        history = []
        for task_id, mode in ((diagnosis_task, "diagnosis"), (review_task, "review")):
            with self.subTest(mode=mode):
                request = self.horizontal_request(task_id, mode, instance=mode, context=context,
                                                  locator="SC000001-SH0001")
                self.horizontal_action("start", request)
                active = self.horizontal_context()
                self.assertEqual(active["origin"]["locator"], request["origin_locator"])
                self.assertEqual(active["completed_boundary"], request["completed_boundary"])
                payload = {k: request[k] for k in ("instance_id", "task_id", "definition_version",
                           "mode", "range", "script_revision", "script_sha256", "source_refs")}
                payload.update(findings=[finding] if mode == "diagnosis" else [], conclusion="已核对")
                before = self.state.read_bytes(), self.board_path().read_bytes()
                target = request["locator"]

                def publish_candidate(fields, success, *, keep_history=True):
                    row = rec(mode, "professional_review", dict(payload, **fields))
                    candidate = json.loads(self.state.read_text())
                    candidate["artifacts"] = [a for a in candidate["artifacts"] if a["artifact_id"] != "reviews"]
                    candidate["artifacts"].append(pair(
                        self.staging, "P11", "professional_review", "reviews", "reviews/SC000001.md",
                        (history if keep_history else []) + [row], revision=f"r{len(history) + 1}"))
                    result = self.publish(candidate, success=success)
                    if success:
                        history.append(row)
                    return result

                for fields, code in (({}, "INVALID_RECORD_STRUCTURE"),
                                     ({"locator": target}, "INVALID_RECORD_STRUCTURE"),
                                     ({"locator": target, "target_locator": target}, "DUPLICATED_RECORD_PAYLOAD")):
                    self.assertEqual(publish_candidate(fields, False)["code"], code)
                    self.assertEqual((self.state.read_bytes(), self.board_path().read_bytes()), before)

                if history:
                    rejected = publish_candidate({"target_locator": target}, False, keep_history=False)
                    self.assertEqual(rejected["code"], "REVIEW_HISTORY_CHANGED")
                    self.assertEqual((self.state.read_bytes(), self.board_path().read_bytes()), before)
                publish_candidate({"target_locator": target}, True)
                row, = self.run_cli("project", "query", "--workline", "line-a", "--kind",
                                    "professional_review", "--id", mode)["result"]["records"]
                self.assertEqual(row["source_locator"]["locator"]["heading"], mode)
                self.assertEqual(row["payload"]["target_locator"], target)
                self.assertEqual(row["payload"]["findings"], payload["findings"])
                self.horizontal_action("complete", {"instance_id": mode, "reviewed": True,
                                                    "evidence": [self.horizontal_ref("reviews")]})
                restored = json.loads(self.state.read_text())
                artifact = restored["artifacts"].pop()
                saved = json.loads((self.project / artifact["record_path"]).read_text(encoding="utf-8"))
                self.assertEqual(saved["records"], history)
                self.assertEqual(restored, origin)
                self.assertEqual(self.board_path().read_bytes(), before[1])

    def test_dir_diagnosis_evidence_query_and_isolation(self):
        self.horizontal_setup()
        keys = ("perspective", "audience_information", "dramatic_beats", "audience_tension",
                "narrative_time_space", "visual_rhetoric", "genre_medium", "vo_os")
        req = self.horizontal_request("N2D-P11-DIR-T02", "diagnosis", context=dict.fromkeys(keys, False))
        self.horizontal_action("start", req)
        before = self.board_path().read_bytes()
        baseline = self.run_cli("project", "context", "--workline", "line-a")["result"]
        change = self.root / "change.json"
        change.write_text(json.dumps(self.horizontal_ref("board")))
        def affected():
            return self.run_cli("project", "affected", "--workline", "line-a",
                                "--input", str(change), success=False)["result"]
        baseline_affected = affected()
        for index, (field, value) in enumerate((("instance_id", "wrong"), ("target_locator", "wrong"),
                             ("definition_version", "wrong"), ("range", "wrong"),
                             ("script_revision", "wrong"), ("source_refs", []),
                             ("task_id", "N2D-P11-CAM-T02"),
                             ("script_sha256", "0" * 64),
                             ("source_refs", [dict(req["source_refs"][0], sha256="0" * 64)]),
                             ("findings", [{}]), ("kind", "storyboard"))):
            # Bad structural evidence must fail publication. Well-formed but
            # mismatched evidence must fail completion. Isolate each test case.
            prior = self.state.read_bytes()
            invalid_structure = (field in ("findings", "kind") or (field=="source_refs" and not value))
            ref = self.register_review_evidence("bad-" + str(index) + "-" + field,
                                                success=not invalid_structure, **{field: value})
            if not invalid_structure:
                self.horizontal_action("complete", {"instance_id":"case-1","reviewed":True,
                                                    "evidence":[ref]}, success=False)
                self.state.write_bytes(prior)
                (self.project/"P11-storyboards/line-a/reviews/SC000001.md").unlink()
                (self.project/"records/line-a/P11/reviews/SC000001.json").unlink()
        self.register_review_evidence("multiple-records")
        duplicate = self.register_review_evidence("second-same-instance")
        self.horizontal_action("complete", {"instance_id":"case-1","reviewed":True,
                                            "evidence":[duplicate]}, success=False)
        self.state.write_bytes(prior)
        (self.project/"P11-storyboards/line-a/reviews/SC000001.md").unlink()
        (self.project/"records/line-a/P11/reviews/SC000001.json").unlink()
        foreign = self.run_cli("project", "query", "--kind", "professional_review",
                               "--workline", "line-b", success=False)
        self.assertEqual(foreign["diagnostics"][0]["code"], "PROJECT_SCOPE_MISMATCH")
        ref = self.register_review_evidence("valid-diagnosis")
        result = self.run_cli("project", "query", "--kind", "professional_review",
                              "--id", "valid-diagnosis", "--workline", "line-a")["result"]
        self.assertEqual(result["records"][0]["payload"]["instance_id"], "case-1")
        self.assertEqual(result["records"][0]["version"]["sha256"], ref["sha256"])
        normal = self.run_cli("project", "context", "--workline", "line-a")["result"]
        self.assertFalse(any(r["kind"] == "professional_review" for r in normal["records"]))
        self.assertEqual(normal, baseline)
        self.assertEqual(affected(), baseline_affected)
        self.horizontal_action("complete", {"instance_id": "case-1", "reviewed": True,
                                            "evidence": [ref]})
        self.assertEqual(self.board_path().read_bytes(), before)

    def test_new_action_reviews_reject_retired_ids_and_preserve_source(self):
        self.horizontal_setup()
        original = self.board_path().read_bytes()
        for owner in ("FIGHT", "VFX"):
            instance = "review-" + owner
            request = self.horizontal_request(f"N2D-P11-{owner}-T03", "review", instance)
            self.horizontal_action("start", request)
            self.register_review_evidence(instance, success=False, task_id="N2D-P11-REAL-T03")
            ref = self.register_review_evidence(instance)
            self.horizontal_action("complete", {"instance_id": instance, "reviewed": True,
                                                "evidence": [ref]})
            self.assertEqual(original, self.board_path().read_bytes())

    def test_horizontal_registered_tasks_and_dry_run(self):
        self.horizontal_setup()
        definitions = json.loads((ROOT / ".agents/skills/storyboard-director/references/task-definitions.json").read_text())
        tasks = [t for t in definitions["tasks"] if t["phase"] == "P11" and not t["dependencies"]]
        self.assertEqual(len(tasks), 21)
        self.assertEqual(len([t for t in tasks if not t["id"].startswith("N2D-P11-DIR-")]), 18)
        modes = {"T01": "design", "T02": "diagnosis", "T03": "review"}
        for task in tasks:
            with self.subTest(task=task["id"]):
                required_context = {key: False if False in choices else choices[0]
                                    for key, choices in task.get("context_choices", {}).items()}
                req = self.horizontal_request(task["id"], modes[task["id"].rsplit("-", 1)[-1]],
                                              context=required_context)
                result = self.horizontal_action("start", req, apply=False)["result"]
                self.assertEqual(result["state"]["current_task"], task["id"])
                self.assertFalse(result["applied"])
        self.assertFalse((self.project / "task-log.json").exists())
        req = self.horizontal_request("N2D-P11-NOTREGISTERED-T99", "design")
        self.assertEqual(self.horizontal_action("start", req, success=False)["code"], "TASK_NOT_FOUND")

    def test_dir_registered_instance_uses_unchanged_horizontal_lifecycle(self):
        origin = self.horizontal_setup()
        keys = ("perspective", "audience_information", "dramatic_beats", "audience_tension",
                "narrative_time_space", "visual_rhetoric", "genre_medium", "vo_os")
        context = dict.fromkeys(keys, False)
        context["perspective"] = True
        req = self.horizontal_request("N2D-P11-DIR-T03", "review", "dir-review", context=context)
        self.assertEqual(self.horizontal_action("start", dict(req, context=dict(context, invented=True)),
                                                success=False)["code"], "INVALID_TASK_CONTEXT")
        self.horizontal_action("start", req)
        self.assertEqual(self.horizontal_context()["task_id"], req["task_id"])
        self.assertEqual(self.horizontal_context()["context"], context)
        self.horizontal_action("pause", {"instance_id": "dir-review", "completed_boundary": "shot-1", "question": "check"})
        self.assertEqual(self.horizontal_context()["lifecycle"], "blocked")
        self.horizontal_action("resume", {"instance_id": "dir-review", "resolved": True})
        self.horizontal_action("complete", {"instance_id": "dir-review", "reviewed": True,
                                             "evidence": [self.register_review_evidence("dir-lifecycle-review")]})
        restored = json.loads(self.state.read_text())
        self.assertEqual(restored["artifacts"].pop()["artifact_id"], "reviews")
        self.assertEqual(restored, origin)

    def test_dir_t01_design_checkpoints_pauses_recovers_and_returns_to_origin(self):
        origin = self.horizontal_setup()
        keys = ("perspective", "audience_information", "dramatic_beats", "audience_tension",
                "narrative_time_space", "visual_rhetoric", "genre_medium", "vo_os")
        context = dict.fromkeys(keys, False)
        req = self.horizontal_request("N2D-P11-DIR-T01", "design", "dir-design", context=context)
        for change, code in (
            ({"workline": "line-b"}, "TASK_SCOPE_MISMATCH"),
            ({"range": "scene-9"}, "TASK_SCOPE_MISMATCH"),
            ({"script_revision": "stale"}, "TASK_SCRIPT_VERSION_MISMATCH"),
            ({"definition_version": "1"}, "TASK_DEFINITION_VERSION_MISMATCH"),
        ):
            self.assertEqual(
                self.horizontal_action("start", dict(req, **change), success=False)["code"],
                code,
            )
        self.horizontal_action("start", req)
        self.horizontal_action("checkpoint", {"instance_id": "dir-design",
                                                 "completed_boundary": "scene-1/beat-2"})
        self.horizontal_action("pause", {"instance_id": "dir-design",
                                          "completed_boundary": "scene-1/beat-2",
                                          "question": "confirm narrative intention"})
        recovered = self.run_cli("recover")["result"]["horizontal_context"]
        self.assertEqual(recovered["task_id"], "N2D-P11-DIR-T01")
        self.assertEqual(recovered["completed_boundary"], "scene-1/beat-2")
        self.horizontal_action("resume", {"instance_id": "dir-design", "resolved": True})
        self.horizontal_action("complete", {"instance_id": "dir-design", "reviewed": True,
                                             "evidence": [self.horizontal_ref("review")]})
        self.assertEqual(
            self.horizontal_action("complete", {"instance_id": "dir-design", "reviewed": True,
                                                "evidence": [self.horizontal_ref("review")]},
                                   success=False)["code"],
            "HORIZONTAL_INSTANCE_MISMATCH",
        )
        self.assertEqual(json.loads(self.state.read_text()), origin)

    def test_dir_t02_revision_requires_authorization_and_p11_source_then_restores_origin(self):
        origin = self.horizontal_setup()
        keys = ("perspective", "audience_information", "dramatic_beats", "audience_tension",
                "narrative_time_space", "visual_rhetoric", "genre_medium", "vo_os")
        context = dict.fromkeys(keys, False)
        # A P12 artifact is not an authorized DIR revision source.
        state = json.loads(self.state.read_text())
        state["artifacts"].append(pair(self.staging,"P12","reference_plan","asset","SC000001-wiring.md",
            [rec("WIRING","reference_plan",{"segment_ref":ref("video","SEG000001"),
                "reference_plan":[],"reference_bindings":[]})], revision="a1"))
        self.publish(state)
        origin = json.loads(self.state.read_text())
        diagnosis = self.horizontal_request("N2D-P11-DIR-T02", "diagnosis", "dir-diagnosis", context=context)
        unauthorized = self.horizontal_request("N2D-P11-DIR-T02", "revision", "dir-unauthorized", context=context)
        self.assertEqual(self.horizontal_action("start", unauthorized, success=False)["code"],
                         "TASK_REVISION_AUTHORIZATION_REQUIRED")
        self.horizontal_action("start", diagnosis)
        diagnosis_source_before = self.board_path().read_bytes()
        self.horizontal_action("pause", {"instance_id": "dir-diagnosis",
                                          "completed_boundary": "scene-1/shot-2",
                                          "question": "localized narrative issue"})
        self.assertEqual(self.board_path().read_bytes(), diagnosis_source_before)

        invalid_source = self.horizontal_request(
            "N2D-P11-DIR-T02", "revision", "dir-invalid-source", context=context,
            revision_authorized=True, source_refs=[self.horizontal_ref("asset", "a1")],
        )
        self.assertEqual(self.horizontal_action("repair", {"instance_id": "dir-diagnosis",
                                                   "repair": invalid_source}, success=False)["code"],
                         "TASK_REVISION_SOURCE_NOT_P11")

        repair = self.horizontal_request("N2D-P11-DIR-T02", "revision", "dir-repair",
                                         context=dict(context, cross_professional_review=True,
                                                      upstream_recovery=True), revision_authorized=True)
        self.horizontal_action("repair", {"instance_id": "dir-diagnosis", "repair": repair})
        active = self.horizontal_context()
        self.assertEqual(active["parent"]["task_id"], "N2D-P11-DIR-T02")
        self.assertEqual(active["context"], repair["context"])
        self.assertTrue(active["context"]["cross_professional_review"])
        self.assertTrue(active["context"]["upstream_recovery"])
        state = json.loads(self.state.read_text())
        updated_board = self.board_pair("r2", "DIR narrative revision")
        state["artifacts"][0] = updated_board
        self.publish(state)
        revised = self.horizontal_ref("board", "r2")
        self.horizontal_action("complete", {"instance_id": "dir-repair", "reviewed": True,
                                             "impact_reviewed": True, "source_refs": [revised],
                                             "evidence": [self.horizontal_ref("review")]})
        self.assertTrue(self.horizontal_context()["needs_recheck"])
        self.horizontal_action("resume", {"instance_id": "dir-diagnosis", "resolved": True,
                                           "reviewed": True, "impact_reviewed": True,
                                           "source_refs": [revised]})
        self.horizontal_action("complete", {"instance_id": "dir-diagnosis", "reviewed": True,
                                             "evidence": [self.register_review_evidence("dir-post-repair-diagnosis")]})
        expected = json.loads(json.dumps(origin))
        expected["artifacts"][0] = updated_board
        restored = json.loads(self.state.read_text())
        self.assertEqual(restored["artifacts"].pop()["artifact_id"], "reviews")
        self.assertEqual(restored, expected)

    def test_dir_t03_readonly_review_rejects_source_as_evidence_and_restores_origin(self):
        origin = self.horizontal_setup()
        keys = ("perspective", "audience_information", "dramatic_beats", "audience_tension",
                "narrative_time_space", "visual_rhetoric", "genre_medium", "vo_os")
        context = dict.fromkeys(keys, False)
        req = self.horizontal_request("N2D-P11-DIR-T03", "review", "dir-independent-review", context=context)
        source_before = self.board_path().read_bytes()
        self.horizontal_action("start", req)
        self.horizontal_action("pause", {"instance_id": "dir-independent-review",
                                          "completed_boundary": "scene-1/shot-2",
                                          "question": "awaiting review input"})
        self.horizontal_action("resume", {"instance_id": "dir-independent-review", "resolved": True})
        self.assertEqual(self.horizontal_action(
            "complete", {"instance_id": "dir-independent-review", "reviewed": True,
                         "evidence": [self.horizontal_ref("board")]}, success=False)["code"],
            "TASK_READONLY_EVIDENCE_REQUIRED")
        self.horizontal_action("complete", {"instance_id": "dir-independent-review", "reviewed": True,
                                             "evidence": [self.register_review_evidence("dir-review")]})
        self.assertEqual(self.board_path().read_bytes(), source_before)
        restored = json.loads(self.state.read_text())
        self.assertEqual(restored["artifacts"].pop()["artifact_id"], "reviews")
        self.assertEqual(restored, origin)

    def test_act_new_design_can_use_script_location_without_existing_shot(self):
        definitions = json.loads((self.skill / "references/task-definitions.json").read_text())
        tid = "N2D-P11-ACT-T01"
        version = next(t["definition_version"] for t in definitions["tasks"] if t["id"] == tid)
        self._start_script_design(tid, version, {"character_profile": True})

    def test_cam_new_design_can_use_script_location_without_existing_shot(self):
        definitions = json.loads((self.skill / "references/task-definitions.json").read_text())
        tid = "N2D-P11-CAM-T01"
        version = next(t["definition_version"] for t in definitions["tasks"] if t["id"] == tid)
        self._start_script_design(tid, version, {"camera_geometry": True})

    def _start_script_design(self, task_id, version, context):
        self.cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        self.data["scope"] = {"enabled_phases": ["P11"], "workline": "line-a"}
        self.input.write_text(json.dumps(self.data))
        self.run_cli("init", "--input", str(self.input), "--apply")
        request = dict(instance_id="new-design", task_id=task_id, mode="design",
                       project="demo", workline="line-a", range="all", locator="script/paragraph-1",
                       origin_locator="script/start", completed_boundary="script/start",
                       return_condition="review the proposal", authorization="fixture design only",
                       script_revision="v1", script_sha256=self.data["script_input"]["sha256"],
                       definition_version=version, context=context, source_refs=[])
        self.horizontal_action("start", request)
        active = self.horizontal_context()
        self.assertEqual(active["locator"], request["locator"])
        self.assertEqual(active["source_refs"], [])
        self.assertFalse(active["revision_authorized"])
        self.assertFalse(self.board_path().exists())

    def test_horizontal_design_lifecycle_and_no_silent_overwrite(self):
        origin = self.horizontal_setup()
        req = self.horizontal_request("N2D-P11-ACT-T01", "design")
        for change, code in [
            ({"workline": "line-b"}, "TASK_SCOPE_MISMATCH"),
            ({"script_revision": "wrong"}, "TASK_SCRIPT_VERSION_MISMATCH"),
            ({"definition_version": "wrong"}, "TASK_DEFINITION_VERSION_MISMATCH"),
            ({"locator": ""}, "TASK_CONTEXT_INCOMPLETE"),
            ({"source_refs": [dict(self.horizontal_ref("board"), revision="r9")]}, "TASK_SOURCE_VERSION_MISMATCH"),
        ]:
            self.assertEqual(self.horizontal_action("start", dict(req, **change), success=False)["code"], code)
        self.horizontal_action("start", req)
        self.assertEqual(self.horizontal_context()["locator"], "scene-1/shot-2")
        state = json.loads(self.state.read_text())
        state["artifacts"][0]["revision"] = "unapproved"
        before = self.state.read_bytes()
        self.input.write_text(json.dumps(state))
        self.assertEqual(self.run_cli("update-state", "--input", str(self.input), "--apply",
                                     success=False)["code"], "RECORD_DOCUMENT_MISMATCH")
        self.assertEqual(self.state.read_bytes(), before)
        self.assertEqual(self.horizontal_action("start", dict(req, instance_id="case-2"), success=False)["code"],
                         "HORIZONTAL_TASK_ACTIVE")
        state = json.loads(self.state.read_text())
        for change in ({"open_questions": []}, {"current_task": "N2D-P11-T03"}, {"status": "accepted"}):
            before = self.state.read_bytes()
            self.input.write_text(json.dumps(dict(state, **change)))
            self.assertEqual(self.run_cli("update-state", "--input", str(self.input), "--apply",
                                         success=False)["code"], "MANAGED_TASK_TRANSITION_REQUIRED")
            self.assertEqual(self.state.read_bytes(), before)
        self.horizontal_action("checkpoint", {"instance_id": "case-1", "completed_boundary": "shot-1"})
        self.horizontal_action("pause", {"instance_id": "case-1", "completed_boundary": "shot-1", "question": "wait"})
        self.assertEqual(self.horizontal_context()["completed_boundary"], "shot-1")
        self.assertEqual(self.horizontal_context()["lifecycle"], "blocked")
        self.horizontal_action("complete", {"instance_id": "case-1", "reviewed": True,
                                            "evidence": [self.horizontal_ref("review")]}, success=False)
        self.horizontal_action("resume", {"instance_id": "case-1", "resolved": False}, success=False)
        self.horizontal_action("resume", {"instance_id": "case-1", "resolved": True})
        done = self.horizontal_action("complete", {"instance_id": "case-1", "reviewed": True,
                                                    "evidence": [self.horizontal_ref("review")]})["result"]
        self.assertEqual(done["resume_locator"]["locator"], "scene-1/shot-1")
        self.assertEqual(json.loads(self.state.read_text()), origin)
        self.horizontal_action("start", dict(req, instance_id="case-2", locator="scene-2/shot-1"))
        self.assertEqual(self.horizontal_context()["instance_id"], "case-2")

    def test_cam_readonly_evidence_is_independent_from_cross_professional_flag(self):
        self.horizontal_setup()
        for task_id, mode in (("N2D-P11-CAM-T02", "diagnosis"),
                              ("N2D-P11-CAM-T03", "review")):
            for index, context in enumerate(({}, {"cross_professional_review": False},
                                             {"cross_professional_review": True})):
                with self.subTest(task=task_id, context=context):
                    instance = f"cam-review-{task_id[-3:]}-{index}"
                    request = self.horizontal_request(task_id, mode, instance, context=context)
                    source_before = self.board_path().read_bytes()
                    self.horizontal_action("start", request)
                    self.assertEqual(self.horizontal_context()["context"], context)
                    evidence = self.register_review_evidence(instance + "-evidence")
                    self.horizontal_action("complete", {
                        "instance_id": instance, "reviewed": True, "evidence": [evidence],
                    })
                    self.assertEqual(self.board_path().read_bytes(), source_before)
                    self.assertEqual(json.loads(self.state.read_text())["current_task"], "N2D-P11-T05")

    def test_horizontal_diagnosis_repair_and_review_readonly(self):
        origin = self.horizontal_setup()
        req = self.horizontal_request("N2D-P11-CAM-T02", "diagnosis",
                                      context={"cross_professional_review": True})
        self.horizontal_action("start", req)
        self.horizontal_action("pause", {"instance_id": "case-1", "completed_boundary": "shot-1", "question": "camera"})
        child = self.horizontal_request("N2D-P11-CAM-T02", "revision", "repair-1",
                                        context={"cross_professional_review": True})
        self.assertEqual(self.horizontal_action("repair", {"instance_id": "case-1", "repair": child},
                                                success=False)["code"], "TASK_REVISION_AUTHORIZATION_REQUIRED")
        child["revision_authorized"] = True
        self.horizontal_action("repair", {"instance_id": "case-1", "repair": child})
        self.assertEqual(self.horizontal_context()["parent"]["instance_id"], "case-1")
        complete = {"instance_id": "repair-1", "reviewed": True, "impact_reviewed": True,
                    "source_refs": [self.horizontal_ref("board")], "evidence": [self.horizontal_ref("review")]}
        self.assertEqual(self.horizontal_action("complete", complete, success=False)["code"], "TASK_REVISION_NOT_VERIFIED")
        state = json.loads(self.state.read_text())
        state["artifacts"][0] = self.board_pair("r2", "revised board")
        self.publish(state)
        self.assertEqual(self.run_cli("recover")["result"]["horizontal_source_check"]["status"], "unverified")
        complete["source_refs"] = [self.horizontal_ref("board", "r2")]
        self.horizontal_action("complete", complete)
        self.assertTrue(self.horizontal_context()["needs_recheck"])
        resume = {"instance_id": "case-1", "resolved": True, "reviewed": True,
                  "source_refs": complete["source_refs"]}
        self.assertEqual(self.horizontal_action("resume", resume, success=False)["code"], "TASK_RECHECK_REQUIRED")
        self.horizontal_action("resume", dict(resume, impact_reviewed=True))
        self.horizontal_action("complete", {"instance_id": "case-1", "reviewed": True,
                                            "evidence": [self.register_review_evidence("camera-diagnosis")]})
        review = self.horizontal_request("N2D-P11-EDIT-T03", "review", "review-2",
                                         locator="scene-2/shot-1", source_refs=complete["source_refs"])
        self.horizontal_action("start", review)
        self.horizontal_action("pause", {"instance_id": "review-2", "completed_boundary": "shot-1", "question": "wait"})
        self.assertEqual(self.horizontal_context()["mode"], "review")
        self.horizontal_action("resume", {"instance_id": "review-2", "resolved": True})
        self.assertEqual(self.horizontal_action("complete", {"instance_id": "review-2", "reviewed": True,
                         "evidence": complete["source_refs"]}, success=False)["code"], "TASK_READONLY_EVIDENCE_REQUIRED")
        self.horizontal_action("complete", {"instance_id": "review-2", "reviewed": True,
                                            "evidence": [self.register_review_evidence("edit-review")]})
        state = json.loads(self.state.read_text())
        self.assertEqual(state["phases"], origin["phases"])
        self.assertEqual(state["open_questions"], origin["open_questions"])
        self.assertEqual(state["current_task"], origin["current_task"])

    def test_concurrent_initialization(self):
        command = [sys.executable, str(self.cli), "init", "--config", str(self.config),
                   "--input", str(self.input), "--apply"]
        first = subprocess.Popen(command, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        second = subprocess.Popen(command, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        first.communicate()
        second.communicate()
        self.assertEqual(sorted([first.returncode, second.returncode]), [0, 1])
        self.assertTrue(self.config.is_file())
        self.assertTrue(self.state.is_file())

    def test_symlink_escape(self):
        self.project.mkdir()
        outside = self.root / "outside.json"
        outside.write_text("unchanged")
        self.state.symlink_to(outside)
        self.run_cli("init", "--input", str(self.input), "--apply", success=False)
        self.assertEqual(outside.read_text(), "unchanged")
        self.assertFalse(self.config.exists())

    def test_failed_configuration_write_rolls_back(self):
        import importlib.util
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location("production_runtime_case", self.cli)
        runtime = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(self.cli.parent))
        self.addCleanup(sys.path.remove, str(self.cli.parent))
        spec.loader.exec_module(runtime)
        original = runtime.atomic
        def fail_config(path, data, **kwargs):
            if path == self.config:
                raise OSError("injected failure")
            return original(path, data, **kwargs)
        with patch.object(runtime, "atomic", side_effect=fail_config):
            with self.assertRaises(OSError):
                runtime.initialize(self.config, self.data, apply=True)
        self.assertFalse(self.project.exists())
        self.assertFalse(self.state.exists())
        self.assertFalse(self.config.exists())
