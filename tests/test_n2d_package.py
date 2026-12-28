import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_package import apply_project_index_diagnostics, compile_package, validate_package


def package_input():
    ref1 = {"scope": {"project": "demo", "workline": "line-a"},
            "artifact_id": "script-source", "revision": "r1", "record_id": "SCRIPT-1"}
    ref2 = {"scope": {"project": "demo", "workline": "line-a"},
            "artifact_id": "p12-segments", "revision": "r2", "record_id": "SEG-1"}
    return {
        "schema_version": 1,
        "scope": {"project": "demo", "workline": "line-a"},
        "baseline_refs": {"script": "r1", "segments": "r2"},
        "source_catalog": [
            {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "script-source",
             "revision": "r1", "record_id": "SCRIPT-1", "access": {"shared": False},
             "payload": {"script": {"scenes": ["scene-1"]}}},
            {"scope": {"project": "demo", "workline": "line-a"}, "artifact_id": "p12-segments",
             "revision": "r2", "record_id": "SEG-1", "access": {"shared": False},
             "payload": {"segment": {"timeline": [{"start_ms": 0, "end_ms": 6000}]}}},
        ],
        "expected_targets": [
            {"id": "scene-1", "kind": "scene", "status": "planned"},
            {"id": "shot-1", "kind": "shot", "status": "planned"},
        ],
        "ordered_batches": [
            {"id": "batch-01", "target_ids": ["scene-1"],
             "artifact_refs": [{"baseline_key": "script", "covers_target_ids": ["scene-1"], "ref": ref1,
                                "execution_text": "场景一：人物进入茶室。"}]},
            {"id": "batch-02", "target_ids": ["shot-1"],
             "artifact_refs": [{"baseline_key": "segments", "covers_target_ids": ["shot-1"], "ref": ref2,
                                "execution_text": "【画幅风格】真人写实。\n【时间轴分镜】0–6秒：人物入场。"}]},
        ],
    }


class PackageCoverageTests(unittest.TestCase):
    def test_trajectory_coverage_distinguishes_retired_and_foreign(self):
        import test_p12_deliverable_contract as delivery
        from production_project import records
        from production_package import registered_coverage
        from production_state import Error
        t = delivery.P12DeliverableContractTests()
        self.addCleanup(t.doCleanups)
        t.setUp()
        delivery.register_drawings(t)
        rows = [r for r in records(t.config, delivery.WL)[2] if r["kind"] in ("inventory", "trajectory_prompt")]
        inventory = next(r for r in rows if r["kind"] == "inventory")
        data = inventory["payload"]
        data["image_figures"][-1]["state"] = "retired"
        selected = [delivery.script_ref(), delivery.ref("p11-board", "INITIAL_PANORAMA")]
        manifest = dict(scope=inventory["scope"], payload=dict(unit_ids=data["unit_ids"],
                        coverage=dict(target_map={"scene": selected})))
        rows.append(dict(rows[-1], scope=dict(inventory["scope"], workline="other")))
        def check():
            return registered_coverage(manifest, rows, {"P10", "P11"}, set())
        with self.assertRaises(Error) as caught:
            check()
        self.assertEqual(caught.exception.code, "P14_UNMAPPED_DELIVERY_TARGET")
        selected.append(delivery.ref("p11-board", "PERSON_TRAJECTORY"))
        report = check()
        self.assertEqual({e["figure_number"] for e in report["direct"]}, {5, 6})
        self.assertEqual([e["reason"] for e in report["excluded"]], ["retired"])

    def test_cue_evidence_boundary_in_package(self):
        data = package_input()
        cue = {"id": "CUE-1", "kind": "bgm_cue", "cue_id": "CUE-1",
               "cue_version": "1", "scope_ref": {"scene": "S1"},
               "narrative_function": "收束悬念", "music_state": "exit",
               "source_layer": "P13", "relation_to_p12": "none", "time_basis": "unset",
               "cue_design_status": "approved", "audio_asset_status": "not_created",
               "review_status": "text_reviewed", "rights_status": "unknown"}
        data["source_catalog"][1]["payload"] = cue
        self.assertEqual(validate_package(data)["status"], "OK")
        self.assertEqual(compile_package(data)["acceptance_status"], "NOT_ACCEPTED")
        for field, value in (("rights_status", "verified"), ("review_status", "audio_reviewed")):
            old = cue[field]
            cue[field] = value
            self.assertIn("INVALID_CUE_FIELD", {d["code"] for d in validate_package(data)["diagnostics"]})
            cue[field] = old

    def test_visual_style_baseline_coverage_and_groups(self):
        data = package_input()
        baseline = {"id": "09", "version": "1", "sha256": "a" * 64,
                    "branch": None, "hybrid_roles": None}
        first, second = data["source_catalog"]
        item = data["ordered_batches"][1]["artifact_refs"][0]
        item["style_required"] = True
        def codes():
            return {d["code"] for d in validate_package(data)["diagnostics"]}
        self.assertIn("MISSING_STYLE_BASELINE", codes())
        second["payload"]["style_baseline"] = dict(baseline)
        self.assertEqual(validate_package(data)["status"], "OK")
        first["payload"]["style_baseline"] = dict(baseline)
        self.assertEqual(validate_package(data)["status"], "OK")
        second["payload"]["style_baseline"]["id"] = "01"
        self.assertIn("STYLE_INHERITANCE_MISMATCH", codes())
        item["style_group"] = "dream"
        self.assertIn("MISSING_STYLE_GROUP_REASON", codes())
        item["style_group_reason"] = "梦境段落采用独立视觉媒介，需专业复核。"
        self.assertEqual(validate_package(data)["status"], "OK")
        self.assertEqual(compile_package(data)["acceptance_status"], "NOT_ACCEPTED")
        second["payload"]["style_baseline"].pop("sha256")
        self.assertIn("INVALID_STYLE_BASELINE", codes())

    def test_invalid_style_baseline_values(self):
        data = package_input()
        baseline = {"id": "09", "version": "1", "sha256": "a" * 64,
                    "branch": None, "hybrid_roles": None}
        for key, bad in (("id", ""), ("version", 1), ("sha256", "invalid"),
                         ("branch", "unknown"), ("hybrid_roles", {"character": "live_action"})):
            with self.subTest(key=key):
                data["source_catalog"][0]["payload"]["style_baseline"] = dict(baseline, **{key: bad})
                self.assertIn("INVALID_STYLE_BASELINE", {d["code"] for d in validate_package(data)["diagnostics"]})

    def test_valid_multi_batch_package_and_order(self):
        data = package_input()
        result = compile_package(data)
        self.assertIn("## batch-01", result["prompt"])
        self.assertLess(result["prompt"].index("batch-01"), result["prompt"].index("batch-02"))
        self.assertEqual(result["coverage"]["basis"], "declared_targets")
        self.assertNotIn("registered", result["coverage"])
        self.assertEqual(result["coverage"]["targets"], 2)
        self.assertEqual(result["coverage"]["covered"], 2)
        self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
        self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")

    def test_missing_target_is_partial_not_silently_covered(self):
        data = package_input()
        data["ordered_batches"].pop()
        result = validate_package(data)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("MISSING_TARGET_COVERAGE", {d["code"] for d in result["diagnostics"]})

    def test_duplicate_target_mapping_is_rejected(self):
        data = package_input()
        data["ordered_batches"][1]["target_ids"].append("scene-1")
        result = validate_package(data)
        self.assertIn("DUPLICATE_TARGET_COVERAGE", {d["code"] for d in result["diagnostics"]})

    def test_stale_baseline_is_reported(self):
        data = package_input()
        data["ordered_batches"][0]["artifact_refs"][0]["ref"]["revision"] = "r0"
        result = validate_package(data)
        self.assertIn("STALE_REFERENCE", {d["code"] for d in result["diagnostics"]})

    def test_cross_workline_reference_requires_explicit_shared_flag(self):
        data = package_input()
        data["ordered_batches"][0]["artifact_refs"][0]["ref"]["scope"]["workline"] = "other"
        data["source_catalog"][0]["scope"]["workline"] = "other"
        result = validate_package(data)
        self.assertIn("CROSS_WORKLINE_REFERENCE", {d["code"] for d in result["diagnostics"]})

    def test_target_requires_explicit_source_mapping(self):
        data = package_input()
        data["ordered_batches"][1]["artifact_refs"][0].pop("covers_target_ids")
        result = validate_package(data)
        self.assertIn("MISSING_TARGET_SOURCE_MAPPING", {d["code"] for d in result["diagnostics"]})
        self.assertEqual(result["coverage"]["unmapped"], 1)

    def test_not_applicable_target_is_not_a_missing_delivery_target(self):
        data = package_input()
        data["expected_targets"].append({"id": "optional-media", "status": "not_applicable"})
        result = validate_package(data)
        self.assertNotIn("MISSING_TARGET_COVERAGE", {d["code"] for d in result["diagnostics"]})
        self.assertEqual(result["coverage"]["not_applicable"], 1)

    def test_not_provided_target_is_distinct_from_not_applicable_and_missing(self):
        data = package_input()
        data["expected_targets"].extend([
            {"id": "awaiting-source", "status": "not_provided"},
            {"id": "excluded", "status": "not_applicable"}
        ])
        result = validate_package(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["coverage"]["not_provided"], 1)
        self.assertEqual(result["coverage"]["not_applicable"], 1)
        self.assertEqual(result["coverage"]["missing"], 0)
        diag = next(d for d in result["diagnostics"] if d["code"] == "TARGET_NOT_PROVIDED")
        self.assertEqual(diag["gate_id"], "P14-NOT-PROVIDED")
        self.assertEqual(diag["status"], "WARN")
        self.assertEqual(diag["requirement_source"],
                         "ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M01")
        for step in ("漏映射", "缺件回源", "不适用", "授权", "复验原范围"):
            self.assertIn(step, diag["required_method"])
        data["expected_targets"].pop(-2)
        recovered = validate_package(data)
        self.assertEqual(recovered["status"], "OK")
        self.assertEqual(recovered["coverage"]["not_applicable"], 1)

    def test_unindexed_source_is_partial_not_missing_or_not_applicable(self):
        validation = validate_package(package_input())
        result = apply_project_index_diagnostics(validation, [
            {"code": "UNINDEXED_SOURCE", "path": "unindexed.md"}
        ])
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["coverage"]["unindexed_sources"], 1)
        self.assertEqual(result["coverage"]["missing"], 0)
        self.assertEqual(result["coverage"]["not_applicable"], 0)
        self.assertEqual(result["coverage"]["not_provided"], 0)

    def test_not_provided_target_cannot_be_marked_as_source_covered(self):
        data = package_input()
        data["expected_targets"].append({"id": "awaiting-source", "status": "not_provided"})
        data["ordered_batches"][0]["target_ids"].append("awaiting-source")
        data["ordered_batches"][0]["artifact_refs"][0]["covers_target_ids"].append("awaiting-source")
        result = validate_package(data)
        self.assertIn("NOT_PROVIDED_TARGET_MAPPED", {d["code"] for d in result["diagnostics"]})

    def test_project_index_diagnostics_keep_unindexed_distinct_from_missing_and_invalid(self):
        validation = validate_package(package_input())
        result = apply_project_index_diagnostics(validation, [
            {"code": "UNINDEXED_SOURCE", "path": "unindexed.md"},
            {"code": "MALFORMED_RECORD", "path": "broken.md"}
        ])
        codes = {d["code"] for d in result["diagnostics"]}
        self.assertIn("UNINDEXED_SOURCE", codes)
        self.assertIn("MALFORMED_INDEX_RECORD", codes)
        self.assertEqual(result["coverage"]["unindexed_sources"], 1)
        self.assertEqual(result["status"], "ERROR")

    def test_selector_must_resolve_inside_indexed_record(self):
        data = package_input()
        data["ordered_batches"][0]["artifact_refs"][0]["ref"]["selector"] = "/script/scenes/0"
        self.assertNotIn("UNRESOLVED_SELECTOR",
                         {d["code"] for d in validate_package(data)["diagnostics"]})
        data["ordered_batches"][0]["artifact_refs"][0]["ref"]["selector"] = "/script/missing"
        self.assertIn("UNRESOLVED_SELECTOR",
                      {d["code"] for d in validate_package(data)["diagnostics"]})

    def test_cross_workline_requires_indexed_shared_authorization(self):
        data = package_input()
        ref = data["ordered_batches"][0]["artifact_refs"][0]["ref"]
        ref["scope"]["workline"] = "other"
        data["ordered_batches"][0]["artifact_refs"][0]["shared"] = True
        data["source_catalog"][0]["scope"]["workline"] = "other"
        self.assertIn("CROSS_WORKLINE_REFERENCE",
                      {d["code"] for d in validate_package(data)["diagnostics"]})
        data["source_catalog"][0]["access"]["shared"] = True
        self.assertNotIn("CROSS_WORKLINE_REFERENCE",
                         {d["code"] for d in validate_package(data)["diagnostics"]})

    def test_artifact_level_ambiguous_reference_requires_record_id(self):
        data = package_input()
        ref = data["ordered_batches"][0]["artifact_refs"][0]["ref"]
        ref.pop("record_id")
        data["source_catalog"].append(dict(data["source_catalog"][0], record_id="SCRIPT-2"))
        self.assertIn("AMBIGUOUS_REFERENCE",
                      {d["code"] for d in validate_package(data)["diagnostics"]})

    def test_plan_only_reference_does_not_require_real_media(self):
        data = package_input()
        data["ordered_batches"][0]["artifact_refs"][0].pop("execution_text")
        result = validate_package(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(result["coverage"]["covered"], 2)
        self.assertIn("EXECUTION_TEXT_UNAVAILABLE", {d["code"] for d in result["diagnostics"]})

    def test_empty_expected_targets_are_rejected(self):
        data = package_input()
        data["expected_targets"] = []
        self.assertEqual(validate_package(data)["status"], "ERROR")

    def test_duplicate_json_keys_rejected_by_cli(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "compile", "package", "--input", "-"],
            input='{"schema_version":1,"schema_version":1}', capture_output=True,
            text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "DUPLICATE_JSON_KEY")

    def test_cli_json_envelope_and_text_output(self):
        raw = json.dumps(package_input(), ensure_ascii=False)
        result = subprocess.run(
            [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "compile", "package", "--input", "-"],
            input=raw, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        envelope = json.loads(result.stdout)
        self.assertEqual(envelope["operation"], "compile.package")
        self.assertEqual(envelope["result"]["semantic_status"], "NEEDS_REVIEW")
        result = subprocess.run(
            [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "compile", "package",
             "--input", "-", "--format", "text"],
            input=raw, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("## batch-01"))

    def registered_package(self, root):
        from p14_review_fixture import bind_navigation
        from test_production_layout_v2 import pair,rec,digest,OUTPUTS
        (root/"script.md").write_text("第一场：甲进入茶室。",encoding="utf-8")
        config=root/"production-project.json"
        config.write_text(json.dumps({"schema_version":2,"production_project_id":"demo","title":"Demo",
            "production_root":".","scope":{"enabled_phases":["P10","P11","P12","P13","P14"]},
            "script_input":{"path":"script.md","revision":"script-v1","scope":"all","external_read_only":False},
            "production_spec":{},"output_paths":OUTPUTS,"records_root":"records","state_file":"production-state.json"}))
        asset=pair(root,"P10","asset_supplement","P10-ASSETS","scenes.md",[rec("A1","asset",
            {"asset_id":"A1","category":"scenes","template_id":"SCENE-MASTER","reference_roles":[],"source_refs":[]})])
        refs=[{"scope":{"project":"demo"},"artifact_id":"script-input","revision":"script-v1",
            "record_id":"SCRIPT","sha256":digest(root/"script.md")},
            {"scope":{"project":"demo","workline":"line-a"},"artifact_id":"P10-ASSETS","revision":"r1",
             "record_id":"A1","sha256":asset["sha256"]}]
        manifest=pair(root,"P14","delivery_manifest","DELIVERY","delivery.md",[rec("MANIFEST","delivery_manifest",
            {"unit_ids":["SC000001"],"artifact_refs":refs,"coverage":{"expected_target_ids":["scene-1","asset-1"],
             "target_map":{"scene-1":[refs[0]],"asset-1":[refs[1]]}},"unverified_items":[]})])
        bind_navigation(root, [asset], manifest)
        state={"schema_version":2,"current_phase":"P10","status":"pending","open_questions":[],
            "artifacts":[asset,manifest],"production_project_id":"demo",
            "script_input":{"path":"script.md","revision":"script-v1","read_only":True},
            "phases":[{"phase":p,"lifecycle":"pending","review_status":"not_started"} for p in ("P10","P11","P12","P13","P14")],
            "range":"all"}
        (root/"production-state.json").write_text(json.dumps(state))
        args=[sys.executable,str(ROOT/".agents/skills/storyboard-director/scripts/production.py"),"compile","package",
            "--config",str(config),"--workline","line-a","--artifact","DELIVERY","--record","MANIFEST"]
        return args,state,asset

    def test_registered_unit_uses_scene_mapping_and_excludes_other_episode(self):
        from test_production_layout_v2 import pair, rec
        from test_multi_episode_layout_717 import inventory_data, storyboard_record
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, state, asset = self.registered_package(root)
            mapping = {"SC000001": "EP0002", "SC000002": "EP0001"}
            inv = inventory_data(["EP0001", "EP0002"], list(mapping), mapping)
            inv["data"]["category_counts"]["scenes"] = 1
            inv["data"]["asset_ids"] = ["A1"]
            manifest = json.loads((root / state["artifacts"].pop()["record_path"]).read_bytes())["records"][0]["data"]
            manifest["unit_ids"] = ["EP0001"]
            state["artifacts"].append(pair(root, "P10", "asset_inventory", "inv", "inventory.md", [inv]))
            boards = {}
            for scene, unit in mapping.items():
                art = pair(root, "P11", "storyboard", scene, f"{unit}/{scene}.md", [storyboard_record(scene)])
                state["artifacts"].append(art)
                boards[scene] = {"scope": {"project": "demo", "workline": "line-a"},
                                 "artifact_id": scene, "record_id": "BOARD-" + scene,
                                 "revision": "r1", "sha256": art["sha256"]}

            def invoke():
                delivery = pair(root, "P14", "delivery_manifest", "DELIVERY", "EP0001/delivery.md",
                                [rec("MANIFEST", "delivery_manifest", manifest)])
                from p14_review_fixture import bind_navigation
                bind_navigation(root, state["artifacts"], delivery)
                (root / "production-state.json").write_text(json.dumps(
                    dict(state, artifacts=state["artifacts"] + [delivery])))
                return subprocess.run(args, capture_output=True, text=True)

            missing = invoke()
            self.assertIn("P14_UNMAPPED_DELIVERY_TARGET", missing.stdout)
            self.assertIn("BOARD-SC000002", missing.stdout)
            manifest["coverage"]["expected_target_ids"].append("board")
            manifest["artifact_refs"].append(boards["SC000001"])
            manifest["coverage"]["target_map"]["board"] = [boards["SC000001"]]
            self.assertIn("P14_TARGET_OUTSIDE_SCOPE", invoke().stdout)
            manifest["artifact_refs"][-1] = boards["SC000002"]
            manifest["coverage"]["target_map"]["board"] = [boards["SC000002"]]
            run = invoke()
            self.assertEqual(run.returncode, 0, run.stdout)
            audit = json.loads(run.stdout)["coverage"]["registered"]
            self.assertEqual([r["record_id"] for r in audit["excluded"]], ["BOARD-SC000001"])
            self.assertEqual(audit["unit"], "EP0001")

    def test_registered_shared_source_requires_grant_and_explicit_ref(self):
        from test_production_layout_v2 import pair, rec
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, state, _ = self.registered_package(root)
            data = json.loads((root / state["artifacts"].pop()["record_path"]).read_bytes())["records"][0]
            other = pair(root, "P10", "asset_supplement", "other", "props.md", [rec("A1", "asset", {
                "asset_id": "A1", "category": "props", "template_id": "PROP-1",
                "reference_roles": [], "source_refs": []})], wl="line-b")
            state["artifacts"].append(other)
            ref = {"scope": {"project": "demo", "workline": "line-b"}, "artifact_id": "other",
                   "record_id": "A1", "revision": "r1", "sha256": other["sha256"], "shared": True}
            data["data"]["artifact_refs"].append(ref)
            data["data"]["coverage"]["target_map"]["asset-1"].append(ref)

            def run():
                manifest = pair(root, "P14", "delivery_manifest", "DELIVERY", "delivery.md", [data])
                from p14_review_fixture import bind_navigation
                bind_navigation(root, state["artifacts"], manifest)
                (root / "production-state.json").write_text(json.dumps(
                    dict(state, artifacts=state["artifacts"] + [manifest])))
                return subprocess.run(args, capture_output=True, text=True)

            self.assertNotEqual(run().returncode, 0)
            other["shared_with"] = ["line-a"]
            valid = run()
            self.assertEqual(valid.returncode, 0, valid.stdout)
            audit = json.loads(valid.stdout)["coverage"]["registered"]
            self.assertEqual({r["workline"] for r in audit["direct"]}, {"line-a", "line-b"})
            ref.pop("shared")
            self.assertNotEqual(run().returncode, 0)

    def test_registered_duplicate_ref_and_disabled_phase_do_not_add_coverage(self):
        from test_production_layout_v2 import pair
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, state, _ = self.registered_package(root)
            record = json.loads((root / state["artifacts"][-1]["record_path"]).read_bytes())["records"][0]
            data = record["data"]
            def invoke():
                state["artifacts"][-1] = pair(root, "P14", "delivery_manifest", "DELIVERY", "delivery.md", [record])
                from p14_review_fixture import bind_navigation
                bind_navigation(root, state["artifacts"], state["artifacts"][-1])
                (root / "production-state.json").write_text(json.dumps(state))
                return subprocess.run(args, capture_output=True, text=True)
            links = data["coverage"]["target_map"]["asset-1"]
            links.append(links[0])
            self.assertIn("DUPLICATE_ARTIFACT_REFERENCE", invoke().stdout)
            links.pop()
            self.assertEqual(invoke().returncode, 0)
            cfg = root / "production-project.json"
            project = json.loads(cfg.read_bytes())
            project["scope"]["enabled_phases"].remove("P10")
            cfg.write_text(json.dumps(project))
            state["phases"].pop(0)
            state["current_phase"] = "P14"
            self.assertIn("P14_TARGET_OUTSIDE_SCOPE", invoke().stdout)

    def test_cli_resolves_script_and_asset_refs_from_project_index(self):
        from test_production_layout_v2 import pair,rec
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            args,state,asset=self.registered_package(root)
            run=subprocess.run(args,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stdout)
            envelope=json.loads(run.stdout)
            self.assertEqual(envelope["result"]["package_validation"]["status"], "OK")
            self.assertEqual(envelope["coverage"]["covered"],2)
            self.assertEqual(envelope["coverage"]["referenced"],2)
            evidence=pair(root,"P11","professional_review","review","reviews/SC000001.md",[rec("REVIEW",
                "professional_review",{"instance_id":"case-1","task_id":"N2D-P11-CAM-T03","definition_version":"1",
                "mode":"review","range":"all","target_locator":"scene-1","script_revision":"script-v1",
                "script_sha256":hashlib.sha256((root/"script.md").read_bytes()).hexdigest(),
                "conclusion":"checked","source_refs":[{"artifact_id":"P10-ASSETS","revision":"r1","sha256":asset["sha256"]}],
                "findings":[]})])
            state["artifacts"].append(evidence)
            (root/"production-state.json").write_text(json.dumps(state))
            repeat=subprocess.run(args,capture_output=True,text=True)
            self.assertEqual(repeat.returncode,0,repeat.stdout)
            self.assertEqual(json.loads(repeat.stdout),envelope)
            (root/evidence["record_path"]).write_text("{}")
            broken=subprocess.run(args,capture_output=True,text=True)
            self.assertNotEqual(broken.returncode,0)
            self.assertIn("ARTIFACT_DIGEST_MISMATCH",broken.stdout)

    def test_project_source_cannot_be_used_as_package_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            args,state,asset=self.registered_package(root)
            for path in (asset["path"],asset["record_path"],"script.md","production-state.json","production-project.json"):
                file=root/path
                before=file.read_bytes()
                result=subprocess.run(args+["--output",str(file)],capture_output=True,text=True)
                self.assertEqual(result.returncode,1,result.stdout)
                self.assertIn("OUTPUT_OVERWRITES_PROJECT_SOURCE",result.stdout)
                self.assertEqual(file.read_bytes(),before)

    def test_failed_compile_preserves_existing_output(self):
        data = package_input()
        data["ordered_batches"].pop()
        with tempfile.TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "in.json", Path(tmp) / "out.txt"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            output.write_text("previous valid package", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "compile", "package",
                 "--input", str(source), "--output", str(output), "--format", "text"],
                capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 1)
            self.assertEqual(output.read_text(encoding="utf-8"), "previous valid package")
            self.assertEqual({p.name for p in Path(tmp).iterdir()}, {"in.json", "out.txt"})



    def test_single_segment_needs_no_edge_and_explicit_invalid_review_is_preserved(self):
        from production_gate_contract import metadata_for_code
        from production_state import ConfigError
        data = package_input()
        data["source_catalog"][1]["kind"] = "generation_segment"
        self.assertEqual(compile_package(data)["acceptance_status"], "NOT_ACCEPTED")
        self.assertNotIn("continuity_review", data)
        data["continuity_review"] = None
        with self.assertRaises(ConfigError) as raised:
            compile_package(data)
        self.assertEqual(raised.exception.code, "PACKAGE_STRUCTURE_INVALID")
        self.assertEqual(raised.exception.diagnostic["causes"][0]["code"], "INVALID_CONTINUITY_REVIEW")
        self.assertEqual(metadata_for_code(raised.exception.code)["gate_id"], "P14-DELIVERY-PACKAGE-RELEASE")
        self.assertEqual(metadata_for_code("AUDIO_SOURCE_INVALID")["gate_id"], "P13-AUDIO-SCHEMA")

    def test_registered_package_path_calls_validate_package_and_rejects_its_error(self):
        from unittest.mock import patch
        from production_state import ConfigError
        from production_compile import compile_registered
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args, state, asset = self.registered_package(root)
            config = args[args.index("--config") + 1]
            result, _ = compile_registered("package", config, "line-a", "DELIVERY", "MANIFEST")
            self.assertEqual(result["package_validation"]["status"], "OK")
            error = {"status": "ERROR", "coverage": {},
                     "diagnostics": [{"code": "TEST_COVERAGE_GAP", "severity": "error"}]}
            with patch("production_package.validate_package", return_value=error):
                with self.assertRaises(ConfigError) as raised:
                    compile_registered("package", config, "line-a", "DELIVERY", "MANIFEST")
            self.assertEqual(raised.exception.code, "PACKAGE_STRUCTURE_INVALID")
            self.assertIn("TEST_COVERAGE_GAP", str(raised.exception))

if __name__ == "__main__":
    unittest.main()
