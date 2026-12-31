import json
import re
import sys
import unittest
from pathlib import Path
from anchor_utils import anchor_count, has_anchor, heading_anchors

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/p10_prompt_examples.json"
TEMPLATES = ROOT / ".agents/skills/visual-asset-prompt-design/references/asset-image-layout-and-purity.md"


sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
import production  # Register specialist modules.
from production_templates import compile_template


class P10PromptExamples(unittest.TestCase):
    def test_same_board_examples_compile_as_changes_only(self):
        from production_compile import compile_prompt
        from production_resources import resource
        from production_templates import master_contract
        text = resource("n2d-p10-m10")["content"]
        for letter, template in zip("ABCDE", ("CHAR-4", "CHAR-4", "SCENE-MASTER", "SCENE-MASTER", "PROP-1")):
            with self.subTest(example=letter):
                change = text.split("##### 示例" + letter + "：")[1].split("```text")[1].split("```")[0].strip()
                field, _ = master_contract(template)
                source = dict(asset="source", template_id=template, role="primary", status="planned")
                source[field] = "example"
                request = dict(schema_version=1, template_id=template, references=[source],
                               creation_mode="derivative", values=dict(changes=change))
                request[field] = "example"
                result = compile_prompt("image", request)
                self.assertEqual(result["prompt"], change)
                self.assertEqual(result["source_comparison"], "NOT_EVALUATED")
                self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")
                self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")

    def test_tea_shed_reverse_view_preserves_world_axis_and_shadow(self):
        keys = [s["name"] for s in compile_template("SCENE-5")["slots"]]
        facts = ["真人实景暖灰，暗部留木纹", "宋代渡口单间茶棚，北门两柱，中央木桌，西凳东通道，湿砖地",
                 "南墙内梁下向北斜俯，桌与北门之间留出通路",
                 "南墙向北，左凳右通道，桌遮门槛下沿", "北门向南，左通道右凳，桌后见南墙",
                 "东墙向西，隔桌见长凳，桌沿遮凳脚", "西墙向东，越凳见桌，通道靠东墙",
                 "傍晚北门天光，桌影向南，湿地冷青反光", "无标注"]
        values = dict(zip(keys, facts, strict=True))
        body = compile_template("SCENE-5", values)["prompt"]
        for number, fact in enumerate(facts[2:7], 1):
            self.assertIn(f"第{number}格：{fact}。", body)
        self.assertEqual(body.count("桌影向南"), 1)
        # A wrong reverse view is a professional review failure, not a syntax error.
        mirrored = compile_template("SCENE-5", {**values, keys[4]: facts[3]})["prompt"]
        self.assertNotIn(facts[4], mirrored)
        self.assertEqual(mirrored.count(facts[3]), 2)
        self.assertEqual(compile_template("SCENE-5", values)["prompt"], body)

    def test_all_ten_templates_have_independent_examples(self):
        cases = json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]
        anchors = {x for x in heading_anchors(TEMPLATES.read_text(encoding="utf-8")) if x.startswith("N2D-P10-TPL-")}
        self.assertEqual(len(cases), 10)
        self.assertEqual({c["template"] for c in cases}, anchors)
        for case in cases:
            with self.subTest(template=case["template"]):
                prompt = case["prompt"]
                self.assertNotRegex(prompt, r"〔|〕|同上|N2D-|已提供|已上传")
                self.assertIn("生成", prompt)
                self.assertIn("3:2" if case["template"].endswith("CHAR-8") else "16:9", prompt)
                self.assertEqual(case["reference_status"], "planned")
                for ref in case["references"]:
                    self.assertEqual(ref["status"], "planned")
                    self.assertTrue(ref["role"])
                if case["template"].endswith("SCENE-FUSED"):
                    for phrase in ("实景", "通顶", "木梁", "蓝色", "红色", "东窗"):
                        self.assertIn(phrase, prompt)
                    self.assertNotIn("无纹理", prompt)
                if "WHITE-" in case["template"]:
                    for phrase in ("正交轴测", "平行投影", "浅灰白", "无纹理"):
                        self.assertIn(phrase, prompt)
                if "CHAR-" in case["template"]:
                    self.assertIn("纯白无缝背景（#FFFFFF）", prompt)
                    self.assertIn("均匀中性棚拍照明", prompt)
                    self.assertNotIn("纯灰", prompt)
                if "PROP-" in case["template"]:
                    self.assertIn("纯灰无接缝背景", prompt)
                    self.assertIn("柔和均匀中性照明", prompt)

    def test_unnamed_relatives_share_features_and_uniform_but_have_distinct_boards(self):
        slots = [s["name"] for s in compile_template("CHAR-4")["slots"]]
        common = "青布短衣、素色里衫、布鞋白袜"
        features = [("窄颌", "平肩"), ("圆颌", "溜肩")]
        portraits = []
        for jaw, shoulders in features:
            facts = ["真人写实", "棉纤维清晰", f"成年女子，{shoulders}，七头身",
                     f"平眉杏眼，{jaw}，直鼻薄唇", "乌发低束", common]
            body = compile_template("CHAR-4", dict(zip(slots, facts, strict=True)))["prompt"]
            self.assertNotRegex(body, "姐姐|妹妹|亲缘|替身|疤痕|胎记")
            self.assertIn(common, body)
            self.assertIn("平眉杏眼", body)
            portraits.append(body)
        for index, (jaw, shoulders) in enumerate(features):
            for visible in (jaw, shoulders):
                self.assertIn(visible, portraits[index])
                self.assertNotIn(visible, portraits[1 - index])

    def test_static_vfx_and_same_category_character_examples(self):
        data = json.loads((ROOT / "tests/fixtures/p10_asset_matching_examples.json").read_text(encoding="utf-8"))
        effect = data["static_vfx_example"]["prompt"]
        for phrase in ("单幅静态特效", "淡蓝色半透明球形光团", "亮度", "透明度",
                       "边缘", "空间范围", "木杖", "局部照亮"):
            self.assertIn(phrase, effect)
        visible, separator, exclusions = effect.partition("；无人物")
        self.assertTrue(separator, "静态特效必须区分可见事实与禁项")
        for forbidden in ("运动轨迹", "消散过程", "持续时间", "施法动作"):
            self.assertNotIn(forbidden, visible)
            self.assertIn(forbidden, exclusions)
        pair = data["character_pair_example"]["characters"]
        self.assertEqual(len(pair), 2)
        self.assertEqual({item["id"] for item in pair}, {"C-A", "C-B"})
        self.assertNotEqual(pair[0]["prompt"], pair[1]["prompt"])
        for prompt in (item["prompt"] for item in pair):
            self.assertIn("成年男性驿卒", prompt)
            self.assertIn("青灰交领粗布短衣", prompt)
        self.assertIn("长方脸", pair[0]["prompt"])
        self.assertIn("圆方脸", pair[1]["prompt"])
        self.assertIn("左眉尾", pair[0]["prompt"])
        self.assertIn("右颊", pair[1]["prompt"])

    def test_scene_shared_facts(self):
        cases = {c["template"]: c["prompt"] for c in json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]}
        for fact in ("南门至北侧桌案为主轴", "东墙一扇木格窗", "西墙一座木架", "午后东窗漫射自然光"):
            for suffix in ("SCENE-MASTER", "SCENE-5"):
                self.assertIn(fact, cases["N2D-P10-TPL-" + suffix])

    def test_shared_geometry_and_prop_dimensions(self):
        cases = {c["template"]: c["prompt"] for c in json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]}
        for suffix in ("SCENE-MASTER", "SCENE-5", "WHITE-EMPTY", "WHITE-BLOCK"):
            prompt = cases["N2D-P10-TPL-" + suffix]
            for fact in ("东西宽6米", "南北深8米", "净高3.6米", "中央通道畅通"):
                self.assertIn(fact, prompt)
        for suffix in ("PROP-1", "PROP-4"):
            self.assertIn("长30厘米、宽20厘米、高12厘米", cases["N2D-P10-TPL-" + suffix])
        block = cases["N2D-P10-TPL-WHITE-BLOCK"]
        self.assertIn("距南门3米，身体及头部朝北", block)
        self.assertIn("距南门4.5米，身体及头部朝南", block)
        self.assertIn("相隔1.5米", block)
        self.assertIn("约2.8米高机位", cases["N2D-P10-TPL-SCENE-5"])

    def test_template_specific_details(self):
        cases = {c["template"]: c["prompt"] for c in json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]}
        required = {"CHAR-4": ("弱化五官细节", "完整头型"), "CHAR-8": ("前襟以上正面清晰面部", "不裁头裁鞋"),
                    "SCENE-5": ("无黑边", "无额外留白"), "GROUP-3": ("不复制同一张脸", "整装待值状态"),
                    "WHITE-EMPTY": ("从东南方向",), "WHITE-BLOCK": ("从东南方向", "双臂垂放", "不强制消除真实遮挡")}
        for suffix, phrases in required.items():
            for phrase in phrases:
                self.assertIn(phrase, cases["N2D-P10-TPL-" + suffix])
