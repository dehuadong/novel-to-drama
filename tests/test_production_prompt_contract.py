import json
from pathlib import Path
from anchor_utils import has_anchor, location_count, section_by_anchor
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProductionPromptSkillContractTests(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_production_controller_defines_only_its_own_input_contract(self):
        controller = self.read(".agents/skills/storyboard-director/SKILL.md")
        for phase, skill in enumerate(("visual-asset-prompt-design", "storyboard-development",
                                       "shot-prompt-design", "audio-editing-design",
                                       "ai-production-prompt-development"), 10):
            rows = [line for line in controller.splitlines() if line.startswith(f"| P{phase} |")]
            self.assertEqual(len(rows), 1)
            self.assertIn(f"`{skill}`", rows[0].split("|")[2])
            self.assertIn(f"N2D-ENTRY-P{phase}", rows[0].split("|")[3])
        self.assertNotIn("`visual-asset-prompt-design`—`ai-production-prompt-development`", controller)
        for term in ("用户明确指定的剧本文件", "只读制作输入", "production-project.json", "production-state.json"):
            self.assertIn(term, controller)
        for term in ("P1—P9", "P9 accepted", "READY_FOR_HANDOFF", "screenplay-engine", "drama-director", "ancient-text-to-drama"):
            self.assertNotIn(term, controller)

    def test_production_controller_uses_registered_horizontal_routing_resources(self):
        controller = self.read(".agents/skills/storyboard-director/SKILL.md")
        routing = self.read(".agents/skills/storyboard-director/references/p11-horizontal-routing.md")
        workflow = self.read(".agents/skills/storyboard-director/references/production-workflow-anchors.md")
        registry = json.loads(self.read(".agents/skills/storyboard-director/references/resource-registry.json"))
        for rid, filename, anchor, source, evidence in (
            ("p11-horizontal-routing", "p11-horizontal-routing.md", "N2D-P11-HORIZONTAL-ROUTING",
             routing, "N2D-ENTRY-P11-DIR"),
            ("p11-horizontal-call-contract", "production-workflow-anchors.md", "N2D-P11-HORIZONTAL-CALL-CONTRACT",
             workflow, "professional_review"),
        ):
            path = f"references/{filename}"
            self.assertIn(f"{path}#{anchor}", controller)
            targets = [(row["path"], row["anchor"]) for row in registry["resources"] if row["id"] == rid]
            self.assertEqual(targets, [(f"storyboard-director/{path}", anchor)])
            self.assertIn(evidence, section_by_anchor(source, anchor))
        self.assertIn("director-narrative-design", controller.split("| P11 |", 1)[1].splitlines()[0])
        for skill in ("acting-performance-design", "cinematography-design", "scene-blocking-design",
                      "editing-and-transition-design", "fight-scene-director", "visual-effects-design", "director-narrative-design"):
            self.assertIn(skill, routing)

    def test_p10_visual_asset_references_are_wired(self):
        skill = self.read(".agents/skills/visual-asset-prompt-design/SKILL.md")
        for ref in ("visual-style-and-character-assets.md", "scene-prop-vfx-assets.md"):
            self.assertIn(ref, skill)
            self.assertTrue((ROOT / ".agents/skills/visual-asset-prompt-design/references" / ref).is_file())

    def test_p11_horizontal_specialists_and_shared_templates_are_wired(self):
        skill = self.read(".agents/skills/storyboard-development/SKILL.md")
        specialists = {
            "BLOCK": (".agents/skills/scene-blocking-design/SKILL.md", "N2D-ENTRY-P11-BLOCK"),
            "ACT": (".agents/skills/acting-performance-design/SKILL.md", "N2D-ENTRY-P11-ACT"),
            "CAM": (".agents/skills/cinematography-design/SKILL.md", "N2D-ENTRY-P11-CAM"),
            "EDIT": (".agents/skills/editing-and-transition-design/SKILL.md", "N2D-ENTRY-P11-EDIT"),
            "FIGHT": (".agents/skills/fight-scene-director/SKILL.md", "N2D-ENTRY-P11-FIGHT"),
            "VFX": (".agents/skills/visual-effects-design/SKILL.md", "N2D-ENTRY-P11-VFX"),
        }
        for name, (path, anchor) in specialists.items():
            with self.subTest(specialist=name):
                self.assertEqual(location_count(ROOT / path, anchor), 1)
                self.assertIn(name, skill)

        action_template = ROOT / ".agents/skills/storyboard-development/references/combat-construction-and-load.md"
        vfx_template = ROOT / specialists["VFX"][0]
        self.assertEqual(location_count(action_template, "N2D-P11-TPL-ACTION"), 1)
        self.assertEqual(location_count(vfx_template, "N2D-P11-TPL-VFX"), 1)
        self.assertIn("references/combat-construction-and-load.md", skill)
        self.assertIn("storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING", skill)
        self.assertIn("storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT", skill)
        self.assertIn("visual-effects-design/SKILL.md#N2D-P11-TPL-VFX", skill)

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
        # P12 maps the approved P11 edit design into generation segments; it
        # must not independently authorize picture cuts or select transitions.
        self.assertIn("`editing-and-transition-design`决定是否采用", continuity)
        self.assertIn("`shot-prompt-design`只将已批准意图映射", continuity)
        self.assertIn("不得按叙事信息、动作结果、反应或空间可读性重新决定画面切点", continuity)
        self.assertNotIn("按叙事信息、动作结果、反应和空间可读性决定切点", continuity)
        # P13 owns post-production sound editing, not picture-edit decisions.
        self.assertIn("跨段声音剪辑与混音", continuity)
        self.assertIn("跨段声音剪辑与混音", audio)
        self.assertIn("不负责画面镜序、画面切点或画面转场决策", continuity)
        self.assertNotIn("跨段整体混音/剪辑", continuity)
        self.assertNotIn("跨段混音与整体剪辑方案", audio)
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

    def test_p13_sound_editing_does_not_claim_picture_edit_authority(self):
        skill = self.read(".agents/skills/audio-editing-design/SKILL.md")
        guide = self.read(".agents/skills/audio-editing-design/references/voice-sound-music-editing.md")
        self.assertIn("消费P11已批准的画面剪辑事实，不决定画面镜序、切点或转场", skill)
        self.assertIn("声音剪辑节奏", skill)
        self.assertIn("N2D-P13-T04｜声音剪辑、声桥与声画预算", skill)
        self.assertIn("N2D-P13-M04｜5. 声音剪辑与声画关系", guide)
        self.assertIn("editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T01", guide)
        self.assertIn("已批准画面镜序、切点/禁切范围", guide)
        self.assertIn("不得改变、增删或重新批准画面镜序、切点", guide)
        self.assertIn("声音先入（J-cut）", guide)
        self.assertIn("声音后延（L-cut）", guide)
        self.assertIn("声音桥", guide)
        self.assertIn("生成段内对白、声音事件及声画同步以 "
                      "`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07` 为源", guide)
        self.assertIn("N2D-P13-M03 中已有的 Cue ID", guide)
        self.assertNotIn("逐段说明切点、动作匹配、视线匹配", guide)

    def test_p14_assembly_review_reference_is_wired(self):
        skill = self.read(".agents/skills/ai-production-prompt-development/SKILL.md")
        ref = "prompt-assembly-and-review.md"
        self.assertIn(ref, skill)
        self.assertTrue((ROOT / ".agents/skills/ai-production-prompt-development/references" / ref).is_file())



if __name__ == "__main__":
    unittest.main()
