import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register explicit production specialist module paths.
from production_resources import task, resource


class StyleTaskAssemblyTests(unittest.TestCase):
    def test_complete_shared_resource(self):
        content = resource("style-translation")["content"]
        for marker in ("P10 按专业资产对象转译", "跨阶段编译与验收接口",
                       "候选参数取舍与参考职责边界", "style_group_reason"):
            self.assertIn(marker, content)

    def test_independent_task_entry_without_style_reselection(self):
        contexts = {
            "N2D-P10-T02": {},
            "N2D-P10-T03": {"character_board": "char-4", "group_board": False, "appearance_variant": False},
            "N2D-P10-T04": {"scene_master": True, "scene_five": False,
                            "prop_single": False, "prop_four": False, "empty_white": False, "scene_design": False, "prop_design": False,
                            "static_vfx": False, "continuity_review": False, "state_variant": False, "complex_space": False, "appearance_variant": False, "derivative_variants": False},
            "N2D-P10-T05": {"character_board": "none", "group_board": False, "scene_master": False, "scene_five": False,
                "prop_single": False, "prop_four": False, "empty_white": False, "static_vfx": False, "continuity_review": False,
                "state_variant": False, "scene_design": False, "prop_design": False, "complex_space": False, "appearance_variant": False, "derivative_variants": False},
        }
        contexts["N2D-P11-T03"] = {"real_action": False, "martial_action": False, "fantasy_action": False, "style_fit": False}
        contexts["N2D-P11-T04"] = {"storyboard_artifact": False}
        contexts["N2D-P12-T02"] = {"storyboard_previsualization": False}
        contexts["N2D-P12-T04"] = {"model_capacity": False, "segment_boundaries": False, "reference_mapping": False,
            "storyboard_previsualization": False, "seven_section_body": False,
            "cross_segment_continuity": False, "audio_dialogue_sync": False}
        contexts["N2D-P13-T03"] = {"bgm_cue_sheet": False, "music_search": False, "original_music_prompt": False}
        contexts["N2D-P13-T04"] = {"segment_audio": False, "music_cue": False}
        for phase, numbers in ((11, (3, 4, 5)), (12, (2, 3, 4, 5)), (14, (2, 4, 5))):
            for number in numbers:
                contexts.setdefault(f"N2D-P{phase}-T{number:02d}", {})
        for key, context in contexts.items():
            with self.subTest(task=key):
                result = task(key, context=context if key not in ("N2D-P10-T01",) else {"continuity_review": False})
                resources = {item["id"]: item["content"] for item in result["resources"]}
                if key not in ("N2D-P13-T03", "N2D-P13-T04"):
                    self.assertIn("N2D-STYLE-TRANSLATE", resources[key.lower()])
                if key not in ("N2D-P13-T03", "N2D-P13-T04"):
                    self.assertEqual(resources["style-translation"], resource("style-translation")["content"])

    def test_unrelated_coverage_does_not_force_style(self):
        for key in ("N2D-P10-T01", "N2D-P14-T01"):
            with self.subTest(task=key):
                self.assertNotIn("style-translation", {r["id"] for r in task(key, context={"continuity_review": False} if key == "N2D-P10-T01" else {})["resources"]})


if __name__ == "__main__":
    unittest.main()
