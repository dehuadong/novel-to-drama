"""Exact P10 owner, episode projection and independent instances."""
from copy import deepcopy
import json
import unittest

import test_entry_recovery as entry
import test_task_contract as tc
from production_blocking import static_basis
from production_gate_contract import error_diagnostic
from production_records import validate_placement, white_state_at, validate_links


class FigureLineage(unittest.TestCase):
    def setUp(self):
        f = self.f = tc.FigureUnitContract()
        f.setUp()
        for row in f.rows[1:]:
            row["payload"].update(category="props", asset_id="P02")

    def variant(self, ident, units, parent="base", number="P02"):
        f = self.f
        asset = f.add("variant", ident, parent_asset_ref=f.ref(parent), category="props",
                      asset_id=number, unit_ids=units)
        target = f.add("image_target", ident+"-T", asset_ref=f.ref(ident), category="props",
                       asset_id=number, unit_ids=units)
        f.inv["image_figures"].append(dict(state="active", figure_number=len(f.inv["image_figures"])+1,
                                            image_target_ref=f.ref(ident+"-T")))
        return asset, target

    def test_same_number_variants(self):
        f = self.f
        self.variant("wet", f.units)
        self.variant("mud", f.units)
        self.variant("torn", f.units[1:], "wet")
        self.variant("loose", f.units[1:], "torn", "P02-C")
        result = f.figures()
        self.assertEqual([k for k, v in result.items() if "EP0001" in v["units"]],
                         ["shared", "first", "wet-T", "mud-T"])
        self.assertEqual([x["record_id"] for x in result["loose-T"]["lineage"]],
                         ["loose", "torn", "wet", "base"])
        f.rows.reverse()
        f.inv["image_figures"].reverse()
        self.assertEqual(list(result.items()), list(f.figures().items()))

    def test_bad_edges_and_repair(self):
        f = self.f
        asset, target = self.variant("wet", f.units)
        for bad in [dict(record_id="missing"), dict(record_id="first", artifact_id="first"),
                    dict(scope=dict(f.scope, workline="other")), dict(sha256="wrong"),
                    dict(revision="old"), dict(record_id="wet", artifact_id="wet")]:
            asset["parent_asset_ref"] = dict(f.ref("base"), **bad)
            with self.subTest(bad=bad), self.assertRaises(entry.Error) as caught:
                f.figures()
            self.assertEqual(caught.exception.code, "P10-FIGURE-UNIT")
        asset["parent_asset_ref"] = f.ref("base")
        asset.update(unit_ids=f.units[1:], category="scenes")
        target["asset_id"] = "other"
        with self.assertRaises(entry.Error) as caught:
            validate_links(f.rows, tc.WL)
        diag = error_diagnostic("register", caught.exception, {})
        self.assertEqual(diag["gate_id"], "P10-FIGURE-UNIT")
        self.assertEqual({x["field"] for x in diag["actual"]}, {"category", "asset_id", "unit_ids"})
        self.assertTrue(all(x["location"] for x in diag["actual"]))
        asset.update(category="props")
        target.update(asset_id="P02", unit_ids=f.units[1:])
        self.assertEqual(f.figures()["wet-T"]["units"], f.units[1:])

    def test_unillustrated_variant_and_parent_domain(self):
        f = self.f
        self.variant("wet", f.units[1:])
        child = f.add("variant", "torn", category="props", asset_id="P02", parent_asset_ref=f.ref("wet"))
        self.assertRaises(entry.Error, f.figures)
        child["unit_ids"] = f.units[1:]
        self.assertIn("wet-T", f.figures())
        child["parent_asset_ref"] = f.ref("lost")
        self.assertRaises(entry.Error, f.figures)

    def test_narrow_source_and_prop_consumption(self):
        f = self.f
        _, target = self.variant("wet", f.units)
        target["source_refs"] = [f.ref("second")]
        self.assertRaises(entry.Error, f.figures)
        target["unit_ids"] = f.units[1:]
        board = f.add("storyboard", "board", scene_id="SC000001",
                      entry_state=dict(prop_positions=[dict(prop_ref=f.ref("wet-T"))]))
        self.assertRaises(entry.Error, f.figures)
        board["scene_id"] = "SC000002"
        self.assertIn("wet-T", f.figures())

    def test_parent_change_invalidates_correction(self):
        f = self.f
        tid = "N2D-P10-T05"
        text = f.history(tid)
        output = {}
        def replay(value):
            return tc.pc.reconcile(value, tid, f.units[0], f.figures(), f.state, output=output)
        replay(text)
        corrected = text + tc.pc.CORRECTION + json.dumps(output["corrections"][0]) + "\n"
        self.assertFalse(replay(corrected))
        f.rows[1]["record_sha256"] = "new"
        with self.assertRaises(entry.Error) as caught:
            replay(corrected)
        self.assertEqual(caught.exception.code, "STALE_FIGURE_CORRECTION")

    def test_missing_exact_owner_in_first_entry(self):
        case = entry.FirstEntry()
        case.setUp()
        self.addCleanup(case.doCleanups)
        data, root, rows, issues = entry.records(case.config, entry.WL)
        self.assertFalse(issues)
        def basis():
            return static_basis(case.config, data, root, json.loads(case.path.read_text()), case.req, rows)
        expected = basis()
        rows.reverse()
        self.assertEqual(basis(), expected)
        prop = next(r for r in rows if r["id"] == "PROP-1")
        variant = deepcopy(prop)
        variant.update(kind="variant", id="torn")
        variant["payload"]["parent_asset_ref"] = entry.ref("p10-props", "PROP-1")
        rows.append(variant)
        for missing in ("torn", "PROP-1"):
            with self.assertRaises(entry.Error) as caught:
                basis()
            diag = caught.exception.diagnostic
            self.assertEqual(diag["field"], "static_assets")
            self.assertEqual([x["record_id"] for x in diag["actual"]], [missing])
            next(r for r in rows if r["id"] == "PROP-1-T")["payload"]["asset_ref"]["record_id"] = "torn"

    def test_two_baskets_pickup_then_transfer(self):
        # Isolated movement study. Both instances keep the same appearance throughout.
        a, b, c, x, y = [entry.ref("assets", name) for name in ("tall", "short", "receiver", "P02", "T11")]
        anchors = ["南栏", "车轴"]
        def person(actor, held):
            return dict(identity_ref=actor, location_anchors=anchors, held_prop_refs=held,
                        facing="东", head_facing="东", pose="站立")
        first = dict(prop_ref=x, holder_ref=a, hand="双肩带", position="高童背上")
        second = dict(prop_ref=y, holder_ref=b, hand="右手", position="矮童右膝外，篓底触地")
        board = dict(entry_state=dict(scene_ref=entry.ref("space", "bridge"), geometry_anchors=anchors,
                     occupants=[person(a,[x]), person(b,[y]), person(c,[])], prop_positions=[first,second]),
                     ordered_shots=[dict(shot_id="s", phase_ids=["lift","catch","release","end"])], state_events=[])
        def change(phase, who, **values):
            events = board["state_events"]
            events.append(dict(instance_ref=who["record_id"], story_order=len(events),
                               shot_or_phase_ref=dict(kind="phase", id=phase),
                               changes={k:{"from":old, "to":new} for k,(old,new) in values.items()}))
        up, caught, end = "右手提带，篓底悬垂", "左掌接底托稳，带松", "接者左掌托底"
        change("lift", y, position=(second["position"],up))
        change("catch", y, position=(up,caught))
        change("release", b, held_prop_refs=([y],[]))
        change("release", c, held_prop_refs=([],[y]))
        change("release", y, holder_ref=(b,c), hand=("右手","左手"), position=(caught,end))
        for phase, position in zip(board["ordered_shots"][0]["phase_ids"], [second["position"],up,caught,end]):
            layout = white_state_at(board, dict(shot_ref="s", phase_refs=[phase], source_interval=dict(start_ms=0)))
            validate_placement(layout)
            one, two = layout["prop_positions"]
            self.assertEqual(one, first)
            self.assertEqual((two["holder_ref"],two["position"]), (c if phase == "end" else b, position))
        two["prop_ref"] = x
        self.assertRaises(entry.Error, validate_placement, layout)
