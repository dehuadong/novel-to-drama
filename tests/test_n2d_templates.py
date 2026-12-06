import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = ("CHAR-8", "CHAR-4", "SCENE-MASTER", "SCENE-5", "PROP-1",
       "PROP-4", "GROUP-3", "WHITE-EMPTY", "WHITE-BLOCK")


class TemplateTests(unittest.TestCase):
    def call(self, *args):
        p = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"),
                            "template", *args], capture_output=True, text=True, encoding="utf-8")
        return p.returncode, json.loads(p.stdout)

    def test_all_templates(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "values.json"
            for key in IDS:
                with self.subTest(template=key):
                    code, data = self.call(key)
                    self.assertEqual(code, 0, data)
                    slots = data["result"]["slots"]
                    self.assertTrue(slots)
                    values = {s["name"]: "测试事实" + str(i) for i, s in enumerate(slots) if s["required"]}
                    path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
                    code, out = self.call(key, "--input", str(path))
                    self.assertEqual(code, 0, out)
                    prompt = out["result"]["prompt"]
                    self.assertNotIn("〔", prompt)
                    self.assertNotIn("〕", prompt)
                    self.assertEqual(out["result"]["semantic_status"], "NEEDS_REVIEW")
                    self.assertEqual(out["result"]["sha256"], data["result"]["sha256"])
                    self.assertEqual(self.call(key, "--input", str(path))[1], out)
                    for value in values.values():
                        self.assertIn(value, prompt)
                    values["unknown"] = "invalid"
                    path.write_text(json.dumps(values), encoding="utf-8")
                    self.assertEqual(self.call(key, "--input", str(path))[0], 1)
                    del values["unknown"]
                    del values[next(iter(values))]
                    path.write_text(json.dumps(values), encoding="utf-8")
                    self.assertEqual(self.call(key, "--input", str(path))[0], 1)

    def test_unknown_template(self):
        self.assertEqual(self.call("NOT-A-TEMPLATE")[0], 1)


if __name__ == "__main__":
    unittest.main()
