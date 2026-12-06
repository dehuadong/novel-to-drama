import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/p10_prompt_examples.json"
TEMPLATES = ROOT / ".agents/skills/visual-asset-prompt-design/references/asset-image-layout-and-purity.md"


class P10PromptExamples(unittest.TestCase):
    def test_all_nine_templates_have_independent_examples(self):
        cases = json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]
        anchors = set(re.findall(r"<!-- (N2D-P10-TPL-[A-Z0-9-]+) -->", TEMPLATES.read_text(encoding="utf-8")))
        self.assertEqual(len(cases), 9)
        self.assertEqual({c["template"] for c in cases}, anchors)
        for case in cases:
            with self.subTest(template=case["template"]):
                prompt = case["prompt"]
                self.assertNotRegex(prompt, r"〔|〕|同上|N2D-|已提供|已上传")
                self.assertIn("生成", prompt)
                self.assertIn("3:2" if case["template"].endswith("CHAR-8") else "16:9", prompt)
                self.assertEqual(case["reference_status"], "planned")
                for ref in case["references"]:
                    self.assertEqual(ref["status"], "planned")
                    self.assertTrue(ref["role"])
                if "WHITE-" in case["template"]:
                    for phrase in ("正交轴测", "平行投影", "浅灰白", "无纹理"):
                        self.assertIn(phrase, prompt)
                if "CHAR-" in case["template"] or "PROP-" in case["template"]:
                    self.assertIn("纯灰无接缝背景", prompt)
                    self.assertIn("柔和均匀中性照明", prompt)

    def test_scene_shared_facts(self):
        cases = {c["template"]: c["prompt"] for c in json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]}
        for fact in ("南门至北侧桌案为主轴", "东墙一扇木格窗", "西墙一座木架", "午后东窗自然光"):
            for suffix in ("SCENE-MASTER", "SCENE-5"):
                self.assertIn(fact, cases["N2D-P10-TPL-" + suffix])
