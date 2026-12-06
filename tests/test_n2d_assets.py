import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts/n2d.py"


class ProjectAssetTests(unittest.TestCase):
    def test_scoped_queries(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "项目配置.json"
            config.write_text(json.dumps({"schema_version": 1, "project_id": "demo", "title": "Demo", "root": ".",
                "parts": {"production": {"state_path": "state.json"}},
                "inputs": {"script_ref": {"path": "script.md", "revision": "1"}}}), encoding="utf-8")
            (root / "script.md").write_text("甲将玉佩交给乙。", encoding="utf-8")
            artifacts = []
            for i, line, shared, kind in [(1, "A", [], "asset_inventory"), (2, "B", [], "asset_inventory"),
                                          (3, "B", ["A"], "asset_supplement")]:
                path = f"asset{i}.md"
                record = {"id": f"P-{i}", "kind": "asset", "aliases": ["玉佩"], "scene_refs": ["S1"]}
                (root / path).write_text(f"<!-- N2D-RECORD: P-{i} -->\n\n```json\n"+json.dumps(record)+"\n```\n", encoding="utf-8")
                artifacts.append({"artifact_id": f"A{i}", "path": path, "revision": "1", "kind": kind,
                                  "workline": line, "shared_with": shared})
            (root / "state.json").write_text(json.dumps({"project_id": "demo", "part": "production", "artifacts": artifacts}), encoding="utf-8")
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            def call(action, *args):
                proc = subprocess.run([sys.executable, str(CLI), "project", action, "--config", str(config),
                                       "--workline", "A", *args], capture_output=True, text=True)
                return proc.returncode, json.loads(proc.stdout)
            code, result = call("query", "--kind", "alias", "--id", "玉佩")
            self.assertEqual(code, 2)
            self.assertEqual({r["id"] for r in result["result"]["records"]}, {"P-1", "P-3"})
            self.assertIn("AMBIGUOUS_MATCH", [d["code"] for d in result["diagnostics"]])
            code, result = call("context")
            self.assertEqual(code, 0)
            self.assertEqual(result["result"]["script"]["content"], "甲将玉佩交给乙。")
            code, result = call("query", "--kind", "asset", "--id", "P-2")
            self.assertEqual(code, 2)
            self.assertEqual(result["result"]["records"], [])
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})
            (root / "asset1.md").write_text("# legacy combined heading", encoding="utf-8")
            code, result = call("query", "--kind", "asset")
            self.assertEqual(code, 2)
            self.assertIn("UNINDEXED_SOURCE", [d["code"] for d in result["diagnostics"]])


if __name__ == "__main__":
    unittest.main()
