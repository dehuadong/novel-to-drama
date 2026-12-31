import re, sys, unittest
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

    def test_assembled_contract_separates_header_checks_from_professional_review(self):
        section = resource("production-delivery-contract")["content"].split("制作产物文档头（人读）")[1]
        section = section.split("\n## ")[0]
        self.assertNotIn("机械检查词项", section)
        for field in ("类型信息", "专业审查", "覆盖范围", "盲区", "实际采用", "复验"):
            self.assertIn(field, section)
        for category in ("inventory", "style.md", "出图稿", "白模目标", "场分镜", "面板与预演附件",
                         "专业审查", "UNIT-video.md", "UNIT-wiring.md", "UNIT-previs.md",
                         "voice-profiles.md", "UNIT-audio.md", "delivery.md", "review.md"):
            self.assertIn(category, section)

    def test_each_production_stage_skill_points_to_the_shared_header_contract(self):
        for skill in ("visual-asset-prompt-design", "storyboard-development", "shot-prompt-design",
                      "audio-editing-design", "ai-production-prompt-development"):
            text = (ROOT / ".agents/skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                self.assertIn("正式产物文档头", text)
                self.assertIn("p0-production-contract.md", text)

    def test_runtime_skill_package_has_no_development_batch_metadata(self):
        patterns = [
            re.compile(r"(?<![A-Za-z0-9])I0\d(?![0-9A-Za-z])"),
            re.compile(r"docs/implementation|tests/"),
            re.compile(r"#(?:690|712|723|738|740)(?![0-9])"),
            re.compile(r"§(?:3\.2\.1|4\.3|5\.1|5\.3|6\.1|12)(?![0-9])"),
        ]
        for path in sorted((ROOT / ".agents/skills").rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".py", ".json"):
                continue
            for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if "指南 §" in line:  # external model guide citations are not development labels
                    continue
                for pattern in patterns:
                    found = pattern.search(line)
                    self.assertIsNone(found, "%s:%d has development metadata %r" %
                                      (path.relative_to(ROOT), line_number, found.group(0) if found else None))


if __name__ == "__main__":
    unittest.main()
