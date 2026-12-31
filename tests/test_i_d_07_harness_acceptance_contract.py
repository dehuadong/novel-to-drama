import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "tests/fixtures/i_d_07_harness_scenarios.json"
FIXTURE = ROOT / "tests/fixtures/i-d-07/synthetic-screenplay.md"
RUNBOOK = ROOT / "docs/tests/parallel-orchestrators/i-d-07-harness-acceptance.md"


class I_D_07HarnessAcceptanceContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
        cls.scenarios = cls.matrix["scenarios"]
        cls.by_id = {item["id"]: item for item in cls.scenarios}
        cls.runbook = RUNBOOK.read_text(encoding="utf-8")
        cls.fixture = FIXTURE.read_text(encoding="utf-8")

    def test_matrix_is_explicitly_unexecuted_until_real_harness_evidence_exists(self):
        self.assertEqual(self.matrix["suite"], "I-D-07")
        self.assertEqual(self.matrix["historical_baseline"], "8b23a5ababdf7917d768f6d22ae6e6cc6cba7315")
        self.assertEqual(self.matrix["status"], "NOT_RUN_REAL_HARNESS")
        self.assertIn("Harness", self.matrix["note"])
        self.assertTrue(all(item.get("status", "NOT_RUN") == "NOT_RUN"
                            for item in self.scenarios))

    def test_all_required_independent_and_negative_scenarios_are_present(self):
        expected = {
            "A-01", "A-02", "A-03", "A-04",
            "B-01", "B-02", "B-03", "B-04",
            "X-01", "X-02", "X-03", "X-04",
        }
        self.assertEqual(set(self.by_id), expected)
        self.assertEqual(len(self.scenarios), len(expected))
        self.assertEqual(self.by_id["A-01"]["kind"], "independent-source")
        self.assertIn("N2D-ENTRY-SCREENPLAY-EXTERNAL", self.by_id["A-02"]["expected"][0])
        self.assertIn("新会话", self.by_id["A-03"]["prompt"])
        self.assertEqual(self.by_id["B-02"]["kind"], "direct-p10-entry")
        self.assertEqual(self.by_id["X-01"]["side"], "A")
        self.assertEqual(self.by_id["X-02"]["side"], "B")
        self.assertEqual(self.by_id["X-03"]["side"], "both")

    def test_each_scenario_has_reproducible_input_and_observable_assertions(self):
        for scenario in self.scenarios:
            with self.subTest(scenario=scenario["id"]):
                self.assertTrue(scenario["prompt"].strip())
                self.assertTrue(scenario["preconditions"])
                self.assertTrue(scenario["expected"])
                self.assertTrue(scenario["forbidden"])
                self.assertTrue(scenario["evidence"])
                evidence = " ".join(scenario["evidence"]).lower()
                self.assertTrue(any(token in evidence for token in ("trace", "session", "workspace", "filesystem")),
                                scenario["id"])

    def test_b_direct_p10_case_explicitly_excludes_a_and_p9_prerequisites(self):
        scenario = self.by_id["B-02"]
        contract = " ".join(scenario["expected"] + scenario["forbidden"])
        self.assertIn("P10", contract)
        self.assertIn("P1-P9/P9 accepted", contract)
        self.assertIn("A config/state", contract)
        self.assertIn("不得要求 P9 accepted", scenario["prompt"])

    def test_a_and_b_negative_cases_require_observable_non_access_not_just_response_text(self):
        for scenario_id in ("A-04", "B-04", "X-01", "X-02"):
            scenario = self.by_id[scenario_id]
            evidence = " ".join(scenario["evidence"])
            self.assertIn("trace", evidence.lower())
            self.assertTrue(any("invoke" in item.lower() or "read" in item.lower()
                                or "search" in item.lower() for item in scenario["evidence"]))

    def test_synthetic_script_fixture_is_versioned_and_read_only(self):
        self.assertIn("Fixture ID：I-D-07-SCRIPT-FIXTURE", self.fixture)
        self.assertIn("Revision：fixture-v1", self.fixture)
        self.assertIn("只读", self.fixture)
        self.assertIn("合成测试输入", self.fixture)
        self.assertIn("synthetic-screenplay.md", self.by_id["B-02"]["prompt"])
        self.assertIn("revision=fixture-v1", self.by_id["B-02"]["prompt"])

    def test_runbook_distinguishes_static_cli_and_real_harness_evidence(self):
        for phrase in (
            "静态契约测试", "CLI 机械集成测试", "真实 Harness 会话",
            "UNVERIFIED", "BLOCKED_ENVIRONMENT", "NOT_RUN",
            "不能以回答文本推断", "不会将其称为真实会话验收",
        ):
            self.assertIn(phrase, self.runbook)

    def test_runbook_requires_separate_sessions_and_never_promotes_simulation_to_pass(self):
        self.assertIn("两个全新会话", self.runbook)
        self.assertIn("两个分离会话", self.runbook)
        self.assertIn("不能记为 PASS", self.runbook)
        self.assertIn("当前连接没有启动独立 Harness 会话", self.runbook)


if __name__ == "__main__":
    unittest.main()
