"""Authorization, physical lines and independent budget reconstruction."""
from pathlib import Path
import tempfile
import unittest

from test_delivery_init import OUTPUT_PATHS, audit, state, user_decision
import production_project as project
from slice_context import estimate


SCRIPT = ("《航灯》\r\n第一集 借灯\r\n外景 渡口\r\n甲：“借我。”\r\n"
          "第二集 还灯 外景 渡口\r\n乙：“拿好。”\r\n第三集 收灯\r\n外景 渡口\r\n丙：“域外。”\r\n")
TWO = SCRIPT.split("第三集")[0]


def units(*numbers):
    return {f"EP{i:04}": dict(id=f"EP{i:04}", range=f"第{i}集") for i in numbers}


def locate(scope, text, entries=None):
    return project.resolve_source(scope, project.script_lines(text), entries or {})[:3]


class SourceBounds(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "production-project.json"
        self.script = self.root / "剧本.md"

    def init(self, text, scope, entries):
        self.script.write_bytes(text.encode())
        data = dict(schema_version=2, production_project_id="demo", title="航灯", production_root=".",
                    scope=dict(enabled_phases=["P10"], workline="main"),
                    script_input=dict(path=self.script.name, revision="v1", scope=scope, external_read_only=False),
                    production_spec={}, output_paths=OUTPUT_PATHS.copy(), records_root="records",
                    state_file="production-state.json")
        target = dict(project="demo")
        decisions = [user_decision("input", "scope", scope, target),
                     user_decision("permit", "authorization", "允许制作", target),
                     user_decision("style", "production_requirements", dict(aspect_ratio="9:16", medium="hybrid"), target),
                     user_decision("units", "delivery_units", dict(scope=scope, units=list(entries.values())),
                                   dict(target, workline="main", revision="v1"))]
        preview = state.initialize(self.path, data, decisions=decisions)
        self.assertFalse(self.path.exists())
        state.initialize(self.path, data, True, decisions=decisions, preview_id=preview["preview_id"])
        return preview["readiness"]

    def test_counted_scope(self):
        for scope in ("全部两集", "全部 2 集", "全部二集"):
            self.assertEqual(locate(scope, TWO, units(1, 2)), (1, 6, {"EP0001": [2, 4], "EP0002": [5, 6]}))
        facts = self.init(TWO, "全部两集", units(1, 2))
        self.assertEqual(facts["source_bounds"]["last_line"], 6)
        result = project.context(self.path, "main")
        self.assertEqual(result["script"]["content"], TWO)
        source = result["coverage"]["source"]
        self.assertEqual(source["scope"]["requested"], "全部两集")
        self.assertEqual([s["first_line"] for s in source["scenes"]], [3, 5])
        self.assertEqual([s["first_line"] for s in source["utterances"]], [4, 6])

    def test_partial(self):
        scope = "第一集至第二集"
        entries = units(1, 2)
        self.init(SCRIPT, scope, entries)
        result = project.context(self.path, "main")
        self.assertEqual(result["script"]["content"], TWO.split("\r\n", 1)[1])
        self.assertNotIn("域外", str(result))
        budget = estimate(self.root, SCRIPT, entries, "EP0002", scope, [], [],
                          dict(budget=dict(limit=1000, reserve=20, output=50)), bodies=[], identity={})
        wrapping = budget["batches"][0]["costs"]["packaging"]
        self.assertEqual(budget["full_input"] - budget["context_size"] - wrapping, len(result["script"]["content"]))
        self.assertNotIn("域外", budget["readings"][0])
        self.assertTrue(budget["readings"][0].endswith("乙：“拿好。”\r\n\n"))
        self.assertEqual(budget["spans"][0]["lines"], [5, 6])
        self.assertNotIn("lines", entries["EP0001"])

    def test_one_and_drift(self):
        self.init(SCRIPT, "第二集", units(2))
        result = project.context(self.path, "main")
        self.assertEqual(result["script"]["content"], "第二集 还灯 外景 渡口\r\n乙：“拿好。”\r\n")
        self.assertEqual([s["first_line"] for s in result["coverage"]["source"]["utterances"]], [6])
        self.script.write_bytes(("改行\n" + SCRIPT).encode())
        result = project.context(self.path, "main")
        self.assertEqual(result["script"]["content"], "")
        self.assertEqual(result["diagnostics"][0]["code"], "SCRIPT_CHANGED")

    def test_draft_not_grant(self):
        facts = self.init(SCRIPT, "全部两集", units(1, 2))
        self.assertEqual(facts["source_bounds"]["gate_id"], "PRODUCTION-SOURCE-BOUNDS")
        self.assertEqual(facts["source_bounds"]["code"], "SCOPE_NOT_LOCATED")
        self.assertNotEqual(facts["status"], "READY")
        result = project.context(self.path, "main")
        self.assertEqual(result["script"]["content"], "")
        self.assertFalse(result["coverage"]["source"]["scenes"])
        with self.assertRaises(state.Error) as caught:
            audit.plan(self.path, "main", "EP0001")
        self.assertEqual(caught.exception.code, "SCOPE_NOT_LOCATED")

    def test_pseudo_headers(self):
        front = ("目录\n第一集\n第二集\n第三集\n正文\n<!--\n第三集\n-->\n"
                 "~~~\n第三集\n~~~\n> 第三集\n示例：\n第三集\n\n")
        text = front + TWO.replace("借我。", "借我。\n第三集\n借我。")
        self.assertEqual(locate("全部两集", text)[:2], (1, len(text.splitlines())))
        for bad in ("全部零集", "全部0集", "全部几集", "全部一两集", "全部两集除片尾", "全部1至2集", "全部2.0集"):
            with self.subTest(bad=bad), self.assertRaises(state.Error):
                locate(bad, TWO)
        for bad in (SCRIPT, TWO.replace("第二集", "EP0001"), TWO.replace("第一集", "第三集"),
                    TWO.split("第二集")[0] + "第二集", "他跑开了。\n" + TWO):
            with self.subTest(bad=bad), self.assertRaises(state.Error):
                locate("全部两集", bad)

    def test_no_heading_requires_complete_current_grant(self):
        text = "外景 渡口\n甲停。\n外景 渡口\n乙走。"
        entries = units(1, 2)
        entries["EP0001"]["lines"] = [1, 2]
        entries["EP0002"]["lines"] = [3, 4]
        self.assertEqual(locate("全部两集", text, entries)[:2], (1, 4))
        for span in ([2, 4], [4, 4], [3, 5], None):
            entries["EP0002"]["lines"] = span
            with self.assertRaises(state.Error):
                locate("全部两集", text, entries)
        with self.assertRaises(state.Error):
            locate("全部两集", text)

    def test_withdrawal_and_revision(self):
        self.init(TWO, "全部两集", units(1, 2))
        data = state.read(self.path)
        stored = state.read(self.root / data["state_file"])
        script = state.read_script(self.root, data)
        stored["decisions"].append(user_decision("stop", "authorization", "withdrawn", dict(project="demo"),
                                                 "2026-12-21T00:00:00Z"))
        result = project.source_view(data, stored, "main", script, "P10")
        self.assertFalse(result["scenes"])
        self.assertEqual(result["unresolved"][0]["reason"], "USER_DECISION_RECORD_REQUIRED")
        stored["decisions"].pop()
        stored["decisions"][-1]["scope"]["revision"] = "v0"
        with self.assertRaises(state.Error):
            project.source_view(data, stored, "main", script, "P10")

    def test_contradictory_roster_and_local_withdrawal(self):
        entries = units(1, 2)
        entries["EP0001"].update(lines=[2, 4], range="L2-3")
        with self.assertRaises(state.Error):
            locate("全部两集", TWO, entries)
        with self.assertRaises(state.Error):
            locate("全部两集", "甲停。\n乙走。", {"SC000001": dict(lines=[1, 1], range="L1"),
                                               "SC000002": dict(lines=[2, 2], range="L2")})
        self.init(TWO, "全部两集", units(1, 2))
        data = state.read(self.path)
        stored = state.read(self.root / data["state_file"])
        stored["decisions"].append(user_decision("stop", "authorization", "withdrawn",
                                                 dict(project="demo", workline="main", unit="EP0002")))
        script = state.read_script(self.root, data)
        with self.assertRaises(state.Error):
            project.source_view(data, stored, "main", script, "P10")
        allowed = project.source_view(data, stored, "main", script, "P10", "EP0001")
        self.assertEqual([s["first_line"] for s in allowed["utterances"]], [4])

    def test_spaced_neighbor_cannot_extend_grant(self):
        for marker in ("第 3 集", "第　三　集", "第３集", "EP 0003", "ep03"):
            with self.subTest(marker=marker):
                text = SCRIPT.replace("第三集", marker)
                with self.assertRaises(state.Error):
                    locate("全部两集", text)
                self.assertEqual(locate("第二集", text, units(2))[:2], (5, 6))
                self.assertEqual(locate("全部三集", text, units(1, 2, 3))[2]["EP0003"], [7, 9])
