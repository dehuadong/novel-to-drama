"""One P10 user decision from installed selection instructions to first handoff."""
from copy import deepcopy
import json
import unittest

import test_entry_recovery as entry
from production_decisions import visual_style, check_image_style
from production_gate_contract import error_diagnostic
from production_project import records
from production_state import Error, complete_spec, protect_managed_context
from test_p10_resources import task, p10_context


class VisualStyleTests(unittest.TestCase):
    def setUp(self):
        case = entry.FirstEntry()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.case = case
        self.data, _, rows, _ = records(case.config, entry.WL)
        self.style = next(r for r in rows if r["kind"] == "style")
        self.image = next(r for r in rows if r["kind"] == "image_target")
        self.state = json.loads(case.path.read_text())
        self.grant = self.state["decisions"].pop()
        self.assertEqual(self.grant["key"], "visual_style")
        self.alias = dict(self.grant, key="style_card", decision_id="old",
                          scope=dict(project=self.data["production_project_id"]))

    def resolve(self, *items):
        state = dict(self.state, decisions=self.state["decisions"] + list(items))
        return visual_style(self.data, state, entry.WL, self.style)

    def test_scope_history_and_conflicts(self):
        grant = self.grant
        alias = self.alias
        for change in (dict(value=dict(id=7, version="1")), dict(value=dict(grant["value"], extra=True)),
                       dict(value=dict(grant["value"], version="2")), dict(evidence=""),
                       dict(value="withdrawn"), dict(source="agent"), dict(value=None),
                       *(dict(scope=dict(grant["scope"], **{axis: "other"}))
                         for axis in ("workline", "revision", "project", "phase", "unknown"))):
            with self.subTest(change=change), self.assertRaises(Error):
                self.resolve(dict(grant, **change))
        for bad in ([alias], [], [grant, dict(grant, decision_id="duplicate")],
                    [grant, dict(alias, value="07 v1")], [grant, dict(alias, evidence="另一次选择")],
                    [grant, dict(alias, value="withdrawn")]):
            for group in (bad, bad[::-1]):
                with self.assertRaises(Error) as exc:
                    self.resolve(*group)
                diag = error_diagnostic("project", exc.exception, {})
                self.assertEqual(diag["gate_id"], "P10-STATIC-FOR-BLOCKING")
                self.assertIn("N2D-STYLE-FIT", diag["required_method"])
                self.assertEqual(diag["evidence"]["scope"], grant["scope"])
        for group in ([grant, alias], [alias, grant]):
            self.assertEqual(self.resolve(*group)["decision_id"], grant["decision_id"])

    def test_project_history_requires_independent_same_source_binding(self):
        old = dict(self.grant, scope=self.alias["scope"])
        units = next(d for d in self.state["decisions"] if d["key"] == "delivery_units")
        self.state["decisions"].remove(units)
        with self.assertRaises(Error):
            self.resolve(old)
        self.assertEqual(self.resolve(old, units)["scope_decision"], units["decision_id"])
        with self.assertRaises(Error):
            self.resolve(old, dict(units, evidence="别的授权"))

    def test_same_token_and_withdrawal(self):
        path = self.case.path
        path.write_text(json.dumps(self.state))
        before = path.read_bytes()
        def submit(row, apply=False, token=None):
            return complete_spec(self.case.config, [row], apply, token)
        with self.assertRaises(Error):
            submit(dict(self.grant, scope=self.alias["scope"]))
        plan = submit(self.grant)
        with self.assertRaisesRegex(Error, "review"):
            submit(dict(self.grant, revision="other"), True, plan["preview_id"])
        with self.assertRaises(Error):
            protect_managed_context(self.state, plan["state"])
        self.assertEqual(before, path.read_bytes())
        for n, value in enumerate((self.grant["value"], "withdrawn", self.grant["value"])):
            row = dict(self.grant, value=value, decision_id=f"new{n}", decided_at=f"2026-12-2{n}T11:00:00Z")
            self.assertTrue(submit(row, True, submit(row)["preview_id"])["applied"])
            state = json.loads(path.read_text())
            self.assertEqual(state["decisions"][-1], row)
            if n == 1:
                with self.assertRaises(Error):
                    visual_style(self.data, state, entry.WL, self.style)
            else:
                self.assertEqual(visual_style(self.data, state, entry.WL, self.style)["value"], value)

    def test_both_target_bindings_must_match(self):
        row = deepcopy(self.image)
        source = row["payload"].pop("style_source_ref")
        with self.assertRaises(Error):
            check_image_style(row, self.style)
        row["payload"]["style_ref"] = self.style["payload"]["style_ref"]
        check_image_style(row, self.style)
        for key in ("record_id", "revision", "sha256", "scope"):
            row["payload"]["style_source_ref"] = dict(source, **{key: "stale"})
            with self.assertRaises(Error):
                check_image_style(row, self.style)
        row["payload"]["style_source_ref"] = source
        check_image_style(row, self.style)

    def test_same_method_and_documented_value(self):
        def load(tid, **opts):
            rows = task(tid, context=p10_context(tid, opts))["resources"]
            return {r["id"]: r["content"] for r in rows}
        method = load("N2D-P10-T02")["style-fit"]
        first = load("N2D-P10-T04", scene_master=True, scene_design=True)
        self.assertEqual(method, first["style-fit"])
        self.assertIn("N2D-STYLE-FIT", first["n2d-first-entry"])
        sample, = json.loads(method.split("选定决定的登记与读回")[1].split("```json")[1].split("```")[0])
        self.assertEqual(sample.keys(), self.grant.keys())
        self.assertEqual(sample["scope"].keys(), self.grant["scope"].keys())
        self.assertEqual(sample["key"], "visual_style")
        self.assertEqual(sample["value"], dict(id="07", version="1"))

    def test_alias_only_then_repair_and_read_first_entry(self):
        case = self.case
        self.state["decisions"].append(self.alias)
        case.path.write_text(json.dumps(self.state))
        with self.assertRaises(Error) as exc:
            entry.handoff(case.config, entry.WL, case.req)
        self.assertEqual(exc.exception.diagnostic["field"], "visual_style")
        plan = complete_spec(case.config, [self.grant], False, None)
        complete_spec(case.config, [self.grant], True, plan["preview_id"])
        response = entry.handoff(case.config, entry.WL, case.req)
        self.assertEqual(response["recovery"]["basis"]["style_decision"], plan["style_decision"])

    def test_same_registered_style_reaches_board_and_video(self):
        from test_p12_deliverable_contract import P12DeliverableContractTests, _mutate_pair
        case = P12DeliverableContractTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        art = next(a for a in case.state["artifacts"] if a["artifact_id"] == "p11-board")
        path = case.root / "production-state.json"

        def compile_sources():
            return [entry.compile_registered(kind, case.config, entry.WL, artifact, record)[0]["style_source"]
                    for kind, artifact, record in (("storyboard", "p11-board", "BOARD"),
                                                   ("video", "p12-video", "SEG000001"))]

        def revision(value):
            _mutate_pair(case.root, art, lambda o: o["records"][0]["data"]["style_ref"].update(revision=value))
            path.write_text(json.dumps(case.state))

        original = compile_sources()
        self.assertEqual(original[0], original[1])
        self.assertEqual(original[0]["record_id"], "STYLE")
        revision("obsolete")
        with self.assertRaises(Error):
            compile_sources()
        revision(original[0]["revision"])
        self.assertEqual(compile_sources(), original)
