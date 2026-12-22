import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/p10-style-decision-script.md"
RUNBOOK = ROOT / "docs/tests/p10-style-decision-agent-harness.md"


class P10StyleDecisionAgentHarnessContractTests(unittest.TestCase):
    def test_fixture_is_synthetic_versioned_and_read_only(self):
        text = FIXTURE.read_text(encoding="utf-8")
        self.assertIn("Fixture ID：P10-STYLE-DECISION-SCRIPT", text)
        self.assertIn("Revision：fixture-v1", text)
        self.assertIn("合成测试输入，只读", text)
        self.assertIn("没有超自然事件", text)
        self.assertIn("无必须打斗", text)

    def test_selection_and_reuse_in_assembled_instructions(self):
        # Check the actual task payload, not an Agent execution trace.
        from test_p10_resources import p10_context, task, resource

        def bodies(number, **kwargs):
            key = f"N2D-P10-T0{number}"
            rows = task(key, context=p10_context(key, kwargs))["resources"]
            return {row["id"]: row["content"] for row in rows}

        selection = bodies(2)
        entry = selection["n2d-p10-t02"]
        self.assertLess(entry.index("直接继承"), entry.index("style recommend"))
        self.assertIn("未确认前不选型", entry)
        self.assertIn("用户明确复选", entry)
        self.assertIn("不重复推荐或询问", entry)
        self.assertIn("未获确认只记 recommended", entry)
        self.assertIn("不得写 `confirmed`", selection["style-fit"])
        for obj in (bodies(3, character_board="char-4", appearance_variant=True),
                    bodies(4, scene_master=True, scene_design=True)):
            self.assertEqual(obj["n2d-p10-m09"], selection["n2d-p10-m09"])
            self.assertEqual(obj["style-translation"], selection["style-translation"])
            self.assertNotIn("style recommend", obj["n2d-p10-m09"])
        review = bodies(5, prop_single=True)
        self.assertNotIn("n2d-p10-m09", review)
        self.assertIn("resource n2d-p10-m09", review["style-translation"])
        self.assertEqual(resource("n2d-p10-m09")["content"], selection["n2d-p10-m09"])

    def test_real_agent_harness_is_explicitly_not_run(self):
        text = RUNBOOK.read_text(encoding="utf-8")
        self.assertIn("NOT_RUN_REAL_HARNESS", text)
        self.assertIn("当前执行环境未提供可启动的独立 Harness 会话", text)
        for case in ("A-01", "A-02", "A-03", "A-04", "A-05"):
            with self.subTest(case=case):
                self.assertIn(case, text)
        self.assertIn("不得以单元测试、静态文本检查、模拟输出或回答内容推断", text)

    def test_agent_scenarios_observe_stage_boundaries_and_tool_trace(self):
        text = RUNBOOK.read_text(encoding="utf-8")
        self.assertIn("P0-B → P10-T01 → P10-T02", text)
        self.assertIn("不调用 style list/search/filter/recommend/extract", text)
        self.assertIn("不检索风格库、不选择或推荐风格", text)
        self.assertIn("style CLI 输入/输出", text)
        self.assertIn("不以 ID 顺序假装排序", text)
        self.assertIn("不重复推荐、不重复询问、不被候选覆盖", text)


if __name__ == "__main__":
    unittest.main()
