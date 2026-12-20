"""#738 readable feed aliases and claim-free prompt prose."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
sys.path.insert(0, str(ROOT / ".agents/skills/shot-prompt-design/scripts"))
from production_state import ConfigError
from production_video import (check_anchors_and_figures, collect_prompt_anchors,
                              validate_feed_translation)

ANCHOR_SECTIONS = ("场景资产", "核心人物", "站位声明", "时间轴分镜")


def anchor_sections(alias_text):
    value = {title: "本栏文字完整。" for title in ANCHOR_SECTIONS}
    value["场景资产"] = alias_text
    return value


class FeedLanguageTests(unittest.TestCase):
    def rejects(self, text, code):
        with self.assertRaises(ConfigError) as caught:
            validate_feed_translation({"场景资产": text})
        self.assertEqual(caught.exception.code, code, text)

    def test_stage_references_rejected_including_fullwidth(self):
        for text in ("摄影与表演配合：按P11景别与焦段。", "镜头按Ｐ１２镜头设计。"):
            self.rejects(text, "P12_INTERNAL_STAGE_REFERENCE")

    def test_old_anchors_and_old_image_tokens_are_explicitly_rejected(self):
        self.rejects("@甲（图1，身份与当前造型）坐在桌旁。", "P12_LEGACY_ANCHOR_SYNTAX")
        self.rejects("甲，使用@图1保持身份。", "P12_LEGACY_ANCHOR_SYNTAX")

    def test_template_labels_and_missing_aliases_do_not_pass_as_prose(self):
        self.rejects("角色中文名站在桌旁，画面清楚。", "P12_FEED_PLACEHOLDER")
        self.rejects("人物参考图N，保留当前造型。", "P12_FEED_PLACEHOLDER")

    def test_generic_instruction_without_stage_code_is_rejected(self):
        for text in ("站位按既定设计执行。", "人物按上游已确认的入口站位就位。",
                     "人物按照原有空间关系行动。", "环境声按照既定声音方案生成。"):
            with self.subTest(text=text):
                self.rejects(text, "P12_FEED_PROCESS_LANGUAGE")

    def test_sourced_dialogue_is_protected_but_prose_delegation_is_not(self):
        original = "按P11执行，别说错。"
        validate_feed_translation({"时间轴分镜": "她说：“" + original + "”"}, [original])
        with self.assertRaises(ConfigError) as caught:
            validate_feed_translation({"时间轴分镜": original})
        self.assertEqual(caught.exception.code, "P12_INTERNAL_STAGE_REFERENCE")

    def test_image_alias_uses_fixed_figure_number_and_requires_name_consistency(self):
        anchors = collect_prompt_anchors(anchor_sections("蓝布包袱的形制与材质参考 @图片11。"))
        self.assertEqual([f for a in anchors for f in a["figures"]], [11])
        self.assertEqual(check_anchors_and_figures(anchors, {11}, {11: "蓝布包袱"}), {11})
        with self.assertRaises(ConfigError) as caught:
            check_anchors_and_figures(anchors, {11}, {11: "无关人物板"})
        self.assertEqual(caught.exception.code, "P12_ANCHOR_NAME_MISMATCH")

    def test_alias_in_sourced_dialogue_does_not_count_as_reference(self):
        text = "她念出：“参考 @图片11。”"
        anchors = collect_prompt_anchors(anchor_sections(text), [text])
        self.assertEqual(anchors, [])


class FeedGateEntryTests(unittest.TestCase):
    def test_direct_compile_rejects_process_language_before_output(self):
        from test_n2d_video import payload
        from production_video import compile_video
        data = payload()
        data["sections"]["核心人物"] += "机位尊重P11景别与焦段。"
        with self.assertRaises(ConfigError) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "P12_INTERNAL_STAGE_REFERENCE")

    def test_registered_final_text_runs_the_same_gate(self):
        from test_p12_inline_dialogue import InlineDialogueContractTests
        fixture = InlineDialogueContractTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        prompt = fixture.compile_video()["result"]["prompt"]
        old = "摄影与表演配合：略低视点让眼神和手势可读，固定观察保留人物距离，衔接维持同一空间。"
        self.assertIn(old, prompt)
        fixture.edit_prompt(old, "摄影与表演配合：按既定设计执行。")
        out = fixture.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_FEED_PROCESS_LANGUAGE")


if __name__ == "__main__":
    unittest.main()
