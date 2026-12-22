import json
import subprocess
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
    def test_t02_translates_analysis_into_m09_delivery(self):
        path = ROOT / ".agents/skills/visual-asset-prompt-design/references/style-library-fit-and-selection.md"
        items = {r["id"]: r["content"] for r in task("N2D-P10-T02", context={})["resources"]}
        protocol = items["style-fit"]
        self.assertEqual(protocol.strip(), path.read_text(encoding="utf-8").strip())
        for field in ("production_spec.aspect_ratio", "medium", "production_requirements",
                      "live_action", "animation_2d", "animation_3d", "hybrid_roles", "固定版式"):
            self.assertIn(field, protocol)
        for retired in ("目标时长", "画幅、平台", "媒介未明确且确实影响筛选时"):
            self.assertNotIn(retired, protocol)
        self.assertNotIn("、八维基准、", protocol)
        self.assertNotIn("风格基准只描述静态", protocol)
        self.assertIn("不另交八维表", protocol)
        m09 = items["n2d-p10-m09"].split("确认后 style.md 的固定三部分", 1)[1]
        sections = ("确认风格来源与适用媒介", "视觉执行基准（八项）", "表演与动作执行基准（四项）")
        self.assertIn("、".join(sections), protocol)
        translation = protocol.split("## 八维风格基准与专业转译", 1)[1]
        for title, count in zip(sections[1:], (8, 4)):
            names = m09.split(f"**{title}**：", 1)[1].split("。", 1)[0].split("、")
            self.assertEqual(len(names), count)
            positions = [translation.index(f"**{name}**") for name in names]
            self.assertEqual(positions, sorted(positions))
        for marker in ("时代与地域", "排除项", "不默认加雾", "普通写实", "已确认的特殊效果",
                       "剧本", "实际采用", "静态资产提示词不写动作过程"):
            self.assertIn(marker, translation)

    def test_complete_shared_resource(self):
        content = resource("style-translation")["content"]
        for marker in ("P10 按专业资产对象转译", "跨阶段编译与验收接口",
                       "候选参数取舍与参考职责边界", "style_group_reason"):
            self.assertIn(marker, content)

    def test_shared_translation_separates_selection_from_prompt_evidence(self):
        path = ROOT / ".agents/skills/visual-asset-prompt-design/references/style-library-translation.md"
        content = resource("style-translation")["content"]
        self.assertEqual(content.strip(), path.read_text(encoding="utf-8").strip())
        for marker in ("P10-T02", "每个候选槽", "具体理由与替代技法", "仅记录本次实际采用",
                       "母版未承载或本次改变", "空场无人", "站位人偶", "reference_roles",
                       "negative_constraints", "style_source_ref", "style_required", "NEEDS_REVIEW"):
            with self.subTest(marker=marker):
                self.assertIn(marker, content)

    def test_style_evidence_never_grants_semantic_acceptance(self):
        from production_compile import compile_prompt
        cases = json.loads((ROOT / "tests/fixtures/p10_style_translation_execution.json").read_text(
            encoding="utf-8"))["cases"]
        for case in cases:
            payload = dict(case["payload"])
            matched = compile_prompt("image", payload)
            payload.pop("style_translation")
            missing = compile_prompt("image", payload)
            self.assertEqual(matched["prompt"], missing["prompt"])
            for result, status in ((matched, "EVIDENCE_MATCHED"), (missing, "EVIDENCE_MISSING")):
                with self.subTest(asset=case["id"], status=status):
                    self.assertEqual(result["style_translation"]["status"], status)
                    self.assertEqual(result["style_translation"]["semantic_status"], "NEEDS_REVIEW")
                    self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")

    def test_independent_task_entry_without_style_reselection(self):
        contexts = {
            "N2D-P10-T02": {},
            "N2D-P10-T03": {"character_board": "char-4", "group_board": False, "appearance_variant": False},
            "N2D-P10-T04": {"scene_master": True, "scene_five": False,
                            "prop_single": False, "prop_four": False, "empty_white": False, "standing_white": False, "scene_design": False, "prop_design": False,
                            "static_vfx": False, "continuity_review": False, "state_variant": False, "complex_space": False, "derivative_variants": False},
            "N2D-P10-T05": {"character_board": "none", "group_board": False, "scene_master": False, "scene_five": False,
                "prop_single": False, "prop_four": False, "empty_white": False, "standing_white": False, "static_vfx": False, "continuity_review": False,
                "state_variant": False, "scene_design": False, "prop_design": False, "complex_space": False, "appearance_variant": False, "derivative_variants": False},
        }
        contexts["N2D-P11-T03"] = {"real_action": False, "martial_action": False, "fantasy_action": False, "style_fit": False}
        contexts["N2D-P11-T04"] = {"storyboard_artifact": False}
        contexts["N2D-P12-T04"] = {"model_capacity": False, "segment_boundaries": False, "reference_mapping": False,
            "seven_section_body": False,
            "cross_segment_continuity": False, "audio_dialogue_sync": False}
        contexts["N2D-P13-T03"] = {"music_search": False, "original_music_prompt": False}
        contexts["N2D-P13-T04"] = {"segment_audio": False, "music_cue": False}
        for phase, numbers in ((11, (3, 4, 5)), (12, (2, 3, 4, 5)), (14, (2, 4, 5))):
            for number in numbers:
                contexts.setdefault(f"N2D-P{phase}-T{number:02d}", {})
        video_tasks = {"N2D-P12-T01", "N2D-P12-T02", "N2D-P12-T03", "N2D-P12-T04",
                       "N2D-P12-T05", "N2D-P14-T04"}
        for key, context in contexts.items():
            context = dict(context)
            if key in video_tasks:
                context.setdefault("model_adapter", "seedance25")
            with self.subTest(task=key):
                result = task(key, context=context if key not in ("N2D-P10-T01",) else {"continuity_review": False})
                resources = {item["id"]: item["content"] for item in result["resources"]}
                if key not in ("N2D-P13-T03", "N2D-P13-T04"):
                    self.assertIn("N2D-STYLE-TRANSLATE", resources[key.lower()])
                if key not in ("N2D-P13-T03", "N2D-P13-T04"):
                    self.assertEqual(resources["style-translation"], resource("style-translation")["content"])
                else:
                    self.assertNotIn("style-translation", resources)

    def test_unrelated_coverage_does_not_force_style(self):
        for key in ("N2D-P10-T01", "N2D-P14-T01"):
            with self.subTest(task=key):
                self.assertNotIn("style-translation", {r["id"] for r in task(key, context={"continuity_review": False} if key == "N2D-P10-T01" else {})["resources"]})


    def test_p0b_does_not_select_or_require_visual_style(self):
        for number in range(1, 6):
            with self.subTest(task=number):
                result = task(f"N2D-P0B-T{number:02d}")
                resource_ids = {item["id"] for item in result["resources"]}
                self.assertFalse(any("style" in key for key in resource_ids))
                self.assertFalse(any("style" in item.get("path", "").casefold()
                                     for item in result["resources"]))

    def test_p10_t02_is_the_only_p10_style_selection_entry(self):
        t01 = task("N2D-P10-T01", context={"continuity_review": False})
        t02 = task("N2D-P10-T02")
        t01_ids = {item["id"] for item in t01["resources"]}
        t02_ids = {item["id"] for item in t02["resources"]}
        self.assertNotIn("style-fit", t01_ids)
        self.assertNotIn("style-translation", t01_ids)
        self.assertIn("style-fit", t02_ids)
        self.assertIn("style-translation", t02_ids)
        self.assertIn("n2d-p10-m09", t02_ids)

    def test_recommend_diagnostics_across_both_entries(self):
        skills = ROOT / ".agents/skills"
        for entry in ([str(skills / "storyboard-director/scripts/production.py"), "style"],
                      [str(skills / "visual-asset-prompt-design/scripts/style_library.py")]):
            def run(media, *args, expected):
                proc = subprocess.run([sys.executable, *entry, "recommend", "--media", media, *args],
                                      capture_output=True, text=True, encoding="utf-8")
                payload = json.loads(proc.stdout)
                self.assertEqual((proc.returncode, payload["status"]), expected)
                return payload

            with self.subTest(entry=entry):
                for media, args, status, gate in (
                    ("live_action", ["--task", "无打斗仙侠文戏"], "PARTIAL", "UNRANKED"),
                    ("animation_2d", ["--selected-id", "09"], "NEEDS_DECISION", "CONFLICT"),
                ):
                    payload = run(media, *args, expected=(2, status))
                    diag, = payload["diagnostics"]
                    result = payload["result"]
                    self.assertEqual(diag["code"], result["reason"])
                    self.assertEqual(diag["status"], status)
                    self.assertEqual(diag["gate_id"], "STYLE-RECOMMEND-" + gate)
                    self.assertEqual(diag["actual"]["media"], media)
                    self.assertIn(media, diag["reason"])
                    self.assertEqual(diag["evidence"]["diagnostic"], diag["reason"])
                    self.assertEqual(result["decision_required"], gate == "CONFLICT")
                    self.assertFalse(result["cards"])
                    if gate == "CONFLICT":
                        self.assertEqual(diag["actual"]["selected_id"], "09")
                        self.assertIn("MEDIA_MISMATCH", diag["actual"]["excluded_reasons"])
                    else:
                        self.assertGreater(diag["actual"]["candidate_count"], 0)
                        self.assertEqual(diag["actual"]["matched_metadata_count"], 0)
                error = run("live_action", "--selected-id", "999", expected=(1, "ERROR"))
                diag, = error["diagnostics"]
                self.assertEqual(diag["status"], "FAIL")
                self.assertIn("999", diag["reason"])
                self.assertEqual(diag["code"], "EXECUTION_ERROR" if len(entry) == 2 else "STYLE_LIBRARY_INVALID")
                fixed = run("live_action", "--selected-id", "09", expected=(0, "OK"))
                self.assertEqual(fixed["result"]["recommendation_status"], "USER_SELECTED")
                self.assertFalse(fixed["diagnostics"])
                ranked = run("live_action", "--prefer-tag", "史诗尺度", expected=(0, "OK"))
                self.assertEqual(ranked["result"]["recommendation_status"], "RANKED_CANDIDATES")

    def test_production_cli_keeps_unranked_recommendation_non_blocking(self):
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        result = subprocess.run(
            [sys.executable, str(cli), "style", "recommend", "--media", "live_action",
             "--task", "无打斗仙侠文戏"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "PARTIAL")
        self.assertEqual(payload["result"]["recommendation_status"], "UNRANKED")
        self.assertFalse(payload["result"]["decision_required"])
        self.assertEqual(payload["diagnostics"][0]["code"], "NO_EXPLICIT_METADATA_MATCH")

    def test_production_cli_does_not_block_ranked_recommendation(self):
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        result = subprocess.run(
            [sys.executable, str(cli), "style", "recommend", "--media", "live_action",
             "--prefer-tag", "史诗尺度", "--task", "历史朝堂对峙"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "OK")
        self.assertEqual(payload["result"]["recommendation_status"], "RANKED_CANDIDATES")
        self.assertFalse(payload["result"]["decision_required"])

    def test_production_cli_reports_only_explicit_media_conflict_as_decision(self):
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        result = subprocess.run(
            [sys.executable, str(cli), "style", "recommend", "--media", "animation_2d",
             "--selected-id", "09"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "NEEDS_DECISION")
        self.assertEqual(payload["diagnostics"][0]["code"], "SELECTED_MEDIA_CONFLICT")

    def test_script_led_style_protocol_contract(self):
        skill = (ROOT / ".agents/skills/visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        protocol = (ROOT / ".agents/skills/visual-asset-prompt-design/references/style-library-fit-and-selection.md").read_text(encoding="utf-8")
        p0b = (ROOT / ".agents/skills/storyboard-director/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("P10-T01 必须先完成剧本/资产盘点", skill)
        self.assertNotIn("推荐本身不得触发 NEEDS_DECISION", skill)
        self.assertIn("推荐完成后必须请用户明确采纳", skill)
        self.assertIn("UNRANKED", skill)
        self.assertIn("不把风格设为建项必答项", p0b)
        self.assertIn("剧本视觉需求画像", protocol)
        self.assertIn("不得把 ID 顺序当推荐", protocol)
        self.assertIn("已确认风格直接继承", protocol)


if __name__ == "__main__":
    unittest.main()
