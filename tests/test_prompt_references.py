import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from n2d_validation import check_prompt_references


class PromptReferences(unittest.TestCase):
    def test_planned_reference(self):
        ref = {"asset": "room", "role": "geometry", "status": "planned"}
        self.assertTrue(all(c["status"] == "PASS" for c in check_prompt_references("空间布局参考[REF:room]", [ref])))
        for prompt, refs in [("参考[REF:unknown]", [ref]), ("〔场景〕", [ref]),
                             ("参考[REF:room]", [{**ref, "slot": "@image1"}])]:
            self.assertIn("FAIL", {c["status"] for c in check_prompt_references(prompt, refs)})
    def test_no_reference(self):
        self.assertTrue(all(c["status"] == "PASS" for c in check_prompt_references("完整文字空间描述", [])))

    def test_public_cli_all_nine_examples(self):
        import json
        import subprocess
        import tempfile
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "tests/fixtures/p10_prompt_examples.json").read_text(encoding="utf-8"))["cases"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "record.json"
            def invoke(record, code, status):
                path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
                run = subprocess.run([sys.executable, str(root / "scripts/n2d.py"), "prompt-check", "--input", str(path)], capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stdout + run.stderr)
                result = json.loads(run.stdout)
                self.assertEqual(result["status"], status)
                return result
            for case in cases:
                with self.subTest(template=case["template"]):
                    record = {k: case[k] for k in ("prompt", "references")}
                    result = invoke(record, 0, "OK")
                    self.assertEqual(result["result"]["media_readiness"], "NOT_APPLICABLE")
                    if record["references"]:
                        ref = record["references"][0]["asset"]
                        invoke({**record, "prompt": record["prompt"] + " [REF:" + ref + "]"}, 0, "OK")
            invoke({"prompt": "参考[REF:missing]", "references": []}, 1, "ERROR")
            invoke({"prompt": "〔未填变量〕", "references": []}, 1, "ERROR")
            invoke({"prompt": "空间参考[REF:room]", "references": [{"asset": "room", "role": "geometry", "status": "planned", "slot": "@image1"}]}, 1, "ERROR")
