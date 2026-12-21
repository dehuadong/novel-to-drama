import json
import re
import unittest
from pathlib import Path
from anchor_utils import has_anchor

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/acting-performance-design"
REGISTRY = ROOT / ".agents/skills/storyboard-director/references/resource-registry.json"
TASKS = ROOT / ".agents/skills/storyboard-director/references/task-definitions.json"


class P11ActMethodConvergenceTests(unittest.TestCase):
    def test_third_party_source_and_license_sections_are_removed(self):
        au = (SKILL / "references/facs-au-dictionary.md").read_text(encoding="utf-8")
        recipes = (SKILL / "references/facs-emotion-recipes.md").read_text(encoding="utf-8")
        for text in (au, recipes):
            self.assertNotIn("来源与许可记录", text)
            self.assertNotIn("MIT License", text)
            self.assertNotIn("Copyright (c)", text)
        self.assertNotIn("来源", au)
        self.assertTrue(has_anchor(au, "N2D-P11-ACT-AU-DICTIONARY"))
        self.assertTrue(has_anchor(recipes, "N2D-P11-ACT-EMOTION-RECIPES"))

    def test_act_facial_lookups_preserve_visible_distinctions(self):
        dictionary = (SKILL / "references/facs-au-dictionary.md").read_text(encoding="utf-8")
        entries = dict(re.findall(r"^\|\s*AU(\d+)\s*\|([^|]+)\|", dictionary, re.M))
        for number, shape in {"5": "上.*睑.*提", "7": "睑.*收紧", "9": "皱鼻",
                              "43": "闭眼", "44": "半垂|半合", "45": "眨眼", "46": "单眼"}.items():
            self.assertRegex(entries[number], shape)
        self.assertRegex(dictionary, r"AU5\s*与\s*AU7")
        self.assertRegex(dictionary, r"另一眼.{0,6}(?:不能|不得|不可).{0,8}单眼")
        self.assertRegex(dictionary, r"停用.{0,8}编号")

    def test_act_facial_candidates_keep_action_evidence_and_alternatives(self):
        recipes = (SKILL / "references/facs-emotion-recipes.md").read_text(encoding="utf-8")
        rows = {}
        for line in recipes.splitlines():
            match = re.match(r"^\|\s*([A-E]\d+)\s+", line)
            if match:
                rows[match[1]] = "".join(line.split())
        # Check the selected action, not the spelling of the emotion label.
        shapes = {
            "A1": "AU12.*AU6", "A2": "AU1内眉.*睑缘收紧.*AU7",
            "A3": "松唇.*AU27", "A4": "AU4.*聚拢", "A5": "AU26.*持续.*(?:不能|不可|不得).*真假",
            "A6": "AU9皱鼻.*AU10", "A7": "AU10.*AU14",
            "B1": "A1.*眼颊", "B2": "AU12.*不凭.*真伪", "B3": "单侧AU12", "B4": "AU12.*AU15.*分时",
            "C1": "AU24.*开口前.*解除", "C2": "AU23.*AU24", "C3": "AU20.*松开",
            "C4": "垂眼另记.*睑缘收紧.*AU7", "C5": "已证隐瞒.*不能证明撒谎",
            "D1": "AU5.*AU12", "D2": "AU25.*AU26", "D3": "AU6.*AU7",
            "D4": "鼻酸或鼻红不能.*皱鼻.*横褶.*AU9", "D5": "AU44.{0,10}(?:半合|半垂).{0,10}(?:闭眼|完全闭合).{0,8}AU43",
            "E1": "单侧AU2", "E2": "AU5.*新信息", "E3": "AU46.*另一眼",
            "E4": "半垂不等于AU7", "E5": "原有AU4.*解除",
        }
        self.assertEqual(rows.keys(), shapes.keys())
        for key, pattern in shapes.items():
            with self.subTest(candidate=key):
                self.assertRegex(rows[key], pattern)
        self.assertNotRegex(recipes, r"(?m)直接套|一律照搬|直接投喂|\d\s*(?:秒|s\b|%)|^\s*- EN:")
        self.assertNotRegex(recipes, r"AU43\s*半|(?:鼻酸|鼻红|垂眼)\s*[（(]?AU(?:7|9)\b")
        self.assertNotRegex(recipes, r"(?:必须|强制|一律)(?:使用|套用|照搬)(?:该|本)?配方")
        self.assertNotRegex(recipes.split("## 按条件查找")[-1], r"AU\d+")

    def test_act_facial_method_checks_visibility_timing_and_speech(self):
        method = (SKILL / "references/facs-and-micro-expression.md").read_text(encoding="utf-8")
        compact = "".join(method.split())
        for pattern in (r"普通文戏(?:不强制|无需|不要求)编码", r"物件特写.{0,5}不触发", r"已有先知.*依据",
                        r"背面.*不写眼睑", r"遮眼.{0,15}头位", r"角色左右.*画面左右.*不换侧",
                        r"压唇.{0,8}开口.{0,8}(?:松开|放松)", r"冲突.*弃用", r"不得.{0,30}持续长短判真假"):
            self.assertRegex(compact, pattern)

    def test_delivery_review_module_is_a_compact_contract_not_a_second_method_library(self):
        text = (SKILL / "references/templates-and-review.md").read_text(encoding="utf-8")
        self.assertTrue(has_anchor(text, "N2D-P11-ACT-M06"))
        self.assertLessEqual(len(text.splitlines()), 110)
        sections = re.split(r"(?m)^##\s+\d+\.\s*", text)[1:]
        self.assertEqual(len(sections), 7)
        call, inputs, delivery, repair, _, _, resume = (
            re.sub(r"[\s`]", "", section) for section in sections
        )
        self.assertRegex(call, r"授权修订.{0,25}必读")
        self.assertRegex(inputs, r"无镜号.{0,12}剧本定位")
        self.assertRegex(inputs, r"已有源稿.{0,30}版本.{0,5}摘要")
        for pattern in (r"diagnosis、review只读被审稿.{0,6}不改.{0,10}版本",
                        r"追加独立professional_review", r"保留历史", r"不建生产依赖",
                        r"外层locator.{0,5}审查章节", r"data\.target_locator.{0,12}被审位置",
                        r"findings\[\]\.locator.{0,8}问题位置", r"origin_locator.{0,8}发起位置",
                        r"findings可为空数组", r"revision不作独立诊断登记"):
            self.assertRegex(delivery, pattern)
        self.assertRegex(repair, r"明确授权后才修订.{0,12}表演段")
        self.assertRegex(repair, r"实际修订后.{0,8}源版本.{0,15}projectaffected")
        self.assertRegex(resume, r"原判据.{0,6}复验.*返回原工作线.*实例.*位置.*完成边界")
        self.assertIn("不替代阶段验收", resume)
        self.assertEqual(len(re.findall(r"(?m)^- ", sections[4])), 6)
        self.assertEqual(len(re.findall(r"(?m)^\|", sections[5])), 12)
        self.assertNotIn("案例10", text)
        self.assertNotIn("AU编号和形态是否来自正式字典条目", text)
        self.assertNotIn("沿实际镜头顺序逐项核对", text)

    def test_act_entry_decides_conditions_before_assembly(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        rows = dict(re.findall(r"(?m)^\|\s*`([a-z_]+)(?:=true)?`\s*\|([^|]+)\|", text))
        definitions = json.loads(TASKS.read_text(encoding="utf-8"))["tasks"]
        for definition in definitions:
            if definition["id"].startswith("N2D-P11-ACT-"):
                self.assertEqual(rows.keys(), definition["optional_context_choices"].keys())
        for key, criteria in {
            "emotional_arc_or_choreography": ("高压对峙", "隐忍", "仪式"),
            "facs_detail": ("近摄", "关键转折", "跨镜表情", "物件特写不触发"),
            "au_dictionary_lookup": ("易混", "用码"),
            "emotion_recipe_lookup": ("候选", "逐码"),
            "crowd_behavior": ("群像", "单人听戏不自动触发"),
            "cross_professional_review": ("任何授权修订", "影响分析", "复验"),
            "upstream_recovery": ("跨任务", "跨阶段", "恢复原任务"),
        }.items():
            for criterion in criteria:
                self.assertIn(criterion, "".join(rows[key].split()))
        entry = text.split("## ", 1)[0]
        for owner in ("director-narrative-design", "cinematography-design",
                      "shot-prompt-design", "audio-editing-design"):
            self.assertIn(owner, entry)
        self.assertIn("人物行为归本技能", entry)

    def test_act_profile_connects_stable_traits_to_scene_constraints(self):
        profile = (SKILL / "references/character-performance.md").read_text(encoding="utf-8")
        rows = dict(re.findall(r"^\|\s*([^|]+?)\s*\|([^|]+)\|", profile, re.M))
        for key, pattern in {
            "身份与依据": "版本.*服饰.*换装", "身体履历": "训练.*不凭.*疾病",
            "驱动力": "长期.*可观察", "身体四参": "重心.*节奏.*开放度.*呼吸",
            "声音表现": "声线.*当场", "标志习惯": "触发.*幅度.*停止.*不逐镜",
            "掩饰与裂缝": "追求.*策略.*维持.*不强求", "步态": "支撑.*步幅.*速度.*躯干.*摆臂.*头部",
            "眼戏": "注视.*眨眼.*不设机位", "情境变体": "恢复.*放松.*没有",
            "连续性": "常态.*暂态.*长期.*疲劳不改常态",
        }.items():
            with self.subTest(key=key):
                self.assertRegex("".join(rows.get(key, "").split()), pattern)
        text = "".join(profile.split())
        for pattern in ("双手受限.*保留目标.*静候.*不加道具", "起步.*行进.*转向.*停步.*负重.*恢复",
                        "微扫视.*眨眼.*眼神光.*不增设光源.*静止.*眼头.*节拍.*不抢演",
                        "焦外.*不可辨就省略", "情绪色.*力度.*音质表现.*节奏",
                        "同时听令.*同时静止.*先后听见不能无因齐动"):
            self.assertRegex(text, pattern)

    def test_act_methods_preserve_authority_recovery_and_visibility(self):
        for filename in ("core.md", "character-performance.md"):
            text = "".join((SKILL / "references" / filename).read_text(encoding="utf-8").split())
            with self.subTest(filename=filename):
                self.assertRegex(text, "面部为重点的近摄.*隐忍.*跨镜表情不稳.*物件特写本身不触发")
                self.assertRegex(text, "诊断与独审只读原稿.*另登记证据.*明确授权修订必读")
                self.assertRegex(text, "版本.*projectaffected.*相邻连续性.*原判据复验.*返回原任务")


    def test_act_method_anchors_and_resource_registry_contract_are_preserved(self):
        expected = {
            "n2d-p11-act-m01": ("N2D-P11-ACT-M01", "acting-performance-design/references/core.md"),
            "n2d-p11-act-m02": ("N2D-P11-ACT-M02", "acting-performance-design/references/character-performance.md"),
            "n2d-p11-act-m03": ("N2D-P11-ACT-M03", "acting-performance-design/references/dialogue-and-reaction.md"),
            "n2d-p11-act-m04": ("N2D-P11-ACT-M04", "acting-performance-design/references/emotion-and-choreography.md"),
            "n2d-p11-act-m05": ("N2D-P11-ACT-M05", "acting-performance-design/references/facs-and-micro-expression.md"),
            "n2d-p11-act-m06": ("N2D-P11-ACT-M06", "acting-performance-design/references/templates-and-review.md"),
            "n2d-p11-act-au-dictionary": ("N2D-P11-ACT-AU-DICTIONARY", "acting-performance-design/references/facs-au-dictionary.md"),
            "n2d-p11-act-emotion-recipes": ("N2D-P11-ACT-EMOTION-RECIPES", "acting-performance-design/references/facs-emotion-recipes.md"),
        }
        registry = {item["id"]: item for item in json.loads(REGISTRY.read_text(encoding="utf-8"))["resources"]}
        for resource_id, (anchor, path) in expected.items():
            with self.subTest(resource=resource_id):
                self.assertIn(resource_id, registry)
                self.assertEqual(registry[resource_id]["anchor"], anchor)
                self.assertEqual(registry[resource_id]["path"], path)
                body = (ROOT / ".agents/skills" / path).read_text(encoding="utf-8")
                if resource_id.startswith("n2d-p11-act-m0"):
                    self.assertTrue(has_anchor(body, anchor))
                self.assertTrue(body.strip())

    def test_act_task_resource_assembly_includes_shared_call_and_review_evidence(self):
        tasks = {item["id"]: item for item in json.loads(TASKS.read_text(encoding="utf-8"))["tasks"]}
        for task_id in ("N2D-P11-ACT-T01", "N2D-P11-ACT-T02", "N2D-P11-ACT-T03"):
            with self.subTest(task=task_id):
                task = tasks[task_id]
                expected = [task_id.lower(), "n2d-p11-act-m01", "n2d-p11-act-m06"]
                if task_id != "N2D-P11-ACT-T01":
                    expected.append("n2d-p11-professional-review-evidence")
                expected.append("p11-horizontal-call-contract")
                self.assertEqual(task["required_resources"], expected)
                conditional_ids = {item["resource_id"] for item in task["conditional_resources"]}
                self.assertTrue({
                    "n2d-p11-act-m02", "n2d-p11-act-m03", "n2d-p11-act-m04",
                    "n2d-p11-act-m05", "n2d-p11-act-au-dictionary",
                    "n2d-p11-act-emotion-recipes", "n2d-p11-world-state-contract",
                    "n2d-p11-professional-review-contract", "n2d-p11-block-m04",
                } <= conditional_ids)


if __name__ == "__main__":
    unittest.main()
