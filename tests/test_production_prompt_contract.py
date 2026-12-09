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

    def test_p10_archive_contract_is_phase_owned_and_reused(self):
        skill = self.read(".agents/skills/visual-asset-prompt-design/SKILL.md")
        delivery = self.read(".agents/skills/visual-asset-prompt-design/references/image-prompt-delivery.md")
        self.assertIn("N2D-P10-M01 §1.5", skill)
        for term in ("P10-视觉资产/", "asset_inventory", "asset_supplement",
                     "owner_task", "shared_with_ranges", "project query", "project affected",
                     "不得写入P0初始化配置", "不得另建一份可编辑的资产总表"):
            self.assertIn(term, delivery)
        for task in ("N2D-P10-T01", "N2D-P10-T03", "N2D-P10-T04", "N2D-P10-T05"):
            start = skill.index("<!-- " + task + " -->")
            next_anchor = skill.find("<!-- N2D-P10-T", start + 8)
            section = skill[start: next_anchor if next_anchor >= 0 else len(skill)]
            self.assertIn("P10资产", section)

    def test_p11_archive_contract_preserves_storyboard_as_single_source(self):
        skill = self.read(".agents/skills/storyboard-development/SKILL.md")
        template = self.read(".agents/skills/storyboard-development/references/storyboard-and-state-templates.md")
        for term in ("P11自主选择", "N2D-P11-T04", "P10资产", "canonical", "range"):
            self.assertIn(term, skill)
        for term in ("完整文字分镜", "kind=storyboard", "uses", "source_refs",
                     "projection_ref", "镜头", "面板", "不得另建独立镜头台账",
                     "故事板图像/预演附件", "compile preview", "未经明确确认"):
            self.assertIn(term, template)

    def test_p11_directing_references_are_wired(self):
        skill = self.read(".agents/skills/storyboard-development/SKILL.md")
        for ref in ("blocking-and-spatial-design.md", "acting-and-action-design.md", "cinematic-shot-design.md"):
            self.assertIn(ref, skill)
            self.assertTrue((ROOT / ".agents/skills/storyboard-development/references" / ref).is_file())

    def test_p12_shared_reference_method_and_asset_roles(self):
        skill = self.read(".agents/skills/shot-prompt-design/SKILL.md")
        previs = self.read(".agents/skills/shot-prompt-design/references/storyboard-previsualization.md")
        guide = self.read(".agents/skills/shot-prompt-design/references/model-adapters.md")
        wiring = self.read(".agents/skills/shot-prompt-design/references/reference-asset-mapping.md")
        self.assertIn("全能素材参考", skill)
        for term in ("图片、视频、音频", "参考", "视频修改、延续"):
            self.assertIn(term, guide)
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
        model = self.read(root + "model-adapters.md")
        audio = self.read(root + "audio-and-dialogue-sync.md")
        qc = self.read(root + "prompt-quality-review.md")
        continuity = self.read(root + "segment-continuity-and-editing.md")
        for term in ("图片、视频、音频", "身份、空间、动作、运镜或声音", "max_duration_seconds"):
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

    def test_p12_uses_shared_capacity_without_fixed_duration_advice(self):
        root = ".agents/skills/shot-prompt-design/references/"
        model = self.read(root + "model-adapters.md")
        planning = self.read(root + "generation-segment-planning.md")
        for field in ("reference_types", "max_reference_counts", "max_duration_seconds",
                      "max_total_references", "max_text_characters"):
            self.assertIn(field, model)
        self.assertNotIn("25–30秒", planning)
        self.assertIn("实际使用量由创作需求决定", model)

    def test_p12_segment_state_continuity_has_one_rule_owner(self):
        root = ".agents/skills/shot-prompt-design/references/"
        planning = self.read(root + "generation-segment-planning.md")
        template = self.read(root + "video-prompt-template.md")
        continuity = self.read(root + "segment-continuity-and-editing.md")
        self.assertIn("状态连续性规则", planning)
        self.assertIn("按 N2D-P12-M06 执行", planning)
        self.assertIn("按 N2D-P12-M06 执行", template)
        self.assertIn("段首正向复述真实初态", continuity)
        self.assertNotIn("段首只写00:00真实存在的世界状态", planning)
        self.assertNotIn("段首只写00:00净初态", continuity)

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
        self.assertIn("model_adapter", skill)
        for name in ("model-adapters.md", "generation-segment-planning.md", "reference-asset-mapping.md",
                     "storyboard-previsualization.md", "video-prompt-template.md",
                     "segment-continuity-and-editing.md", "audio-and-dialogue-sync.md",
                     "prompt-quality-review.md"):
            self.assertTrue((ROOT / ".agents/skills/shot-prompt-design/references" / name).is_file())

    def test_p12_reference_method_supports_planned_media(self):
        skill = self.read(".agents/skills/shot-prompt-design/SKILL.md")
        guide = self.read(".agents/skills/shot-prompt-design/references/model-adapters.md")
        self.assertNotIn("纯文字提示词，不使用首尾帧图片", skill)
        self.assertNotIn("不使用首帧图片或尾帧图片作为视频生成输入", guide)
        self.assertIn("每份素材承担明确的", guide)

    def test_p13_audio_reference_is_wired(self):
        skill = self.read(".agents/skills/audio-editing-design/SKILL.md")
        ref = "voice-sound-music-editing.md"
        self.assertIn(ref, skill)
        self.assertTrue((ROOT / ".agents/skills/audio-editing-design/references" / ref).is_file())

    def test_i05_p11_sound_intent_is_optional_and_remains_in_existing_shot_field(self):
        template = self.read(".agents/skills/storyboard-development/references/storyboard-and-state-templates.md")
        section_start = template.index("#### 声音意图的按需表达")
        section_end = template.index("### 状态事件模板", section_start)
        section = template[section_start:section_end]
        self.assertIn("沿用逐镜主模板中的现有字段，不另增列", section)
        self.assertIn("普通镜头不必逐项填写", section)
        for term in ("声源与可见性", "空间关系", "移动与听者反应",
                     "物理反馈", "环境连续性与声桥"):
            self.assertIn(term, section)
        self.assertIn("不编写完整后期音轨或混音方案", section)
        self.assertIn("不虚构敲门声", section)

    def test_i05_p13_cue_sheet_is_optional_and_separates_execution_evidence(self):
        source = self.read(".agents/skills/audio-editing-design/references/voice-sound-music-editing.md")
        start = source.index("### 可选：BGM Cue Sheet")
        end = source.index("<!-- N2D-P13-M04 -->", start)
        section = source[start:end]
        for term in ("不是每个项目、每场戏或每个镜头的必交表",
                     "p12_audio_refs", "relation_to_p12", "planned_in_out",
                     "time_basis", "actual_in_out", "search_terms",
                     "selection_filters", "original_music_prompt",
                     "rights_source / rights_status", "audio_asset_status",
                     "review_status", "audio_review_evidence"):
            self.assertIn(term, section)
        self.assertIn("不把P12原始声音事件复制进Cue Sheet", section)
        self.assertIn("未创建Cue时不要求空记录", section)
        self.assertIn("机械检查仅核对声明与引用，不代替证据真实性", section)

    def test_i05_p14_sound_review_is_reference_only_and_evidence_bounded(self):
        source = self.read(".agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md")
        start = source.index("### 5.1 跨阶段声音与剪辑终审")
        end = source.index("## 6. 验收结果分级", start)
        section = source[start:end]
        for term in ("N2D-P11-M07", "N2D-P12-M07", "N2D-P13-M01",
                     "N2D-P13-M02", "N2D-P13-M03", "N2D-P13-M04",
                     "来源与唯一归属", "去重与替代", "时间依据",
                     "音频素材状态", "审查状态", "版权证据"):
            self.assertIn(term, section)
        self.assertIn("P14只给出引用完整性和证据充分性结论", section)
        self.assertIn("不代替专业音频制作、实际听审或法律判断", section)
        self.assertIn("不创建P14自己的声音状态台账", source)

    def test_i05_cross_stage_sound_acceptance_fixture_covers_p12_p13_cue_and_p14(self):
        integration = self.read("tests/test_n2d_p12_integration.py")
        start = integration.index("    def test_p14_package_consumes_all_production_source_families(self):")
        end = integration.index("    def test_image_cli_project_reference_and_output_protection", start)
        section = integration[start:end]
        for term in ("N2D-RECORD", "generation_segment", "sound_event",
                     "bgm_cue", "compile_video", "compile_audio",
                     "compile", "CUE-001", "NOT_ACCEPTED", "NEEDS_REVIEW"):
            self.assertIn(term, section)
        self.assertIn("A-P11-STORYBOARD", self.read("tests/test_n2d_p12_integration.py"))
    def test_p14_assembly_review_reference_is_wired(self):
        skill = self.read(".agents/skills/ai-production-prompt-development/SKILL.md")
        ref = "prompt-assembly-and-review.md"
        self.assertIn(ref, skill)
        self.assertTrue((ROOT / ".agents/skills/ai-production-prompt-development/references" / ref).is_file())



if __name__ == "__main__":
    unittest.main()
