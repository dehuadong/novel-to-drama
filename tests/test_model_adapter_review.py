"""Installed model lookup, paired delivery and review-only splice examples."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import test_n2d_p12_integration as integration
from test_p12_deliverable_contract import build, PROJECT, WL
from test_production_acceptance_gates_728 import user_decision
from production_records import validate_data
from production_resources import model_capacity_table, model_capability, match_video_requirements, task
from production_state import Error
from production_video import compile_video, validate_segment_sources


class DirectorModelDecisionTests(unittest.TestCase):
    def setUp(self):
        self.value = dict(model_key="seedance25",mode="全能参考",source="confirmed")
        self.project = dict(production_project_id=PROJECT,script_input=dict(revision="script-1"),
            production_spec=dict(planning_contract="director_segments_v1",aspect_ratio="9:16",
                                 video_model=dict(self.value,decision_id="global")))
        self.scope = dict(project=PROJECT,workline=WL,unit="EP0001",phase="P12",revision="r2")
        self.state = dict(phases=[dict(phase="P12",revision="r2")])
        self.ds = [user_decision("global","video_model",self.value,dict(project=PROJECT))]

    def resolve(self, unit="EP0001"):
        from production_resources import resolve_execution_model
        return resolve_execution_model(self.project,self.ds,self.state,WL,unit=unit)

    def test_select_local_without_changing_project_or_falling_back(self):
        self.assertEqual(self.resolve()["video_model"]["decision_id"],"global")
        original = deepcopy(self.project)
        local = user_decision("local","video_model",self.value,self.scope)
        self.ds.append(local)
        self.assertEqual(self.resolve()["video_model"]["decision_id"],"local")
        self.assertEqual(self.resolve("EP0002")["video_model"]["decision_id"],"global")
        self.assertEqual(original,self.project)
        for issue in (dict(value=None),dict(evidence="继续"),dict(evidence="默认"),
                      dict(value=dict(self.value,mode="")),dict(value=dict(self.value,source="default_execution_path")),
                      dict(scope=dict(self.scope,revision="r1")),dict(value=dict(self.value,model_key="happywan")),
                      dict(value=dict(self.value,mode="其他模式"))):
            self.ds[-1] = dict(local,**issue)
            with self.subTest(issue=issue), self.assertRaises(Error):
                self.resolve()
        self.ds[-1]=local
        self.ds.append(dict(local,decision_id="conflict"))
        with self.assertRaises(Error):
            self.resolve()
        self.ds[-1].update(decided_at="2026-12-21T00:00:00Z",value=None)
        with self.assertRaises(Error):
            self.resolve()
        self.ds[-1]["value"]=self.value
        self.assertEqual(self.resolve()["video_model"]["decision_id"],"conflict")

    def test_confirmed_limits_and_fixed_headings(self):
        def match(**changes):
            req = dict(planned_generation_duration_ms=30000, prompt_characters=15000,
                       reference_counts=dict(image=30,video=10,audio=10))
            req.update(changes)
            return task("N2D-P12-T01",project_config=self.project,decisions=self.ds,state=self.state,
                        decision_scope=self.scope,context=dict(video_requirements=req))["capacity_match"]
        self.assertEqual(match()["status"],"satisfied")
        for demand in (dict(prompt_characters=15001),dict(reference_counts=dict(image=31,video=0,audio=0)),
                       dict(reference_counts=dict(image=30,video=11,audio=10))):
            self.assertEqual(match(**demand)["status"],"unmet")
        self.assertEqual(match(reference_counts=dict(image=1))["status"],"partial")
        self.assertEqual(match()["status"],"satisfied")
        for prefix in ("STYLE","PERFORMANCE"):
            payload = integration.segment_payload()
            payload["segment"]["model_key"] = self.resolve()["key"]
            sections = payload["sections"]
            heading = next(h for h in sections if h.startswith(prefix))
            original = sections.pop(heading)
            with self.assertRaises(Error):
                compile_video(payload)
            sections[heading] = original
            self.assertIn(heading,compile_video(payload)["prompt"])

    def test_preflight_and_direct_selection(self):
        from unittest.mock import patch
        from production_resources import resolve_video_payload
        def assemble(**extra):
            return task("N2D-P12-T01",project_config=self.project,context=dict(unit="EP0001",**extra),
                        decision_scope=dict(workline=WL),decisions=self.ds,state=self.state)
        self.ds.clear()
        with patch("production_resources.resolve_execution_model",side_effect=AssertionError):
            guide = assemble(model_adapter="seedance25")
        self.assertEqual(guide["status"],"NEEDS_DECISION")
        self.assertEqual([m["id"] for m in guide["resources"]],["n2d-p12-t01"])
        self.assertNotIn("adapter_selection",guide)
        self.ds.append(user_decision("unit","video_model",self.value,dict(self.scope,workline="other")))
        self.assertEqual(assemble()["status"],"NEEDS_DECISION")
        self.ds[-1]["scope"] = self.scope
        self.ds[-1]["value"] = dict(model_key="seedance25",source="confirmed")
        self.assertEqual(assemble()["confirmation"]["field"],"mode")
        self.ds[-1]["value"] = self.value
        result = assemble(execution_boundary=True)
        self.assertEqual(result["dependencies"],["N2D-P11-T06","N2D-P13-T01"])
        self.assertIn("n2d-p12-m06",[m["id"] for m in result["resources"]])
        self.assertNotIn("n2d-p12-m06",[m["id"] for m in assemble()["resources"]])
        for feature in ("extension","first_frame","last_frame"):
            with self.assertRaises(Error):
                assemble(execution_features={feature:True})
        with self.assertRaises(Error):
            resolve_video_payload(dict(segment=dict(model_key="seedance25")),project_config=self.project,
                                  workline=WL,decisions=self.ds,state=self.state)
        with self.assertRaises(Error):
            assemble(model_adapter="happywan")


class InstalledAdapterTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skills = self.root / "skills"
        shutil.copytree(Path(__file__).resolve().parents[1] / ".agents/skills", self.skills,
                        ignore=shutil.ignore_patterns("__pycache__"))
        self.cli = self.skills / "storyboard-director/scripts/production.py"

    def call(self, *args, error=None):
        proc = subprocess.run([sys.executable, "-E", str(self.cli), *args], cwd=self.root,
                              env=dict(os.environ, N2D_REPOSITORY_ROOT=str(self.root), PYTHONPATH=""),
                              capture_output=True, encoding="utf-8")
        self.assertEqual(proc.returncode == 0, error is None, (proc.stdout + proc.stderr)[:600])
        out = json.loads(proc.stdout)
        if error:
            self.assertIn(error, [d["code"] for d in out["diagnostics"]])
        return out["result"]

    def test_installed_table_and_boundary_checks(self):
        context = self.root / "input.json"
        for key, ms, chars, images in (("seedance25", 30000, 15000, 30), ("happywan", 45000, 25000, 50)):
            needed = dict(planned_generation_duration_ms=ms, prompt_characters=chars,
                          reference_counts=dict(image=images, video=10, audio=10))
            for delta, code in (({}, None), (dict(planned_generation_duration_ms=ms+1), "MODEL_DURATION_EXCEEDED"),
                                (dict(prompt_characters=chars+1), "MODEL_TEXT_LIMIT_EXCEEDED")):
                ctx = dict(model_adapter=key, video_requirements={**needed, **delta})
                context.write_text(json.dumps(ctx), encoding="utf-8")
                result = self.call("task", "N2D-P12-T01", "--context", context)
                direct = task("N2D-P12-T01", context=ctx)["capacity_match"]
                actual = deepcopy(result["capacity_match"])
                for diag, expected in zip(actual["diagnostics"], direct["diagnostics"]):
                    self.assertEqual({k: diag[k] for k in expected}, expected)
                self.assertEqual(len(actual.pop("diagnostics")), len(direct.pop("diagnostics")))
                self.assertEqual(actual, direct)
                match = result["capacity_match"]
                self.assertEqual(match["status"], "unmet" if code else "satisfied")
                if code:
                    self.assertIn(code, [d["code"] for d in match["diagnostics"]])
                caps = result["adapter_selection"]["capabilities"]
                self.assertEqual(caps["max_total_references"], images + 20)
                for check in match["checks"]:
                    self.assertEqual(check["evidence"], caps["capability_evidence"][check["field"]])
                resources = {r["id"]: r["content"] for r in result["resources"]}
                self.assertIn(model_capacity_table(self.root), resources["n2d-p12-m01"])
                adapter = resources["n2d-p12-m01"]
                self.assertRegex(
                    adapter,
                    r"源片本地时间.*合成时轴.*左闭右开[\s\S]*?前插.*新增段末帧接源片首帧.*新增 \[0,(\d+)\).*原片 \[\1,\d+\)",
                )
                self.assertRegex(
                    adapter,
                    r"后延.*源片尾帧接新增段首帧.*原片 \[0,(\d+)\).*新增 \[\1,\d+\)"
                    r"[\s\S]*返回范围.*各只拼一次.*完整输出不得再贴原片",
                )
                self.assertIn("接续方式", resources["n2d-p12-m02"])
        policy = caps["extension_review"]
        bounds = policy["fill_sources"]
        self.assertEqual(bounds["evidence"], "user_provided_unverified")
        self.assertIn(f'{bounds["min"]} 至 {bounds["max"]} 段获准实片', resources["n2d-p12-m01"])
        wiring = self.call("task", "N2D-P12-T02", "--context", context)
        self.assertIn("操作对象", next(r["content"] for r in wiring["resources"] if r["id"] == "n2d-p12-m03"))

    def test_installed_unknown_limit_does_not_pass_as_zero(self):
        path = self.skills / "storyboard-director/references/resource-registry.json"
        registry = json.loads(path.read_text(encoding="utf-8"))
        caps = next(c for c in registry["model_capabilities"] if c["model_key"] == "happywan")
        context = self.root / "input.json"
        demand = dict(planned_generation_duration_ms=1, prompt_characters=1,
                      reference_counts=dict(image=0, video=0, audio=1))
        context.write_text(json.dumps(dict(model_adapter="happywan", video_requirements=demand)), encoding="utf-8")
        for limit, status in ((None, "unknown"), (0, "unmet"), (1, "satisfied")):
            caps["max_reference_counts"]["audio"] = limit
            path.write_text(json.dumps(registry), encoding="utf-8")
            result = self.call("task", "N2D-P12-T01", "--context", context)
            self.assertEqual(result["capacity_match"]["status"], status)

    def test_drift_and_repair_from_registry(self):
        path = self.skills / "shot-prompt-design/references/model-adapters.md"
        original = path.read_text(encoding="utf-8")
        table = model_capacity_table(self.root)
        self.assertEqual(original.count(table), 1)
        for field in ("seedance25", "15000", "user_confirmed", "毫秒", "image 50", "derived sum"):
            broken = table.replace(field, "?", 1)
            path.write_text(original.replace(table, broken), encoding="utf-8")
            self.assertNotIn(model_capacity_table(self.root), path.read_text(encoding="utf-8"))
            path.write_text(path.read_text(encoding="utf-8").replace(broken, model_capacity_table(self.root)),
                            encoding="utf-8")
            self.assertEqual(original, path.read_text(encoding="utf-8"))

    def test_default_authorization_through_registered_pair(self):
        state = build(self.root)
        cfg = self.root / "production-project.json"
        config = json.loads(cfg.read_text(encoding="utf-8"))
        config["scope"]["authorization_note"] = "approved"
        config["production_spec"]["video_model"] = dict(model_key="seedance25", source="default_execution_path",
                                                      policy_ref="seedance25-v1", authorization_id="grant")
        state["decisions"] = [d for d in state["decisions"] if d["key"] not in ("video_model", "authorization")]
        state["decisions"].append(user_decision("grant", "authorization", "approved", {"project": PROJECT}))
        cfg.write_text(json.dumps(config), encoding="utf-8")
        (self.root / "production-state.json").write_text(json.dumps(state), encoding="utf-8")
        common = ("--config", cfg, "--workline", WL)
        planned = self.call("task", "N2D-P12-T01", *common)
        self.assertEqual(planned["adapter_selection"]["sources"][0]["authorization_id"], "grant")
        ctx = self.root / "conflict.json"
        ctx.write_text('{"model_adapter":"happywan"}', encoding="utf-8")
        self.call("task", "N2D-P12-T01", *common, "--context", ctx, error="VIDEO_MODEL_CONFLICT")
        for command in (("compile", "video"), ("video-check",)):
            result = self.call(*command, *common, "--artifact", "p12-video", "--record", "SEG000001")
            self.assertEqual(result["p12_contract"]["status"], "OK")
            self.assertEqual(result["capacity_match"]["status"], "satisfied")


class ModelReviewTests(unittest.TestCase):
    def test_complete_prompt_at_limit_plus_one_and_repaired(self):
        for key in ("seedance25", "happywan"):
            payload = integration.segment_payload()
            payload["segment"]["model_key"] = key
            limit = model_capability(key)["max_text_characters"]
            pad = limit - len(compile_video(payload)["prompt"])
            payload["sections"]["场景资产"] += "灯" * pad
            good = compile_video(payload)
            self.assertEqual(len(good["prompt"]), limit)
            payload["sections"]["场景资产"] += "光"
            with self.assertRaises(Error) as error:
                compile_video(payload)
            self.assertEqual(error.exception.code, "MODEL_TEXT_LIMIT_EXCEEDED")
            payload["sections"]["场景资产"] = payload["sections"]["场景资产"][:-1]
            self.assertEqual(compile_video(payload)["sha256"], good["sha256"])

    def test_missing_unknown_zero_and_excess(self):
        caps = model_capability("happywan")
        for kind in caps["reference_types"]:
            demand = {"reference_counts": {kind: caps["max_reference_counts"][kind] + 1}}
            self.assertEqual(match_video_requirements(demand, caps)["status"], "unmet")
        caps["max_reference_counts"]["audio"] = None
        counts = dict(image=0, video=0, audio=1)
        demand = dict(planned_generation_duration_ms=1, prompt_characters=1, reference_counts=counts)
        self.assertEqual(match_video_requirements(demand, caps)["status"], "unknown")
        counts["audio"] = 0
        self.assertEqual(match_video_requirements(demand, caps)["status"], "satisfied")
        caps["max_reference_counts"]["audio"] = 0
        counts["audio"] = 1
        self.assertEqual(match_video_requirements(demand, caps)["status"], "unmet")
        counts.pop("audio")
        self.assertEqual(match_video_requirements(demand, caps)["status"], "partial")
        for context in ({}, {"model_adapter": "unregistered"}):
            with self.assertRaises(Error) as error:
                task("N2D-P12-T01", context=context)
            self.assertEqual(error.exception.code, "NEEDS_DECISION")

    def test_extension_is_not_an_operation_or_a_future_reference(self):
        case = integration.P10P11P12IntegrationTests("test_p14_package_consumes_all_production_source_families")
        case.setUp()
        self.addCleanup(case.doCleanups)
        payload = deepcopy(case.segment)
        segment = payload["segment"]
        segment["id"] = "SEG000002"
        for binding in segment["reference_bindings"]:
            binding["segment_id"] = segment["id"]
        row = next(r for r in case.rows if r["kind"] == "generation_segment")
        ref = integration.ref(row["source_locator"]["artifact_id"], row["version"]["revision"], row["id"])
        item = dict(logical_id="clip", media_type="video", continuity_mode="extension",
                    source=dict(ref=ref), representation="门口整段", status="planned", necessity="required",
                    roles=[dict(target="continuity", controls=["motion"], excludes=[])], excluded_roles=[])
        plan = segment["reference_plan"]
        plan.append(item)
        pair = dict(segment_ref=integration.ref("segment", "r1", segment["id"]),
                    reference_plan=plan, reference_bindings=segment["reference_bindings"])

        def check(code=None):
            if code:
                with self.assertRaises(Error) as error:
                    validate_data("reference_plan", pair)
                self.assertEqual(error.exception.code, code)
                self.assertIn(code, [d["code"] for d in validate_segment_sources(payload, case.rows)["diagnostics"]])
            else:
                validate_data("reference_plan", pair)
                self.assertEqual(validate_segment_sources(payload, case.rows)["status"], "OK")

        check()
        for field, value in (("direction", "prepend"), ("operation", "fill"), ("output_scope", "full")):
            item[field] = value
            check("UNSUPPORTED_EXTENSION_OPERATION")
            del item[field]
        plan.append(dict(item, logical_id="other"))
        check("AMBIGUOUS_EXTENSION_TARGET")
        plan.pop()
        item["source"].update(start_ms=0, end_ms=0)
        check("EXTENSION_RANGE_MUST_COVER_SOURCE")
        item["source"]["end_ms"] = 6000
        check()
        for target in ("SEG000002", "SEG000003"):
            future = deepcopy(row)
            future["id"] = ref["record_id"] = target
            case.rows.append(future)
            self.assertIn("SOURCE_SEGMENT_NOT_PRIOR",
                          [d["code"] for d in validate_segment_sources(payload, case.rows)["diagnostics"]])

    def test_splice_examples_review_only(self):
        # A paper edit on the final timeline. No new inputs to production.
        def review(key, mode, originals, additions, returned):
            policy = model_capability(key)["extension_review"]
            self.assertEqual(policy["scope"], "review_only")
            output = policy["outputs"].get(mode, "unknown")
            if output == "unknown":
                return "unverified"
            if mode == "fill":
                limits = policy["fill_sources"]
                if not limits["min"] <= len(originals) <= limits["max"]:
                    return "missing_or_excess_sources"
                if len(additions) != len(originals) - 1:
                    return "missing_gap"
                timeline = [originals[0]]
                for gap, right in zip(additions, originals[1:]):
                    timeline.extend([gap, right])
            else:
                if len(originals) != 1 or len(additions) != (2 if mode == "both" else 1):
                    return "missing_boundary"
                timeline = ((additions[:1] if mode in ("prepend", "both") else []) + originals
                            + (additions[-1:] if mode in ("append", "both") else []))
            if len({piece[0] for piece in timeline}) != len(timeline):
                return "duplicate"
            cursor = 0
            for _, start, end in timeline:
                if start != cursor or end <= start:
                    return "wrong_join"
                cursor = end
            if returned != (additions if output == "new_only" else timeline):
                return "wrong_output"
            return "paper_match"

        before, original, after = ("new-head", 0, 2), ("door", 2, 8), ("new-tail", 8, 9)
        left, tail = ("door", 0, 6), ("new-tail", 6, 8)
        for mode, src, added in (("prepend", original, before), ("append", left, tail)):
            self.assertEqual(review("seedance25", mode, [src], [added], [added]), "unverified")
            self.assertEqual(review("happywan", mode, [src], [added], [added]), "paper_match")
            self.assertEqual(review("happywan", mode, [src], [added], [src, added]), "wrong_output")
            reverse = "append" if mode == "prepend" else "prepend"
            self.assertEqual(review("happywan", reverse, [src], [added], [added]), "wrong_join")
        full = [before, original, after]
        self.assertEqual(review("happywan", "both", [original], [before, after], full), "paper_match")
        self.assertEqual(review("happywan", "both", [original], [before], full), "missing_boundary")
        self.assertEqual(review("happywan", "both", [original], [before, after], full+[original]), "wrong_output")
        gap, right = ("step", 6, 7), ("outside", 7, 9)
        full = [left, gap, right]
        self.assertEqual(review("happywan", "fill", [left, right], [gap], full), "paper_match")
        self.assertEqual(review("happywan", "fill", [left, right], [gap], full+[right]), "wrong_output")
        self.assertEqual(review("happywan", "fill", [left, left], [gap], full), "duplicate")
        self.assertEqual(review("happywan", "fill", [right, left], [gap], full), "wrong_join")
        self.assertEqual(review("happywan", "fill", [left], [gap], full), "missing_or_excess_sources")
        self.assertEqual(review("happywan", "fill", [left]*11, [], []), "missing_or_excess_sources")
        self.assertEqual(review("seedance25", "fill", [left, right], [gap], full), "unverified")
