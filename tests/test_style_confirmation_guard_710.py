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
    def test_registered_media_and_confirmed_branches(self):
        import production  # Register the installed style library.
        from production_records import confirmed_style_medium
        roles = {"character": "二维线稿", "background": "三维环境"}
        data = style_data({"status": "confirmed", "basis": "user_selected_card", "source": "用户选定"})
        for key, fields, medium in (("01", {}, "live_action"), ("29", {}, "animation_2d"),
                                    ("65", {}, "animation_3d"), ("28", {"hybrid_roles": roles}, "hybrid"),
                                    ("47", {"branch": "live-action"}, "live_action"),
                                    ("custom", {"branch": "animation_2d"}, "animation_2d")):
            with self.subTest(key=key):
                data["style_ref"] = {"id": key, "version": "1", **fields}
                self.assertEqual(confirmed_style_medium(data), medium)
        for ref in ({}, {"id": "01", "version": "old"}, {"id": "01", "sha256": "obsolete"},
                    {"id": "47"}, {"id": "47", "branch": "animation_2d"},
                    {"id": "28", "hybrid_roles": {"character": "人物"}},
                    {"id": "29", "branch": "live_action"}, {"id": "custom", "branch": "guess"}):
            data["style_ref"] = {"version": "1", **ref}
            with self.subTest(ref=ref), self.assertRaises(Error):
                confirmed_style_medium(data)
        data["style_ref"] = {"id": "01", "version": "1", "confirmation_source": "旧来源"}
        data["confirmation"]["status"] = "recommended"
        with self.assertRaises(Error) as caught:
            confirmed_style_medium(data)
        self.assertEqual(caught.exception.code, "STYLE_DECISION_REQUIRED")

    def test_recommendation_and_scoped_delegation_at_visual_gate(self):
        import production  # Register the installed style library.
        from production_validation import visual_release_checks

        data = style_data({"status": "recommended", "basis": "agent_professional_selection",
                           "source": "本次测试候选"})
        data["style_ref"]["id"] = "09"
        row = dict(scope={"workline": "A"}, kind="style", source_locator={"path": "style.md"}, payload=data)

        def gate():
            readiness = {"confirmed_spec": {"aspect_ratio": "9:16", "medium": "live_action"}}
            result, = visual_release_checks(ROOT, "A", [row], readiness)
            self.assertEqual(result["id"], "P10_STYLE_MEDIUM")
            return result.get("diagnostic", {}).get("code", result["status"])

        self.assertEqual(gate(), "STYLE_DECISION_REQUIRED")
        data["confirmation"]["status"] = "confirmed"
        self.assertEqual(gate(), "STYLE_CONFIRMATION_REQUIRES_USER")
        data["confirmation"].update(basis="user_delegated_agent_selection", source="测试委托 A 线茶棚")
        self.assertEqual(gate(), "PASS")
        data["style_ref"]["version"] = "obsolete"
        self.assertEqual(gate(), "STALE_STYLE_VERSION")
        data["style_ref"].update(version="1", id="29")
        self.assertEqual(gate(), "STYLE_MEDIUM_MISMATCH")
        data["style_ref"]["id"] = "09"
        self.assertEqual(gate(), "PASS")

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
        self.assertIn("visual-asset-prompt-design/SKILL.md#N2D-P10-T02", p0b)
        self.assertRegex(p0b, r"推荐.*明确采纳.*另选.*授权代选.*才写 confirmed")
        self.assertRegex(p0b, r"未回复.*recommended.*不得锁定")
        self.assertNotIn("推荐本身不得触发 NEEDS_DECISION", skill)
        self.assertNotIn("用户没有要求参与选型时，先给出首选和专业依据，再继续完成风格基准", protocol)


if __name__ == "__main__":
    unittest.main()
