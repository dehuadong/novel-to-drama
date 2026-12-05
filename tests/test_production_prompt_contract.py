from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProductionPromptSkillContractTests(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_p10_visual_asset_references_are_wired(self):
        skill = self.read(".agents/skills/visual-asset-prompt-design/SKILL.md")
        for ref in ("visual-style-and-character-assets.md", "scene-prop-vfx-assets.md"):
            self.assertIn(ref, skill)
            self.assertTrue((ROOT / ".agents/skills/visual-asset-prompt-design/references" / ref).is_file())

    def test_p11_directing_references_are_wired(self):
        skill = self.read(".agents/skills/storyboard-development/SKILL.md")
        for ref in ("blocking-and-spatial-design.md", "acting-and-action-design.md", "cinematic-shot-design.md"):
            self.assertIn(ref, skill)
            self.assertTrue((ROOT / ".agents/skills/storyboard-development/references" / ref).is_file())

    def test_p12_seedance_omni_reference_modes_and_asset_roles(self):
        skill = self.read(".agents/skills/shot-prompt-design/SKILL.md")
        previs = self.read(".agents/skills/shot-prompt-design/references/storyboard-previsualization.md")
        guide = self.read(".agents/skills/shot-prompt-design/references/seedance-25-text-video-prompts.md")
        self.assertIn("指定生成模式", skill)
        for mode in ("文生视频", "全能参考", "首帧/首尾帧", "视频编辑", "视频延长"):
            self.assertIn(mode, guide)
        for modality in ("图片参考", "视频参考", "音频参考", "白模参考", "故事板参考"):
            self.assertIn(modality, guide)
        for field in ("继承范围", "排除项", "@图片1", "@视频1", "@音频1"):
            self.assertIn(field, guide)
        self.assertIn("不是天然的首帧/尾帧输入", previs)
        self.assertIn("全能参考", previs)
        self.assertIn("30张图片、10段视频和10段音频", guide)
        self.assertIn("不要求在本阶段实际生成", guide)

    def test_p12_does_not_force_text_only_or_ban_supported_frame_modes(self):
        skill = self.read(".agents/skills/shot-prompt-design/SKILL.md")
        guide = self.read(".agents/skills/shot-prompt-design/references/seedance-25-text-video-prompts.md")
        self.assertNotIn("纯文字提示词，不使用首尾帧图片", skill)
        self.assertNotIn("不使用首帧图片或尾帧图片作为视频生成输入", guide)
        self.assertIn("只有用户明确要求严格控制起止画面并确认改用该模式时", guide)

    def test_p13_audio_reference_is_wired(self):
        skill = self.read(".agents/skills/audio-editing-design/SKILL.md")
        ref = "voice-sound-music-editing.md"
        self.assertIn(ref, skill)
        self.assertTrue((ROOT / ".agents/skills/audio-editing-design/references" / ref).is_file())

    def test_p14_assembly_review_reference_is_wired(self):
        skill = self.read(".agents/skills/ai-production-prompt-development/SKILL.md")
        ref = "prompt-assembly-and-review.md"
        self.assertIn(ref, skill)
        self.assertTrue((ROOT / ".agents/skills/ai-production-prompt-development/references" / ref).is_file())

    def test_ci_is_limited_to_skill_and_tooling_development(self):
        workflow = self.read(".github/workflows/validate.yml")
        policy = self.read(".agents/skills/ancient-text-to-drama/references/phase-validation-spec.md")
        self.assertIn(".agents/skills/**", workflow)
        self.assertIn("scripts/**", workflow)
        self.assertIn("tests/**", workflow)
        self.assertNotIn("projects/**", workflow)
        self.assertNotIn("validate_project.py", workflow)
        self.assertNotIn("validate_artifacts.py", workflow)
        self.assertIn("P0—P14", policy)
        self.assertIn("不接入CI", policy)
        self.assertIn("手动运行", policy)

    def test_project_brief_records_seedance_profile(self):
        brief = self.read("projects/san-sui-ping-yao/00-project/project-brief.md")
        self.assertIn("Seedance 2.5", brief)
        self.assertIn("指定使用全能参考（R2V）模式", brief)
        self.assertIn("首帧/首尾帧", brief)


if __name__ == "__main__":
    unittest.main()
