import json
import sys
import unittest
from pathlib import Path
from anchor_utils import anchor_count

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
sys.path.insert(0, str(SKILLS / "storyboard-director/scripts"))
from production_resources import index, resource, task
from production_state import Error as ConfigError


def read(path):
    return path.read_text(encoding="utf-8")


class StoryboardDeliveryDecisionContractTests(unittest.TestCase):
    def test_stage_entry_owns_decision_before_conditional_resources(self):
        text = read(SKILLS / "storyboard-development/SKILL.md")
        block = resource("n2d-p11-t04")["content"]
        self.assertIn(block, text)
        for phrase in (
            "交付范围先确认", "同工作线、批次、场次", "P0-B 只继承用户明确提出的要求",
            "历史缺件、旧布尔值、沉默或缺参数都不是", "纯诊断不重开交付选择",
            "生产故事板", "剧情推演格", "人工预演附件", "逐镜线稿卡", "动作专项预演",
            "即使推荐只交文字也要请用户确认", "明确授权你代选", "open_questions",
            "NEEDS_DECISION", "只执行确认的类型和范围", "缺依据或范围不一致",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, block)
        self.assertLess(block.index("交付范围先确认"), block.index("storyboard-and-previs.md#N2D-P11-M08"))

    def test_no_default_or_unconfirmed_boolean_before_assembly(self):
        content = resource("n2d-p11-t04")["content"]
        pending = next(line for line in content.splitlines() if "NEEDS_DECISION" in line)
        self.assertIn("未答或暂缓时不得传默认值", pending)
        self.assertIn("open_questions", pending)
        self.assertLess(content.index(pending), content.index("storyboard-and-previs.md#"))
        for selected in (True, False):
            with self.subTest(selected=selected), self.assertRaises(ConfigError) as error:
                task("N2D-P11-T04", context={"storyboard_artifact": selected}, decisions=[])
            self.assertEqual(error.exception.code, "NEEDS_DECISION")

    def test_shot_guidance_preserves_unknown_and_splits_budget_ownership(self):
        text = read(SKILLS / "storyboard-development/SKILL.md")
        self.assertNotIn("不知/无事件", text)
        for fact in ("末次确认事实", "未知区间", "待查来源", "必要事实未核实不得交付"):
            self.assertIn(fact, text)
        self.assertIn("必读 N2D-P11-M07 和 N2D-P11-TPL-SHOT", text)
        shot = resource("n2d-p11-tpl-shot")["content"]
        self.assertEqual(shot.count("4.5 字/秒"), 1)
        self.assertNotIn("4.5 字/秒", text)
        budget = next(line for line in shot.splitlines() if "4.5 字/秒" in line)
        self.assertIn("标点不计", budget)
        self.assertIn("可按 6 字/秒", budget)
        self.assertIn("换气、停顿、拖音", budget)
        self.assertIn("仅普通短促且无指定演法的次要对白", budget)
        self.assertIn("重叠动作不重复计时", budget)
        self.assertIn("镜内不足回分镜调预算", budget)
        self.assertIn("段内不足交 `shot-prompt-design`", budget)
        delivery = resource("n2d-p11-t04")["content"]
        self.assertIn("未知留末次事实与待核区间", delivery)
        self.assertIn("生成容量不足交 shot-prompt-design 重排", delivery)
        self.assertNotIn("由本任务重算段界", delivery)
        self.assertIn("scene_unit_map", delivery)

    def test_storyboard_artifact_requires_valid_explicit_boolean(self):
        with self.assertRaises(ConfigError) as missing:
            task("N2D-P11-T04", context={})
        self.assertEqual(missing.exception.code, "NEEDS_DECISION")
        for value in ("true", 1, None):
            with self.subTest(value=value):
                with self.assertRaises(ConfigError) as invalid:
                    task("N2D-P11-T04", context={"storyboard_artifact": value})
                self.assertEqual(invalid.exception.code, "INVALID_CONTEXT")

    def test_controller_routes_to_stage_entry_without_default_skip(self):
        text = read(SKILLS / "storyboard-director/SKILL.md")
        self.assertIn("storyboard-development/SKILL.md#N2D-P11-T04", text)
        self.assertIn("交付范围先确认", text)
        self.assertIn("不得默认", text)
        self.assertIn("storyboard_artifact=false", text)

    def test_conditional_previs_document_has_no_self_selection_authority(self):
        text = read(SKILLS / "storyboard-development/references/storyboard-and-previs.md")
        self.assertEqual(anchor_count(text, "N2D-P11-M08"), 1)
        self.assertEqual(anchor_count(text, "N2D-P11-TPL-PANEL"), 1)
        for phrase in ("### 2. 已确认的交付范围", "无可追溯的确认记录", "不是用户选择的证据",
                       "不得根据风险、格数或资源存在重新选择", "生产故事板", "剧情推演格",
                       "人工预演附件", "逐镜线稿卡", "动作专项预演"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertNotIn("调用裁决与产物选择", text)
        self.assertNotIn("必须显式填写 storyboard_artifact true/false", text)
        self.assertEqual(anchor_count(text, "N2D-P11-M09"), 0)

    def test_registry_paths_versions_and_extracted_boundaries(self):
        registry = {item["id"]: item for item in json.loads(
            read(SKILLS / "storyboard-director/references/resource-registry.json"))["resources"]}
        self.assertEqual(registry["n2d-p11-m08"]["path"], "storyboard-development/references/storyboard-and-previs.md")
        self.assertEqual(registry["n2d-p11-tpl-panel"]["path"], "storyboard-development/references/storyboard-and-previs.md")
        self.assertEqual(registry["n2d-p11-m08"]["version"], "4")
        self.assertEqual(registry["n2d-p11-tpl-panel"]["version"], "2")
        self.assertEqual(registry["n2d-p11-m07"]["version"], "4")
        self.assertEqual(registry["n2d-p11-m09"]["version"], "5")
        self.assertEqual(registry["n2d-p11-tpl-space"]["version"], "2")

        enabled = task("N2D-P11-T04", context={"storyboard_artifact": True})
        by_id = {item["id"]: item["content"] for item in enabled["resources"]}
        self.assertIn("n2d-p11-m08", by_id)
        self.assertIn("N2D-P11-TPL-PANEL", by_id["n2d-p11-m08"])
        self.assertEqual(anchor_count(by_id["n2d-p11-m08"], "N2D-P11-M09"), 0)
        self.assertIn("动作专项预演", by_id["n2d-p11-m08"])
        self.assertNotIn("### 2. 调用裁决与产物选择", by_id["n2d-p11-m08"])

        disabled = task("N2D-P11-T04", context={"storyboard_artifact": False})
        self.assertNotIn("n2d-p11-m08", {item["id"] for item in disabled["resources"]})

        m07 = resource("n2d-p11-m07")["content"]
        self.assertEqual(anchor_count(m07, "N2D-P11-M08"), 0)
        self.assertNotIn("N2D-P11-TPL-PANEL", m07)
        self.assertIn("N2D-P11-TPL-SHOT", m07)
        self.assertIn("N2D-P11-TPL-STATE", m07)
        self.assertIn("N2D-P11-TPL-SPACE", m07)
        m09 = resource("n2d-p11-m09")["content"]
        self.assertIn("storyboard-and-previs.md#N2D-P11-M08", m09)
        self.assertIn("storyboard-and-previs.md#N2D-P11-TPL-PANEL", m09)

    def test_panel_guidance_separates_mapping_from_build_dependencies(self):
        panel = resource("n2d-p11-tpl-panel")["content"]
        guidance = panel.split("#### 10.1", 1)[1]
        for field in ("source_refs", "uses", "build_dependency", "revision", "sha256"):
            self.assertIn(field, guidance)
        self.assertIn("间接", guidance)
        self.assertIn("逐格", guidance)
        for name, context in (("N2D-P11-T04", {"storyboard_artifact": True}),
                              ("N2D-P11-CAM-T02", {"storyboard_previsualization": True})):
            texts = {r["id"]: r["content"] for r in task(name, context=context)["resources"]}
            method = texts["n2d-p11-m08"]
            self.assertEqual(method.count(panel), 1)
            if name == "N2D-P11-CAM-T02":
                self.assertEqual(texts["n2d-p11-tpl-panel"], panel)
            example = method.split("### 12.", 1)[1]
            self.assertIn("局部", example)
            self.assertIn("逐格", example)
            self.assertRegex(example, r"source_refs.*同一长镜.*递出相位.*接稳相位")
            self.assertRegex(example, r"缺接触相位引用.*不能交付.*重取原格.*前格.*后格")

    def test_registered_guidance_in_tasks_and_standalone_templates(self):
        def assembled(name, **context):
            return {r["id"]: r["content"] for r in task(name, context=context)["resources"]}

        m07 = resource("n2d-p11-m07")["content"]
        for name, switch in (("N2D-P11-T02", "complex_space"), ("N2D-P11-T04", "storyboard_artifact")):
            for value in (False, True):
                parts = assembled(name, **{switch: value})
                self.assertEqual(parts["n2d-p11-m07"], m07)
                self.assertEqual("n2d-p11-m08" in parts, name == "N2D-P11-T04" and value)
                self.assertNotIn("n2d-p11-tpl-panel", parts)
        for field in ("planned_duration", "ordered_shots", "duration_budget_ms", "phase_ids"):
            self.assertIn(field, m07)
        for internal in ("production_storyboard.py", "production_resources.py", "include_nested_anchors"):
            self.assertNotIn(internal, m07)
        for suffix in ("shot", "space", "state"):
            template = resource("n2d-p11-tpl-" + suffix)["content"]
            self.assertEqual(m07.count(template), 1)
            self.assertNotIn("N2D-P11-TPL-PANEL", template)
        self.assertNotIn("Issue", resource("n2d-p11-m09")["content"])

        method = assembled("N2D-P11-T04", storyboard_artifact=True)["n2d-p11-m08"]
        panel = resource("n2d-p11-tpl-panel")["content"]
        self.assertEqual(method.count(panel), 1)
        self.assertIn("compile preview --config FILE --workline WL --artifact ARTIFACT_ID --record RECORD_ID", method)
        for field in ("source_refs", "locator", "result.prompt", "input_versions.resolved", "--output"):
            self.assertIn(field, panel)
        for internal in ("--input", "开发夹具", "ordered_panels", "page_header", "storyboard_ref",
                         "semantic_status", "media_readiness", "acceptance_status"):
            self.assertNotIn(internal, method)
        self.assertNotIn("### 11.", panel)
        self.assertNotIn("案例 F", panel)

    def test_m07_retains_essential_boundaries_after_compression(self):
        text = read(SKILLS / "storyboard-development/references/storyboard-and-state-templates.md")
        self.assertIn("### 原创正反判例：状态边界", text)
        for phrase in ("道具交接", "跨生成段推门", "画外人物", "摄影投影改变",
                       "跨场继承", "合法省略"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        # A change in panel visibility cannot end an effect or prove unchanged state.
        rows = [line.strip("|").split("|") for line in text.splitlines()
                if line.startswith("|未知、解除、不变|")]
        self.assertEqual(len(rows), 1)
        _, valid, invalid = rows[0]
        self.assertRegex(valid, r"遮挡只影响观察.*熄灭须有证据")
        self.assertIn("无记录即判不变", invalid)
        method = resource("n2d-p11-m08")["content"]
        self.assertRegex(method, r"遮挡不等于离场.*画外人位置未知.*不补站位")
        self.assertNotIn("### 故事板产物路由", text)
        self.assertNotIn("<!-- N2D-P11-M08 -->", text)
        self.assertNotIn("<!-- N2D-P11-TPL-PANEL -->", text)

    def test_p12_default_manual_previs_is_still_independent(self):
        self.assertIn("`shot-prompt-design` 默认人工预演", read(SKILLS / "storyboard-development/SKILL.md"))
        self.assertIn("人工预演", read(SKILLS / "shot-prompt-design/SKILL.md"))


if __name__ == "__main__":
    unittest.main()
