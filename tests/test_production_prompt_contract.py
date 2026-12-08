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
        wiring = self.read(".agents/skills/shot-prompt-design/references/reference-asset-mapping.md")
        self.assertIn("生成模式边界", skill)
        for mode in ("文生视频", "全能参考", "首帧", "尾帧", "视频编辑", "视频延长"):
            self.assertIn(mode, guide)
        for modality in ("人物图片", "场景图片", "道具图片", "特效图片", "动作视频", "运镜视频", "音频", "故事板图"):
            self.assertIn(modality, wiring)
        for field in ("控制范围", "不自动控制", "职责", "待生成", "待核验"):
            self.assertIn(field, wiring)
        self.assertIn("全能参考", previs)
        self.assertIn("首帧", previs)
        self.assertIn("尾帧", previs)
        self.assertIn("不要求实际生成图像、视频或音频", skill)
        self.assertIn("不得虚构真实文件", wiring)
        self.assertIn("record_id?（可选）", wiring)
        self.assertIn("selector?（可选）", wiring)

    def test_p12_professional_modules_cover_research_complements(self):
        root = ".agents/skills/shot-prompt-design/references/"
        model = self.read(root + "seedance-25-text-video-prompts.md")
        audio = self.read(root + "audio-and-dialogue-sync.md")
        qc = self.read(root + "prompt-quality-review.md")
        continuity = self.read(root + "segment-continuity-and-editing.md")
        for term in ("图片、视频、音频多模态参考", "白模", "运动参考", "2026-12-06"):
            self.assertIn(term, model)
        self.assertIn("三层候选优先关系", audio)
        self.assertIn("自然语义分句", audio)
        self.assertIn("音色的稳定继承不等于每场语气恒定", audio)
        self.assertIn("状态事件的生效区间", continuity)
        self.assertIn("事实冲突与责任路由", continuity)
        for term in ("真长镜", "隐藏缝长镜", "常规剪辑", "混合策略", "反应前切", "状态事件的生效区间", "事实冲突与责任路由"):
            self.assertIn(term, continuity)
        for text in (model, audio, qc, continuity):
            self.assertNotIn(r"\n", text)
        for term in ("其他作品名称", "示例人物/道具", "旧模型", "后台管理码", "单场临时状态", "不采用固定6字/秒", "不得强制R1/R2/R3互斥"):
            self.assertIn(term, qc)

    def test_p12_uses_seedance_official_sources_only_and_keeps_duration_advisory(self):
        root = ".agents/skills/shot-prompt-design/references/"
        model = self.read(root + "model-adapters.md")
        adapter = self.read(root + "seedance-25-text-video-prompts.md")
        planning = self.read(root + "generation-segment-planning.md")
        research = self.read("docs/research/P12-video-prompt-design-research.md")
        for text in (model, adapter, planning, research):
            self.assertNotIn("Runway", text)
            self.assertNotIn("BytePlus", text)
        self.assertIn("Seedance 官方发布", adapter)
        self.assertIn("25–30秒是可参考的创作组织建议", adapter)
        self.assertIn("不设硬下限", adapter)
        self.assertIn("不设硬下限", adapter)

    def test_p12_quality_gate_preserves_research_severity(self):
        qc = self.read(".agents/skills/shot-prompt-design/references/prompt-quality-review.md")
        for term in ("缺少任务必需的对应资产引用", "虚构实际槽位", "图像核验"):
            self.assertIn(term, qc)
        for term in ("以空镜替代剧情", "缺少完成当前叙事所必需的可见信息"):
            self.assertIn(term, qc)

    def test_p12_skill_entry_routes_all_eight_full_module_anchors(self):
        skill = self.read(".agents/skills/shot-prompt-design/SKILL.md")
        for n in range(1, 9):
            self.assertIn(f"N2D-P12-M{n:02d}", skill)
        self.assertIn("N2D-P12-ADAPTER-SEEDANCE25", skill)
        for name in ("model-adapters.md", "generation-segment-planning.md", "reference-asset-mapping.md",
                     "storyboard-previsualization.md", "video-prompt-template.md",
                     "segment-continuity-and-editing.md", "audio-and-dialogue-sync.md",
                     "prompt-quality-review.md", "seedance-25-text-video-prompts.md"):
            self.assertTrue((ROOT / ".agents/skills/shot-prompt-design/references" / name).is_file())

    def test_p12_does_not_force_text_only_or_ban_supported_frame_modes(self):
        skill = self.read(".agents/skills/shot-prompt-design/SKILL.md")
        guide = self.read(".agents/skills/shot-prompt-design/references/seedance-25-text-video-prompts.md")
        self.assertNotIn("纯文字提示词，不使用首尾帧图片", skill)
        self.assertNotIn("不使用首帧图片或尾帧图片作为视频生成输入", guide)
        self.assertIn("只有用户明确提出切换任务模式时", guide)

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

    def test_project_model_selection_stays_out_of_generic_skills(self):
        brief = self.read("projects/san-sui-ping-yao/00-project/project-brief.md")
        self.assertIn("Seedance 2.5", brief)
        self.assertIn("指定使用全能参考（R2V）模式", brief)
        self.assertIn("首帧/首尾帧", brief)
        generic_paths = (
            ".agents/skills/shot-prompt-design/SKILL.md",
            ".agents/skills/shot-prompt-design/references/model-adapters.md",
            ".agents/skills/shot-prompt-design/references/seedance-25-text-video-prompts.md",
            ".agents/skills/ai-production-prompt-development/SKILL.md",
            ".agents/skills/ancient-text-to-drama/references/workflow-anchors.md",
        )
        for path in generic_paths:
            text = self.read(path)
            self.assertNotIn("当前项目已选 Seedance", text, path)
            self.assertNotIn("本项目默认使用Seedance", text, path)
        self.assertNotIn("Seedance 2.5", self.read(generic_paths[4]))
        self.assertIn("只有项目明确选用 Seedance 2.5 时才调用本文件", self.read(generic_paths[2]))


if __name__ == "__main__":
    unittest.main()
