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
    from test_p11_panel_delivery_files import board_record
    record = board_record()
    record["id"] = "BOARD-" + scene
    record["data"]["scene_id"] = scene
    for shot in record["data"]["ordered_shots"]:
        shot["shot_id"] = shot["shot_id"].replace("SC000001", scene)
    return record


class MultiEpisodeLayoutTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_natural_headers_and_unit_filenames_resolve_same_order(self):
        import production
        from production_state import inspect_sources
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for number in [2, 1]:
                (root / f"EP{number:03d}_SCRIPT.md").write_text(f"SC{number:06d} 站台", encoding="utf-8")
            sources = [dict(path=f"EP{number:03d}_SCRIPT.md", revision="r1") for number in [2, 1]]
            result = inspect_sources(dict(scope="all", revision="v", sources=sources), root)
            self.assertEqual([u["unit"] for u in result["units"]], ["EP0001", "EP0002"])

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


class AssetLookupTests(unittest.TestCase):
    def setUp(self):
        import production
        from test_production_audit import episode_project, WL, UNITS
        from production_project import records
        self.path, _ = episode_project(self)
        self.wl, self.units = WL, UNITS
        self.data, self.root, rows, _ = records(self.path, WL)
        self.rows = [r for r in rows if r["kind"] in ("inventory", "image_target", "storyboard")]
        self.inv = next(r["payload"] for r in self.rows if r["kind"] == "inventory")
        self.target = next(r for r in self.rows if r["kind"] == "image_target")
        self.boards = sorted((r for r in self.rows if r["kind"] == "storyboard"), key=lambda r:r["id"])
        self.ref = self.inv["image_figures"][0]["image_target_ref"]
        self.target["payload"].update(usage_units=UNITS[:1], source_refs=[], uses=[])
        for row in self.boards:
            row["payload"]["uses"] = []

    def lookup(self, key=None, at=None):
        from production_project import asset_index
        return asset_index(self.data, self.root, self.wl, self.rows, [], key, at)

    def test_declaration_is_not_permission_or_use(self):
        self.boards[1]["payload"]["uses"] = [self.ref]
        result = self.lookup()
        a,b = (result["coverage"]["by_unit"][u] for u in self.units)
        self.assertEqual((a["direct"], a["declared"], b["direct"], b["declared"]), (0,1,1,0))
        self.assertEqual((a["candidates"], b["candidates"], b["mounted"]), (1,1,0))
        item = self.lookup(at=self.units[1])["records"][0]
        self.assertEqual(item["restriction"], "SOURCE_ONLY")
        self.assertEqual(item["issues"][0]["code"], "ASSET_DECLARATION_CONFLICT")
        self.assertNotIn("shot", item["first_use"])
        self.target["payload"]["unit_ids"] = self.units[:1]
        self.assertIn("ASSET_UNIT_EXCLUDED", str(self.lookup()["diagnostics"]))
        self.boards[1]["payload"]["uses"] = [dict(self.ref, revision="old")]
        self.assertIn("STALE_REFERENCE", str(self.lookup()["diagnostics"]))

    def test_distinct_states_indirect_chains_and_file_scope(self):
        from copy import deepcopy
        from unittest.mock import patch
        from production_project import affected
        refs = [self.ref]
        for n in range(2,5):
            child = deepcopy(self.target)
            child["id"] = "STATE-" + str(n)
            child["source_locator"].update(record_id=child["id"])
            child["payload"].update(id=child["id"], usage_units=self.units,
                                    source_refs=refs[-1:] if n<4 else [])
            refs.append(dict(self.ref, record_id=child["id"]))
            self.inv["image_figures"].append(dict(figure_number=n, image_target_ref=refs[-1], state="active"))
            self.rows.append(child)
        self.boards[0]["payload"]["uses"] = [refs[2], refs[1]]
        self.boards[1]["payload"]["uses"] = [refs[3]]
        result = self.lookup(self.target["payload"]["asset_id"])
        self.assertEqual([t["figure_number"] for t in result["records"]], [1,2,3,4])
        self.target["payload"]["usage_units"] = self.units[1:]
        self.boards[0]["payload"]["uses"].append(self.ref)
        changed = self.lookup()
        self.assertIn("ASSET_DECLARATION_CONFLICT", str(changed["diagnostics"]))
        self.assertNotIn("ASSET_SOURCE_UNVERIFIED", str(changed["diagnostics"]))
        self.boards[0]["payload"]["uses"].pop()
        self.assertIn([3,2,1], [u["chain"] for u in result["records"][0]["usages"]])
        counts = result["coverage"]["by_unit"][self.units[0]]
        self.assertEqual((counts["direct"], counts["indirect"], counts["used"]), (2,2,3))
        with patch("production_project.records", return_value=(self.data,self.root,self.rows,[])):
            impact = affected(self.path,self.wl,self.ref["artifact_id"],"new","0"*64,
                              self.target["id"])["asset_impact"]
        self.assertEqual(impact["content_review"]["units"], self.units[:1])
        self.assertEqual(impact["file_rebind"]["units"], self.units)
        self.target["payload"].update(creation_mode="derivative", source_refs=[])
        self.assertIn("DERIVATIVE_MASTER_REQUIRED", str(self.lookup()["diagnostics"]))
        self.target["payload"]["source_refs"] = [refs[2]]
        with self.assertRaises(Error):
            self.lookup()

    def test_unverified_mount_or_master_cannot_count_as_bound(self):
        from production_project import records
        plans = [r for r in records(self.path, self.wl)[2] if r["kind"]=="reference_plan"]
        self.rows.extend(plans)
        self.assertIn("SOURCE_ONLY_REFERENCE", str(self.lookup()["diagnostics"]))
        self.target["payload"]["template_id"] = "PROP-1"
        item = plans[0]["payload"]["reference_plan"][0]
        item.update(status="mounted", actual_slot="@图片1", mount_evidence="unreadable")
        res = self.lookup()
        self.assertTrue(res["diagnostics"])
        self.assertEqual(sum(c["mounted"] for c in res["coverage"]["by_unit"].values()), 0)


if __name__ == "__main__":
    unittest.main()
