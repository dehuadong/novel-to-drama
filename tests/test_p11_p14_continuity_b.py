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


class ExecutionEdgeTests(unittest.TestCase):
    """Two units restart their local segment numbers. The artifacts disambiguate them."""

    def setUp(self):
        from production_video import execution_seams
        from production_audio import seam_audio
        from production_state import ConfigError
        self.error = ConfigError
        self.rows, self.videos, self.plans = [], [], {}
        scope = dict(project="fixture", workline="line")
        self.units = ["EP0001", "EP0002"]

        def register(artifact, ident, kind, **body):
            row = dict(scope=scope, kind=kind, id=ident, source_locator=dict(artifact_id=artifact),
                       version=dict(revision="r2"), payload=dict(id=ident, kind=kind, **body))
            self.rows.append(row)
            return dict(scope=scope, artifact_id=artifact, record_id=ident, revision="r2")

        states = [dict(scene_ref="garden", instances=dict(bag="held")),
                  dict(scene_ref="garden", instances=dict(bag="held")),
                  dict(scene_ref="garden", instances=dict(bag="held")),
                  dict(scene_ref="study", instances=dict(lamp="desk", paper="sleeve"))]
        previous = None
        for i, state in enumerate(states):
            unit = self.units[i//2]
            number = i%2 + 1
            sid, shot = f"SEG{number:06}", f"SC{i+1:06}-SH0001"
            span = dict(shot_ref=shot, phase_refs=["p"], events=[],
                        local_interval=dict(domain="segment", start_ms=0, end_ms=3000))
            if i == 1:
                span["events"].append(dict(id="fall", local_ms=200))
            ref = register(unit, sid, "generation_segment", order=number, planned_generation_duration_ms=3000,
                           planning_contract="director_segments_v1", director_interval=[0, 3000],
                           director_segment_ref=dict(unit=unit, record_id=sid, director_revision="d1"),
                           entry=state, exit=state, plan_revision="exec-1", ordered_spans=[span], sound_refs=[])
            self.videos.append(self.rows[-1])
            plan = dict(segment=ref, references=[])
            self.plans[unit, sid] = plan
            if previous:
                plan["incoming"] = dict(from_ref=previous, basis="动作承接", preserve="包未离手", discard="原机位",
                                        opening="听者转头", strategy="hard_cut", shared_event="落地只发生一次",
                                        sound_bridge=dict(required=False, basis="室外脚步止于门外"))
            previous = ref

        self.read = lambda r: self.plans[r["source_locator"]["artifact_id"], r["id"]]
        self.cross = self.read(self.videos[2])["incoming"]
        self.cross["event_id"] = "fall"
        self.reset = self.read(self.videos[3])["incoming"]
        self.reset.update(strategy="reset", scene_ref="study", instances=["lamp", "paper"],
                          opening="案灯下纸已入袖", preserve="纸仍在袖内", discard="园中站位")
        self.edges = lambda: execution_seams(self.units, self.videos[::-1], self.read)
        self.check = lambda: seam_audio(self.edges(), self.rows)
        points = {}
        for side, i, a, b in [("from", 1, 2500, 3000), ("to", 2, 0, 600)]:
            row = self.videos[i]
            shot = row["payload"]["ordered_spans"][0]["shot_ref"]
            def event(name, owner, start, end):
                link = register("sound", name, "sound_event", owner=owner, source_ref=shot,
                                interval=dict(domain="segment", start_ms=start, end_ms=end))
                row["payload"]["sound_refs"].append(link)
                return link
            if i == 1:
                event("impact", "generation", 200, 400)
            points[side] = dict(segment_ref=self.read(row)["segment"], shot_ref=shot,
                                sound_event_ref=event("step-"+side, "post", a, b),
                                window=dict(domain="segment:"+row["id"], start_ms=a, end_ms=b))
        self.bridge = dict(mode="j_cut", owner="post", lead_ms=500, **points)
        link = register("mix", "steps", "edit_link", from_span=self.videos[1]["id"], to_span=self.videos[2]["id"],
                        sound_event_ref=points["to"]["sound_event_ref"], bridge=self.bridge)
        self.cross["sound_bridge"] = dict(required=True, basis="闷响止后脚步先入听者视角", edit_link_ref=link)

    def reject(self, obj, key, value):
        original = obj.copy()
        obj[key] = value
        try:
            with self.assertRaises(self.error) as caught:
                self.check()
            self.assertTrue(caught.exception.diagnostic["field"])
        finally:
            obj.clear()
            obj.update(original)
        self.assertEqual(len(self.check()["edges"]), 3)

    def test_projection_history_reset_and_open_end(self):
        import copy
        before = copy.deepcopy(self.check())
        edges = before["edges"]
        self.assertEqual([e["unit"] for e in edges], ["EP0001", "EP0002", "EP0002"])
        self.assertEqual(len({e["id"] for e in edges}), 3)
        self.assertEqual(edges[1]["audio"]["events"]["from"][0]["ref"]["record_id"], "impact")
        self.reject(self.cross, "from_ref", dict(self.cross["from_ref"], revision="old"))
        self.reject(self.cross, "strategy", "candidate")
        self.reject(self.cross, "layer", "director")
        self.reject(self.reset, "instances", ["lamp", "paper", "attendant"])
        self.reject(self.reset, "scene_ref", "garden")
        self.reject(self.videos[2]["payload"]["ordered_spans"][0], "events", [dict(id="fall", local_ms=0)])
        self.videos[1]["payload"]["plan_revision"] = "exec-2"
        changed = self.check()["edges"]
        self.assertNotEqual(changed[1]["id"], edges[1]["id"])
        self.assertEqual(changed[2]["id"], edges[2]["id"])
        self.videos = self.videos[:2]
        self.assertEqual(len(self.edges()["edges"]), 1)
        self.assertEqual(self.edges()["open_ends"][0]["missing_unit"], "EP0002")

    def final_fixture(self):
        from test_production_audit import edge
        pairs = []
        for e in self.check()["edges"]:
            pairs.append(dict(edge(e["left"]["ref"], e["right"]["ref"]),
                              id=e["id"], sound_bridge=e["audio"]["decision"]))
        reviews = {unit: dict(ordered_nodes=[pairs[i]["from_ref"], pairs[i]["to_ref"]], pairs=[pairs[i]])
                   for unit, i in zip(self.units, (0, 2))}
        return copy.deepcopy((reviews, {self.units[1]: [pairs[1]]}))

    def test_h1_rebuild_and_same_size_mutations(self):
        from production_package import audit_execution_edges
        from production_state import ConfigError
        a, b = self.units
        reviews, incoming = self.final_fixture()
        def audit():
            return audit_execution_edges(self.units, self.videos[::-1], self.rows, self.edges(), reviews, incoming)
        result = audit()
        self.assertEqual(len(result["pairs"]), 3)
        self.assertEqual(result["backlinks"], {a: dict(unit=b, id=incoming[b][0]["id"])})
        self.assertEqual([r["artifact_id"] for r in result["ordered_nodes"]], [a, a, b, b])
        for change in ("delete", "duplicate", "reverse", "skip", "early", "stale", "both", "wrong-key"):
            with self.subTest(change=change):
                reviews, incoming = self.final_fixture()
                cross = incoming[b][0]
                if change == "delete":
                    incoming.clear()
                elif change == "duplicate":
                    incoming[b] = reviews[a]["pairs"]
                elif change == "reverse":
                    cross.update(from_ref=cross["to_ref"], to_ref=cross["from_ref"])
                elif change == "skip":
                    cross["from_ref"] = reviews[a]["ordered_nodes"][0]
                elif change == "early":
                    incoming[a] = incoming.pop(b)
                elif change == "stale":
                    cross["from_ref"] = dict(cross["from_ref"], revision="r1")
                elif change == "both":
                    reviews[a]["ordered_nodes"].reverse()
                    left, right = reviews[a]["ordered_nodes"]
                    reviews[a]["pairs"][0].update(from_ref=left, to_ref=right)
                else:
                    cross["id"] = "old"
                with self.assertRaises(ConfigError) as caught:
                    audit()
                self.assertIn("field", caught.exception.diagnostic)
                reviews, incoming = self.final_fixture()
                self.assertEqual(audit(), result)
        single = dict(ordered_nodes=result["ordered_nodes"][:1], pairs=[])
        from production_video import execution_seams
        self.assertEqual(audit_execution_edges([a], self.videos[:1], self.rows,
                         execution_seams([a], self.videos[:1], self.read), {a: single}, {})["pairs"], [])

    def test_h1_later_ledger_only_and_no_fenced_evidence(self):
        import json
        import tempfile
        from unittest.mock import patch
        from production_validation import final_execution_check
        from test_production_acceptance_gates_728 import user_decision
        reviews, incoming = self.final_fixture()
        a, b = self.units
        scope = self.videos[0]["scope"]
        data = dict(production_project_id="fixture", script_input=dict(revision="s1"))
        grant = user_decision("units", "delivery_units", dict(scope="all", units=[
            dict(id=u, range=u) for u in self.units]), dict(scope, revision="s1"))
        manifests = [dict(scope=scope, payload=dict(unit_ids=[u], continuity_review=reviews[u]))
                     for u in self.units]
        state = dict(decisions=[grant], range="all")
        with tempfile.TemporaryDirectory() as folder, patch("production_state.read_script", return_value={"content": ""}), \
                patch("production_compile.registered_seams", side_effect=lambda *args: self.edges()):
            root = Path(folder)
            first, second = [root/f"交付/line/分集登记/{u}.md" for u in self.units]
            first.parent.mkdir(parents=True)
            first.write_text("# 前集\n", encoding="utf-8")
            line = "跨集复核 · "+json.dumps(incoming[b][0])+"\n"
            def check():
                return final_execution_check(data, root, state, "line", self.rows, manifests)[0]
            for body in ("", line*2, "```\n"+line+"```\n", "跨集复核 · {"):
                second.write_text(body, encoding="utf-8")
                self.assertEqual(check()["status"], "UNVERIFIED")
            second.write_text(line, encoding="utf-8")
            self.assertEqual(check()["backlinks"][a]["id"], incoming[b][0]["id"])
            first.write_text(line, encoding="utf-8")
            self.assertEqual(check()["diagnostic"]["code"], "BOUNDARY_PAIR_NOT_ADJACENT")

    def test_h4_final_reopens_sources_and_review(self):
        from production_package import audit_execution_edges
        from production_state import ConfigError
        reviews, incoming = self.final_fixture()
        def audit():
            return audit_execution_edges(self.units, self.videos, self.rows, self.edges(), reviews, incoming)
        cross = incoming[self.units[1]][0]
        left = self.videos[1]["payload"]
        for obj, key, bad, code in (
                (cross, "judgment", "needs_review", "BOUNDARY_REVIEW_PENDING"),
                (cross, "sound_bridge", dict(required=False, basis="硬切"), "BOUNDARY_SOUND_BRIDGE_BROKEN"),
                (cross["sound_bridge"]["edit_link_ref"], "revision", "old", "BOUNDARY_SOUND_BRIDGE_BROKEN"),
                (self.cross["sound_bridge"], "edit_link_ref", None, "P13_SEAM_INVALID"),
                (self.reset["sound_bridge"], "basis", "", "P13_SEAM_INVALID"),
                (self.bridge["to"]["sound_event_ref"], "revision", "old", "P13_SEAM_INVALID"),
                (left, "sound_refs", left["sound_refs"] + left["sound_refs"][:1], "P13_SEAM_INVALID")):
            with self.subTest(key=key):
                original, obj[key] = obj[key], bad
                with self.assertRaises(ConfigError) as caught:
                    audit()
                self.assertEqual(caught.exception.code, code)
                self.assertIn("responsible_owner", caught.exception.diagnostic)
                obj[key] = original
                self.assertEqual(len(audit()["pairs"]), 3)

    def test_bridge_sources_windows_and_sync(self):
        self.reject(self.cross["sound_bridge"], "edit_link_ref", None)
        self.reject(self.cross["sound_bridge"], "required", False)
        self.reject(self.reset["sound_bridge"], "basis", "")
        self.reject(self.bridge, "lead_ms", 501)
        left = self.videos[1]["payload"]
        self.reject(left, "sound_refs", left["sound_refs"] + left["sound_refs"][:1])
        self.reject(self.bridge["to"]["window"], "end_ms", 601)
        self.reject(self.cross, "sound_bridge", dict(required=False, basis="本段静默"))
        self.reject(self.bridge["to"], "segment_ref", self.read(self.videos[0])["segment"])
        self.reject(self.bridge["from"]["window"], "end_ms", 2999)
        self.reject(self.bridge["to"]["sound_event_ref"], "revision", "old")
        self.reject(self.bridge["from"], "sound_event_ref", self.bridge["to"]["sound_event_ref"])
        self.reject(self.videos[2]["payload"], "sound_refs", [])
        edit = self.rows[-1]["payload"]
        self.reject(edit, "sound_event_ref", self.bridge["from"]["sound_event_ref"])
        edit["sound_event_ref"] = self.bridge["from"]["sound_event_ref"]
        self.bridge.update(mode="l_cut", tail_ms=600)
        del self.bridge["lead_ms"]
        self.assertEqual(self.check()["edges"][1]["audio"]["bridge"]["mode"], "l_cut")
        self.reject(self.bridge, "tail_ms", 601)
        self.reject(self.bridge["to"]["window"], "start_ms", 1)

    def test_tail_frame_only_for_same_state_and_same_source(self):
        import hashlib
        import json
        import tempfile
        from production_video import _media, _continuity_media
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        clip = b"synthetic source v2"
        still = b"\x89PNG\r\n\x1a\n0000IHDRfixtureIDATframeIEND0000"
        (root / "clip").write_bytes(clip)
        (root / "frame").write_bytes(still)
        digest, image = (hashlib.sha256(raw).hexdigest() for raw in (clip, still))
        self.videos[0]["payload"]["output_media"] = dict(
            media_id="take2", media_type="video", path="clip", duration_ms=3000, sha256=digest,
            last_frame_ms=2960, last_frame_sha256=image)
        plan = self.read(self.videos[1])
        incoming = plan["incoming"]
        incoming["strategy"] = "tail_frame"
        source = dict(ref=incoming["from_ref"], tail_frame=True, media_id="take2", start_ms=2960, end_ms=2960)
        proof = dict(segment_id=self.videos[1]["id"], segment_ref=plan["segment"], media_type="image",
                     ref=incoming["from_ref"], source=copy.deepcopy(source), sha256=image, source_sha256=digest)
        binding = dict(segment_id=proof["segment_id"], logical_id="still", local_token="@图片7")
        frame = dict(continuity_mode="first_frame", status="mounted", source=source, media_type="image",
                     logical_id="still", actual_slot="@图片1", mount_evidence="receipt",
                     media_evidence=dict(proof, path="frame", review=dict(
                         reviewer="fixture", finding="草地承托", sha256=image)))
        receipt = dict(proof, **binding, actual_slot="@图片1", receipt_id="confirmed")
        (root / "receipt").write_text(json.dumps(receipt))
        plan["references"] = [dict(plan=frame)]
        read = self.read

        def verified(row):
            if row is self.videos[1]:
                _media(root, row["id"], source["ref"], frame, [binding], "seedance25", segment_ref=plan["segment"])
                _continuity_media(root, row["id"], frame, self.rows)
            return read(row)
        self.read = verified
        self.assertEqual(self.check()["edges"][0]["strategy"], "tail_frame")
        self.reject(frame, "status", "planned")
        self.reject(frame["source"], "ref", dict(incoming["from_ref"], revision="old"))
        self.reject(frame["source"], "tail_frame", False)
        self.reject(self.videos[1]["payload"], "entry", dict(scene_ref="road"))
        (root / "clip").write_bytes(b"replacement")
        with self.assertRaises(self.error):
            self.check()
        (root / "clip").write_bytes(clip)
        self.assertEqual(len(self.check()["edges"]), 3)
