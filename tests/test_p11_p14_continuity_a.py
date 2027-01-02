"""P11–P14 continuity A: explicit prior-segment source references for P12."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
import test_n2d_p12_integration as integration  # noqa: E402
from production_video import compile_video, validate_segment, validate_segment_sources, validate_wiring_rows, WIRING_HEADER  # noqa: E402
from production_records import validate_data  # noqa: E402


class PriorSegmentSourceTests(unittest.TestCase):
    def setUp(self):
        self.base = integration.P10P11P12IntegrationTests(
            "test_p14_package_consumes_all_production_source_families")
        self.base.setUp()
        self.addCleanup(self.base.doCleanups)
        self.rows = self.base.rows
        self.source_row = next(r for r in self.rows if r["kind"] == "generation_segment" and r["id"] == "SEG000001")
        self.source_ref = {"scope": self.source_row["scope"],
                           "artifact_id": self.source_row["source_locator"]["artifact_id"],
                           "revision": self.source_row["version"]["revision"],
                           "record_id": self.source_row["id"]}
        self.target = copy.deepcopy(self.base.segment)
        self.target["segment"]["id"] = "SEG000002"
        for binding in self.target["segment"]["reference_bindings"]:
            binding["segment_id"] = "SEG000002"

    def dynamic_item(self, *, mode="first_frame", media="image", start=6000, end=6000):
        return {"logical_id": "CONT-1",
                "source": {"ref": copy.deepcopy(self.source_ref), "media_id": "MEDIA-SEG000001-END",
                           "start_ms": start, "end_ms": end},
                "continuity_mode": mode, "representation": "上一段实际尾帧",
                "media_type": media, "necessity": "required",
                "roles": [{"target": "continuity", "controls": ["pose"], "excludes": []}],
                "excluded_roles": [], "status": "planned"}

    def codes(self, result):
        return {d["code"] for d in result["diagnostics"]}

    def test_first_frame_source_compiles_without_a_p10_figure_number(self):
        item = self.dynamic_item()
        self.target["segment"]["reference_plan"].append(item)
        self.assertEqual(validate_segment(self.target)["status"], "OK")
        self.assertEqual(validate_segment_sources(self.target, self.rows)["status"], "OK")
        self.assertNotIn("figure_number", item)
        self.assertEqual(compile_video(self.target)["semantic_status"], "NEEDS_REVIEW")
        plan = copy.deepcopy(next(r for r in self.rows if r["kind"] == "reference_plan")["payload"])
        for extra in ("id", "kind", "uses", "locator"):
            plan.pop(extra, None)
        plan["reference_plan"].append(item)
        validate_data("reference_plan", plan, "REFPLAN-001")

    def test_extension_uses_entire_prior_video_and_must_match_media_type(self):
        extension = self.dynamic_item(mode="extension", media="video", start=0, end=6000)
        self.target["segment"]["reference_plan"].append(extension)
        self.assertEqual(validate_segment_sources(self.target, self.rows)["status"], "OK")
        extension["source"]["end_ms"] = 5500
        self.assertIn("EXTENSION_RANGE_MUST_COVER_SOURCE",
                      self.codes(validate_segment_sources(self.target, self.rows)))
        extension["continuity_mode"] = "first_frame"
        self.assertIn("CONTINUITY_MODE_MEDIA_MISMATCH", self.codes(validate_segment(self.target)))

    def test_dynamic_source_and_static_asset_reference_are_mutually_exclusive(self):
        item = self.dynamic_item()
        item["ref"] = copy.deepcopy(self.target["segment"]["reference_plan"][0]["ref"])
        self.target["segment"]["reference_plan"].append(item)
        self.assertIn("REFERENCE_SOURCE_CONFLICT", self.codes(validate_segment(self.target)))
        self.target["segment"]["reference_plan"].pop()
        self.target["segment"]["reference_plan"][0]["continuity_mode"] = "reference"
        self.assertIn("STATIC_REFERENCE_CONTINUITY_MODE", self.codes(validate_segment(self.target)))

    def test_ranges_must_be_in_bounds_points_or_full_clip(self):
        item = self.dynamic_item(start=5900, end=6000)
        self.target["segment"]["reference_plan"].append(item)
        self.assertIn("FIRST_FRAME_RANGE_NOT_POINT", self.codes(validate_segment(self.target)))
        item["continuity_mode"] = "reference"; item["media_type"] = "video"; item["source"]["start_ms"] = 0
        item["source"]["end_ms"] = 6500
        self.assertIn("SOURCE_RANGE_EXCEEDS_SEGMENT", self.codes(validate_segment_sources(self.target, self.rows)))

    def test_source_must_be_an_earlier_matching_revision_and_workline(self):
        item = self.dynamic_item()
        self.target["segment"]["reference_plan"].append(item)
        self.target["segment"]["id"] = "SEG000001"
        for binding in self.target["segment"]["reference_bindings"]:
            binding["segment_id"] = "SEG000001"
        self.assertIn("SOURCE_SEGMENT_NOT_PRIOR", self.codes(validate_segment_sources(self.target, self.rows)))
        self.target["segment"]["id"] = "SEG000002"
        for binding in self.target["segment"]["reference_bindings"]:
            binding["segment_id"] = "SEG000002"
        item["source"]["ref"]["revision"] = "segment-r0"
        self.assertIn("PROJECT_REFERENCE_STALE", self.codes(validate_segment_sources(self.target, self.rows)))
        item["source"]["ref"]["revision"] = self.source_ref["revision"]
        item["source"]["ref"]["scope"] = dict(self.source_ref["scope"], workline="line-b")
        self.assertIn("REFERENCE_WORKLINE_MISMATCH", self.codes(validate_segment_sources(self.target, self.rows)))

    def test_dynamic_image_wiring_uses_logical_id_without_stealing_a_figure(self):
        item = self.dynamic_item()
        cells = ["CONT-1", "上一段实际尾帧", "图（上一段媒体）", "SEG000001 的尾帧",
                 "上一段姿态", "身份、场景、风格", "待生成", "未挂载"]
        table = [dict(zip(WIRING_HEADER, cells))]
        self.assertEqual(validate_wiring_rows(table, [item], set()), {})
        table[0]["稳定参考号"] = "图99"
        with self.assertRaises(Exception):
            validate_wiring_rows(table, [item], set())

    def test_missing_prior_source_media_id_and_slot_conflict_are_rejected(self):
        item = self.dynamic_item()
        self.target["segment"]["reference_plan"].append(item)
        item["source"]["ref"]["record_id"] = "SEG999999"
        self.assertIn("PROJECT_REFERENCE_NOT_FOUND", self.codes(validate_segment_sources(self.target, self.rows)))
        item["source"]["ref"]["record_id"] = "SEG000001"
        item["source"]["media_id"] = " "
        self.assertIn("MISSING_CONTINUITY_MEDIA_ID", self.codes(validate_segment(self.target)))
        item["source"]["media_id"] = "MEDIA-1"
        item["status"] = "mounted"; item["actual_slot"] = "图槽1"; item["mount_evidence"] = "e1"
        other = self.dynamic_item(mode="reference", media="image")
        other["logical_id"] = "CONT-2"; other["status"] = "mounted"; other["actual_slot"] = "图槽1"; other["mount_evidence"] = "e2"
        self.target["segment"]["reference_plan"].append(other)
        self.assertIn("REFERENCE_SLOT_CONFLICT", self.codes(validate_segment(self.target)))

    def test_ordinary_reference_to_prior_media_is_allowed(self):
        item = self.dynamic_item(mode="reference", media="image", start=5900, end=6000)
        self.target["segment"]["reference_plan"].append(item)
        self.assertEqual(validate_segment(self.target)["status"], "OK")
        self.assertEqual(validate_segment_sources(self.target, self.rows)["status"], "OK")

    def test_planned_source_uses_logical_slot_without_real_media_fields(self):
        item = self.dynamic_item()
        item["source"] = {"ref": copy.deepcopy(self.source_ref)}
        self.target["segment"]["reference_plan"].append(item)
        self.assertEqual(validate_segment(self.target)["status"], "OK")
        self.assertEqual(validate_segment_sources(self.target, self.rows)["status"], "OK")
        self.assertEqual(compile_video(self.target)["semantic_status"], "NEEDS_REVIEW")

    def test_planned_source_uses_logical_at_anchor_even_without_upload(self):
        item = self.dynamic_item(mode="extension", media="video")
        item["source"] = {"ref": copy.deepcopy(self.source_ref)}
        self.target["segment"]["reference_plan"].append(item)
        self.target["segment"]["reference_bindings"].append(
            {"segment_id": "SEG000002", "logical_id": "CONT-1", "local_token": "@视频1", "order": 1})
        self.target["sections"]["站位声明"] += " 前段视频的末尾动作仅作向后延长参考 @视频1，素材待提供。"
        self.assertEqual(compile_video(self.target)["semantic_status"], "NEEDS_REVIEW")
        item["source"]["start_ms"] = 0
        self.assertIn("INVALID_CONTINUITY_RANGE", self.codes(validate_segment(self.target)))


if __name__ == "__main__":
    unittest.main()


class ExecutionSplitTests(unittest.TestCase):
    def test_frozen_parent_replayed_before_splitting_and_rejoining(self):
        from test_board_plan import BoardPlanTests
        from production_storyboard import director_plan
        from production_video import director_execution, verified_execution, execution_seams
        from production_state import ConfigError
        harness = BoardPlanTests()
        harness.setUp()
        self.addCleanup(harness.doCleanups)
        board, unit = harness.source([27000, 12000]), harness.unit
        body = board["payload"]
        shot = body["ordered_shots"][0]
        shot.update(resume_ms=[14000], phase_windows=[dict(phase_ref="phase-1", start_ms=0, end_ms=27000)],
                    resume_evidence={"14000": dict(basis="遮挡", action="过门", focus="门框",
                                                  motion="向右", sound="脚步不断", constraint="不退回")})
        body.update(director_plan([board], unit, revision="r1")["scenes"][unit])

        def project(limit):
            model = dict(capabilities=dict(max_duration_seconds=limit), key="fixture", video_model={},
                         adapter_revision="a", decision_revision="d")
            plan = director_execution([board], unit, model)
            rows, wiring, previous = [], {}, None
            for sid, p in plan["segments"].items():
                ref = dict(scope=board["scope"], artifact_id="video", record_id=sid, revision="v1")
                rows.append(dict(id=sid, scope=board["scope"], kind="generation_segment", payload=p,
                                 version=dict(revision="v1"), source_locator=dict(artifact_id="video")))
                wiring[sid] = dict(segment=ref, references=[], incoming=dict(
                    from_ref=previous, strategy="hard_cut", basis="遮挡", preserve="方向", discard="上一机位",
                    opening="门外续步", shared_event="过门"))
                if previous is None:
                    del wiring[sid]["incoming"]
                previous = ref

            def replay():
                verified_execution([board], unit, model, rows)
                return execution_seams([unit], rows, lambda r: wiring[r["id"]])["edges"]
            return rows, replay

        _, original = project(30)
        history = original()
        self.assertEqual(len(history), 1)
        rows, replay = project(15)
        edges = replay()
        self.assertEqual([e["split"] for e in edges], [True, False])
        self.assertEqual(edges[1]["left"]["parent"], history[0]["left"]["parent"])
        self.assertNotIn(history[0]["id"], [e["id"] for e in edges])
        for at in (13999, 14001):
            rows[1]["payload"]["director_interval"][0] = at
            with self.assertRaises(ConfigError):
                replay()
            rows[1]["payload"]["director_interval"][0] = 14000
            self.assertEqual(replay(), edges)
        shot["protected"] = [dict(start_ms=13000, end_ms=15000)]
        with self.assertRaises(ConfigError):
            replay()
        del shot["protected"]
        self.assertEqual(replay(), edges)
        self.assertEqual(original(), history)
