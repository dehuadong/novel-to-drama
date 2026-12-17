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
