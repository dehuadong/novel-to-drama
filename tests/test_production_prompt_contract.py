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

    def test_p12_previs_is_not_video_start_or_end_frame_input(self):
        skill = self.read(".agents/skills/shot-prompt-design/SKILL.md")
        previs = self.read(".agents/skills/shot-prompt-design/references/storyboard-previsualization.md")
        video = self.read(".agents/skills/shot-prompt-design/references/seedance-25-text-video-prompts.md")
        self.assertIn("Seedance 2.5", skill)
        self.assertIn("不使用首帧/尾帧图片", skill)
        self.assertIn("不是Seedance 2.5视频生成的首帧/尾帧输入", previs)
        self.assertIn("不使用首帧图片或尾帧图片", video)
        self.assertIn("连续动作", video)
        self.assertNotIn("参考首帧/尾帧图", skill)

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

    def test_project_brief_records_seedance_profile(self):
        brief = self.read("projects/san-sui-ping-yao/00-project/project-brief.md")
        self.assertIn("Seedance 2.5", brief)
        self.assertIn("不使用首帧/尾帧图片", brief)


if __name__ == "__main__":
    unittest.main()
