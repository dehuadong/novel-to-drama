import json
import re
import unittest
from pathlib import Path
from anchor_utils import location_count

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
        for source in (au, recipes):
            self.assertNotIn("N2D-P11-ACT-", source)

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
        rows = {name.strip(): "".join((action + alternative).split())
                for name, action, alternative in re.findall(
                    r"^\| ([^|]+) \|([^|]+)\|([^|]+)\|", recipes, re.M)}
        # Check the selected action, not the spelling of the emotion label.
        shapes = {
            "快乐": "AU12.*AU6", "悲伤": "AU1内眉.*睑缘收紧.*AU7",
            "愤怒": "松唇.*AU27", "恐惧": "AU4.*聚拢", "惊讶": "AU26.*持续.*(?:不能|不可|不得).*真假",
            "厌恶": "AU9皱鼻.*AU10", "轻蔑": "AU10.*AU14",
            "开怀笑": "AU12.*AU6.*眼颊", "社交笑": "AU12.*不凭.*真伪", "玩味": "单侧AU12", "苦笑": "AU12.*AU15.*分时",
            "抿唇决心": "AU24.*开口前.*解除", "高度隐忍": "AU23.*AU24", "紧张或尴尬": "AU20.*松开",
            "口是心非": "垂眼另记.*睑缘收紧.*AU7", "隐瞒时的泄露": "已证隐瞒.*不能证明撒谎",
            "害羞或心动": "AU5.*AU12", "愣住": "AU25.*AU26", "痛苦": "AU6.*AU7",
            "哭泣": "鼻酸或鼻红不能.*皱鼻.*横褶.*AU9", "疲惫或无奈": "AU44.{0,10}(?:半合|半垂).{0,10}(?:闭眼|完全闭合).{0,8}AU43",
            "挑眉": "单侧AU2", "来兴致": "AU5.*新信息", "单眼示意": "AU46.*另一眼",
            "傲慢或掌控": "半垂不等于AU7", "释然": "原有AU4.*解除",
        }
        self.assertEqual(rows.keys(), shapes.keys())
        for key, pattern in shapes.items():
            with self.subTest(candidate=key):
                self.assertRegex(rows[key], pattern)
        self.assertNotRegex(recipes, r"(?m)直接套|一律照搬|直接投喂|\d\s*(?:秒|s\b|%)|^\s*- EN:")
        self.assertNotRegex(recipes, r"AU43\s*半|(?:鼻酸|鼻红|垂眼)\s*[（(]?AU(?:7|9)\b")
        self.assertNotRegex(recipes, r"(?:必须|强制|一律)(?:使用|套用|照搬)(?:该|本)?配方")
        known = set(re.findall(r"^\| (AU\d+) ", (SKILL / "references/facs-au-dictionary.md").read_text(), re.M))
        self.assertFalse(set(re.findall(r"AU\d+", recipes)) - known)

    def test_act_facial_method_checks_visibility_timing_and_speech(self):
        method = (SKILL / "references/facs-and-micro-expression.md").read_text(encoding="utf-8")
        compact = "".join(method.split())
        for pattern in (r"普通文戏(?:不强制|无需|不要求)编码", r"物件特写.{0,5}不触发", r"事先知情.*依据",
                        r"背面.*不写眼睑", r"遮眼.{0,15}头位", r"角色左右.*画面左右.*不换侧",
                        r"压唇.{0,8}开口.{0,8}(?:松开|放松)", r"冲突.*弃用", r"不得.{0,30}持续长短判真假"):
            self.assertRegex(compact, pattern)

    def test_delivery_review_module_is_a_compact_contract_not_a_second_method_library(self):
        text = (SKILL / "references/templates-and-review.md").read_text(encoding="utf-8")
        for pattern in ("原句.*动作顺序", "理解先后.*口型.*可见范围.*持物", "独审.*自验",
                        "只读.*professional_review.*修订不作独审", "写权.*版本.*project affected",
                        "复验邻镜.*原实例.*解除条件"):
            self.assertRegex(text, pattern)
        self.assertNotIn("findings[].locator", text)

    def test_act_entry_decides_conditions_before_assembly(self):
        text = (SKILL / "SKILL.md").read_text()
        conditions = set(re.findall(r"（([a-z_]+)）", text))
        self.assertEqual(len(conditions), 17)
        for definition in json.loads(TASKS.read_text())["tasks"]:
            if definition["id"].startswith("N2D-P11-ACT-"):
                self.assertEqual(conditions, definition["optional_context_choices"].keys())
        self.assertRegex(text, "未知.*不能当作关闭")
        self.assertRegex(text, "隐忍.*物件特写本身不触发")
        self.assertRegex(text, "三项独立.*逐码")

    def test_act_profile_connects_stable_traits_to_scene_constraints(self):
        profile = (SKILL / "references/character-performance.md").read_text()
        for pattern in ("常态.*暂态.*长期变化.*伤损.*不自动恢复", "触发.*停止条件.*不逐镜",
                        "支撑.*重心.*节奏.*开放度.*呼吸", "双手受限.*保留目标.*静候.*不加道具",
                        "起步.*行进.*转向.*停步.*负重.*恢复", "微扫视.*眨眼.*眼神光.*不增设光源.*静止.*眼头.*节拍.*不抢演",
                        "焦外.*不可辨就省略", "声线.*情绪色.*力度.*音质表现.*节奏"):
            self.assertRegex("".join(profile.split()), pattern)

    def test_act_methods_preserve_authority_recovery_and_visibility(self):
        core = (SKILL / "references/core.md").read_text()
        for pattern in ("同时理解且行动条件(?:相同|一致)可同步回应.*先后听见不能无因齐动", "焦点移来前.*移来后",
                        "摄影机移动.*被挡.*重现.*不.*重演", "背拍.*肩背.*不重置"):
            self.assertRegex(core, pattern)
        for path in SKILL.rglob("*.md"):
            self.assertNotRegex(path.read_text(), r"N2D-(?:ENTRY-P11-ACT|P11-ACT-)|<!--")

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
                self.assertEqual(registry[resource_id].get("anchor", resource_id.upper()), anchor)
                self.assertEqual(registry[resource_id]["path"], path)
                body = (ROOT / ".agents/skills" / path).read_text(encoding="utf-8")
                if resource_id.endswith(("m01", "m03", "m04")):
                    self.assertEqual(location_count(ROOT / ".agents/skills" / path, anchor), 1)
                else:
                    self.assertNotIn("anchor", registry[resource_id])
                    self.assertNotIn("heading", registry[resource_id])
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
                    "n2d-p11-professional-review-contract", "n2d-p11-tpl-state",
                } <= conditional_ids)


if __name__ == "__main__":
    unittest.main()
