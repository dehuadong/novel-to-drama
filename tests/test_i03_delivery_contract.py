"""I03 delivery contract: upstream style/white-block/P13 prerequisites and resource assembly."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
import production  # noqa: F401
from production_audio import SECTION_TITLES
from production_resources import task, resource
from test_n2d_resources import task_context


def ids(task_id, context=None):
    ctx = task_context(task_id)
    ctx.update(context or {})
    return {item["id"] for item in task(task_id, context=ctx)["resources"]}


class I03DeliveryContractTests(unittest.TestCase):
    def test_p10_standing_white_assembly_owns_the_template(self):
        base = task_context("N2D-P10-T04")
        selected = ids("N2D-P10-T04", {"standing_white": True})
        self.assertIn("n2d-p10-m08", selected)
        self.assertIn("n2d-p10-tpl-white-block", selected)
        self.assertNotIn("n2d-p10-tpl-white-empty", selected)
        empty = ids("N2D-P10-T04", {"empty_white": True})
        self.assertIn("n2d-p10-tpl-white-empty", empty)
        self.assertNotIn("n2d-p10-tpl-white-block", empty)
        self.assertIn("standing_white", task("N2D-P10-T04", context=base)["context_choices"])
        self.assertIn("standing_white", task_context("N2D-P10-T05"))

    def test_voice_profile_baseline_runs_before_p11_and_p12(self):
        self.assertEqual(task("N2D-P13-T01")["dependencies"], ["N2D-P10-T03"])
        self.assertNotIn("N2D-P12-T05", task("N2D-P13-T01")["dependencies"])
        self.assertIn("N2D-P12-T05", task("N2D-P13-T02")["dependencies"])
        for task_id in ("N2D-P11-T01", "N2D-P12-T01", "N2D-P12-T03", "N2D-P12-T05"):
            context = {} if task_id == "N2D-P11-T01" else {"model_adapter": "seedance25"}
            self.assertIn("N2D-P13-T01", task(task_id, context=context)["dependencies"])

    def test_p13_new_resources_and_always_required_audiovisual_presets(self):
        for key in ("n2d-p13-audiovisual-presets", "n2d-p13-dialect-voice-control-dictionary"):
            self.assertTrue(resource(key)["content"].strip())
        self.assertIn("n2d-p13-audiovisual-presets", ids("N2D-P13-T01"))
        dialect = "n2d-p13-dialect-voice-control-dictionary"
        for stage in ("N2D-P13-T01", "N2D-P13-T02"):
            with self.subTest(stage=stage):
                self.assertNotIn(dialect, ids(stage))
                self.assertNotIn(dialect, ids(stage, {"confirmed_accent": False}))
                self.assertIn(dialect, ids(stage, {"confirmed_accent": True}))
        self.assertIn("n2d-p13-audiovisual-presets", ids("N2D-P13-T03",
                                                        {"music_search": False,
                                                         "original_music_prompt": False}))
        t03 = task("N2D-P13-T03", context={"music_search": False, "original_music_prompt": False})
        self.assertNotIn("bgm_cue_sheet", t03["context_choices"])
        m03 = next(r for r in t03["resources"] if r["id"] == "n2d-p13-m03")["content"]
        for term in ("BGM Cue Sheet", "音乐检索与筛选", "AI原创音乐提示词", "Cue结构化记录接口"):
            self.assertIn(term, m03)

    def test_i03_documents_use_the_new_contract_terms(self):
        p10 = (ROOT / ".agents/skills/visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        for term in ("standing_white", "WB06", "成像与形体", "表演幅度与细节", "图N｜中文名称｜模板/造型名称",
                     "图号｜资产类别｜中文资产名称｜模板/造型/状态名称｜目标状态｜出图提示词位置"):
            self.assertIn(term, p10)
        self.assertNotIn("WHITE-BLOCK 仍属于 P11", p10)
        shot = resource("n2d-p11-tpl-shot")["content"]
        for selected in (False, True):
            rows = task("N2D-P11-T04", context={"storyboard_artifact": selected})["resources"]
            texts = {row["id"]: row["content"] for row in rows}
            self.assertRegex(texts["n2d-p11-t04"], r"必读[^。]*N2D-P11-M07")
            self.assertIn("N2D-P11-TPL-SHOT", texts["n2d-p11-t04"])
            self.assertEqual(texts["n2d-p11-m07"].count(shot), 1)
            self.assertEqual(sum(row["content"].count(shot) for row in rows), 1)
        example = shot.split("```text", 1)[1].split("```", 1)[0]
        self.assertEqual([line.partition("：")[0] for line in example.splitlines() if "：" in line],
                         ["时间预算", "叙事任务", "摄影", "构图", "调度", "表演与动作", "光影", "声音", "台词", "剪辑"])
        for n in range(1, 5):
            tid = f"N2D-P13-T0{n}"
            texts = {r["id"]: r["content"] for r in task(tid, context=task_context(tid))["resources"]}
            entry = texts[tid.lower()]
            module = f"n2d-p13-m0{n}"
            self.assertIn("voice-sound-music-editing.md#" + module.upper(), entry)
            self.assertEqual(texts[module], resource(module)["content"])
            if n in (1, 2):
                self.assertIn("N2D-P13-DIALECT-VOICE", entry)
            if n in (1, 3):
                self.assertIn("N2D-P13-AUDIOVISUAL-PRESETS", entry)
            if n == 1:
                self.assertIn("voice-profiles.md", entry)
                for term in ("工作线声景基准", "完整音色描述", "固定声线锁", "description_locator",
                             "lock_locator", "Voice Description", "Voice Lock"):
                    self.assertIn(term, texts[module])
            if n == 2:
                for term in ("performance_locator", "朗读原文：", "声学距离", "重音", "换气"):
                    self.assertIn(term, texts[module])
            if n == 4:
                self.assertIn("N2D-P13-M02", entry)
                self.assertEqual(texts["n2d-p13-m02"], resource("n2d-p13-m02")["content"])
                self.assertIn("真实音频待验", texts[module])
                for i, title in enumerate(SECTION_TITLES, 1):
                    self.assertIn(f"{i}. **{title}**", texts[module])

    def test_p14_templates_follow_task_outputs(self):
        from production_contract import definitions
        templates = {
            "delivery_manifest": ("delivery", ("delivery.md", "范围：工作线｜单元ID", "交付：记录ID@修订",
                                               "1. 覆盖范围", "2. P10 资产与风格", "3. P11 导演分镜",
                                               "4. P12 视频/接线/预演", "5. P13 声音", "6. 实际缺失/未验证项")),
            "delivery_review": ("review", ("review.md", "逐项验收结果", "问题与责任源", "用户验收待确认状态",
                                           "criterion_id", "DLV-01", "DLV-09", "相邻段：", "摘录：", "机械：", "专业：",
                                           "可直接执行", "需补充素材", "需返工", "待用户裁定")),
        }
        outputs = definitions(["P14"])
        for n in range(1, 6):
            tid = f"N2D-P14-T0{n}"
            parts = task(tid, context=task_context(tid))["resources"]
            entry = next(r["content"] for r in parts if r["id"] == tid.lower())
            for kind, (suffix, terms) in templates.items():
                key = "n2d-p14-tpl-" + suffix
                expected = kind in outputs[tid][1]
                with self.subTest(task=tid, template=key):
                    texts = [r["content"] for r in parts if r["id"] == key]
                    self.assertEqual(key.upper() in entry, expected)
                    self.assertEqual(texts, [resource(key)["content"]] if expected else [])
                    if expected:
                        for term in terms:
                            self.assertIn(term, texts[0])

    def test_delivery_methods_reach_their_consumers_including_review_evidence(self):
        for n, terms in ((1, ("先列应交对象", "实际引用", "其他单元")),
                         (3, ("独立取出", "正文块", "多个用途")),
                         (5, ("coverage.registered", "review.md", "criterion_id", "DLV-09", "媒体未验"))):
            task_id = f"N2D-P14-T{n:02d}"
            key = f"n2d-p14-m{n:02d}"
            assembled = task(task_id, context=task_context(task_id))["resources"]
            texts = [r["content"] for r in assembled if r["id"] == key]
            self.assertEqual(texts, [resource(key)["content"]])
            for term in terms:
                self.assertIn(term, texts[0])

    def test_mixed_action_review_contains_all_required_professional_layers(self):
        doc = (ROOT / "docs/implementation/i03-mixed-action-review.md").read_text(encoding="utf-8")
        for term in ("REAL-T01", "MARTIAL-T01", "FANTASY-T01", "CAM-T01", "BLOCK-T01",
                     "ACT-T01", "EDIT-T01", "DIR-T01", "WB01", "WB02", "WB05", "WB06",
                     "图7", "CUE-002", "声桥", "接触", "蹬地", "水幕", "五名脚夫"):
            self.assertIn(term, doc)


if __name__ == "__main__":
    unittest.main()
