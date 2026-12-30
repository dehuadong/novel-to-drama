import json
import sys
import unittest
from pathlib import Path
from anchor_utils import anchor_count, location_count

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
        self.assertLess(block.index("交付范围先确认"), block.index("storyboard-and-previs.md#N2D-P11-M08"))
        self.assertIn("N2D-P11-BOARD-SCOPE", block)
        for phrase in ("纯诊断不重开", "请用户确认", "明确授权", "代选", "沉默", "不能代选", "实际范围", "文件内来源并集",
                       "manual_previs", "不新增", "不抵扣", "basis", "selections"):
            self.assertIn(phrase, block)
        scope = resource("n2d-p11-board-scope")["content"]
        for term in ("旧 false", "仅免", "storyboard_artifact:false", "final_previs:false", "overrides",
                     "撤回", "revision", "凭证"):
            self.assertIn(term, scope)
        from production_decisions import panel_methods
        for kind in (None, "line_art", "story_deduction", "action_previs", "production"):
            with self.subTest(kind=kind):
                value = {"storyboard_artifact": kind == "production", "basis": "user_confirmed",
                         "selections": [{"selection_kind": kind, "scope_refs": [{"kind": "shot", "id": "S"}]}] if kind else []}
                selected = panel_methods(value)
                self.assertIs(selected, kind is not None)
                self.assertIs(value["storyboard_artifact"], kind == "production")
                for tid in ("N2D-P11-T04", "N2D-P11-T05"):
                    rows = task(tid, context={"storyboard_artifact": selected})["resources"]
                    texts = {row["id"]: row["content"] for row in rows}
                    self.assertEqual("n2d-p11-m08" in texts, selected)
                    if tid == "N2D-P11-T04":
                        self.assertEqual(texts["n2d-p11-board-scope"], scope)
                        self.assertEqual(texts[tid.lower()], block)

    def test_no_default_or_unconfirmed_boolean_before_assembly(self):
        content = resource("n2d-p11-t04")["content"]
        pending = next(line for line in content.splitlines() if "NEEDS_DECISION" in line)
        self.assertIn("不得传默认值", pending)
        self.assertIn("open_questions", pending)
        self.assertLess(content.index(pending), content.index("storyboard-and-previs.md#N2D-P11-M08", content.index("旧契约必读")))
        for selected in (True, False):
            with self.subTest(selected=selected), self.assertRaises(ConfigError) as error:
                task("N2D-P11-T04", context={"storyboard_artifact": selected}, decisions=[])
            self.assertEqual(error.exception.code, "NEEDS_DECISION")

    def test_shot_guidance_preserves_unknown_and_splits_budget_ownership(self):
        text = read(SKILLS / "storyboard-development/SKILL.md")
        self.assertNotIn("不知/无事件", text)
        for fact in ("末次确认事实", "未知区间", "待查来源", "必要事实未核实不得交付"):
            self.assertIn(fact, text)
        self.assertIn("N2D-P11-M07 中的 N2D-P11-TPL-SHOT", resource("n2d-p11-t04")["content"])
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
        for key in ("m08", "tpl-panel", "board-scope"):
            row = resource("n2d-p11-" + key)
            self.assertEqual(location_count(SKILLS / row["path"], row["anchor"]), 1)
            self.assertEqual(anchor_count(text, row["anchor"]), 0)
            self.assertIn(row["content"], text)
        for phrase in ("### 已确认的交付范围", "无可追溯的确认记录", "不是用户选择的证据",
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
        for name, version in (("m08", "6"), ("tpl-panel", "4"), ("m07", "5"),
                              ("m09", "6"), ("tpl-space", "3"), ("tpl-state", "2"),
                              ("tpl-shot", "4"), ("world-state-contract", "2"), ("board-scope", "2")):
            row = registry["n2d-p11-" + name]
            self.assertEqual(row["version"], version)
            self.assertIn(row["heading"], resource(row["id"])["content"].splitlines()[0])

        enabled = task("N2D-P11-T04", context={"storyboard_artifact": True})
        by_id = {item["id"]: item["content"] for item in enabled["resources"]}
        self.assertIn("n2d-p11-m08", by_id)
        self.assertIn(resource("n2d-p11-tpl-panel")["content"], by_id["n2d-p11-m08"])
        self.assertEqual(anchor_count(by_id["n2d-p11-m08"], "N2D-P11-M09"), 0)
        self.assertIn("动作专项预演", by_id["n2d-p11-m08"])
        self.assertNotIn("### 2. 调用裁决与产物选择", by_id["n2d-p11-m08"])

        disabled = task("N2D-P11-T04", context={"storyboard_artifact": False})
        self.assertNotIn("n2d-p11-m08", {item["id"] for item in disabled["resources"]})

        m07 = resource("n2d-p11-m07")["content"]
        self.assertEqual(anchor_count(m07, "N2D-P11-M08"), 0)
        self.assertNotIn("N2D-P11-TPL-PANEL", m07)
        for name in ("shot", "state", "space"):
            self.assertEqual(m07.count(resource("n2d-p11-tpl-" + name)["content"]), 1)
        m09 = resource("n2d-p11-m09")["content"]
        self.assertIn("storyboard-and-previs.md#N2D-P11-M08", m09)
        self.assertIn("每格实际来源", m09)

    def test_panel_guidance_separates_mapping_from_build_dependencies(self):
        panel = resource("n2d-p11-tpl-panel")["content"]
        guidance = panel.split("#### 登记面板取文与复核", 1)[1]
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
                self.assertNotIn("n2d-p11-tpl-panel", texts)
            mapping = method.split("### 映射复核", 1)[1]
            self.assertIn("同镜多格", mapping)
            self.assertRegex(mapping, r"生产板.*occurrences.*所属镜.*时点.*相位.*覆盖")
            self.assertRegex(mapping, r"动作专项.*已选相位.*逐格.*source_refs.*相位所属镜")
            self.assertRegex(mapping, r"只引源镜.*(?:不能|不得|不可)代替.*相位")
            self.assertRegex(mapping, r"漏引.*错引.*授权.*修正映射.*保留正确源稿")
            self.assertRegex(mapping, r"重取原格.*相邻格.*动作.*状态.*复验.*下游")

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
        self.assertNotIn("### 交付验收", panel)
        self.assertNotIn("案例 F", panel)

    def test_m07_retains_essential_boundaries_after_compression(self):
        text = read(SKILLS / "storyboard-development/references/storyboard-and-state-templates.md")
        method = resource("n2d-p11-m07")["content"]
        for phrase in ("接稳未松手", "切镜或分段不重置", "画外或遮挡不等于离场",
                       "不代表走入", "跨场只继承", "合法省略", "确认熄灭才写解除",
                       "未知保留末次确认事实", "有连续依据"):
            self.assertIn(phrase, method)
        method = resource("n2d-p11-m08")["content"]
        self.assertRegex(method, r"遮挡不等于离场.*画外人位置未知.*不补站位")
        self.assertNotIn("### 故事板产物路由", text)
        self.assertNotIn("<!-- N2D-P11-M08 -->", text)
        self.assertNotIn("<!-- N2D-P11-TPL-PANEL -->", text)

    def test_p12_default_manual_previs_is_still_independent(self):
        self.assertIn("`shot-prompt-design` 默认人工预演", read(SKILLS / "storyboard-development/SKILL.md"))
        self.assertIn("人工预演", read(SKILLS / "shot-prompt-design/SKILL.md"))


class DirectorExtras(unittest.TestCase):
    def setUp(self):
        self.data = dict(production_project_id="demo", production_spec=dict(planning_contract="director_segments_v1"))
        self.scope = dict(project="demo", phase="P11", workline="main", unit="EP0001", scene="SC000001", revision="v1")
        self.answers = []
        self.story = dict(selection_kind="story_deduction", scope_refs=[dict(kind="beat", id="B1")])
        self.line = dict(selection_kind="line_art", scope_refs=[dict(kind="shot", id="SC000001-SH000"+i) for i in "12"])
        self.move = dict(selection_kind="action_previs", scope_refs=[dict(kind="phase", id="P2")],
                         interval=dict(shot_ref="SC000001-SH0002", start_ms=100, end_ms=800))

    def answer(self, value, evidence, **scope):
        from test_production_acceptance_gates_728 import user_decision
        n = len(self.answers)
        record = user_decision(str(n), "storyboard_extras", value, dict(self.scope, **scope),
                               f"2026-12-20T00:00:{n:02}Z")
        self.answers.append(dict(record, evidence=evidence))

    def read_task(self, expected, status="READY", scene="SC000001"):
        for tid in ("N2D-P11-T04", "N2D-P11-T05"):
            result = task(tid, project_config=self.data, decisions=self.answers,
                          state=dict(phases=[dict(phase="P11", revision="v1")]),
                          decision_scope=dict(workline="main", unit="EP0001"), context=dict(scene=scene))
            self.assertEqual(result["storyboard_extras"]["status"], status)
            methods = {r["id"]: r["content"] for r in result["resources"]}
            self.assertEqual(len(methods), len(result["resources"]))
            self.assertTrue({"n2d-p11-m07", "n2d-p11-world-state-contract", "n2d-board-layout"} <= methods.keys())
            self.assertEqual("n2d-p11-m09" in methods, tid.endswith("05"))
            self.assertNotIn("n2d-p11-board-scope", methods)
            self.assertEqual({k for k in methods if k.startswith("n2d-p11-m08")},
                             {"n2d-p11-m08-"+k for k in ["director", *expected]})
            self.assertIn("occurrences", methods["n2d-p11-m08-director"])
            for k, term in (("action","支撑脚"), ("story","信息差"), ("line","视平线")):
                if k in expected:
                    self.assertIn(term, methods["n2d-p11-m08-"+k])

    def test_only_named_scopes_and_replacements(self):
        self.read_task([], "NEEDS_DECISION")
        self.answer([self.move], "只看这一招")
        self.read_task(["action"])
        self.read_task([], "NEEDS_DECISION", "SC000002")
        self.answer([self.story, self.line, self.move], "这一场加剧情格和头两镜线稿")
        self.read_task(["action", "story", "line"])
        self.answer([self.line], "只留两镜线稿")
        self.answer([], "其他集全不选", unit="EP0002")
        self.answer([], "旧版撤回", revision="v0")
        self.read_task(["line"])
        self.answer([], "这场专项都不要")
        self.read_task([])
        self.answer(None, "先撤回决定")
        self.read_task([], "NEEDS_DECISION")

    def test_invalid_authority_and_stale_evidence(self):
        for choice in ([dict(self.move, interval=dict(self.move["interval"], end_ms=10))],
                       [dict(self.line, scope_refs=[])], True):
            self.answer(choice, "只要专项")
            self.read_task([], "NEEDS_DECISION")
        self.answer([], "继续")
        self.read_task([], "NEEDS_DECISION")
        self.answer([self.story], "只要剧情格")
        self.read_task(["story"])
        with self.assertRaises(ConfigError):
            task("N2D-P11-T04", project_config=self.data, context={"storyboard_artifact": False})
        self.answers[-1]["source"] = "agent"
        with self.assertRaises(ConfigError):
            self.read_task(["story"])


if __name__ == "__main__":
    unittest.main()
