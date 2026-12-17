import json
from copy import deepcopy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_video import SECTIONS, compile_video, validate_segment, validate_video, validate_model_capacity
from production_resources import model_capability, match_video_requirements, task
from production_compile import compile_prompt
from production_state import ConfigError
from production_project import query


def ref(workline="line-a", artifact="asset-source", revision="1"):
    return {"scope": {"project": "demo", "workline": workline},
            "artifact_id": artifact, "revision": revision}


def payload():
    return {
        "schema_version": 1,
        "scope": {"project": "demo", "workline": "line-a"},
        "source_versions": {"script": "r1", "storyboard": "r2"},
        "segment": {
            "id": "SEG-001",
            "model_key": "happywan",
            "planned_generation_duration_ms": 6000,
            "entry_state_ref": ref("line-a", "storyboard", "r2"),
            "exit_state_ref": ref("line-a", "storyboard", "r2"),
            "reference_plan_ref": ref("line-a", "p12-reference-plan", "r1"),
            "ordered_spans": [
                {"shot_ref": "SHOT-001", "source_domain": "shot:SHOT-001",
                 "source_interval": {"domain": "shot:SHOT-001", "start_ms": 0, "end_ms": 3000},
                 "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 3000},
                 "phase_refs": ["PHASE-001"]},
                {"shot_ref": "SHOT-002", "source_domain": "shot:SHOT-002",
                 "source_interval": {"domain": "shot:SHOT-002", "start_ms": 0, "end_ms": 3000},
                 "local_interval": {"domain": "segment", "start_ms": 3000, "end_ms": 6000},
                 "phase_refs": []}
            ],
            "reference_plan": [
                {"logical_id": "CHAR-A", "ref": ref(), "representation": "portrait-front",
                 "media_type": "image", "necessity": "required", "roles": [{"target": "identity", "controls": ["face"],
                 "excludes": ["pose"]}], "status": "planned"}
            ],
            "reference_bindings": [{"segment_id": "SEG-001", "logical_id": "CHAR-A", "local_token": "@图1", "order": 0}],
            "sound_refs": [ref("line-a", "sound-plan", "r1")]
        },
        "sections": {
            "画幅风格": "9:16真人写实，低饱和自然光。",
            "场景资产": "计划引用CHAR-A，仅控制人物身份。",
            "核心人物": "甲，沿用已确认造型。",
            "站位声明": "00:00甲坐在桌旁，右手持杯。",
            "时间轴分镜": "00:00–00:03甲放下杯；00:03–00:06甲抬眼说：“请坐（停顿）。”",
            "音效": "室内环境声，无配乐。",
            "强制禁止项": "不增加额外人物或对白。"
        },
        "declared_tokens": ["@图1"]
    }


class VideoRequirementMatchingTests(unittest.TestCase):
    def setUp(self):
        self.caps = model_capability("seedance25")
        self.requirements = {"planned_generation_duration_ms": 30000,
                             "reference_counts": {"image": 30, "video": 10, "audio": 10},
                             "prompt_characters": 15000}

    @staticmethod
    def check(result, field, media_type=None):
        return next(row for row in result["checks"] if row["field"] == field
                    and row.get("media_type") == media_type)

    def test_exact_registered_edges_and_evidence(self):
        result = match_video_requirements(self.requirements, self.caps, model_key="seedance25")
        self.assertEqual(result["status"], "satisfied")
        self.assertEqual(result["model_status"], "registered")
        self.assertEqual(result["diagnostics"], [])
        for field in ("max_duration_seconds", "max_total_references", "max_text_characters"):
            row = self.check(result, field)
            self.assertEqual(row["status"], "satisfied")
            self.assertEqual(row["evidence"], self.caps["capability_evidence"][field])
        self.assertEqual(self.check(result, "max_duration_seconds")["requirement"], 30000)
        self.assertEqual(self.check(result, "max_duration_seconds")["limit"], 30)
        self.assertEqual(self.check(result, "max_total_references")["requirement"], 50)
        self.assertEqual(self.check(result, "max_text_characters")["requirement_source"], "task_context_estimate")

    def test_overflow_and_unsupported_are_independent(self):
        requirements = {"planned_generation_duration_ms": 30001,
                        "reference_counts": {"image": 31, "video": 11, "audio": 11},
                        "prompt_characters": 15001}
        result = match_video_requirements(requirements, self.caps)
        self.assertEqual(result["status"], "unmet")
        self.assertEqual({d["code"] for d in result["diagnostics"]}, {
            "MODEL_DURATION_EXCEEDED", "MODEL_REFERENCE_COUNT_EXCEEDED",
            "MODEL_TOTAL_REFERENCES_EXCEEDED", "MODEL_TEXT_LIMIT_EXCEEDED"})
        restricted = {**self.caps, "reference_types": ["image"], "max_reference_counts": {"image": 30}}
        result = match_video_requirements({"reference_types": ["audio"]}, restricted)
        self.assertEqual(self.check(result, "reference_types", "audio")["status"], "unsupported")
        self.assertEqual(result["status"], "unmet")

    def test_missing_demands_and_partial_counts_are_not_zero(self):
        empty = match_video_requirements({}, self.caps)
        self.assertEqual(empty["status"], "not_evaluated")
        self.assertEqual(empty["diagnostics"], [])
        partial = match_video_requirements({"reference_counts": {"image": 1}}, self.caps)
        self.assertEqual(partial["status"], "partial")
        self.assertIsNone(self.check(partial, "max_total_references")["requirement"])
        self.assertEqual(self.check(partial, "max_total_references")["status"], "not_evaluated")
        self.assertIsNone(self.check(partial, "max_reference_counts", "video")["requirement"])
        exact_zero = match_video_requirements({"reference_counts": dict.fromkeys(("image", "video", "audio"), 0)}, self.caps)
        self.assertEqual(self.check(exact_zero, "max_total_references")["requirement"], 0)
        self.assertEqual(self.check(exact_zero, "max_total_references")["status"], "not_applicable")
        lower = match_video_requirements({"reference_counts": {"image": 51}}, self.caps)
        self.assertEqual(self.check(lower, "max_total_references")["status"], "exceeded")
        self.assertEqual(self.check(lower, "max_total_references")["requirement_source"],
                         "task_context_known_lower_bound")

    def test_unknown_values_and_unverified_evidence_distinguished(self):
        caps = dict(self.caps)
        caps["max_text_characters"] = None
        caps["capability_evidence"] = {**caps["capability_evidence"], "max_text_characters": {"status": "unknown"}}
        result = match_video_requirements(self.requirements, caps)
        self.assertEqual(result["status"], "unknown")
        row = self.check(result, "max_text_characters")
        self.assertEqual((row["status"], row["limit"], row["evidence_status"]), ("unknown", None, "unknown"))
        self.assertEqual(row["evidence"], {"status": "unknown"})
        happy = model_capability("happywan")
        result = match_video_requirements(self.requirements, happy)
        self.assertEqual(result["status"], "satisfied")
        self.assertEqual(self.check(result, "max_duration_seconds")["evidence_status"],
                         happy["capability_evidence"]["max_duration_seconds"]["status"])
        for key, model_status in ((None, "unspecified"), ("unregistered", "unregistered")):
            result = match_video_requirements(self.requirements, None, model_key=key)
            self.assertEqual(result["model_status"], model_status)
            self.assertEqual(result["status"], "unknown")
            self.assertEqual({d["code"] for d in result["diagnostics"]}, {"MODEL_CAPACITY_UNCONFIRMED"})

    def test_invalid_or_conflicting_requirements_fail_closed(self):
        for demand in ([], {"prompt_characters": True}, {"planned_generation_duration_ms": 0},
                       {"reference_counts": {"invalid": 1}}, {"reference_counts": {"image": -1}},
                       {"reference_counts": {"image": 2}, "total_references": 1},
                       {"reference_types": ["audio"], "reference_counts": {"audio": 0}},
                       {"reference_types": ["audio"], "total_references": 0},
                       {"reference_counts": {"image": 1, "video": 0, "audio": 0}, "total_references": 2},
                       {"unknown_field": 1}):
            with self.subTest(demand=demand), self.assertRaises(ConfigError) as error:
                match_video_requirements(demand, self.caps)
            self.assertEqual(error.exception.code, "INVALID_VIDEO_REQUIREMENTS")

    def test_segment_missing_plan_is_not_empty_and_text_count_is_actual(self):
        data = payload()
        original = compile_video(data)
        measured = self.check(original["capacity_match"], "max_text_characters")
        self.assertEqual(measured["requirement"], len(original["prompt"]))
        self.assertEqual(measured["requirement_source"], "compiled_text")
        data["segment"].pop("reference_plan")
        data["segment"]["reference_bindings"] = []
        data["declared_tokens"] = []
        missing = compile_video(data)["capacity_match"]
        self.assertEqual(missing["status"], "partial")
        self.assertIsNone(self.check(missing, "max_total_references")["requirement"])
        data["segment"]["reference_plan"] = []
        actual_empty = compile_video(data)["capacity_match"]
        self.assertEqual(self.check(actual_empty, "max_total_references")["requirement"], 0)
        self.assertEqual(actual_empty["status"], "satisfied")


class VideoCapacityAdjustmentTests(unittest.TestCase):
    """Explicit revised examples, not automated creative decisions or media tests."""

    def match_plan(self, data, expected, reason=None):
        from production_video import segment_model_requirements
        before = deepcopy(data)
        key = data["segment"]["model_key"]
        match = task("N2D-P12-T01", context={"model_adapter": key,
                    "video_requirements": segment_model_requirements(data["segment"])})["capacity_match"]
        checked = validate_video(data)
        if expected == "unmet":
            self.assertEqual(match["status"], "unmet")
            self.assertEqual(checked["status"], "ERROR")
            with self.assertRaises(ConfigError) as error:
                compile_video(data)
            self.assertEqual(error.exception.capacity_match, checked["result"]["capacity_match"])
            self.assertIn(reason, {d["code"] for d in match["diagnostics"]})
        else:
            compiled = compile_video(data)
            self.assertEqual(checked["status"], "OK")
            self.assertEqual(compiled["capacity_match"]["status"], expected)
            self.assertEqual(compiled["capacity_match"], checked["result"]["capacity_match"])
            actual = task("N2D-P12-T01", context={"model_adapter": key,
                          "video_requirements": segment_model_requirements(data["segment"],
                              prompt_characters=len(compiled["prompt"]))})["capacity_match"]
            self.assertEqual(actual["status"], expected)
        self.assertEqual(data, before)

    def test_duration_adjustment_preserves_two_source_shots(self):
        original = payload()
        segment = original["segment"]
        segment["model_key"] = "seedance25"
        segment["planned_generation_duration_ms"] = 35000
        for span, start, duration in zip(segment["ordered_spans"], (0, 18000), (18000, 17000)):
            span["source_interval"]["end_ms"] = duration
            span["local_interval"].update(start_ms=start, end_ms=start + duration)
        original["sections"]["时间轴分镜"] = "00:00–00:18甲放下杯；00:18–00:35甲抬眼说：“请坐（停顿）。”"
        self.match_plan(original, "unmet", "MODEL_DURATION_EXCEEDED")
        original_snapshot = deepcopy(original)
        candidates = []
        # Two pre-existing source-shot boundaries are used here, not an algorithmic split.
        for i, (span, direction, text) in enumerate(zip(segment["ordered_spans"],
                ("00:00甲坐在桌旁，右手持杯。", "00:00杯已在桌上，甲坐在桌旁。"),
                ("00:00–00:18甲放下杯。", "00:00–00:17甲抬眼说：“请坐（停顿）。”"))):
            revised = deepcopy(original)
            target = revised["segment"]
            target["id"] = "SEG-00" + str(i + 2)
            duration = span["source_interval"]["end_ms"]
            target["planned_generation_duration_ms"] = duration
            target["ordered_spans"] = [deepcopy(span)]
            target["ordered_spans"][0]["local_interval"].update(start_ms=0, end_ms=duration)
            target["reference_bindings"][0]["segment_id"] = target["id"]
            revised["sections"]["站位声明"] = direction
            revised["sections"]["时间轴分镜"] = text
            self.match_plan(revised, "satisfied")
            self.assertEqual(revised["source_versions"], original["source_versions"])
            self.assertEqual(target["reference_plan"], segment["reference_plan"])
            self.assertEqual(target["model_key"], segment["model_key"])
            candidates.append(revised)
        self.assertEqual([v["segment"]["ordered_spans"][0]["source_interval"] for v in candidates],
                         [v["source_interval"] for v in segment["ordered_spans"]])
        self.assertEqual([v["segment"]["ordered_spans"][0]["phase_refs"] for v in candidates],
                         [v["phase_refs"] for v in segment["ordered_spans"]])
        self.assertEqual(sum(v["segment"]["planned_generation_duration_ms"] for v in candidates), 35000)
        self.assertIn("请坐（停顿）", candidates[1]["sections"]["时间轴分镜"])
        self.assertEqual(original, original_snapshot)

    def test_reference_type_and_total_adjustment_preserve_required_roles(self):
        # Test-only capacity isolates unsupported type and independent total cap.
        caps = {**model_capability("seedance25"), "model_key": "synthetic-image-only",
                "reference_types": ["image"], "max_reference_counts": {"image": 3},
                "max_total_references": 1}
        caps["capability_evidence"] = {field: {"status": "user_provided_unverified",
            "recorded_on": "2026-12-17", "note": "Synthetic test fixture only"}
            for field in caps["capability_evidence"]}
        original = payload()
        original["segment"]["model_key"] = caps["model_key"]
        required = original["segment"]["reference_plan"][0]
        # The candidate ambience sample has no indispensable role: the
        # independent soundtrack plan only calls for generic room ambience.
        audio = {"logical_id": "OPTIONAL-audio", "media_type": "audio",
                 "ref": ref("line-a", "sound-plan", "r1"),
                 "necessity": "optional", "representation": "generic-room-ambience",
                 "roles": [{"target": "environment_sound", "controls": ["room_ambience"],
                            "excludes": ["dialogue"]}], "status": "planned"}
        extra = deepcopy(required)
        extra.update(logical_id="OPTIONAL-image", necessity="optional", representation="duplicate-image")
        original["segment"]["reference_plan"].extend([audio, extra])
        snapshot = deepcopy(original)
        with patch("production_resources.model_capability", return_value=caps):
            self.match_plan(original, "unmet", "MODEL_REFERENCE_TYPE_UNSUPPORTED")
            self.match_plan(original, "unmet", "MODEL_TOTAL_REFERENCES_EXCEEDED")
            # A required audio role is a real unresolved constraint, even if
            # the optional redundant image is removed; no tool drops it.
            blocked = deepcopy(original)
            blocked["segment"]["reference_plan"] = [deepcopy(required), {**audio, "necessity": "required"}]
            self.match_plan(blocked, "unmet", "MODEL_REFERENCE_TYPE_UNSUPPORTED")
            revised = deepcopy(original)
            revised["segment"]["reference_plan"] = [deepcopy(required)]
            self.match_plan(revised, "satisfied")
        self.assertEqual(revised["segment"]["reference_plan"], [required])
        self.assertEqual(revised["segment"]["reference_bindings"], original["segment"]["reference_bindings"])
        self.assertEqual(revised["sections"], original["sections"])
        self.assertEqual(original, snapshot)
        self.assertEqual(revised["segment"]["model_key"], caps["model_key"])


class SegmentValidationTests(unittest.TestCase):
    def test_valid_multishot_segment_and_planned_media(self):
        result = validate_segment(payload())
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        self.assertEqual(result["coverage"]["spans"], 2)
        self.assertEqual(result["coverage"]["references"], 1)

    def test_model_text_character_boundary(self):
        # HappyWan's user-confirmed text limit remains a hard configuration edge.
        data = payload()
        data["segment"]["model_key"] = "happywan"
        base = len(compile_video(data)["prompt"])
        data["sections"]["画幅风格"] += "字" * (25000 - base)
        self.assertEqual(len(compile_video(data)["prompt"]), 25000)
        self.assertEqual(validate_video(data)["status"], "OK")
        data["sections"]["画幅风格"] += "字"
        with self.assertRaises(ConfigError) as error:
            compile_video(data)
        self.assertEqual(error.exception.code, "MODEL_TEXT_LIMIT_EXCEEDED")

    def test_seedance_confirmed_text_character_boundary(self):
        caps = model_capability("seedance25")
        self.assertEqual(caps["max_text_characters"], 15000)
        self.assertIn("用户明确确认", caps["source_note"])
        data = payload()
        data["segment"]["model_key"] = "seedance25"
        base = len(compile_video(data)["prompt"])
        data["sections"]["画幅风格"] += "字" * (15000 - base)
        compiled = compile_video(data)
        self.assertEqual(len(compiled["prompt"]), 15000)
        self.assertEqual(compiled["section_order"], list(SECTIONS))
        self.assertEqual(compiled["semantic_status"], "NEEDS_REVIEW")
        self.assertEqual(validate_video(data)["status"], "OK")
        for length in (15001, 25001):
            with self.subTest(length=length):
                exceeded = payload()
                exceeded["segment"]["model_key"] = "seedance25"
                exceeded["sections"]["画幅风格"] += "字" * (length - base)
                with self.assertRaises(ConfigError) as error:
                    compile_video(exceeded)
                self.assertEqual(error.exception.code, "MODEL_TEXT_LIMIT_EXCEEDED")
                self.assertEqual(validate_video(exceeded)["status"], "ERROR")

    def test_unconfirmed_text_capacity_does_not_block_compilation(self):
        # An explicit synthetic registered model with an unknown text limit,
        # not a claim about the real models' confirmed capacity.
        caps = {**model_capability("seedance25"), "model_key": "synthetic-unknown-limit",
                "max_text_characters": None}
        data = payload()
        data["segment"]["model_key"] = caps["model_key"]
        with patch("production_resources.model_capability", return_value=caps):
            base = len(compile_video(data)["prompt"])
            data["sections"]["画幅风格"] += "字" * (25001 - base)
            compiled = compile_video(data)
            self.assertEqual(len(compiled["prompt"]), 25001)
            self.assertEqual(validate_segment(data)["status"], "OK")
            checked = validate_video(data)
            self.assertEqual(checked["status"], "PARTIAL")
            self.assertEqual(compiled["capacity_match"], checked["result"]["capacity_match"])
            self.assertEqual(
                [(d["code"], d["severity"]) for d in checked["diagnostics"]],
                [("MODEL_TEXT_LIMIT_UNKNOWN", "warning")],
            )
            self.assertEqual(checked["result"]["compiled"]["sha256"], compiled["sha256"])

    def test_known_model_media_and_duration_limits_remain_independent(self):
        for key, duration, images, total in (
            ("seedance25", 30000, 30, 50), ("happywan", 45000, 50, 70)
        ):
            with self.subTest(model=key):
                caps = model_capability(key)
                limits = {"image": images, "video": 10, "audio": 10}
                self.assertEqual(caps["max_duration_seconds"], duration // 1000)
                self.assertEqual(caps["max_reference_counts"], limits)
                self.assertEqual(caps["max_total_references"], total)
                self.assertEqual(set(caps["reference_types"]), set(limits))
                def check(ms, counts, expected):
                    segment = {"planned_generation_duration_ms": ms,
                               "reference_plan": [{"media_type": kind}
                                                  for kind, count in counts.items()
                                                  for _ in range(count)]}
                    diagnostics = validate_model_capacity(segment, caps)
                    self.assertEqual({d["code"] for d in diagnostics}, expected)
                    self.assertTrue(all(d["severity"] == "error" for d in diagnostics))
                check(duration, limits, set())
                check(duration + 1, limits, {"MODEL_DURATION_EXCEEDED"})
                for kind in limits:
                    # Exceed only one type, keeping all other types empty.
                    check(duration, {kind: limits[kind] + 1},
                          {"MODEL_REFERENCE_COUNT_EXCEEDED"})
                check(duration, {**limits, "audio": 11},
                      {"MODEL_TOTAL_REFERENCES_EXCEEDED", "MODEL_REFERENCE_COUNT_EXCEEDED"})
        # Restricted capability fixture exercises the shared unsupported-type branch.
        restricted = {**model_capability("seedance25"),
                      "reference_types": ["image"], "max_reference_counts": {"image": 30}}
        diagnostics = validate_model_capacity(
            {"planned_generation_duration_ms": 6000, "reference_plan": [{"media_type": "audio"}]},
            restricted,
        )
        self.assertEqual([d["code"] for d in diagnostics], ["MODEL_REFERENCE_TYPE_UNSUPPORTED"])

    def test_seedance_confirmed_capacity_does_not_mask_invalid_structure(self):
        data = payload()
        data["segment"]["model_key"] = "seedance25"
        data["segment"]["reference_plan"][0]["media_type"] = "invalid"
        checked = validate_video(data)
        self.assertEqual(checked["status"], "ERROR")
        self.assertIn("INVALID_MEDIA_TYPE", {d["code"] for d in checked["diagnostics"]})
        with self.assertRaises(ConfigError) as error:
            compile_video(data)
        self.assertEqual(error.exception.code, "VIDEO_STRUCTURE_INVALID")

    def test_bool_is_not_integer_duration(self):
        data = payload()
        data["segment"]["planned_generation_duration_ms"] = True
        result = validate_segment(data)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("INVALID_GENERATION_DURATION", {d["code"] for d in result["diagnostics"]})

    def test_time_domains_must_be_explicit(self):
        data = payload()
        data["segment"]["ordered_spans"][0]["local_interval"]["domain"] = "edit"
        result = validate_segment(data)
        self.assertIn("TIME_DOMAIN_MISMATCH", {d["code"] for d in result["diagnostics"]})

    def test_overlapping_local_intervals_fail(self):
        data = payload()
        data["segment"]["ordered_spans"][1]["local_interval"]["start_ms"] = 2500
        result = validate_segment(data)
        self.assertIn("LOCAL_INTERVAL_OVERLAP", {d["code"] for d in result["diagnostics"]})

    def test_undeclared_gap_is_partial_not_pass(self):
        data = payload()
        data["segment"]["ordered_spans"][1]["local_interval"]["start_ms"] = 3500
        result = validate_segment(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("UNDECLARED_TIMELINE_GAP", {d["code"] for d in result["diagnostics"]})

    def test_intentional_gap_is_allowed(self):
        data = payload()
        data["segment"]["ordered_spans"][1]["local_interval"]["start_ms"] = 3500
        data["segment"]["intentional_gaps"] = [{"domain": "segment", "start_ms": 3000, "end_ms": 3500}]
        result = validate_segment(data)
        self.assertEqual(result["status"], "OK", result["diagnostics"])

    def test_unmounted_plan_does_not_require_media_file(self):
        data = payload()
        result = validate_segment(data)
        self.assertEqual(result["status"], "OK")
        self.assertNotIn("actual_slot", data["segment"]["reference_plan"][0])

    def test_unverified_mount_claim_is_rejected(self):
        data = payload()
        data["segment"]["reference_plan"][0]["actual_slot"] = "@图1"
        result = validate_segment(data)
        self.assertIn("UNVERIFIED_MOUNT_CLAIM", {d["code"] for d in result["diagnostics"]})

    def test_role_controls_and_excludes_cannot_conflict(self):
        data = payload()
        data["segment"]["reference_plan"][0]["roles"][0]["excludes"] = ["face"]
        result = validate_segment(data)
        self.assertIn("CONFLICTING_REFERENCE_ROLE", {d["code"] for d in result["diagnostics"]})

    def test_unknown_platform_limits_are_not_hardcoded(self):
        data = payload()
        del data["segment"]["model_key"]
        data["segment"]["planned_generation_duration_ms"] = 45000
        data["segment"]["ordered_spans"][-1]["local_interval"]["end_ms"] = 45000
        result = validate_segment(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("MODEL_CAPACITY_UNCONFIRMED", {d["code"] for d in result["diagnostics"]})

    def test_span_list_order_is_not_inferred_from_sorted_time(self):
        data = payload()
        data["segment"]["ordered_spans"].reverse()
        result = validate_segment(data)
        self.assertIn("SPAN_ORDER_MISMATCH", {d["code"] for d in result["diagnostics"]})

    def test_trailing_unmapped_time_is_reported(self):
        data = payload()
        data["segment"]["planned_generation_duration_ms"] = 7000
        result = validate_segment(data)
        self.assertIn("UNDECLARED_TRAILING_GAP", {d["code"] for d in result["diagnostics"]})

    def test_repeated_shot_ref_is_allowed_for_distinct_spans(self):
        data = payload()
        data["segment"]["ordered_spans"][1]["shot_ref"] = "SHOT-001"
        data["segment"]["ordered_spans"][1]["phase_refs"] = ["PHASE-002"]
        result = validate_segment(data)
        self.assertNotIn("DUPLICATE_SPAN_REF", {d["code"] for d in result["diagnostics"]})

    def test_mounted_reference_requires_evidence(self):
        data = payload()
        data["segment"]["reference_plan"][0]["status"] = "mounted"
        result = validate_segment(data)
        self.assertIn("MOUNT_EVIDENCE_REQUIRED", {d["code"] for d in result["diagnostics"]})

    def test_invalid_role_fields_are_reported_not_crash(self):
        data = payload()
        data["segment"]["reference_plan"][0]["roles"][0]["controls"] = None
        result = validate_segment(data)
        self.assertIn("INVALID_REFERENCE_ROLE_FIELDS", {d["code"] for d in result["diagnostics"]})

    def test_cross_project_reference_is_rejected(self):
        data = payload()
        data["segment"]["reference_plan"][0]["ref"]["scope"]["project"] = "another-project"
        result = validate_segment(data)
        self.assertIn("REFERENCE_PROJECT_MISMATCH", {d["code"] for d in result["diagnostics"]})

    def test_declared_prompt_tokens_must_match_segment_bindings(self):
        data = payload()
        data["declared_tokens"] = ["@图10"]
        with self.assertRaises(Exception) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "REFERENCE_BINDING_TOKEN_MISMATCH")

    def test_unknown_generation_duration_is_unverified_not_fabricated(self):
        data = payload()
        del data["segment"]["planned_generation_duration_ms"]
        result = validate_segment(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("GENERATION_DURATION_UNSPECIFIED", {d["code"] for d in result["diagnostics"]})

    def test_binding_order_must_be_contiguous(self):
        data = payload()
        data["segment"]["reference_bindings"][0]["order"] = 2
        result = validate_segment(data)
        self.assertIn("NONCONTIGUOUS_BINDING_ORDER", {d["code"] for d in result["diagnostics"]})

    def test_direct_compiler_rejects_invalid_segment(self):
        data = payload()
        data["segment"]["ordered_spans"][0]["local_interval"]["domain"] = "edit"
        with self.assertRaises(Exception) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "VIDEO_STRUCTURE_INVALID")

    def test_source_intervals_for_same_domain_cannot_overlap(self):
        data = payload()
        data["segment"]["ordered_spans"][1]["source_domain"] = "shot:SHOT-001"
        data["segment"]["ordered_spans"][1]["source_interval"] = {
            "domain": "shot:SHOT-001", "start_ms": 2000, "end_ms": 4000}
        result = validate_segment(data)
        self.assertIn("SOURCE_INTERVAL_OVERLAP", {d["code"] for d in result["diagnostics"]})

    def test_leading_gap_is_allowed_when_explicit(self):
        data = payload()
        data["segment"]["ordered_spans"][0]["local_interval"]["start_ms"] = 500
        data["segment"]["intentional_gaps"] = [{"domain": "segment", "start_ms": 0, "end_ms": 500}]
        result = validate_segment(data)
        self.assertNotIn("UNDECLARED_LEADING_GAP", {d["code"] for d in result["diagnostics"]})

    def test_intentional_gap_cannot_overlap_a_span(self):
        data = payload()
        data["segment"]["intentional_gaps"] = [{"domain": "segment", "start_ms": 1000, "end_ms": 1500}]
        result = validate_segment(data)
        self.assertIn("INTENTIONAL_GAP_OVERLAPS_SPAN", {d["code"] for d in result["diagnostics"]})


class VideoCompilationTests(unittest.TestCase):
    def test_sections_only_cannot_compile_as_formal_video(self):
        from production_compile import compile_prompt
        data = payload()
        del data["segment"]
        for compile_fn in (compile_video, lambda value: compile_prompt("video", value)):
            with self.subTest(compiler=compile_fn):
                with self.assertRaises(ConfigError) as error:
                    compile_fn(data)
                self.assertEqual(error.exception.code, "VIDEO_STRUCTURE_INVALID")
                self.assertIn("MISSING_SEGMENT", str(error.exception))

    def test_exact_seven_sections_and_order(self):
        result = compile_video(payload())
        self.assertEqual(result["section_order"], list(SECTIONS))
        self.assertEqual([line[1:-1] for line in result["prompt"].splitlines() if line.startswith("【")],
                         list(SECTIONS))
        self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")

    def test_original_dialogue_and_parenthetical_pauses_are_preserved(self):
        result = compile_video(payload())
        self.assertIn("“请坐（停顿）。”", result["prompt"])

    def test_section_body_is_not_recursively_rendered(self):
        data = payload()
        literal = "正文引用【音效】与字面 {sections}，不得替换为另一节。"
        data["sections"]["核心人物"] = literal
        result = compile_video(data)
        self.assertIn(literal, result["prompt"])
        self.assertEqual(result["prompt"].count(data["sections"]["音效"]), 1)
        self.assertEqual(result["section_order"], list(SECTIONS))

    def test_independent_segments_keep_local_bindings_and_stable_output(self):
        first = payload()
        second = payload()
        second["segment"]["id"] = "SEG-002"
        second["segment"]["reference_plan"][0]["logical_id"] = "CHAR-B"
        second["segment"]["reference_bindings"][0].update(
            segment_id="SEG-002", logical_id="CHAR-B")
        second["sections"]["核心人物"] = "乙，使用@图1保持身份。"
        second["sections"]["场景资产"] = "计划引用CHAR-B。"
        first["sections"]["核心人物"] = "甲，使用@图1保持身份。"
        a = compile_video(first)
        b = compile_video(second)
        self.assertNotEqual(a["sha256"], b["sha256"])
        self.assertNotIn("CHAR-A", b["prompt"])
        self.assertNotIn("CHAR-B", a["prompt"])
        self.assertEqual(a, compile_video(first))
        second["sections"]["核心人物"] = "乙，使用@图1保持身份，神情平静。"
        self.assertNotEqual(b["sha256"], compile_video(second)["sha256"])
        self.assertEqual(a, compile_video(first))

    def test_explicit_conditional_sentence_preserves_punctuation_and_planned_reference(self):
        data = payload()
        data["sections"]["场景资产"] = {"ordered_nodes": [
            {"kind": "text", "text": "室内木桌。"},
            {"kind": "conditional", "condition_status": "exclude", "text": "\n另有窗外人群。"},
            {"kind": "conditional", "condition_status": "include", "text": "\n@图1为计划参考。"},
        ]}
        result = compile_video(data)
        self.assertIn("室内木桌。\n@图1为计划参考。", result["prompt"])
        self.assertNotIn("窗外人群", result["prompt"])
        self.assertEqual(result["section_order"], list(SECTIONS))
        data["sections"]["场景资产"]["ordered_nodes"][1]["condition_status"] = "unknown"
        with self.assertRaises(ConfigError) as error:
            compile_video(data)
        self.assertEqual(error.exception.code, "UNDECIDED_SECTION_CONDITION")

    def test_missing_section_is_rejected(self):
        data = payload()
        del data["sections"]["音效"]
        with self.assertRaises(Exception) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "MISSING_SECTION")

    def test_unknown_section_is_rejected(self):
        data = payload()
        data["sections"]["第八节"] = "不允许"
        with self.assertRaises(Exception) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "UNKNOWN_SECTION")

    def test_unresolved_template_slot_is_rejected(self):
        data = payload()
        data["sections"]["核心人物"] = "人物〔待确认〕"
        with self.assertRaises(Exception) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "UNRESOLVED_TEMPLATE_SLOT")

    def test_local_tokens_are_matched_exactly(self):
        data = payload()
        data["sections"]["场景资产"] = "使用@图10作为参考。"
        with self.assertRaises(Exception) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "UNDECLARED_REFERENCE_TOKEN")

    def test_video_validation_does_not_claim_semantic_acceptance(self):
        result = validate_video(payload())
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["result"]["compiled"]["semantic_status"], "NEEDS_REVIEW")

    def test_shared_compiler_dispatches_p12_video(self):
        result = compile_prompt("video", payload())
        self.assertEqual(result["section_order"], list(SECTIONS))

    def test_audio_dispatch_requires_p13_records_not_video_payload(self):
        with self.assertRaises(Exception) as caught:
            compile_prompt("audio", payload())
        self.assertEqual(caught.exception.code, "AUDIO_STRUCTURE_INVALID")


class ProjectQueryTests(unittest.TestCase):
    def test_query_reads_explicit_p12_record_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "script.txt").write_text("剧本", encoding="utf-8")
            source = root / "segments.md"
            source.write_text(
                '<!-- N2D-RECORD: SEG-001 -->\n\n```json\n'
                + json.dumps({"id": "SEG-001", "kind": "generation_segment"}, ensure_ascii=False)
                + "\n```\n\n<!-- N2D-RECORD: REF-001 -->\n\n```json\n"
                + json.dumps({"id": "REF-001", "kind": "reference_plan"}, ensure_ascii=False)
                + "\n```\n", encoding="utf-8")
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'demo', 'title': '测试', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.txt','revision':'r1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}, ensure_ascii=False), encoding="utf-8")
            (root / "production-state.json").write_text(json.dumps({'artifacts': [{'artifact_id': 'p12-segments', 'kind': 'generation_segments', 'path': 'segments.md', 'revision': 'r1', 'workline': 'line-a'}], 'schema_version': 2, 'production_project_id': 'demo', 'script_input': {'path':'script.txt','revision':'r1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}), encoding="utf-8")
            result = query(config, "line-a", "generation_segment", "SEG-001")
            self.assertEqual([row["id"] for row in result["records"]], ["SEG-001"])
            refs = query(config, "line-a", "reference_plan", "REF-001")
            self.assertEqual([row["id"] for row in refs["records"]], ["REF-001"])


class VideoCLITests(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), *map(str, args)],
                              input=stdin, capture_output=True, text=True, encoding="utf-8")

    def test_compile_video_resolves_p10_p11_sources_from_project_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "script.md").write_text("场景一：甲进入茶室。", encoding="utf-8")
            storyboard = {
                "schema_version": 1, "id": "SB-1", "kind": "storyboard",
                "scope": {"project": "demo", "workline": "line-a"},
                "scenes": [{"id": "S1"}],
                "beats": [{"id": "B1", "scene_ref": "S1", "script_refs": ["script:scene:1"],
                           "narrative_function": "advance", "decision": "hold", "action_refs": ["ACT-1"]}],
                "actions": [{"id": "ACT-1"}],
                "shots": [{"id": "SHOT-001", "scene_ref": "S1", "beat_refs": ["B1"],
                           "edit_order": 1, "planned_duration": 3.0,
                           "camera": {"world_direction": "toward-door",
                                      "screen_left_right": "subject-on-screen-left", "distance": None},
                           "state_event_refs": []},
                          {"id": "SHOT-002", "scene_ref": "S1", "beat_refs": ["B1"],
                           "edit_order": 2, "planned_duration": 3.0,
                           "camera": {"world_direction": "toward-door",
                                      "screen_left_right": "subject-on-screen-left", "distance": None},
                           "state_event_refs": []}],
                "phases": [{"id": "PHASE-001", "action_ref": "ACT-1", "shot_refs": ["SHOT-001"],
                            "interval": {"start_ms": 0, "end_ms": 1200}}],
                "instances": [], "state_events": [], "panels": []
            }
            asset = {"id": "A1", "kind": "asset", "aliases": [], "scene_refs": []}
            ref_plan = {"id": "RP1", "kind": "reference_plan", "uses": []}
            sources = [
                ("storyboard.md", "SB-1", storyboard, "p11-board", "storyboard", "r2"),
                ("asset.md", "A1", asset, "p10-assets", "asset_inventory", "r1"),
                ("reference-plan.md", "RP1", ref_plan, "p12-reference-plan", "reference_plan", "r3")
            ]
            artifacts = []
            for filename, ident, payload_data, artifact_id, kind, revision in sources:
                (root / filename).write_text(
                    f"<!-- N2D-RECORD: {ident} -->\n\n```json\n"
                    + json.dumps(payload_data, ensure_ascii=False) + "\n```\n",
                    encoding="utf-8")
                artifacts.append({"artifact_id": artifact_id, "kind": kind, "path": filename,
                                  "revision": revision, "workline": "line-a"})
            (root / "production-state.json").write_text(json.dumps({'schema_version': 2, 'current_phase': 'P10', 'status': 'pending', 'open_questions': [], 'artifacts': artifacts, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'script-r1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all'}), encoding="utf-8")
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'demo', 'title': 'Demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'script-r1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}), encoding="utf-8")
            data = payload()
            data["segment"]["entry_state_ref"].update({"artifact_id": "p11-board", "record_id": "SB-1"})
            data["segment"]["exit_state_ref"].update({"artifact_id": "p11-board", "record_id": "SB-1"})
            data["segment"]["reference_plan_ref"].update({"revision": "r3", "record_id": "RP1"})
            data["segment"]["reference_plan"][0]["ref"].update({
                "artifact_id": "p10-assets", "revision": "r1", "record_id": "A1"})
            source = root / "segment.json"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source,
                                  "--config", config, "--workline", "line-a")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            envelope = json.loads(result.stdout)
            self.assertEqual(envelope["status"], "OK")
            self.assertEqual(envelope["result"]["cross_stage"]["status"], "OK", envelope["diagnostics"])
            self.assertEqual(envelope["result"]["cross_stage"]["coverage"]["shots"], 2)
            self.assertEqual(envelope["result"]["cross_stage"]["coverage"]["assets"], 1)
            self.assertEqual(len(envelope["input_versions"]["resolved"]), 3)

    def test_compile_video_json_envelope(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "提示词.json"
            source.write_text(json.dumps(payload(), ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source)
            self.assertEqual(result.returncode, 0, result.stderr)
            envelope = json.loads(result.stdout)
            self.assertEqual(envelope["operation"], "compile.video")
            self.assertEqual(envelope["result"]["semantic_status"], "NEEDS_REVIEW")

    def test_compile_video_stdin_text_output(self):
        result = self.run_cli("compile", "video", "--input", "-", "--format", "text",
                              stdin=json.dumps(payload(), ensure_ascii=False))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("【画幅风格】"))

    def test_seedance_compile_writes_confirmed_limit_and_rejects_overflow(self):
        data = payload()
        data["segment"]["model_key"] = "seedance25"
        base = len(compile_video(data)["prompt"])
        data["sections"]["画幅风格"] += "字" * (15000 - base)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "segment.json"
            output = Path(tmp) / "compiled.txt"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source,
                                  "--output", output, "--format", "text")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            original = output.read_text(encoding="utf-8")
            self.assertEqual(original, compile_video(data)["prompt"])
            self.assertEqual(len(original), 15000)
            checked = self.run_cli("video-check", "--input", source)
            self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
            self.assertEqual(json.loads(checked.stdout)["status"], "OK")
            data["sections"]["画幅风格"] += "字"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            failed = self.run_cli("compile", "video", "--input", source,
                                  "--output", output, "--format", "text")
            self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
            self.assertEqual(json.loads(failed.stdout)["diagnostics"][0]["code"],
                             "MODEL_TEXT_LIMIT_EXCEEDED")
            self.assertEqual(output.read_text(encoding="utf-8"), original)
            checked = self.run_cli("video-check", "--input", source)
            self.assertEqual(checked.returncode, 1, checked.stdout + checked.stderr)
            self.assertIn("MODEL_TEXT_LIMIT_EXCEEDED",
                          {d["code"] for d in json.loads(checked.stdout)["diagnostics"]})

    def test_compile_refuses_to_overwrite_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.json"
            source.write_text(json.dumps(payload(), ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source, "--output", source)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "OUTPUT_OVERWRITES_INPUT")

    def test_video_check_rejects_duplicate_json_keys(self):
        result = self.run_cli("video-check", "--input", "-", stdin='{"schema_version":1,"schema_version":1}')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "DUPLICATE_JSON_KEY")

    def test_explicit_output_is_written_and_default_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.json"
            output = Path(tmp) / "compiled.txt"
            source.write_text(json.dumps(payload(), ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source, "--output", output, "--format", "text")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(output.is_file())
            self.assertTrue(output.read_text(encoding="utf-8").startswith("【画幅风格】"))
            self.assertFalse((Path(tmp) / "input.compiled").exists())

    def test_failed_compile_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.json"
            output = Path(tmp) / "compiled.txt"
            data = payload()
            del data["sections"]["音效"]
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            output.write_text("existing valid output", encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source, "--output", output, "--format", "text")
            self.assertEqual(result.returncode, 1)
            self.assertEqual(output.read_text(encoding="utf-8"), "existing valid output")

    def test_boolean_schema_version_is_not_accepted(self):
        data = payload()
        data["schema_version"] = True
        self.assertEqual(validate_segment(data)["status"], "ERROR")

    def test_compile_preserves_partial_status_for_unestimated_duration(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.json"
            data = payload()
            del data["segment"]["planned_generation_duration_ms"]
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["status"], "PARTIAL")

    def test_compile_reports_duplicate_json_key(self):
        result = self.run_cli("compile", "video", "--input", "-",
                              stdin='{"schema_version":1,"schema_version":1}')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "DUPLICATE_JSON_KEY")


if __name__ == "__main__":
    unittest.main()
