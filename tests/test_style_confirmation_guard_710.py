import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
from production_state import Error
from production_records import validate_data, validate_style_confirmation


def style_data(confirmation=None):
    data = {"style_ref": {"id": "52", "version": "1"}, "slot_decisions": []}
    if confirmation is not None:
        data["confirmation"] = confirmation
    return data


class StyleConfirmationGuardTests(unittest.TestCase):
    def test_agent_recommendation_cannot_be_recorded_as_user_confirmed(self):
        data = style_data({"status": "confirmed", "basis": "agent_professional_selection",
                           "source": "Agent专业判断"})
        with self.assertRaises(Error) as error:
            validate_data("style", data)
        self.assertEqual(error.exception.code, "STYLE_CONFIRMATION_REQUIRES_USER")

    def test_confirmation_requires_explicit_user_basis_and_source(self):
        for basis in ("user_confirmed_recommendation", "user_selected_card",
                      "user_delegated_agent_selection", "existing_user_confirmation"):
            data = style_data({"status": "confirmed", "basis": basis, "source": "用户决定记录 A1"})
            with self.subTest(basis=basis):
                validate_style_confirmation(data)
        with self.assertRaises(Error) as error:
            validate_style_confirmation(style_data({"status": "confirmed", "basis": "user_confirmed_recommendation", "source": ""}))
        self.assertEqual(error.exception.code, "STYLE_CONFIRMATION_SOURCE_REQUIRED")

    def test_recommended_is_allowed_but_not_confirmed(self):
        data = style_data({"status": "recommended", "basis": "agent_professional_selection",
                           "source": "P10-T02 专业推荐，待用户确认"})
        validate_style_confirmation(data)
        validate_data("style", data)

    def test_skill_rules_require_confirmation_after_recommendation(self):
        root = ROOT / ".agents/skills"
        skill = (root / "visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        protocol = (root / "visual-asset-prompt-design/references/style-library-fit-and-selection.md").read_text(encoding="utf-8")
        p0b = (root / "storyboard-director/references/p0-production-contract.md").read_text(encoding="utf-8")
        self.assertIn("推荐完成后必须请用户明确采纳", skill)
        self.assertIn("推荐不等于确认", protocol)
        self.assertIn("不得写 `confirmed`", protocol)
        self.assertIn("用户只确认画幅、只授权执行全流程、未回复或没有反对，不等于确认视觉风格", skill)
        self.assertIn("推荐完成后须在 P10-T02 取得用户明确采纳", p0b)
        self.assertNotIn("推荐本身不得触发 NEEDS_DECISION", skill)
        self.assertNotIn("用户没有要求参与选型时，先给出首选和专业依据，再继续完成风格基准", protocol)


if __name__ == "__main__":
    unittest.main()
