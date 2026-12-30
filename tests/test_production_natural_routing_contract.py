import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"

PROFESSIONAL = (
    "acting-performance-design", "cinematography-design", "scene-blocking-design",
    "editing-and-transition-design", "fight-scene-director", "visual-effects-design", "director-narrative-design",
)
STAGES = (
    "visual-asset-prompt-design", "storyboard-development", "shot-prompt-design",
    "audio-editing-design", "ai-production-prompt-development",
)


class ProductionNaturalLanguageRoutingContractTests(unittest.TestCase):
    def test_all_professional_entries_route_results_through_object_and_layer(self):
        for name in PROFESSIONAL:
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                if name == "director-narrative-design":
                    for phrase in ("无需建项", "同版获准原文", "只问会改变结果的缺项", "版本与授权"):
                        self.assertIn(phrase, text)
                if name == "acting-performance-design":
                    for fact in ("无需建项", "同版获准原文", "既定风格", "只问会改变结果", "诊断只读", "版本与授权"):
                        self.assertIn(fact, text)
                if name == "cinematography-design":
                    for fact in ("不要求建项或旧镜号", "同版获准原文", "视觉风格", "诊断只读", "版本和权限"):
                        self.assertIn(fact, text)
                if name in ("scene-blocking-design", "editing-and-transition-design"):
                    for fact in ("无需建项", "同版获准原文", "视觉风格", "只问会改变结果", "诊断只读", "版本和权限"):
                        self.assertIn(fact, text)
                self.assertNotIn("storyboard-director/", text)
                self.assertRegex(text, "authorized revision|获准修订")
                self.assertRegex(text, "Leave the draft intact|保留原稿")

    def test_all_stage_entries_route_results_without_keyword_dispatch(self):
        for name in STAGES:
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                self.assertIn("**自然语言", text)
                self.assertIn("对象", text)
                self.assertTrue("只诊断" in text or "只做审查" in text)
                self.assertIn("授权", text)

    def test_director_and_model_routes_resolve_to_owner_tasks(self):
        import json
        controller = SKILLS / "storyboard-director"
        entry = (controller / "SKILL.md").read_text(encoding="utf-8")
        tasks = json.loads((controller / "references/task-definitions.json").read_text(encoding="utf-8"))
        ids = {item["id"] for item in tasks["tasks"]}
        for owner, tid in (("storyboard-development", "N2D-P11-T06"),
                           ("shot-prompt-design", "N2D-P12-T01"),
                           ("storyboard-development", "N2D-P11-T04")):
            self.assertIn(tid, ids)
            self.assertIn(f"{owner}/SKILL.md#{tid}", entry)
            self.assertIn(tid, (SKILLS / owner / "SKILL.md").read_text(encoding="utf-8"))

    def test_controller_and_shared_routing_define_scope_and_clarification(self):
        controller = (SKILLS / "storyboard-director/SKILL.md").read_text(encoding="utf-8")
        routing = (SKILLS / "storyboard-director/references/p11-horizontal-routing.md").read_text(encoding="utf-8")
        self.assertIn("references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING", controller)
        self.assertRegex(controller, r"状态.*交付.*同版.*对象")
        self.assertRegex(controller, r"歧义.*归属.*授权.*澄清")
        self.assertIn("不要求内部编号", controller)
        self.assertRegex(routing, r"只诊断.*只读.*不写回")
        self.assertRegex(routing, r"表达.*所属阶段.*授权修订")
        self.assertIn("N2D-P12-T04", routing)
        self.assertIn("N2D-P11-CAM-T02", routing)
        self.assertIn("只复核实际受影响下游", routing)
        self.assertIn("专业入口直接受理", routing)

    def test_five_stage_entries_name_their_specific_fact_sources(self):
        expected = {
            "visual-asset-prompt-design": ("四格身份母版", "八格细节板", "N2D-P10-T03", "N2D-P10-T04", "N2D-P10-T02"),
            "storyboard-development": (
                "shot-prompt-design/SKILL.md#N2D-P12-T04",
                "cinematography-design/SKILL.md#N2D-P11-CAM-T02",
                "scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T02",
                "editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T02",
            ),
            "shot-prompt-design": ("N2D-P12-T04", "P13", "P10"),
            "audio-editing-design": ("voice-profile", "editing-and-transition-design", "shot-prompt-design"),
            "ai-production-prompt-development": ("P10/P11/P12/P13", "不能由 `ai-production-prompt-development` 直接改上游"),
        }
        for name, needles in expected.items():
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            for needle in needles:
                with self.subTest(skill=name, needle=needle):
                    self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
