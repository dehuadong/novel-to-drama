import unittest
from n2d_core import ConfigError
from n2d_project import build_graph


def row(ident, relations=()):
    return {"id": ident, "kind": "asset", "scope": {"project": "demo", "workline": "a"},
            "source_locator": {"artifact_id": ident}, "payload": {"relations": list(relations)}}


def relation(target, role):
    return {"role": role, "to": {"scope": {"project": "demo", "workline": "a"},
                                 "artifact_id": target, "revision": "r1", "record_id": target}}


class BuildRelationTests(unittest.TestCase):
    def test_only_build_edges_propagate(self):
        rows = [row("P12", [relation("P13", "fact_reference")]),
                row("P13", [relation("P12", "build_dependency")]),
                row("review", [relation("P13", "review_baseline")])]
        graph = build_graph(rows, "demo", [])
        self.assertEqual(graph[("a", "P12")], set())
        self.assertEqual(graph[("a", "P13")], {("a", "P12")})
        self.assertEqual(graph[("a", "review")], set())

    def test_build_cycle_rejected(self):
        rows = [row("A", [relation("B", "build_dependency")]),
                row("B", [relation("A", "build_dependency")])]
        with self.assertRaises(ConfigError) as exc:
            build_graph(rows, "demo", [])
        self.assertEqual(exc.exception.code, "BUILD_DEPENDENCY_CYCLE")

    def test_missing_build_target_reported(self):
        diagnostics = []
        graph = build_graph([row("A", [relation("B", "build_dependency")])], "demo", diagnostics)
        self.assertEqual(graph[("a", "A")], set())
        self.assertEqual(diagnostics[0]["code"], "UNRESOLVED_REFERENCE")
