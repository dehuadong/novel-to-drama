import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register explicit production specialist module paths.
from production_templates import compile_template


class ResourceVersionTests(unittest.TestCase):
    def test_image_resource_pins(self):
        meta = compile_template("PROP-1")
        payload = {"schema_version": 1, "template_id": "PROP-1",
                   "values": {s["name"]: "素瓷杯" for s in meta["slots"] if s["required"]},
                   "template_sha256": meta["sha256"]}
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.json"
            output = Path(directory) / "output.json"
            def run():
                source.write_text(json.dumps(payload), encoding="utf-8")
                return subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"),
                    "compile", "image", "--input", str(source), "--output", str(output)],
                    capture_output=True, text=True)
            proc = run()
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            saved = output.read_bytes()
            self.assertEqual(json.loads(saved)["input_versions"]["resources"][0]["sha256"], meta["sha256"])
            payload["template_sha256"] = "0" * 64
            proc = run()
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("STALE_TEMPLATE_VERSION", proc.stdout)
            diag, = json.loads(proc.stdout)["diagnostics"]
            self.assertEqual(diag["actual"], "0" * 64)
            self.assertEqual(diag["limit"], meta["sha256"])
            self.assertIn("compile image", diag["required_method"])
            self.assertEqual(output.read_bytes(), saved)
            payload["template_sha256"] = meta["sha256"]
            card_path = next(iter(sorted((ROOT / ".agents/skills/visual-asset-prompt-design/references").glob("style-card-*.json"))))
            card = json.loads(card_path.read_text(encoding="utf-8"))
            payload["style_ref"] = {"id": card["id"], "version": card["version"]}
            proc = run()
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            saved = output.read_bytes()
            style = json.loads(saved)["input_versions"]["resources"][1]
            self.assertEqual(style["version"], card["version"])
            payload["style_ref"]["sha256"] = "0" * 64
            proc = run()
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("STALE_STYLE_VERSION", proc.stdout)
            self.assertEqual(output.read_bytes(), saved)
            payload["style_ref"] = {"id": card["id"], "version": "nonexistent-version"}
            proc = run()
            self.assertIn("STALE_STYLE_VERSION", proc.stdout)
            self.assertEqual(output.read_bytes(), saved)
