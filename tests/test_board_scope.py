"""One board choice from opening through actual delivery."""
from copy import deepcopy
from itertools import product
import unittest

from test_production_acceptance_gates_728 import user_decision
from production_decisions import board_duties, board_scope, correct_board_selection
from production_resources import task
from production_state import Error
from production_validation import storyboard_acceptance_checks


class BoardScope(unittest.TestCase):
    def setUp(self):
        self.data = dict(production_project_id="demo")
        self.scope = dict(project="demo", phase="P11", workline="main", revision="v1")
        self.value = dict(storyboard_artifact=True, final_previs=True, basis="user_confirmed", selections=[])
        self.record = user_decision("board", "storyboard_artifact", self.value, self.scope)
        self.record["evidence"] = "逐段生产板与终稿人工预演均开启"
        self.state = dict(phases=[dict(phase="P11", revision="v1")], decisions=[self.record], artifacts=[])
        self.seg = dict(id="SEG000001", revision="s1", spans=[dict(shot_ref="SC000001-SH0001")])

    def check(self, rows=()):
        return storyboard_acceptance_checks(self.data, self.state, "main", rows)

    def assemble(self, i):
        return task(f"N2D-P11-T0{i}", project_config=self.data, state=self.state,
                    decisions=self.state["decisions"], decision_scope=self.scope)

    def test_four_switches(self):
        for enable, final in product((False, True), repeat=2):
            self.value.update(storyboard_artifact=enable, final_previs=final)
            for i in (4, 5):
                result = self.assemble(i)
                ids = [item["id"] for item in result["resources"]]
                self.assertIn("n2d-p11-board-scope", ids)
                self.assertEqual("n2d-p11-m08" in ids, enable)
                self.assertEqual(result["boards"]["final_previs"], final)
            duties = board_duties(self.data, self.state, "main", "EP0001", self.seg, ["SC000001"])
            self.assertEqual((duties["production"], duties["final_previs"]), (enable, final))

    def test_bad_scene_and_explicit_correction(self):
        self.value["selections"] = [dict(selection_kind="production", scope_refs=[dict(kind="scene", id="SC000001")])]
        previous = deepcopy(self.state)
        self.assertEqual(board_scope(self.data, self.state, "main")["status"], "INVALID")
        self.assertEqual(self.check()[0]["diagnostic"]["code"], "STORYBOARD_DECISION_INVALID")
        for i in (4, 5):
            with self.assertRaises(Error) as caught:
                self.assemble(i)
            self.assertEqual(caught.exception.code, "STORYBOARD_DECISION_INVALID")
        request = dict(repair_board_selection="board", evidence=self.record["evidence"], confirmed_all_segments=True)
        for bad in (dict(request, evidence="继续"), dict(request, confirmed_all_segments=False)):
            with self.assertRaises(Error):
                correct_board_selection(self.data, self.state, bad)
        updated, original = correct_board_selection(self.data, self.state, request)
        self.assertEqual(self.state, previous)
        self.assertEqual(original, self.record)
        choice = updated["decisions"][0]
        self.assertEqual(choice["value"]["previous_selections"], self.value["selections"])
        self.assertEqual(choice["value"]["selections"], [])
        self.assertEqual(dict(choice, value=self.value), self.record)
        self.state = updated
        self.assertEqual(self.check()[0]["diagnostic"]["code"], "BOARD_PLAN_UNKNOWN")

    def test_partial_then_both_units(self):
        scope = dict(project="demo", workline="main")
        mapping = dict(SC000001="EP0001", SC000002="EP0002")
        rows = [dict(kind="inventory", scope=scope, payload=dict(scene_unit_map=mapping,
                     scene_ids=list(mapping), unit_ids=list(mapping.values())))]
        for i, scene in enumerate(mapping, 1):
            rows.append(dict(kind="storyboard", scope=scope, payload=dict(scene_id=scene, segment_plan=[self.seg])))
            checks = self.check(rows)
            for check in checks:
                if check["status"] != "PASS":
                    self.assertEqual(check["diagnostic"]["unit"], check["unit"])
            self.assertEqual([c["unit"] for c in checks if c["id"] == "BOARD-PLAN"], ["EP0002"] if i == 1 else [])
            self.assertEqual([c["unit"] for c in checks if c["id"] == "P11-PANEL-DELIVERY"],
                             list(mapping.values())[:i])
        local = user_decision("local", "storyboard_artifact", dict(storyboard_artifact=False, overrides="board"),
                              dict(self.scope, unit="EP0002"), "2026-12-21T00:00:00Z")
        self.state["decisions"].append(local)
        self.assertEqual([c["unit"] for c in self.check(rows) if c["id"] == "P11-PANEL-DELIVERY"], ["EP0001"])
        local["value"] = "withdrawn"
        self.assertEqual([c["unit"] for c in self.check(rows) if c["status"] == "UNVERIFIED"], ["EP0002"])

    def test_specials_are_independent(self):
        item = dict(selection_kind="line_art", scope_refs=[dict(kind="shot", id="SC000001-SH0001")])
        self.value.update(storyboard_artifact=False, selections=[item])
        self.assertTrue(self.assemble(5)["boards"]["panel_methods"])
        self.assertEqual(self.check()[0]["status"], "UNVERIFIED")
        for bad in ([item, item], [dict(item, scope_refs=[])], [dict(item, selection_kind="manual_previs")]):
            self.value["selections"] = bad
            self.assertEqual(board_scope(self.data, self.state, "main")["status"], "INVALID")

    def test_exception_does_not_transfer(self):
        self.seg.update(scene_type="纯过渡", max_in_frame=1, exemptions=[dict(
            kind="production", segment="SEG000001", unit="EP0001", revision="s1",
            basis="静态空桥", owner="导演", reason="单镜无事件")])
        def due():
            return board_duties(self.data, self.state, "main", "EP0001", self.seg, ["SC000001"])
        self.assertFalse(due()["production"])
        self.assertTrue(due()["final_previs"])
        self.seg["revision"] = "s2"
        with self.assertRaises(Error):
            due()
        self.seg.update(revision="s1", max_in_frame=3)
        self.seg["exemptions"][0]["kind"] = "final_previs"
        with self.assertRaises(Error):
            due()
        self.seg["max_in_frame"] = 1
        with self.assertRaises(Error):
            board_duties(self.data, self.state, "main", "EP0001", self.seg, ["SC000001", "SC000002"])

    def test_explicit_override_chain_and_withdrawal(self):
        unit = user_decision("unit", "storyboard_artifact", dict(storyboard_artifact=False, overrides="board"),
                             dict(self.scope, unit="EP0001"), "2026-12-21T00:00:00Z")
        segment = user_decision("seg", "storyboard_artifact", dict(self.value, overrides="unit"),
                                dict(unit["scope"], segment=self.seg["id"]), "2026-12-22T00:00:00Z")
        self.state["decisions"].extend([segment, unit])
        def resolve():
            return board_scope(self.data, self.state, "main", "EP0001", self.seg["id"])
        self.assertEqual(resolve()["decision_id"], "seg")
        segment["value"]["overrides"] = "board"
        self.assertEqual(resolve()["status"], "NEEDS_DECISION")
        segment["value"]["overrides"] = "unit"
        unit["value"] = "withdrawn"
        self.assertEqual(resolve()["status"], "NEEDS_DECISION")

    def test_history_and_wrong_scope_never_convert(self):
        request = dict(repair_board_selection="board", evidence=self.record["evidence"], confirmed_all_segments=True)
        for kind, axis in (("manual_previs", "shot"), ("line_art", "scene"), ("production", "beat")):
            self.value["selections"] = [dict(selection_kind=kind, scope_refs=[dict(kind=axis, id="target")])]
            with self.assertRaises(Error):
                correct_board_selection(self.data, self.state, request)
        self.value["selections"] = [dict(selection_kind="production", scope_refs=[dict(kind="scene", id="SC000001")])]
        with self.assertRaises(Error):
            correct_board_selection(dict(self.data, scope=dict(workline="other")), self.state, request)

    def test_neighbor_special_does_not_block_unrelated_unit(self):
        from production_records import AuditView
        self.value.update(storyboard_artifact=False, selections=[
            dict(selection_kind="line_art", scope_refs=[dict(kind="shot", id="SC000002-SH0001")])])
        mapping = dict(SC000001="EP0001", SC000002="EP0002")
        rows = [dict(kind="inventory", payload=dict(scene_unit_map=mapping, scene_ids=list(mapping),
                                                    unit_ids=list(mapping.values()))),
                dict(kind="storyboard", payload=dict(scene_id="SC000001", segment_plan=[self.seg]))]
        self.state["open_questions"] = []
        self.state = AuditView(self.state, "main", ["P11"], "EP0001", True)
        self.assertEqual([c["status"] for c in self.check(rows)], ["PASS"])
        self.record["scope"]["unit"] = "EP0001"
        self.assertEqual(self.check(rows)[0]["status"], "UNVERIFIED")
