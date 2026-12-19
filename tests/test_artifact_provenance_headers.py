import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
from production_resources import resource


class ArtifactProvenanceHeaderContractTests(unittest.TestCase):
    def test_shared_contract_is_assembled_and_names_typed_fields(self):
        content = resource("production-delivery-contract")["content"]
        self.assertIn("制作产物文档头（人读）", content)
        for phrase in ("权威源", "输入来源", "资产引用", "不写空栏", "可复制纯文本提示词块外",
                       "`visual-asset-prompt-design` style.md", "`storyboard-development` 场分镜", "`shot-prompt-design` UNIT-wiring.md",
                       "`audio-editing-design` voice-profiles.md", "`ai-production-prompt-development` delivery.md"):
            self.assertIn(phrase, content)

    def test_each_production_stage_skill_points_to_the_shared_header_contract(self):
        for skill in ("visual-asset-prompt-design", "storyboard-development", "shot-prompt-design",
                      "audio-editing-design", "ai-production-prompt-development"):
            text = (ROOT / ".agents/skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                self.assertIn("正式产物文档头", text)
                self.assertIn("p0-production-contract.md", text)


if __name__ == "__main__":
    unittest.main()