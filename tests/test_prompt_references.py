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
