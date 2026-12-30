"""P11–P14 continuity B: structured P13 sound bridges and P14 paired boundary review."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
import production  # register specialist module paths
from test_n2d_audio import audio_input
from test_n2d_package import package_input
from production_audio import compile_audio, validate_audio, validate_audio_sources
from production_package import compile_package, validate_continuity_review, validate_package


def sound_ref(scope, ident):
    return {"scope": scope, "artifact_id": "p13-source", "revision": "r1", "record_id": ident}


def bridge_setup():
    data = audio_input()
    scope = data["scope"]
    seg_rows = []
    for ident, shot in (("SEG-1", "SHOT-1"), ("SEG-2", "SHOT-2")):
        seg_rows.append({"id": ident, "kind": "generation_segment", "scope": scope,
            "source_locator": {"artifact_id": "p12-seg", "path": "video.md", "line": 1},
            "version": {"revision": "seg-r1", "sha256": "abc"},
            "payload": {"kind": "generation_segment", "segment": {"planned_generation_duration_ms": 6000,
                "shot_map": [{"shot_ref": shot}], "ordered_spans": [{"shot_ref": shot}]}}})
    def seg_ref(ident):
        return {"scope": scope, "artifact_id": "p12-seg", "revision": "seg-r1", "record_id": ident}
    def endpoint(ident, shot, event):
        return {"segment_ref": seg_ref(ident), "shot_ref": shot, "sound_event_ref": sound_ref(scope, event),
                "window": {"domain": "segment:" + ident, "start_ms": 0, "end_ms": 6000}}
    edit = next(row for row in data["records"] if row["id"] == "EDIT-1")
    edit["payload"]["bridge"] = {"mode": "j_cut", "owner": "post", "lead_ms": 500,
        "from": endpoint("SEG-1", "SHOT-1", "SOUND-1"), "to": endpoint("SEG-2", "SHOT-2", "SOUND-2")}
    return data, data["records"] + seg_rows


class SoundBridgeTests(unittest.TestCase):
    def test_structured_j_cut_resolves_both_segments_shots_events_and_versions(self):
        data, indexed = bridge_setup()
        self.assertEqual(validate_audio(data)["status"], "OK", validate_audio(data)["diagnostics"])
        result = validate_audio_sources(data, indexed)
        self.assertEqual(result["status"], "OK", result["diagnostics"])

    def test_bridge_requires_overlap_with_an_actual_execution_shot(self):
        data, indexed = bridge_setup()
        row = indexed[-1]
        row["payload"] = dict(row["payload"]["segment"], planning_contract="director_segments_v1",
                              sound_refs=[], ordered_spans=[
                                  dict(shot_ref=shot, local_interval=dict(domain="segment", start_ms=a, end_ms=b))
                                  for shot, a, b in [("SHOT-2", 0, 2500), ("SHOT-3", 2500, 6000)]])
        endpoint = next(r for r in data["records"] if r["id"] == "EDIT-1")["payload"]["bridge"]["to"]
        for start in (0, 2500, 3000, 2000):
            endpoint["window"]["start_ms"] = start
            result = validate_audio_sources(data, indexed)
            if start >= 2500:
                self.assertIn("SOUND_BRIDGE_ENDPOINT_SPAN_MISMATCH", [d["code"] for d in result["diagnostics"]])
            else:
                self.assertEqual(result["status"], "OK", result["diagnostics"])

    def test_bridge_uses_registered_segment_fields_without_wrapper(self):
        data, indexed = bridge_setup()
        for row in indexed:
            if row["kind"] == "generation_segment":
                row["payload"] = dict(row["payload"]["segment"], sound_refs=[])
        self.assertEqual(validate_audio_sources(data, indexed)["status"], "OK")
        indexed[-1]["payload"]["planned_generation_duration_ms"] = 1
        errors = validate_audio_sources(data, indexed)["diagnostics"]
        self.assertIn("SOUND_BRIDGE_RANGE_OUT_OF_BOUNDS", {d["code"] for d in errors})

    def test_missing_endpoint_and_bad_window_are_rejected(self):
        data, indexed = bridge_setup()
        bridge = data["records"][-1]["payload"]["bridge"]
        del bridge["to"]
        self.assertIn("SOUND_BRIDGE_ENDPOINT_MISSING", {d["code"] for d in validate_audio(data)["diagnostics"]})
        data, indexed = bridge_setup()
        data["records"][-1]["payload"]["bridge"]["from"]["window"]["end_ms"] = 6500
        self.assertIn("SOUND_BRIDGE_RANGE_OUT_OF_BOUNDS", {d["code"] for d in validate_audio_sources(data, indexed)["diagnostics"]})
        data, indexed = bridge_setup()
        data["records"][-1]["payload"]["bridge"]["from"]["window"]["end_ms"] = 0
        self.assertIn("SOUND_BRIDGE_RANGE_INVALID", {d["code"] for d in validate_audio(data)["diagnostics"]})

    def test_stale_version_unresolved_shot_and_owner_conflict_are_rejected(self):
        data, indexed = bridge_setup()
        data["records"][-1]["payload"]["bridge"]["from"]["segment_ref"]["revision"] = "seg-old"
        self.assertIn("SOUND_BRIDGE_SOURCE_VERSION_MISMATCH", {d["code"] for d in validate_audio_sources(data, indexed)["diagnostics"]})
        data, indexed = bridge_setup()
        data["records"][-1]["payload"]["bridge"]["to"]["shot_ref"] = "SHOT-999"
        self.assertIn("SOUND_BRIDGE_SHOT_UNRESOLVED", {d["code"] for d in validate_audio_sources(data, indexed)["diagnostics"]})
        data, indexed = bridge_setup()
        data["records"][-1]["payload"]["bridge"]["owner"] = "generation"
        self.assertIn("SOUND_BRIDGE_OWNER_CONFLICT", {d["code"] for d in validate_audio(data)["diagnostics"]})

    def test_duplicate_bridge_binding_and_hard_cut_positive(self):
        data, indexed = bridge_setup()
        clone = copy.deepcopy(data["records"][-1])
        clone["id"] = clone["payload"]["id"] = "EDIT-2"
        data["records"].append(clone)
        self.assertIn("SOUND_BRIDGE_DUPLICATE_BINDING", {d["code"] for d in validate_audio(data)["diagnostics"]})
        data, indexed = bridge_setup()
        data["records"][-1]["payload"]["bridge"] = {"mode": "hard_cut"}
        self.assertEqual(validate_audio(data)["status"], "OK", validate_audio(data)["diagnostics"])
        self.assertEqual(validate_audio_sources(data, indexed)["status"], "OK")

    def test_l_cut_and_continuous_bed_need_their_explicit_details(self):
        data, indexed = bridge_setup()
        bridge = data["records"][-1]["payload"]["bridge"]
        bridge["mode"] = "l_cut"
        bridge["tail_ms"] = 400
        self.assertEqual(validate_audio_sources(data, indexed)["status"], "OK")
        data, indexed = bridge_setup()
        bridge = data["records"][-1]["payload"]["bridge"]
        bridge["mode"] = "continuous_bed"
        bridge["continuity"] = {"soundfield": "同一雨幕", "loudness": "近似", "join": "同景续接"}
        self.assertEqual(validate_audio_sources(data, indexed)["status"], "OK")
        del bridge["continuity"]
        self.assertIn("INVALID_SOUND_BRIDGE", {d["code"] for d in validate_audio(data)["diagnostics"]})



def segment_entry(scope, ident, shot):
    return {"scope": scope, "artifact_id": "p12-boundaries", "revision": "boundary-r1", "record_id": ident,
            "payload": {"kind": "generation_segment", "segment": {"planned_generation_duration_ms": 6000,
                "shot_map": [{"shot_ref": shot}]}}}


def boundary_setup():
    data = package_input()
    scope = data["scope"]
    nodes = [segment_entry(scope, "SEG000101", "SC000001-SH0001"), segment_entry(scope, "SEG000102", "SC000001-SH0001"), segment_entry(scope, "SEG000103", "SC000002-SH0001")]
    refs = [{"scope": scope, "artifact_id": node["artifact_id"], "revision": node["revision"], "record_id": node["record_id"]} for node in nodes]
    def endpoint(which):
        return {"segment_ref": refs[which], "shot_ref": nodes[which]["payload"]["segment"]["shot_map"][0]["shot_ref"],
                "sound_event_ref": sound_ref(scope, "SOUND-1"), "window": {"domain": "segment:" + nodes[which]["record_id"], "start_ms": 0, "end_ms": 6000}}
    bridge = {"mode": "j_cut", "owner": "post", "lead_ms": 500, "from": endpoint(0), "to": endpoint(1)}
    edit = {"scope": scope, "artifact_id": "p13-boundaries", "revision": "boundary-r1", "record_id": "EDIT-B1",
            "payload": {"kind": "edit_link", "from_span": "SEG000101", "to_span": "SEG000102", "sound_event_ref": sound_ref(scope, "SOUND-1"), "bridge": bridge}}
    sound_event = {"scope": scope, "artifact_id": "p13-source", "revision": "r1", "record_id": "SOUND-1",
                   "kind": "sound_event", "payload": {"owner": "post"}}
    data["source_catalog"].extend(nodes + [edit, sound_event])
    pair1 = {"id": "B1", "from_ref": refs[0], "to_ref": refs[1], "kinds": ["hidden_seam", "reaction_cut"],
        "exit": "门开三分之一，右手仍握门环。", "entry": "同一门态，右手未换；从该进度续推。",
        "allowed_changes": ["换到更近景别", "不要重放动作"], "text_evidence": "两段正文与批准镜序一致。",
        "wiring_evidence": "下段来源引用上段。", "sound_bridge": {"required": True, "edit_link_ref": {"scope": scope, "artifact_id": "p13-boundaries", "revision": "boundary-r1", "record_id": "EDIT-B1"}},
        "judgment": "passed"}
    pair2 = {"id": "B2", "from_ref": refs[1], "to_ref": refs[2], "kinds": ["episode_recap_then_scene", "hard_cut"],
        "exit": "本集门已开；回忆只引用前集事实。", "entry": "新场进入后重定位，不复用旧场空间。",
        "allowed_changes": ["换场重建站位"], "text_evidence": "回顾不计入新动作。",
        "wiring_evidence": "两段版本引用已列。", "sound_bridge": {"required": False}, "judgment": "needs_review"}
    data["continuity_review"] = {"ordered_nodes": refs, "pairs": [pair1, pair2]}
    return data



class BridgeEndpointContractTests(unittest.TestCase):
    def test_bridge_endpoints_must_match_edit_link_spans_and_window_domain(self):
        data, indexed = bridge_setup()
        edit = next(row for row in data["records"] if row["id"] == "EDIT-1")
        edit["payload"]["from_span"] = "SEG-3"
        codes = {d["code"] for d in validate_audio_sources(data, indexed)["diagnostics"]}
        self.assertIn("SOUND_BRIDGE_ENDPOINT_SPAN_MISMATCH", codes)
        data, indexed = bridge_setup()
        edit = next(row for row in data["records"] if row["id"] == "EDIT-1")
        edit["payload"]["bridge"]["from"]["window"]["domain"] = "segment:SEG-2"
        codes = {d["code"] for d in validate_audio_sources(data, indexed)["diagnostics"]}
        self.assertIn("SOUND_BRIDGE_WINDOW_DOMAIN_MISMATCH", codes)

class BoundaryReviewTests(unittest.TestCase):
    def test_ordered_pair_review_and_no_bridge_hard_cut_pass_compile(self):
        result = validate_package(boundary_setup())
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        compiled = compile_package(boundary_setup())
        self.assertEqual(compiled["acceptance_status"], "NOT_ACCEPTED")
        self.assertIn("场景一", compiled["prompt"])

    def test_missing_pair_duplicate_and_non_adjacent_are_rejected(self):
        data = boundary_setup(); data["continuity_review"]["pairs"].pop()
        codes = {d["code"] for d in validate_package(data)["diagnostics"]}
        self.assertIn("BOUNDARY_PAIR_MISSING", codes)
        data = boundary_setup(); data["continuity_review"]["pairs"].append(copy.deepcopy(data["continuity_review"]["pairs"][0])); data["continuity_review"]["pairs"][-1]["id"]="B1-dup"
        self.assertIn("BOUNDARY_PAIR_DUPLICATE", {d["code"] for d in validate_package(data)["diagnostics"]})
        data = boundary_setup(); data["continuity_review"]["pairs"][0]["from_ref"]=data["continuity_review"]["ordered_nodes"][1]
        self.assertIn("BOUNDARY_PAIR_NOT_ADJACENT", {d["code"] for d in validate_package(data)["diagnostics"]})

    def test_missing_multi_segment_review_and_partial_nodes_are_rejected(self):
        data = boundary_setup(); data.pop("continuity_review")
        result = validate_package(data)
        codes = {d["code"] for d in result["diagnostics"]}
        self.assertIn("CONTINUITY_REVIEW_REQUIRED", codes)
        diagnostic = next(d for d in result["diagnostics"] if d["code"] == "CONTINUITY_REVIEW_REQUIRED")
        self.assertEqual(diagnostic["gate_id"], "P14-CONTINUITY-REVIEW")
        self.assertIn("required_method", diagnostic)
        data = boundary_setup()
        data["continuity_review"]["ordered_nodes"].pop()
        codes = {d["code"] for d in validate_package(data)["diagnostics"]}
        self.assertIn("BOUNDARY_NODE_COVERAGE", codes)

    def test_missing_endpoint_and_wrong_version_are_rejected(self):
        data = boundary_setup(); del data["continuity_review"]["pairs"][0]["to_ref"]
        self.assertIn("BOUNDARY_ENDPOINT_MISSING", {d["code"] for d in validate_package(data)["diagnostics"]})
        data = boundary_setup(); data["continuity_review"]["ordered_nodes"][0]["revision"]="boundary-old"
        self.assertIn("BOUNDARY_ENDPOINT_VERSION_MISMATCH", {d["code"] for d in validate_package(data)["diagnostics"]})

    def test_stale_pair_and_malformed_node_keep_locations_and_recover(self):
        data = boundary_setup()
        original = copy.deepcopy(data["continuity_review"])
        first = data["continuity_review"]["pairs"][0]
        first["to_ref"] = dict(first["to_ref"], revision="old")
        issue = next(d for d in validate_package(data)["diagnostics"]
                     if d["code"] == "BOUNDARY_ENDPOINT_VERSION_MISMATCH")
        self.assertEqual(issue["location"], "continuity_review.pairs[0].to_ref")
        self.assertEqual((issue["left"], issue["right"]), ("SEG000101", "SEG000102"))
        data["continuity_review"]["ordered_nodes"][1] = None
        errors = validate_package(data)["diagnostics"]
        self.assertIn("BOUNDARY_ENDPOINT_MISSING", {item["code"] for item in errors})
        data["continuity_review"] = original
        self.assertEqual(validate_package(data)["status"], "OK")

    def test_required_sound_bridge_must_resolve_to_matching_edit_link(self):
        data = boundary_setup(); data["continuity_review"]["pairs"][0]["sound_bridge"]["edit_link_ref"]["record_id"]="EDIT-NOT-FOUND"
        self.assertIn("BOUNDARY_SOUND_BRIDGE_BROKEN", {d["code"] for d in validate_package(data)["diagnostics"]})
        data = boundary_setup(); edit=next(e for e in data["source_catalog"] if e.get("record_id")=="EDIT-B1"); edit["payload"]["to_span"]="SEG000103"
        self.assertIn("BOUNDARY_SOUND_BRIDGE_BROKEN", {d["code"] for d in validate_package(data)["diagnostics"]})

    def test_required_bridge_rejects_optional_edits_and_recovers(self):
        for optional in ({}, {"sound_bridge": "底声延续"}, {"bridge": {"mode": "hard_cut"}}):
            with self.subTest(optional=optional):
                data = boundary_setup()
                edit = next(row for row in data["source_catalog"] if row.get("record_id") == "EDIT-B1")
                original = edit["payload"]
                without_bridge = original.copy()
                del without_bridge["bridge"]
                without_bridge.update(optional)
                edit["payload"] = without_bridge
                errors = validate_package(data)["diagnostics"]
                self.assertIn(("BOUNDARY_SOUND_BRIDGE_BROKEN", "continuity_review.pairs[0].sound_bridge.edit_link_ref"),
                              [(d["code"], d["location"]) for d in errors])
                edit["payload"] = original
                self.assertEqual(compile_package(data)["acceptance_status"], "NOT_ACCEPTED")
                edit["payload"] = without_bridge
                data["continuity_review"]["pairs"][0]["sound_bridge"] = {"required": False}
                self.assertEqual(validate_package(data)["status"], "OK")

    def test_required_bridge_accepts_all_structured_transitions(self):
        data = boundary_setup()
        edit = next(row["payload"] for row in data["source_catalog"] if row.get("record_id") == "EDIT-B1")
        bridge = edit["bridge"]
        endpoints = {key: bridge[key] for key in ("from", "to", "owner")}
        for transition in (dict(mode="j_cut", lead_ms=320), dict(mode="l_cut", tail_ms=640),
                           dict(mode="continuous_bed", continuity=dict(soundfield="室内", loudness="等响", join="切点"))):
            with self.subTest(mode=transition["mode"]):
                edit["bridge"] = {**endpoints, **transition}
                self.assertEqual(compile_package(data)["semantic_status"], "NEEDS_REVIEW")

    def test_ambiguity_is_a_review_state_not_auto_keyword_pass(self):
        data = boundary_setup(); data["continuity_review"]["pairs"][0]["judgment"]="needs_review"
        self.assertEqual(validate_package(data)["status"], "OK")
        data["continuity_review"]["pairs"][0]["judgment"]="automatic_pass"
        self.assertIn("INVALID_BOUNDARY_JUDGMENT", {d["code"] for d in validate_package(data)["diagnostics"]})



class PackageBridgeResolutionTests(unittest.TestCase):
    def test_package_required_bridge_endpoints_are_resolved_not_only_shape_checked(self):
        data = boundary_setup()
        edit = next(row for row in data["source_catalog"] if row.get("record_id") == "EDIT-B1")
        edit["payload"]["bridge"]["from"]["window"]["end_ms"] = 6500
        codes = {d["code"] for d in validate_package(data)["diagnostics"]}
        self.assertIn("SOUND_BRIDGE_RANGE_OUT_OF_BOUNDS", codes)
        source = next(d for d in validate_package(data)["diagnostics"]
                      if d["code"] == "SOUND_BRIDGE_RANGE_OUT_OF_BOUNDS")
        self.assertEqual(source["responsible_owner"], "audio-editing-design")
        self.assertEqual(source["gate_id"], "SOUND-BRIDGE-ENDPOINTS")
        self.assertIn(".bridge.from.window", source["location"])
        edit["payload"]["bridge"]["from"]["window"]["end_ms"] = 6000
        self.assertEqual(validate_package(data)["status"], "OK")

if __name__ == "__main__":
    unittest.main()
