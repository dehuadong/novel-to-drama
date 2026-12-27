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
            "shot_map": [
                {"local_shot_number": 1, "shot_ref": "SHOT-001",
                 "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 3000},
                 "phase_refs": ["PHASE-001"], "professional_refs": []},
                {"local_shot_number": 2, "shot_ref": "SHOT-002",
                 "local_interval": {"domain": "segment", "start_ms": 3000, "end_ms": 6000},
                 "phase_refs": [], "professional_refs": []}
            ],
            "reference_plan": [
                {"logical_id": "CHAR-A", "ref": ref(), "representation": "portrait-front",
                 "media_type": "image", "necessity": "required", "figure_number": 1,
                 "excluded_roles": ["pose"], "roles": [{"target": "identity", "controls": ["face"],
                 "excludes": ["pose"]}], "status": "planned"}
            ],
            "reference_bindings": [{"segment_id": "SEG-001", "logical_id": "CHAR-A", "local_token": "@图1", "order": 0}],
            "sound_refs": [ref("line-a", "sound-plan", "r1")]
        },
        "sections": {
            "画幅风格": "9:16真人写实，低饱和自然光。",
            "STYLE｜视觉风格 · 全片锁死": (
                "成像与形体：真人摄影，成年人物自然比例，肤色与发丝细节真实。\n"
                "影调：午后柔和自然光，暗部保有层次。\n"
                "色彩：低饱和暖灰与木色。\n"
                "空气介质：清晰干净的室内空气。\n"
                "光学与构图：中景与近景自然衔接，浅景深。\n"
                "材质：旧木、棉麻和纸张纹理真实。\n"
                "特效语言：日常真实物理，无额外超自然特效。\n"
                "视觉例外：室内人物保留自然肤色与真实空间。"
            ),
            "场景资产": (
                "甲的外貌与当前造型参考 @图片1，不沿用参考图中的姿势。\n"
                "时段光影：主光从西窗斜入 · 柔和散射自然光 · 暖白偏中性 · 午后真实窗光 · 东墙木地反射补光。"
            ),
            "核心人物": "甲的面貌与造型参考 @图片1；神情克制。",
            "PERFORMANCE｜表演与动作 · 全片锁死": (
                "表演幅度与细节：克制观察，抬眼与手指轻收呈现反应。\n"
                "动作动势与物理反馈：自然步幅、重心转换与布料轻微反馈。\n"
                "节奏与运动表现：自然停顿，短句清楚。\n"
                "摄影与表演配合：固定观察让眼神和手势可读。"
            ),
            "站位声明": "甲坐在桌旁，右手持杯。",
            "时间轴分镜": (
                "00:00-00:03 [镜头1] 中景 · 50mm等效 · 平视 · 固定（交代人物与桌面）。"
                "画面主体：@甲坐在桌旁，把杯放向桌面。"
                "镜内相位 00:01.000–00:02.000：@甲松手。"
                "声音：室内环境声与杯底轻响同步。\n"
                "00:03-00:06 [镜头2] 近景 · 50mm等效 · 平视 · 固定（观察情绪）。"
                "画面主体：@甲抬眼，3.2–5.6s 甲平静地对人说（4.5字/秒初估）：“请坐（停顿）。”"
                "声音：室内环境声。"
            ),
            "音效": "室内环境声，无配乐。",
            "强制禁止项": "不增加额外人物或对白，不改变室内构图。"
        }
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
        with self.assertRaises(ConfigError) as error:
            compile_video(data)
        missing = error.exception.capacity_match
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
        original["sections"]["时间轴分镜"] = (
            "00:00-00:18 [镜头1] 中景 · 50mm等效 · 平视 · 固定（人物动作）。"
            "画面主体：甲坐在桌旁，右手持杯。声音：室内环境声。\n"
            "00:18-00:35 [镜头2] 近景 · 50mm等效 · 平视 · 固定（人物动作）。"
            "画面主体：甲抬眼，20–22s 甲平静地说（4.5字/秒初估）：“请坐（停顿）。”声音：室内环境声。")
        self.match_plan(original, "unmet", "MODEL_DURATION_EXCEEDED")
        original_snapshot = deepcopy(original)
        candidates = []
        # Two pre-existing source-shot boundaries are used here, not an algorithmic split.
        for i, (span, direction, text) in enumerate(zip(segment["ordered_spans"],
                ("甲坐在桌旁，右手持杯。", "杯已在桌上，甲坐在桌旁。"),
                ("00:00-00:18 [镜头1] 中景 · 50mm等效 · 平视 · 固定（人物动作）。"
                 "画面主体：甲坐在桌旁，右手持杯。镜内相位 00:01.000–00:02.000：甲放下杯。"
                 "声音：室内环境声。",
                 "00:00-00:17 [镜头1] 近景 · 50mm等效 · 平视 · 固定（人物动作）。"
                 "画面主体：甲抬眼，1–2.5s 甲平静地说（4.5字/秒初估）：“请坐（停顿）。”"
                 "声音：室内环境声。"))):
            revised = deepcopy(original)
            target = revised["segment"]
            target["id"] = "SEG-00" + str(i + 2)
            duration = span["source_interval"]["end_ms"]
            target["planned_generation_duration_ms"] = duration
            target["ordered_spans"] = [deepcopy(span)]
            target["ordered_spans"][0]["local_interval"].update(start_ms=0, end_ms=duration)
            target["shot_map"] = [{"local_shot_number": 1, "shot_ref": span["shot_ref"],
                "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": duration},
                "phase_refs": list(span["phase_refs"]), "professional_refs": []}]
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

    def test_unconfirmed_text_capacity_blocks_compilation(self):
        # An unknown registered model limit is not permission to ship a body.
        caps = {**model_capability("seedance25"), "model_key": "synthetic-unknown-limit",
                "max_text_characters": None}
        data = payload()
        data["segment"]["model_key"] = caps["model_key"]
        with patch("production_resources.model_capability", return_value=caps):
            with self.assertRaises(ConfigError) as error:
                compile_video(data)
            self.assertEqual(error.exception.code, "VIDEO_CAPACITY_UNKNOWN")
            self.assertEqual(error.exception.capacity_match["status"], "unknown")
            checked = validate_video(data)
            self.assertEqual(checked["status"], "ERROR")
            self.assertIn("MODEL_TEXT_LIMIT_UNKNOWN", {d["code"] for d in checked["result"]["capacity_match"]["diagnostics"]})
            self.assertIn("VIDEO_CAPACITY_UNKNOWN", {d["code"] for d in checked["diagnostics"]})
            self.assertNotIn("compiled", checked["result"])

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
        data["segment"]["shot_map"][1]["local_interval"]["start_ms"] = 3500
        result = validate_segment(data)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("UNDECLARED_TIMELINE_GAP", {d["code"] for d in result["diagnostics"]})

    def test_intentional_gap_is_allowed(self):
        data = payload()
        data["segment"]["ordered_spans"][1]["local_interval"]["start_ms"] = 3500
        data["segment"]["shot_map"][1]["local_interval"]["start_ms"] = 3500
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
        data["segment"]["shot_map"][-1]["local_interval"]["end_ms"] = 45000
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

    def test_anchor_figure_number_must_exist_in_reference_plan(self):
        data = payload()
        data["sections"]["核心人物"] = data["sections"]["核心人物"].replace("@图片1", "@图片10")
        with self.assertRaises(Exception) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "P12_ANCHOR_UNKNOWN_FIGURE")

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
        second["sections"]["核心人物"] = "乙，使用@图片1保持身份。"
        second["sections"]["场景资产"] = ("甲的外貌与当前造型参考 @图片1，不沿用参考图中的姿势。\n"
            "时段光影：主光从西窗斜入 · 柔和散射自然光 · 暖白偏中性 · 午后真实窗光 · 东墙木地反射补光。")
        first["sections"]["核心人物"] = "甲，使用@图片1保持身份。"
        a = compile_video(first)
        b = compile_video(second)
        self.assertNotEqual(a["sha256"], b["sha256"])
        self.assertNotIn("CHAR-A", b["prompt"])
        self.assertNotIn("CHAR-B", a["prompt"])
        self.assertEqual(a, compile_video(first))
        second["sections"]["核心人物"] = "乙，使用@图片1保持身份，神情平静。"
        self.assertNotEqual(b["sha256"], compile_video(second)["sha256"])
        self.assertEqual(a, compile_video(first))

    def test_feed_rejects_developer_syntax_without_banning_ordinary_words(self):
        data = payload()
        original = data["sections"]["强制禁止项"]
        for fragment in ("ordered_nodes", "“condition_status=exclude”", "kind=conditional",
                         '"kind": "text"', "compile video --input FILE",
                         "compile  video --config=project.json", "source_refs"):
            data["sections"]["强制禁止项"] = original + fragment + "。"
            with self.subTest(fragment=fragment), self.assertRaises(ConfigError) as error:
                compile_video(data)
            self.assertEqual(error.exception.code, "P12_FEED_PROCESS_LANGUAGE")
        data["sections"]["强制禁止项"] = original + "不增加画面外的输入设备或视频。"
        self.assertIn(data["sections"]["强制禁止项"], compile_video(data)["prompt"])

    def test_explicit_conditional_sentence_preserves_punctuation_and_planned_reference(self):
        data = payload()
        data["sections"]["场景资产"] = {"ordered_nodes": [
            {"kind": "text", "text": "室内木桌。\n时段光影：主光从西窗斜入 · 柔和散射自然光 · 暖白偏中性 · 午后真实窗光 · 东墙木地反射补光。"},
            {"kind": "conditional", "condition_status": "exclude", "text": "\n另有窗外人群。"},
            {"kind": "conditional", "condition_status": "include", "text": "\n甲的外貌与造型参考 @图片1，为计划参考。"},
        ]}
        result = compile_video(data)
        self.assertIn("室内木桌。\n时段光影：主光从西窗斜入", result["prompt"])
        self.assertIn("甲的外貌与造型参考 @图片1，为计划参考。", result["prompt"])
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

    def test_anchor_figures_are_matched_exactly(self):
        data = payload()
        data["sections"]["场景资产"] = data["sections"]["场景资产"].replace("@图片1", "@图片10")
        with self.assertRaises(Exception) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "P12_ANCHOR_UNKNOWN_FIGURE")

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
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        fixture=P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        result=query(fixture.config,"line-a","generation_segment","SEG000001")
        refs=query(fixture.config,"line-a","reference_plan","REFPLAN-001")
        self.assertEqual([row["id"] for row in result["records"]],["SEG000001"])
        self.assertEqual([row["id"] for row in refs["records"]],["REFPLAN-001"])
        self.assertNotEqual(result["records"][0]["source_locator"]["record_path"],refs["records"][0]["source_locator"]["record_path"])


class VideoCLITests(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), *map(str, args)],
                              input=stdin, capture_output=True, text=True, encoding="utf-8")

    def test_compile_video_resolves_p10_p11_sources_from_project_index(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests
        from test_production_layout_v2 import pair
        from copy import deepcopy
        fixture=P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        root,config=fixture.root,fixture.config
        state_path=root/"production-state.json"
        state=json.loads(state_path.read_text())
        board=next(a for a in state["artifacts"] if a["artifact_id"]=="p11-storyboard")
        video=next(a for a in state["artifacts"] if a["artifact_id"]=="p12-segments")
        boards=json.loads((root/board["record_path"]).read_text())["records"]
        segments=json.loads((root/video["record_path"]).read_text())["records"]
        shots=boards[0]["data"]["ordered_shots"]
        shots.append(dict(deepcopy(shots[0]),shot_id="SC000001-SH0002",phase_ids=[]))
        for shot in shots:
            shot["duration_budget_ms"] = 3000
        spans=segments[0]["data"]["ordered_spans"]
        spans[0]["source_interval"]["end_ms"]=3000
        spans[0]["local_interval"]["end_ms"]=3000
        spans.append({"span_id":"SP2","shot_ref":"SC000001-SH0002","source_domain":"shot:SC000001-SH0002",
            "source_interval":{"domain":"shot:SC000001-SH0002","start_ms":0,"end_ms":3000},
            "local_interval":{"domain":"segment","start_ms":3000,"end_ms":6000},"phase_refs":[]})
        segdata=segments[0]["data"]
        segdata["shot_map"]=[
            {"local_shot_number":1,"shot_ref":"SC000001-SH0001","local_interval":{"domain":"segment","start_ms":0,"end_ms":3000},"phase_refs":["PHASE-001"],"professional_refs":[]},
            {"local_shot_number":2,"shot_ref":"SC000001-SH0002","local_interval":{"domain":"segment","start_ms":3000,"end_ms":6000},"phase_refs":[],"professional_refs":[]},
        ]
        from test_n2d_p12_integration import _prompt_from_sections, segment_payload, _previs_artifact
        base_sections=deepcopy(segment_payload()["sections"])
        base_sections["时间轴分镜"]=(
            "00:00-00:03 [镜头1] 中景 · 50mm等效 · 平视 · 固定（人物动作）。"
            "画面主体：@甲坐在桌旁，把杯放向桌面。镜内相位 00:01.000–00:02.000：@甲松手，杯落桌。"
            "声音：室内环境声与杯底轻响同步。\n"
            "00:03-00:06 [镜头2] 中景 · 50mm等效 · 平视 · 固定（人物动作）。"
            "画面主体：@甲坐在桌旁，抬眼看向桌面。声音：室内环境声。"
        )
        prompt=_prompt_from_sections({"sections":base_sections,"segment":segdata})
        previs=_previs_artifact(root,prompt,segdata["style_ref"],segdata["shot_map"])
        state["artifacts"]=[previs if a["artifact_id"]=="p12-previs" else a for a in state["artifacts"]]
        board.update(pair(root,"P11","storyboard","p11-storyboard","SC000001.md",boards,revision="story-r2"))
        video.update(pair(root,"P12","generation_segments","p12-segments","SC000001-video.md",segments,revision="segment-r1",prompt_text={"SEG000001":prompt}))
        state_path.write_text(json.dumps(state))
        result=self.run_cli("compile","video","--config",config,"--workline","line-a",
                            "--artifact","p12-segments","--record","SEG000001")
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        envelope=json.loads(result.stdout)
        self.assertEqual(envelope["result"]["cross_stage"]["status"],"OK")
        self.assertEqual(envelope["result"]["cross_stage"]["coverage"]["shots"],2)
        self.assertEqual(envelope["result"]["cross_stage"]["coverage"]["assets"],1)
        self.assertTrue({"CHAR-001","BOARD-001","REFPLAN-001","SEG000001"} <=
            {row["record_id"] for row in envelope["input_versions"]["resolved"]})

    def test_compile_video_json_envelope(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "提示词.json"
            source.write_text(json.dumps(payload(), ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source)
            self.assertEqual(result.returncode, 0, result.stderr)
            envelope = json.loads(result.stdout)
            self.assertEqual(envelope["operation"], "compile.video")
            self.assertEqual(envelope["result"]["semantic_status"], "NEEDS_REVIEW")
            self.assertEqual(envelope["capacity_gate"]["status"], "PASS")
            self.assertTrue(envelope["capacity_gate"]["passed"])

    def test_failed_capacity_envelope_is_not_a_passing_top_level_verdict(self):
        data = payload()
        data["segment"]["model_key"] = "seedance25"
        base = len(compile_video(data)["prompt"])
        data["sections"]["画幅风格"] += "字" * (15001 - base)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "segment.json"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source)
            self.assertEqual(result.returncode, 1)
            envelope = json.loads(result.stdout)
            self.assertEqual(envelope["capacity_gate"]["status"], "FAIL")
            self.assertFalse(envelope["capacity_gate"]["passed"])
            self.assertTrue(envelope["capacity_gate"]["blocking"])
            self.assertIsNone(envelope["result"])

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

    def test_compile_blocks_when_duration_is_not_evaluated(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.json"
            data = payload()
            del data["segment"]["planned_generation_duration_ms"]
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            result = self.run_cli("compile", "video", "--input", source)
            self.assertEqual(result.returncode, 1)
            body = json.loads(result.stdout)
            self.assertEqual(body["status"], "ERROR")
            self.assertIn("VIDEO_CAPACITY_PARTIAL", {d["code"] for d in body["diagnostics"]})

    def test_compile_reports_duplicate_json_key(self):
        result = self.run_cli("compile", "video", "--input", "-",
                              stdin='{"schema_version":1,"schema_version":1}')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "DUPLICATE_JSON_KEY")


if __name__ == "__main__":
    unittest.main()



class SpeechRateUnitTests(unittest.TestCase):
    def test_speech_count_handles_languages_and_stage_directions(self):
        from production_video import _speech_char_count
        self.assertEqual(_speech_char_count("请坐（停顿）。"), 2)
        self.assertEqual(_speech_char_count("Please sit down."), 3)
        self.assertEqual(_speech_char_count("こんにちは"), 5)
        self.assertEqual(_speech_char_count("안녕하세요"), 5)



class CameraTextEqualityTests(unittest.TestCase):
    def test_camera_fields_require_full_normalized_equality_not_substrings(self):
        from production_video import validate_timeline_mapping
        from production_state import ConfigError
        shot_map = [{"local_shot_number": 1, "shot_ref": "SHOT-001",
                     "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 1000},
                     "phase_refs": [], "professional_refs": []}]
        line = {"number": 1, "start_ms": 0, "end_ms": 1000, "size": "中景",
                "focal": "50mm等效", "angle": "平视", "movement": "固定",
                "purpose": "交代", "raw": ""}
        cameras = {"SHOT-001": {"shot_size": "中景", "equivalent_focal_mm": 50,
                                 "angle": "南侧略低平视", "movement": "固定", "purpose": "交代"}}
        with self.assertRaises(ConfigError) as error:
            validate_timeline_mapping([line], shot_map, 1000, cameras)
        self.assertEqual(error.exception.code, "P12_SHOT_CAMERA_MISMATCH")



class PhaseTimecodeTests(unittest.TestCase):
    def test_phase_timecode_must_come_from_phase_marker_and_cover_phase_refs(self):
        from production_video import validate_timeline_mapping
        from production_state import ConfigError
        shot_map = [{"local_shot_number": 1, "shot_ref": "SHOT-001",
                     "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 6000},
                     "phase_refs": ["PH1"], "professional_refs": []}]
        line = {"number": 1, "start_ms": 0, "end_ms": 6000,
                "size": "中景", "focal": "50mm等效", "angle": "平视", "movement": "固定",
                "purpose": "交代", "raw": "",
                "subject": "@甲说话 3.2–5.6s：“请坐。”"}
        with self.assertRaises(ConfigError) as error:
            validate_timeline_mapping([line], shot_map, 6000)
        self.assertEqual(error.exception.code, "P12_PHASE_TIMECODE_MISSING")
        line["subject"] = "镜内相位 00:01.000–00:02.000：@甲松手。@甲说话 3.2–5.6s：“请坐。”"
        self.assertEqual(validate_timeline_mapping([line], shot_map, 6000)["shots"], 1)
        line["subject"] = "镜内相位 00:00.200–00:06.200：@甲松手。"
        with self.assertRaises(ConfigError) as error:
            validate_timeline_mapping([line], shot_map, 6000)
        self.assertEqual(error.exception.code, "P12_PHASE_TIMECODE_OUT_OF_SHOT")
        line["subject"] = "镜内相位：@甲说话 3.2–5.6s：“请坐。”"
        with self.assertRaises(ConfigError) as error:
            validate_timeline_mapping([line], shot_map, 6000)
        self.assertEqual(error.exception.code, "P12_PHASE_TIMECODE_MISSING")



class SpeakerAttributionTests(unittest.TestCase):
    def test_named_addressee_does_not_steal_dialogue(self):
        from production_video import _speaker_at
        identities = {"v1": {"林晚"}, "v2": {"周砚"}}
        self.assertEqual(_speaker_at("林晚克制而急切，朝周砚说：", identities), "v1")
        self.assertEqual(_speaker_at("林晚伸手去拉周砚，急声朝他喊：", identities), "v1")

    def test_last_clause_named_speaker_wins_over_earlier_listener(self):
        from production_video import _speaker_at
        identities = {"v1": {"林晚"}, "v2": {"周砚"}}
        self.assertEqual(_speaker_at("林晚先看向周砚，周砚接着说：", identities), "v2")
        self.assertEqual(_speaker_at("林晚看周砚，周砚低声说：", identities), "v2")


class SixRateEligibilityTests(unittest.TestCase):
    def test_six_rate_requires_explicit_ordinary_terse_unspecified_minor_line(self):
        from production_video import _allows_six_rate
        self.assertTrue(_allows_six_rate("普通短促、未指定演法的次要对白（6字/秒初估）"))
        self.assertFalse(_allows_six_rate("不是次要对白"))
        self.assertFalse(_allows_six_rate("次要对白，6字/秒初估"))
        self.assertFalse(_allows_six_rate("普通、短促、次要对白"))
        self.assertFalse(_allows_six_rate("普通短促、未指定演法的次要对白，但不短促"))
        self.assertFalse(_allows_six_rate("普通短促、未指定演法的次要对白，非普通"))


class CapacityGateSummaryTests(unittest.TestCase):
    def test_only_satisfied_capacity_is_a_passing_top_level_verdict(self):
        from production_video import capacity_gate
        expected = {"satisfied": "PASS", "unmet": "FAIL", "unknown": "UNKNOWN",
                    "partial": "PARTIAL", "not_evaluated": "NOT_EVALUATED"}
        for capacity_status, verdict in expected.items():
            with self.subTest(capacity_status=capacity_status):
                gate = capacity_gate({"status": capacity_status})
                self.assertEqual(gate["status"], verdict)
                self.assertEqual(gate["passed"], capacity_status == "satisfied")
                self.assertEqual(gate["blocking"], capacity_status != "satisfied")

    def test_validate_segment_unknown_capacity_is_visible_as_nonpassing_gate(self):
        from production_video import validate_segment
        data = payload()
        del data["segment"]["model_key"]
        result = validate_segment(data)
        self.assertEqual(result["capacity_match"]["status"], "unknown")
        self.assertEqual(result["capacity_gate"]["status"], "UNKNOWN")
        self.assertFalse(result["capacity_gate"]["passed"])
        self.assertTrue(result["capacity_gate"]["blocking"])

    def test_validate_video_and_compile_publish_the_same_passing_verdict(self):
        from production_video import compile_video, validate_video
        data = payload()
        checked = validate_video(data)
        compiled = compile_video(data)
        self.assertEqual(checked["status"], "OK")
        self.assertEqual(checked["capacity_gate"]["status"], "PASS")
        self.assertEqual(checked["capacity_gate"], compiled["capacity_gate"])
        self.assertTrue(compiled["capacity_gate"]["passed"])
