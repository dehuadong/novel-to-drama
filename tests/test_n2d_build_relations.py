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

    def test_selector_overlap_conservative(self):
        from n2d_project import selector_overlap
        def field(*path):
            return {"kind": "field", "path": list(path)}
        change = field("appearance", "face")
        self.assertTrue(selector_overlap(change, [field("appearance")]))
        self.assertTrue(selector_overlap(change, [field("appearance", "face", "shape")]))
        self.assertFalse(selector_overlap(change, [field("costume")]))
        self.assertTrue(selector_overlap(change, [field("costume"), None]))
        self.assertTrue(selector_overlap(None, [field("costume")]))
        self.assertTrue(selector_overlap({"kind": "anchor", "id": "A"}, [field("costume")]))

    def test_build_edge_selector_collection(self):
        rel = relation("A", "build_dependency")
        rel["to"]["selector"] = {"kind": "field", "path": ["appearance"]}
        edges = {}
        graph = build_graph([row("A"), row("B", [rel])], "demo", [], edges)
        self.assertEqual(graph[("a", "B")], {("a", "A")})
        self.assertEqual(edges[(("a", "B"), ("a", "A"))], [rel["to"]["selector"]])

    def test_cli_selector_propagation(self):
        import json
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "config.json"
            config.write_text(json.dumps({"schema_version": 1, "project_id": "demo", "title": "Demo",
                "root": ".", "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.md", "revision": "r1"}}}), encoding="utf-8")
            (root / "script.md").write_text("Synthetic.", encoding="utf-8")
            artifacts = []
            for ident, target, field in [("A", None, None), ("S1", "A", "appearance"),
                                         ("S2", "A", "costume"), ("S3", "A", None),
                                         ("D", "S1", "other")]:
                payload = {"id": ident, "kind": "asset", "scope": {"project": "demo", "workline": "a"}}
                if target:
                    rel = relation(target, "build_dependency")
                    if field:
                        rel["to"]["selector"] = {"kind": "field", "path": [field]}
                    payload["relations"] = [rel]
                name = ident + ".md"
                (root / name).write_text("<!-- N2D-RECORD: " + ident + " -->\n\n" +
                    "```json\n" + json.dumps(payload) + "\n```\n", encoding="utf-8")
                artifacts.append({"artifact_id": ident, "path": name, "revision": "r1",
                                  "kind": "asset_inventory", "workline": "a"})
            (root / "state.json").write_text(json.dumps({"project_id": "demo", "part": "production",
                                                         "artifacts": artifacts}), encoding="utf-8")
            change = root / "change.json"
            def run(selector):
                payload = {"artifact_id": "A", "revision": "r0", "sha256": "0" * 64}
                if selector is not None:
                    payload["selector"] = selector
                change.write_text(json.dumps(payload), encoding="utf-8")
                proc = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "scripts/n2d.py"),
                    "project", "affected", "--config", str(config), "--workline", "a", "--input", str(change)],
                    capture_output=True, text=True)
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                return {r["id"] for r in json.loads(proc.stdout)["result"]["records"]}
            self.assertEqual(run({"kind": "field", "path": ["appearance"]}), {"A", "S1", "S3", "D"})
            self.assertEqual(run(None), {"A", "S1", "S2", "S3", "D"})

    def test_script_consumed_versions_propagate(self):
        from unittest.mock import patch
        from n2d_project import affected
        current = {"revision": "r2", "sha256": "2" * 64}
        a = row("A")
        b = row("B", [relation("A", "build_dependency")])
        c = row("C")
        for item, revision, digest in [(a, "r1", "1"), (c, "r2", "2")]:
            item["payload"]["uses"] = [{"scope": {"project": "demo"},
                "artifact_id": "script-input", "record_id": "SCRIPT",
                "revision": revision, "sha256": digest * 64}]
        with patch("n2d_project.records", return_value=({"project_id": "demo"}, None, [a, b, c], [])), patch("n2d_project.read_script", return_value=current):
            result = affected("config", "a", "script-input", "r2", "2" * 64)
        self.assertEqual({item["id"] for item in result["records"]}, {"A", "B"})
        self.assertEqual(a["payload"]["uses"][0]["revision"], "r1")

    def test_script_impact_unverified_and_same_revision_changed_content(self):
        from unittest.mock import patch
        from n2d_project import affected
        a = row("A")
        ref = {"scope": {"project": "demo"}, "artifact_id": "script-input",
               "revision": "r1", "sha256": "1" * 64}
        a["payload"]["relations"] = [{"role": "build_dependency", "to": ref}]
        current = {"revision": "r1", "sha256": "2" * 64}
        with patch("n2d_project.records", return_value=({"project_id": "demo"}, None, [a], [])):
            with patch("n2d_project.read_script", return_value=current):
                result = affected("config", "a", "script-input", "r1", "2" * 64)
                self.assertEqual([r["id"] for r in result["records"]], ["A"])
                self.assertNotIn("SCRIPT_DEPENDENCY_COVERAGE_UNVERIFIED", [d["code"] for d in result["diagnostics"]])
                del ref["sha256"]
                result = affected("config", "a", "script-input", "r1", "2" * 64)
                self.assertIn("SCRIPT_BASELINE_UNVERIFIED", [d["code"] for d in result["diagnostics"]])
                a["payload"]["relations"] = []
                result = affected("config", "a", "script-input", "r1", "2" * 64)
                self.assertIn("SCRIPT_DEPENDENCY_COVERAGE_UNVERIFIED", [d["code"] for d in result["diagnostics"]])
            with patch("n2d_project.read_script", side_effect=ConfigError("SCRIPT_NOT_FOUND", "missing")):
                result = affected("config", "a", "script-input", "r1", "2" * 64)
                self.assertIn("SCRIPT_SOURCE_UNVERIFIED", [d["code"] for d in result["diagnostics"]])

    def test_script_affected_cli_read_only(self):
        import hashlib
        import json
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "config.json"
            script = root / "script.md"
            script.write_text("new script", encoding="utf-8")
            digest = hashlib.sha256(script.read_bytes()).hexdigest()
            config.write_text(json.dumps({"schema_version": 1, "project_id": "demo", "title": "Demo",
                "root": ".", "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.md", "revision": "r2"}}}), encoding="utf-8")
            payload = {"id": "A", "kind": "asset", "uses": [{"scope": {"project": "demo"},
                "artifact_id": "script-input", "record_id": "SCRIPT", "revision": "r1", "sha256": "1" * 64}]}
            asset = root / "asset.md"
            asset.write_text("<!-- N2D-RECORD: A -->\n\n" + "```json\n" + json.dumps(payload) + "\n```\n", encoding="utf-8")
            state = root / "state.json"
            state.write_text(json.dumps({"project_id": "demo", "part": "production", "artifacts": [
                {"artifact_id": "assets", "path": "asset.md", "revision": "r1", "kind": "asset_inventory", "workline": "a"}]}), encoding="utf-8")
            change = root / "change.json"
            change.write_text(json.dumps({"scope": {"project": "demo"}, "artifact_id": "script-input",
                "revision": "r2", "sha256": digest}), encoding="utf-8")
            before = {p: p.read_bytes() for p in root.iterdir()}
            proc = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "scripts/n2d.py"),
                "project", "affected", "--config", str(config), "--workline", "a", "--input", str(change)],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
            self.assertEqual([r["id"] for r in json.loads(proc.stdout)["result"]["records"]], ["A"])
            self.assertEqual(before, {p: p.read_bytes() for p in root.iterdir()})
