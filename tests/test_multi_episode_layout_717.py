"""#717 multi-episode workspace: UNIT paths, explicit scene mapping, unit asset scope."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
from production_records import CATEGORIES, layout, validate_data, validate_state_pairs
from production_state import Error
from test_production_layout_v2 import pair, rec


def inventory_data(unit_ids, scene_ids, scene_unit_map=None):
    data = {
        "unit_ids": unit_ids, "scene_ids": scene_ids, "category_counts": {x: 0 for x in CATEGORIES},
        "asset_ids": [], "image_figures": [],
        "white_block_checks": [{"scene_id": scene, "trigger_codes": [], "required": False,
                                "evidence_locator": "INV"} for scene in scene_ids],
    }
    if scene_unit_map is not None:
        data["scene_unit_map"] = scene_unit_map
    return rec("INV", "inventory", data)


def storyboard_record(scene):
    return rec("BOARD-" + scene, "storyboard", {
        "scene_id": scene, "ordered_shots": [], "entry_state": {}, "state_events": [],
        "exit_state": {}, "style_ref": {},
        "white_block_check": {"trigger_codes": [], "required": False,
                              "evidence_locator": {"heading": "BOARD-" + scene, "block": 0}},
    })


class MultiEpisodeLayoutTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_explicit_scene_unit_map_and_unit_p11_paths(self):
        mapping = {"SC000001": "EP0001", "SC000002": "EP0002"}
        inv = inventory_data(["EP0001", "EP0002"], ["SC000001", "SC000002"], mapping)
        art = [pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inv], wl="main")]
        for scene in mapping:
            art.append(pair(self.root, "P11", "storyboard", "board-" + scene,
                            mapping[scene] + "/" + scene + ".md", [storyboard_record(scene)], wl="main"))
        state = {"workline": "main", "phases": [
            {"phase": "P11", "lifecycle": "ready_for_review", "review_status": "not_started"}]}
        validate_state_pairs(self.root, art, state)

    def test_review_evidence_follows_its_scene_in_both_files(self):
        mapping = {"SC000001": "EP0001", "SC000002": "EP0002"}
        inv = inventory_data(list(mapping.values()), list(mapping), mapping)
        inventory = pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inv], wl="main")
        review = rec("REV", "professional_review", {
            "instance_id": "review-1", "task_id": "N2D-P11-CAM-T03", "mode": "review",
            "definition_version": "1", "range": "shot", "target_locator": "SC000002-SH0001",
            "script_revision": "v1", "script_sha256": "a" * 64, "conclusion": "checked",
            "source_refs": [{"artifact_id": "board", "revision": "r1", "sha256": "b" * 64}],
            "findings": [],
        })
        state = {"workline": "main", "phases": []}
        for prefix in ("", "EP0001/", "EP0002/"):
            with self.subTest(prefix=prefix):
                path = prefix + "reviews/SC000002"
                artifact = pair(self.root, "P11", "professional_review", "reviews",
                                path + ".md", [review], wl="main")
                self.assertEqual(artifact["record_path"], "records/main/P11/" + path + ".json")
                if prefix == "EP0002/":
                    validate_state_pairs(self.root, [inventory, artifact], state)
                else:
                    with self.assertRaises(Error) as caught:
                        validate_state_pairs(self.root, [inventory, artifact], state)
                    self.assertEqual(caught.exception.code, "P11_UNIT_PATH_MISMATCH")

    def test_multi_unit_inventory_requires_scene_unit_map(self):
        inv = inventory_data(["EP0001", "EP0002"], ["SC000001", "SC000002"]).get("data", {})
        with self.assertRaises(Error) as raised:
            validate_data("inventory", inv, "INV")
        self.assertEqual(raised.exception.code, "SCENE_UNIT_MAP_REQUIRED")

    def test_p11_path_must_match_the_scene_unit_map(self):
        inv = inventory_data(["EP0001", "EP0002"], ["SC000001", "SC000002"],
                             {"SC000001": "EP0001", "SC000002": "EP0002"})
        art = [pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inv], wl="main"),
               pair(self.root, "P11", "storyboard", "wrong-unit", "EP0002/SC000001.md",
                    [storyboard_record("SC000001")], wl="main")]
        with self.assertRaises(Error) as raised:
            validate_state_pairs(self.root, art, {"workline": "main", "phases": []})
        self.assertEqual(raised.exception.code, "P11_UNIT_PATH_MISMATCH")

    def test_unit_scoped_asset_requires_known_units(self):
        inv = inventory_data(["EP0001", "EP0002"], ["SC000001", "SC000002"],
                             {"SC000001": "EP0001", "SC000002": "EP0002"})
        asset = rec("ASSET-EP1", "asset", {"asset_id": "ASSET-EP1", "category": "props",
            "template_id": "PROP-1", "reference_roles": [], "source_refs": [], "unit_ids": ["EP0001"]})
        art = [pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inv], wl="main"),
               pair(self.root, "P10", "asset_supplement", "props", "props.md", [asset], wl="main")]
        validate_state_pairs(self.root, art, {"workline": "main", "phases": []})
        asset["data"]["unit_ids"] = ["EP9999"]
        bad = [art[0], pair(self.root, "P10", "asset_supplement", "props-bad", "props.md", [asset], wl="main")]
        with self.assertRaises(Error) as raised:
            validate_state_pairs(self.root, bad, {"workline": "main", "phases": []})
        self.assertEqual(raised.exception.code, "ASSET_UNIT_SCOPE_UNKNOWN")

    def test_unit_p14_view_and_plain_p14_paths_parse(self):
        for relative in ("EP0001/delivery.md", "delivery.md"):
            artifact = {"phase_anchor": "N2D-P14", "workline": "main",
                        "path": "P14-delivery/main/" + relative, "kind": "delivery_manifest",
                        "record_path": "records/main/P14/" + relative[:-3] + ".json"}
            self.assertEqual(layout(artifact), "P14")


    def test_multi_unit_p11_flat_layout_is_rejected_after_mapping_enabled(self):
        inv = inventory_data(["EP0001", "EP0002"], ["SC000001", "SC000002"],
                             {"SC000001": "EP0001", "SC000002": "EP0002"})
        art = [pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inv], wl="main"),
               pair(self.root, "P11", "storyboard", "flat-board", "SC000001.md",
                    [storyboard_record("SC000001")], wl="main")]
        with self.assertRaises(Error) as raised:
            validate_state_pairs(self.root, art, {"workline": "main", "phases": []})
        self.assertEqual(raised.exception.code, "P11_UNIT_PATH_MISMATCH")

    def test_voice_registration_and_second_unit_release_share_one_checklist(self):
        from production_validation import delivery_check
        inv = inventory_data(["EP0001", "EP0002"], ["SC000001", "SC000002"],
                             {"SC000001": "EP0001", "SC000002": "EP0002"})
        art = [pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inv], wl="main")]
        state = {"workline": "main", "artifacts": art, "phases": [
            {"phase": "P13", "lifecycle": "in_progress", "review_status": "not_started"}]}
        indexed = [{"kind": "inventory", "scope": {"workline": "main"}, "payload": inv["data"]}]
        for name, missing in (("voice-profiles", "EP0001"), ("EP0001-audio", "EP0002"), ("EP0002-audio", None)):
            record = (rec(name, "soundscape", {"style_ref": {}, "palette_locator": {}})
                      if name == "voice-profiles" else rec(name, "sound_event", {
                          "owner": "post", "source_ref": "SC000001-SH0001",
                          "interval": {"domain": "segment", "start_ms": 0, "end_ms": 1000}}))
            art.append(pair(self.root, "P13", "audio_editing_plan", name, name + ".md",
                            [record], wl="main"))
            validate_state_pairs(self.root, art, state)
            check = delivery_check("P13", "main", state, indexed)
            for lifecycle in ("ready_for_review", "accepted"):
                state["phases"][0]["lifecycle"] = lifecycle
                if missing:
                    with self.assertRaises(Error) as raised:
                        validate_state_pairs(self.root, art, state)
                    self.assertEqual(check["status"], "UNVERIFIED")
                    self.assertEqual(check["diagnostic"]["detail"], str(raised.exception))
                    self.assertIn(missing + "-audio.md", str(raised.exception))
                else:
                    validate_state_pairs(self.root, art, state)
                    self.assertEqual(check["status"], "PASS")
            state["phases"][0]["lifecycle"] = "in_progress"

    def test_multi_unit_p14_requires_each_unit_view(self):
        inv = inventory_data(["EP0001", "EP0002"], ["SC000001", "SC000002"],
                             {"SC000001": "EP0001", "SC000002": "EP0002"})
        art = [pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inv], wl="main")]
        state = {"workline": "main", "phases": [
            {"phase": "P14", "lifecycle": "ready_for_review", "review_status": "not_started"}]}
        with self.assertRaises(Error) as raised:
            validate_state_pairs(self.root, art, state)
        self.assertEqual(raised.exception.code, "INCOMPLETE_PHASE_DELIVERY")

    def test_single_ep_unit_without_scene_unit_map_keeps_legacy_layout(self):
        inv = inventory_data(["EP0001"], ["SC000001", "SC000002"])
        art = [pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inv], wl="main"),
               pair(self.root, "P11", "storyboard", "legacy-board", "SC000001.md",
                    [storyboard_record("SC000001")], wl="main")]
        validate_state_pairs(self.root, art, {"workline": "main", "phases": []})


if __name__ == "__main__":
    unittest.main()
