"""P12 #694: timed inline dialogue, optional model notation and event-based checks."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))

import test_p12_deliverable_contract as base  # noqa: E402

CLI = base.CLI
WL = base.WL
ORIGINAL_SCRIPT = base.SCRIPT

BEAT_LIN = "1.8–3.6s 林晚克制而急切，朝周砚说（4.5字/秒初估）：“你总算来了。”"
BEAT_ZHOU = "5.6–7.2s 周砚压下声音，沉稳地对林晚说（4.5字/秒初估）：“船家说今晚有雨。”"


class InlineDialogueContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.counter = 0
        self.reset()

    def reset(self, script_text=None):
        self.counter += 1
        self.root = Path(self.temp.name) / ("case%d" % self.counter)
        self.root.mkdir()
        if script_text is None:
            self.state = base.build(self.root)
        else:
            saved = base.SCRIPT
            base.SCRIPT = script_text
            try:
                self.state = base.build(self.root)
            finally:
                base.SCRIPT = saved
        self.config = self.root / "production-project.json"

    def compile_video(self, expected=0):
        proc = subprocess.run(
            [sys.executable, str(CLI), "compile", "video", "--config", str(self.config),
             "--workline", WL, "--artifact", "p12-video", "--record", "SEG000001"],
            capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def artifact(self, aid):
        return next(a for a in self.state["artifacts"] if a["artifact_id"] == aid)

    def save_state(self):
        (self.root / "production-state.json").write_text(
            json.dumps(self.state, ensure_ascii=False), encoding="utf-8", newline="\n")

    def md_text(self, aid):
        return (self.root / self.artifact(aid)["path"]).read_text(encoding="utf-8")

    def rewrite(self, aid, *, md_text=None, mutate=None, revision=None):
        art = self.artifact(aid)
        md_path = self.root / art["path"]
        json_path = self.root / art["record_path"]
        obj = json.loads(json_path.read_text(encoding="utf-8"))
        if md_text is not None:
            md_path.write_text(md_text, encoding="utf-8", newline="\n")
            obj["document"]["sha256"] = base.digest_text(md_text)
        if mutate is not None:
            mutate(obj)
        if revision is not None:
            obj["revision"] = revision
            art["revision"] = revision
        json_path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8", newline="\n")
        art["sha256"] = base.digest_text(md_path.read_text(encoding="utf-8"))
        art["record_sha256"] = base.digest_text(json_path.read_text(encoding="utf-8"))
        if aid == "p12-video" and md_text is not None:
            base.bind_fixture(self.root, self.state)
        self.save_state()

    def edit_prompt(self, old, new):
        prompt = self.compile_video()["result"]["prompt"]
        self.assertIn(old, prompt)
        md = self.md_text("p12-video")
        self.assertIn(prompt, md)
        self.rewrite("p12-video", md_text=md.replace(prompt, prompt.replace(old, new, 1), 1))

    def prompt_from_md(self):
        md = self.md_text("p12-video")
        block = re.search(r"\x60{3}text\n(.*?)\n\x60{3}", md, re.S)
        self.assertIsNotNone(block)
        return block.group(1)

    def replace_prompt(self, old, new):
        prompt = self.prompt_from_md()
        self.assertIn(old, prompt)
        md = self.md_text("p12-video")
        self.assertIn(prompt, md)
        self.rewrite("p12-video", md_text=md.replace(prompt, prompt.replace(old, new, 1), 1))

    def update_sound_event(self, event_id, **changes):
        def mutate(obj):
            for record in obj["records"]:
                if record["id"] == event_id and record["kind"] == "sound_event":
                    record["data"].update(changes)
                    return
            raise AssertionError(event_id)
        self.rewrite("p12-video", mutate=mutate)

    # ---------------------------------------------------------------- I1
    def test_i1_no_dialogue_static_performance_shot_passes(self):
        prompt = self.compile_video()["result"]["prompt"]
        old = prompt.split("【时间轴分镜】\n", 1)[1].split("\n【音效】", 1)[0]
        timeline = (
            "00:00-00:05 [镜头1] 中景 · 35mm等效 · 南侧略低平视 · 固定（同时保留门口与林晚的等待）。"
            "画面主体：林晚静止坐在木桌西侧，目光落在北门，双手放在桌沿，呼吸轻缓。"
            "镜内相位 00:01.500–00:02.500：周砚由北门走到桌边站定；00:03.000–00:04.500：林晚轻轻呼出一口气。"
            "声音：茶棚外细雨底声连续。\n"
            "00:05-00:10 [镜头2] 中近景 · 50mm等效 · 南侧轴内略低视点 · 固定（观察周砚的回避与克制）。"
            "画面主体：周砚静止站在木桌东侧，目光避开林晚，右手停在账簿上方。"
            "镜内相位 00:06.000–00:07.000：周砚手指轻颤后停稳。"
            "声音：衣料轻响随右手动作，茶棚雨声底声持续；7.8–9.6秒周砚内心声由后期加入，本段不生成该内心人声，周砚保持闭口。"
        )
        def drop_generated_refs(obj):
            for record in obj["records"]:
                if record["kind"] == "generation_segment":
                    record["data"]["sound_refs"] = [
                        item for item in record["data"]["sound_refs"]
                        if item["record_id"] != "SE-S01" and item["record_id"] != "SE-S02"]
        self.rewrite("p12-video", md_text=self.md_text("p12-video").replace(old, timeline, 1),
                     mutate=drop_generated_refs)
        out = self.compile_video()["result"]
        self.assertEqual(out["p12_contract"]["status"], "OK")
        self.assertEqual(out["p12_contract"]["dialogue"], [])
        self.assertEqual(out["p12_contract"]["shots"], 2)
        self.assertNotIn("你总算来了", out["prompt"])

    def test_i1_legacy_dialogue_field_is_rejected(self):
        self.edit_prompt("声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。",
                         "声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。台词：无")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_LEGACY_DIALOGUE_FIELD")

    def test_i1_mixed_old_and_inline_dialogue_is_rejected(self):
        self.edit_prompt("声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。",
                         "声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。"
                         "台词：林晚（4.5字/秒初估）：“你总算来了。”")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_LEGACY_DIALOGUE_FIELD")

    def test_i1_empty_dialogue_placeholder_is_rejected(self):
        self.edit_prompt("画面主体：林晚坐在木桌西侧抬眼看向门口，双手轻收；",
                         "画面主体：本镜无对白。林晚坐在木桌西侧抬眼看向门口，双手轻收；")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_PLACEHOLDER")

    def test_i1_empty_quotation_slot_is_rejected(self):
        self.edit_prompt("：“你总算来了。”", "：“”")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_PLACEHOLDER")

    def test_i1_p11_dialogue_field_survives_the_p12_change(self):
        storyboard = (ROOT / ".agents/skills/storyboard-development/SKILL.md").read_text(encoding="utf-8")
        from production_resources import resource

        entry = resource("n2d-p11-t04")["content"]
        self.assertIn(entry, storyboard)
        self.assertIn("N2D-P11-TPL-SHOT", entry)
        shot = resource("n2d-p11-tpl-shot")["content"]
        self.assertIn("台词：说话者、对象、原文、演法", shot)
        self.assertIn("实际发声区间与相应动作相位", shot)
        template = (ROOT / ".agents/skills/shot-prompt-design/references/video-prompt-template.md").read_text(
            encoding="utf-8")
        self.assertIn("不设独立", template)
        self.assertIn("模型声音记号（可选）", template)

    # ---------------------------------------------------------------- I2
    def test_i2_model_notations_and_natural_language_are_equivalent(self):
        baseline = self.compile_video()["result"]["p12_contract"]
        self.assertEqual(baseline["dialogue"][0]["characters"], 5)
        self.assertEqual(baseline["shots"], 2)
        # Seedance 2.5 recommended dialogue notation.
        self.edit_prompt("“你总算来了。”", "{你总算来了。}")
        self.edit_prompt("“船家说今晚有雨。”", "{船家说今晚有雨。}")
        seedance = self.compile_video()["result"]["p12_contract"]
        self.assertEqual(seedance["dialogue"], baseline["dialogue"])
        self.assertEqual(seedance["sound"], baseline["sound"])
        # HappyWan: corner-bracket dialogue, curly-brace sound effects, a
        # positioned subtitle and [镜头N] markers must not become dialogue.
        self.edit_prompt("{你总算来了。}", "「你总算来了。」")
        self.edit_prompt("{船家说今晚有雨。}", "「船家说今晚有雨。」")
        self.edit_prompt("声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。",
                         "声音：{茶棚外细雨底声连续}，{两下脚步与衣料摩擦随动作同步}。"
                         "字幕位于画面下缘：“雨夜渡口”。")
        self.edit_prompt("声音：衣料轻响随右手动作，茶棚雨声底声持续；",
                         "声音：{衣料轻响随右手动作}，{茶棚雨声底声持续}；")
        happywan = self.compile_video()["result"]["p12_contract"]
        self.assertEqual(happywan["dialogue"], baseline["dialogue"])
        self.assertEqual(happywan["sound"], baseline["sound"])
        self.assertEqual(happywan["shots"], 2)
        self.assertIn("雨夜渡口", self.compile_video()["result"]["prompt"])
        # No-symbol natural language is also complete: strip wrappers and keep
        # the spoken original after its delivery note.
        self.edit_prompt("「你总算来了。」", "你总算来了。")
        self.edit_prompt("「船家说今晚有雨。」", "船家说今晚有雨。")
        self.edit_prompt("{茶棚外细雨底声连续}", "茶棚外细雨底声连续")
        self.edit_prompt("{两下脚步与衣料摩擦随动作同步}", "两下脚步与衣料摩擦随动作同步")
        self.edit_prompt("{衣料轻响随右手动作}", "衣料轻响随右手动作")
        self.edit_prompt("{茶棚雨声底声持续}", "茶棚雨声底声持续")
        self.edit_prompt("字幕位于画面下缘：“雨夜渡口”。", "")
        natural = self.compile_video()["result"]["p12_contract"]
        self.assertEqual(natural["dialogue"], baseline["dialogue"])
        self.assertEqual(natural["sound"], baseline["sound"])

    # ---------------------------------------------------------------- I3
    def test_i3_same_text_twice_in_one_shot_and_two_speakers_pass(self):
        script = ORIGINAL_SCRIPT + "周砚：“你总算来了。”\n"
        self.reset(script_text=script)
        self.edit_prompt("周砚在桌前站定。",
                         "周砚在桌前站定。3.6–5.0s 周砚低声重复了一遍（4.5字/秒初估）：“你总算来了。”")
        extra = {
            "id": "SE-S04", "kind": "sound_event", "locator": {"heading": "SE-S04", "block": 0},
            "uses": [], "data": {
                "owner": "generation", "category": "dialogue", "shot_ref": "SC000001-SH0001",
                "source_ref": "SC000001-SH0001",
                "interval": {"domain": "segment", "start_ms": 3600, "end_ms": 5000},
                "original_text": "你总算来了。",
                "voice_profile_ref": base.ref("p13-voice", "VOICE-CHAR-2")}}
        md = self.md_text("p12-video")
        md += "\n## SE-S04\n\n" + chr(96) * 3 + "text\n音频事件语义条目。\n" + chr(96) * 3 + "\n"
        def add_event(obj):
            obj["records"].append(extra)
            for record in obj["records"]:
                if record["kind"] == "generation_segment":
                    record["data"]["sound_refs"].append(base.ref("p12-video", "SE-S04"))
        self.rewrite("p12-video", md_text=md, mutate=add_event)
        result = self.compile_video()["result"]["p12_contract"]
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["shots"], 2)
        self.assertEqual(len(result["dialogue"]), 3)
        self.assertEqual([row["event"] for row in result["dialogue"]], ["SE-S01", "SE-S04", "SE-S02"])

    def test_i3_embedded_quotes_in_original_are_preserved(self):
        original = "你总算来了。（停顿，他说“快走”）"
        script = ORIGINAL_SCRIPT.replace("林晚：“你总算来了。”", "林晚：“" + original + "”")
        self.reset(script_text=script)
        prompt = self.prompt_from_md()
        new_prompt = prompt.replace("1.8–3.6s", "1.8–4.4s").replace("“你总算来了。”", "“" + original + "”")
        self.update_sound_event("SE-S01", original_text=original,
                                interval={"domain": "segment", "start_ms": 1800, "end_ms": 4400})
        self.rewrite("p12-video", md_text=self.md_text("p12-video").replace(prompt, new_prompt, 1))
        out = self.compile_video()["result"]
        self.assertEqual(out["p12_contract"]["status"], "OK")
        self.assertEqual(out["p12_contract"]["dialogue"][0]["characters"], 5)
        self.assertIn(original, out["prompt"])

    def test_i3_non_chinese_dialogue_passes(self):
        script = ORIGINAL_SCRIPT.replace("船家说今晚有雨。", "Yes.")
        self.reset(script_text=script)
        self.replace_prompt("“船家说今晚有雨。”", "“Yes.”")
        self.update_sound_event("SE-S02", original_text="Yes.")
        out = self.compile_video()["result"]
        self.assertEqual(out["p12_contract"]["status"], "OK")
        stats = {row["event"]: row for row in out["p12_contract"]["dialogue"]}
        self.assertEqual(stats["SE-S02"]["characters"], 1)

    def test_i3_approved_generated_off_screen_voice_passes(self):
        self.replace_prompt(
            "声音：衣料轻响随右手动作，茶棚雨声底声持续；7.8–9.6秒周砚内心声由后期加入，本段不生成该内心人声，周砚保持闭口。",
            "声音：衣料轻响随右手动作，茶棚雨声底声持续；7.8–9.6秒周砚的内心声按获准段内生成处理，画内周砚保持闭口。")
        self.replace_prompt("周砚右手悬停在账簿上方，目光垂向桌面。",
                         "周砚右手悬停在账簿上方，目光垂向桌面。"
                         "7.8–9.6s 画外周砚内心声，画内周砚闭口不对口型：“账册不能给他看。”")
        self.update_sound_event("SE-S03", owner="generation")
        out = self.compile_video()["result"]
        self.assertEqual(out["p12_contract"]["status"], "OK")
        self.assertIn("画外周砚内心声", out["prompt"])
        self.assertEqual(len(out["p12_contract"]["dialogue"]), 3)

    def test_i3_wrong_speaker_is_rejected(self):
        self.edit_prompt("林晚克制而急切，朝周砚说（4.5字/秒初估）",
                         "周砚克制而急切，朝周砚说（4.5字/秒初估）")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_SPEAKER_MISMATCH")

    def test_i3_wrong_timing_is_rejected(self):
        self.edit_prompt("1.8–3.6s", "1.6–3.4s")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_TIMING_MISMATCH")

    def test_i3_changed_words_are_rejected(self):
        self.edit_prompt("：“你总算来了。”", "：“你总算回来了。”")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_MISSING_FROM_PROMPT")

    def test_i3_duplicate_occurrence_is_rejected(self):
        self.edit_prompt("“你总算来了。”周砚在桌前站定。",
                         "“你总算来了。”“你总算来了。”周砚在桌前站定。")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_DUPLICATED")

    def test_i3_post_dialogue_original_leak_is_rejected(self):
        self.edit_prompt("周砚内心声与尾部音乐由后期处理。",
                         "周砚内心声与尾部音乐由后期处理。后期原文：账册不能给他看。")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_POST_DIALOGUE_DUPLICATED")

    def test_i3_extra_unverified_voicing_is_rejected(self):
        self.edit_prompt("声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。",
                         "林晚又笑着说：“快走！”声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_UNVERIFIED")

    def test_i3_protected_original_with_field_words_passes(self):
        original = "你总算来了。（停顿）声音：台词：无"
        script = ORIGINAL_SCRIPT.replace("林晚：“你总算来了。”", "林晚：“" + original + "”")
        self.reset(script_text=script)
        prompt = self.prompt_from_md()
        new_prompt = prompt.replace("1.8–3.6s", "1.8–4.5s").replace("“你总算来了。”", "“" + original + "”")
        self.update_sound_event("SE-S01", original_text=original,
                                interval={"domain": "segment", "start_ms": 1800, "end_ms": 4500})
        self.rewrite("p12-video", md_text=self.md_text("p12-video").replace(prompt, new_prompt, 1))
        out = self.compile_video()["result"]
        self.assertEqual(out["p12_contract"]["status"], "OK")
        self.assertIn(original, out["prompt"])

    # ---------------------------------------------------------------- I4
    def test_i4_multiperson_drama_through_normal_entry(self):
        out = self.compile_video()["result"]
        contract = out["p12_contract"]
        self.assertEqual(contract["status"], "OK")
        self.assertEqual(contract["shots"], 2)
        self.assertEqual([row["event"] for row in contract["dialogue"]], ["SE-S01", "SE-S02"])
        self.assertEqual(contract["dialogue"][0]["characters"], 5)
        self.assertEqual(contract["dialogue"][0]["window_ms"], [1800, 3600])
        self.assertEqual(contract["dialogue"][1]["window_ms"], [5600, 7200])
        self.assertIn("林晚克制而急切", out["prompt"])
        self.assertIn("周砚压下声音", out["prompt"])
        self.assertNotIn("台词：", out["prompt"])

    def test_i4_continuous_action_with_shout_through_normal_entry(self):
        script = ORIGINAL_SCRIPT.replace("林晚：“你总算来了。”", "林晚：“等等我！”")
        self.reset(script_text=script)
        self.replace_prompt("“你总算来了。”", "“等等我！”")
        self.replace_prompt(
            "林晚坐在木桌西侧抬眼看向门口，双手轻收；周砚从北侧门口走进，沿桌东侧在桌前停住。"
            "门外细雨斜落，暖灰天光从门口透入，林晚脸侧有柔和天光。",
            "林晚坐在木桌西侧，伸手朝周砚的方向急招；周砚从北门跨进茶棚后一路快步沿桌东侧向东通道口穿行，"
            "衣摆随步幅摆动，脚步不停；林晚随即起身伸手去拉他。门外细雨斜落，暖灰天光从门口透入，林晚脸侧有柔和天光。")
        self.replace_prompt(
            "镜内相位 00:01.500–00:03.500：周砚由门内侧走到桌边；00:03.500–00:05：林晚抬眼看向周砚。",
            "镜内相位 00:00.500–00:04.500：周砚从北门沿桌东侧持续快步走向东通道口，脚步不停；00:04.500–00:05.000：林晚伸手去拉他，手停在半空。")
        self.replace_prompt("林晚克制而急切，朝周砚说（4.5字/秒初估）",
                            "林晚伸手去拉周砚，急声朝他喊（4.5字/秒初估）")
        self.replace_prompt("“等等我！”周砚在桌前站定。", "“等等我！”周砚没有回头，脚步仍不停。")
        self.update_sound_event("SE-S01", original_text="等等我！")
        out = self.compile_video()["result"]
        contract = out["p12_contract"]
        self.assertEqual(contract["status"], "OK")
        self.assertEqual(contract["dialogue"][0]["characters"], 3)
        self.assertIn("脚步不停", out["prompt"])
        self.assertIn("急声朝他喊", out["prompt"])
        self.assertIn("“等等我！”", out["prompt"])
        self.assertIn("周砚没有回头", out["prompt"])
        self.assertNotIn("在桌前站定", out["prompt"].split("【时间轴分镜】", 1)[1])


if __name__ == "__main__":
    unittest.main()
