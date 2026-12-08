import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = ("CHAR-8", "CHAR-4", "SCENE-MASTER", "SCENE-5", "PROP-1",
       "PROP-4", "GROUP-3", "WHITE-EMPTY", "WHITE-BLOCK")


class TemplateTests(unittest.TestCase):
    def call(self, *args):
        p = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"),
                            "template", *args], capture_output=True, text=True, encoding="utf-8")
        return p.returncode, json.loads(p.stdout)

    def test_all_templates(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "values.json"
            for key in IDS:
                with self.subTest(template=key):
                    code, data = self.call(key)
                    self.assertEqual(code, 0, data)
                    slots = data["result"]["slots"]
                    self.assertTrue(slots)
                    values = {s["name"]: "测试事实" + str(i) for i, s in enumerate(slots) if s["required"]}
                    path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
                    code, out = self.call(key, "--input", str(path))
                    self.assertEqual(code, 0, out)
                    prompt = out["result"]["prompt"]
                    self.assertNotIn("〔", prompt)
                    self.assertNotIn("〕", prompt)
                    self.assertEqual(out["result"]["semantic_status"], "NEEDS_REVIEW")
                    self.assertEqual(out["result"]["sha256"], data["result"]["sha256"])
                    self.assertEqual(self.call(key, "--input", str(path))[1], out)
                    for value in values.values():
                        self.assertIn(value, prompt)
                    values["unknown"] = "invalid"
                    path.write_text(json.dumps(values), encoding="utf-8")
                    self.assertEqual(self.call(key, "--input", str(path))[0], 1)
                    del values["unknown"]
                    del values[next(iter(values))]
                    path.write_text(json.dumps(values), encoding="utf-8")
                    self.assertEqual(self.call(key, "--input", str(path))[0], 1)

    def test_back_view_replaces_existing_view(self):
        _, data = self.call("PROP-4")
        slots = data["result"]["slots"]
        values = {s["name"]: "测试事实" for s in slots if s["required"]}
        optional = next(s["name"] for s in slots if not s["required"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "values.json"
            for target, removed in (("右上", "右上：45度侧向完整视图"), ("左下", "左下：顶部俯视")):
                values[optional] = target
                path.write_text(json.dumps(values), encoding="utf-8")
                code, out = self.call("PROP-4", "--input", str(path))
                self.assertEqual(code, 0, out)
                prompt = out["result"]["prompt"]
                self.assertNotIn(removed, prompt)
                self.assertIn(target + "：背面完整视图", prompt)
                for position in ("左上", "右上", "左下", "右下"):
                    self.assertEqual(prompt.count(position + "："), 1)
            values[optional] = "第五格"
            path.write_text(json.dumps(values), encoding="utf-8")
            self.assertEqual(self.call("PROP-4", "--input", str(path))[0], 1)

    def test_scene_planned_reference_and_geometry(self):
        _, data = self.call("SCENE-5")
        slots = data["result"]["slots"]
        facts = [
            "真人写实，木材与灰砖自然质感",
            "古代木构驿站值房，东西宽6米、南北深8米、净高3.6米，南门至北侧桌案为主轴，东墙一扇木格窗，西墙一座木架，中央通道畅通",
            "南侧约2.8米高机位朝北，俯看通道和桌案",
            "南门朝北，通道在前、桌案在后",
            "桌案南侧朝南回望南门，桌案不入镜",
            "东侧朝西见木架，东窗在机位后方",
            "西侧朝东见木格窗，木架在机位后方",
            "午后东窗漫射自然光，空气清澈",
            "有真实参考或明确计划参考时：在图像输入侧引用指定母版，仅写本次机位、光照、天气或状态差异，不重复母版已承载的空间、材质和状态事实；无可引用母版时删除本句，并在正文完整写出首次建立所需的空间事实",
            "无图面文字，格位图外说明",
        ]
        self.assertEqual(len(slots), len(facts))
        values = dict(zip(["完整视觉风格","时代、地域、空间类型、完整空间事实：尺度、固定方向、边界、入口、层级、地标与固定陈设数量位置、材质及当前状态","按空间类型填写真实高角全景的机位、朝向、可见范围与地标关系","正向机位位置、观察方向、前中后景地标及遮挡关系","反向实际机位、回望方向、前中后景地标及遮挡关系","依据固定主轴的左侧观察机位、方向、可见地标及遮挡关系","依据固定主轴的右侧观察机位、方向、可见地标及遮挡关系","时段、世界坐标主光源、色彩、阴影及空气介质","有真实参考或明确计划参考时：在图像输入侧引用指定母版，仅写本次机位、光照、天气或状态差异，不重复母版已承载的空间、材质和状态事实；无可引用母版时删除本句，并在正文完整写出首次建立所需的空间事实","选定图面标注规则"], facts))
        self.assertEqual(set(values), {s["name"] for s in slots})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "values.json"
            path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
            code, out = self.call("SCENE-5", "--input", str(path))
            self.assertEqual(code, 0, out)
            prompt = out["result"]["prompt"]
            for fact in facts:
                self.assertIn(fact, prompt)
            self.assertNotRegex(prompt, r"已提供|已上传|N2D-|〔|〕")
            del values[next(s["name"] for s in slots if not s["required"])]
            path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
            code, out = self.call("SCENE-5", "--input", str(path))
            self.assertEqual(code, 0, out)
            self.assertNotIn("继承计划母版", out["result"]["prompt"])
            self.assertIn(facts[1], out["result"]["prompt"])

    def test_white_model_planned_reference(self):
        _, data = self.call("WHITE-EMPTY")
        slots = data["result"]["slots"]
        facts = [
            "有实际或明确计划场景母版/几何参考时：在图像输入侧引用该参考，只写本次白模所需的几何表达、剖切范围或新增/变化的道具落点，不重复参考已承载的空间布局、固定陈设与比例；不继承摄影机透视和真实材质。无可引用母版/参考时，才完整写出首次建立所需的空间事实",
            "东西宽6米、南北深8米、净高3.6米，南门、北侧一张桌案、东墙一扇窗、西墙一座木架，中央通道畅通",
            "从东南方向观察，移除屋顶及南侧近墙上部，保留门洞及其余墙体",
            "北侧桌案上一个闭合长方木匣，长30厘米、宽20厘米、高12厘米",
        ]
        self.assertEqual(len(slots), len(facts))
        values = dict(zip(["有实际或明确计划场景母版/几何参考时：在图像输入侧引用该参考，只写本次白模所需的几何表达、剖切范围或新增/变化的道具落点，不重复参考已承载的空间布局、固定陈设与比例；不继承摄影机透视和真实材质。无可引用母版/参考时，才完整写出首次建立所需的空间事实","完整空间事实：边界形状、层级、入口、门窗、柱梁、家具数量与方位、通道及关键尺度","室内按实际需要确定移除屋顶及哪一侧近端墙局部剖切，保留门洞和其余高墙；室外按地形确定观察方向","必要独立道具的明确轮廓、状态、数量及固定落点；按实际或明确计划参考写继承指令"], facts))
        self.assertEqual(set(values), {s["name"] for s in slots})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "values.json"
            for planned in (True, False):
                if not planned:
                    del values[slots[0]["name"]]
                path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
                code, out = self.call("WHITE-EMPTY", "--input", str(path))
                self.assertEqual(code, 0, out)
                prompt = out["result"]["prompt"]
                for fact in facts[1:]:
                    self.assertIn(fact, prompt)
                self.assertEqual(facts[0] in prompt, planned)
                for fixed in ("正交轴测", "平行投影", "无纹理哑光浅灰白", "无人偶"):
                    self.assertIn(fixed, prompt)
                self.assertNotRegex(prompt, r"已提供|已上传|N2D-|〔|〕")

    def test_character_medium_and_identity(self):
        examples = {
            "CHAR-4": ["二维水墨动画，细线勾勒与平涂", "纯灰无接缝背景",
                       "均匀墨色层次与布料线条", "成年男性驿卒，瘦长体态，七头身",
                       "长方脸、细眉、左眉尾小痣", "黑发束髻", "灰蓝交领布衣、布鞋"],
            "CHAR-8": ["真人写实，自然皮肤与发丝", "纯灰无接缝背景",
                       "自然皮肤肌理与织物纤维", "成年男性驿卒", "瘦长体态，七头身",
                       "长方脸、细眉、左眉尾小痣", "黑发束髻", "灰蓝交领布衣、布鞋",
                       "右侧五格上二中二下一"],
            "GROUP-3": ["二维水墨动画，细线勾勒与平涂", "纯灰背景、均匀柔和明暗",
                        "古代驿卒，灰蓝交领布衣、束髻、布鞋",
                        "成年男性，体态高矮胖瘦自然不同", "整装待值状态", "十二名驿卒"],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "values.json"
            for key, facts in examples.items():
                with self.subTest(template=key):
                    code, data = self.call(key)
                    self.assertEqual(code, 0, data)
                    slots = data["result"]["slots"]
                    self.assertEqual(len(slots), len(facts))
                    values = dict(zip({"CHAR-4":["已选视觉风格","项目选定的固定纯净无接缝背景","适用媒介的静态材质表现","年龄、性别、身份可见特征、体态及头身比例","完整面部结构及识别点","发型发质","服装层次、材质、颜色、鞋袜及穿戴配饰"],"CHAR-8":["已选视觉风格的完整成像描述","项目选定的纯白或中性纯灰无接缝背景，出稿时只保留一种","适用媒介的静态材质表现","年龄阶段、性别、身份可见特征","身高体态及合理头身比例","骨相、眉眼、鼻唇、肤色、自然肌理、可辨识特征","发型轮廓、发质、束发及发饰","服装廓形、层次、主辅色、材质、穿法、使用痕迹、鞋袜、穿戴配饰","已确认的右侧五格内部布局，如尚未确认则采用明确临时布局并在图外标记"],"GROUP-3":["完整视觉风格","选定纯净背景及光影","群体身份、时代地域、统一服装制式、材质、发式、配饰","年龄性别构成、体态范围及自然个体差异","群体状态","实际需要的群体规模"]}[key], facts))
                    self.assertEqual(set(values), {s["name"] for s in slots})
                    path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
                    code, out = self.call(key, "--input", str(path))
                    self.assertEqual(code, 0, out)
                    prompt = out["result"]["prompt"]
                    for fact in facts:
                        self.assertIn(fact, prompt)
                    self.assertNotRegex(prompt, r"N2D-|〔|〕|同上")
                    if key == "CHAR-4":
                        self.assertIn("严格90度侧面全身", prompt)
                        self.assertIn("弱化五官细节", prompt)
                        self.assertNotIn("八格", prompt)
                    elif key == "CHAR-8":
                        self.assertIn("五个局部特写", prompt)
                        self.assertNotIn("四格", prompt)
                    else:
                        self.assertIn("不复制同一张脸", prompt)

    def test_master_and_prop_professional_examples(self):
        examples = {"SCENE-MASTER":{"选定视觉风格的完整成像描述":"真人写实，木材与灰砖自然质感","时代、地域、空间用途及建筑/自然环境特征":"古代木构驿站值房","空间尺度、固定方向、边界、入口、垂直层级":"东西宽6米、南北深8米、净高3.6米，南门入口","固定陈设或地标的具体数量、方位及相互关系，通行空间":"北侧一张桌案，东墙一扇木格窗，西墙一座木架，中央通道畅通","建筑、地面、墙体、屋顶或自然地貌的材质、色彩、工艺和使用痕迹":"灰砖地、原木梁柱、白灰墙，陈设完好","具体可实现的观察位置":"南门内侧","固定方向或地标":"北侧桌案","主要空间及纵深":"中央通道及室内纵深","按空间类型展开实际可见结构：室内保留完整墙顶，室外保留建筑与地形关系，自然街巷保留道路与地标轴；只保留适用描述":"保留完整墙顶","时段、主光源位置及入射方向、环境反射、阴影、空气介质与当前状态":"午后东窗漫射自然光，空气清澈","项目光影和色彩基调":"低饱和自然木色"},"PROP-1":{"完整视觉风格":"真人写实","道具名、时代地域及用途对应的可见形态":"古代驿站存放文书的长方木匣","尺寸比例":"长30厘米、宽20厘米、高12厘米","轮廓、部件结构及连接":"平盖、后侧双铜铰链、前侧铜扣","材质、工艺、纹样、颜色、使用痕迹":"深褐木材、素面、边角轻微磨损","明确状态及残损范围":"闭合完好","选定固定中性背景":"纯灰背景","水平平拍或轻微俯视的一个确定机位":"轻微俯视","选定标注规则":"无管理文字"},"PROP-4":{"完整视觉风格":"真人写实","选定固定中性背景":"纯灰无接缝背景","道具名、时代用途、尺寸比例、轮廓、结构、材质工艺、色彩纹样、磨损、当前状态":"古代驿站文书木匣，长30厘米、宽20厘米、高12厘米，深褐木材，平盖、后侧双铜铰链、前侧铜扣，边角轻微磨损，闭合完好","关键结构或纹样特写":"前侧铜扣结构特写","若关键叙事信息在背面，将一个非必要格明确替换为背面完整视图；最终只保留确定四格，不增加格数":"左下","选定标注规则":"无管理文字"}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "values.json"
            for key, values in examples.items():
                with self.subTest(template=key):
                    code, data = self.call(key)
                    self.assertEqual(code, 0, data)
                    self.assertEqual(set(values), {s["name"] for s in data["result"]["slots"]})
                    path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
                    code, out = self.call(key, "--input", str(path))
                    self.assertEqual(code, 0, out)
                    prompt = out["result"]["prompt"]
                    self.assertNotRegex(prompt, r"N2D-|〔|〕|同上")
                    if key == "SCENE-MASTER":
                        self.assertIn("保留完整墙顶", prompt)
                        self.assertIn("中央通道畅通", prompt)
                    else:
                        self.assertIn("长30厘米、宽20厘米、高12厘米", prompt)
                        self.assertIn("闭合完好", prompt)
                        self.assertIn("柔和均匀中性照明", prompt)
                    if key == "PROP-4":
                        self.assertIn("左下：背面完整视图", prompt)
                        self.assertNotIn("左下：顶部俯视", prompt)

    def test_back_view_preserves_interpolated_facts(self):
        _, data = self.call("PROP-4")
        slots = data["result"]["slots"]
        values = {s["name"]: "测试事实" for s in slots if s["required"]}
        control = next(s["name"] for s in slots if not s["required"])
        values[control] = "右上"
        fact = "铭文原样为右上：45度侧向完整视图，另有刻字右上。"
        values[next(s["name"] for s in slots if s["name"].startswith("道具名"))] = fact
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "values.json"
            path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
            code, out = self.call("PROP-4", "--input", str(path))
            self.assertEqual(code, 0, out)
            prompt = out["result"]["prompt"]
            self.assertIn(fact, prompt)
            self.assertIn("右上：背面完整视图", prompt)
            self.assertEqual(prompt.count("右上：45度侧向完整视图"), 1)

    def test_shared_style_to_independent_prompt(self):
        def cli(*args):
            p = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), *args],
                               capture_output=True, text=True, encoding="utf-8")
            return p.returncode, json.loads(p.stdout)
        code, listing = cli("style", "list")
        self.assertEqual(code, 0, listing)
        self.assertEqual(len(listing["result"]["cards"]), 74)
        code, selected = cli("style", "recommend", "--media", "live_action", "--selected-id", "01")
        self.assertEqual(code, 0, selected)
        self.assertEqual(selected["result"]["selected_id"], "01")
        code, extracted = cli("style", "extract", "--id", "01", "--phase", "P10", "--version", "1")
        self.assertEqual(code, 0, extracted)
        params = extracted["result"]["parameters"]
        self.assertEqual(len(params), 10)
        self.assertNotIn("performance", params)
        self.assertIn("胶片", params["imaging"]["baseline_candidate"])
        # Explicit professional translation: retain imaging, not dramatic lighting,
        # costume substitutions, weather, or motion from the candidate card.
        values = {
            "已选视觉风格": "真人写实，大画幅胶片色彩观感，纯净黑位与清晰色块",
            "项目选定的固定纯净无接缝背景": "纯灰无接缝背景",
            "适用媒介的静态材质表现": "自然皮肤肌理与棉布纤维",
            "年龄、性别、身份可见特征、体态及头身比例": "成年男性驿卒，瘦长体态，七头身",
            "完整面部结构及识别点": "长方脸、细眉、左眉尾小痣",
            "发型发质": "黑发束髻",
            "服装层次、材质、颜色、鞋袜及穿戴配饰": "灰蓝交领棉布衣、布鞋",
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
            code, compiled = cli("template", "CHAR-4", "--input", str(path))
            self.assertEqual(code, 0, compiled)
            prompt = compiled["result"]["prompt"]
            for fact in values.values():
                self.assertIn(fact, prompt)
            self.assertIn("柔和均匀中性照明", prompt)
            self.assertNotRegex(prompt, r"张艺谋|N2D-|M07|1:8|暴雨|120fps|玄甲|〔|〕")
            path.write_text(json.dumps({"prompt": prompt, "references": []}, ensure_ascii=False), encoding="utf-8")
            code, checked = cli("prompt-check", "--input", str(path))
            self.assertEqual(code, 0, checked)
            self.assertEqual(checked["result"]["media_readiness"], "NOT_APPLICABLE")

    def test_shared_style_cross_phase_and_media_decisions(self):
        def cli(*args):
            p = subprocess.run([sys.executable, str(ROOT / "scripts/n2d.py"), "style", *args],
                               capture_output=True, text=True, encoding="utf-8")
            return p.returncode, json.loads(p.stdout)
        code, listing = cli("list")
        self.assertEqual(code, 0, listing)
        cards = listing["result"]["cards"]
        self.assertEqual(len(cards), 74)
        for medium in ("二维", "三维", "分支", "混合"):
            card = next(c for c in cards if c["medium"] == medium)
            args = ["extract", "--id", card["id"], "--version", card["version"]]
            extra = []
            if medium == "分支":
                self.assertEqual(cli(*args, "--phase", "P10")[0], 2)
                branch = {"真人": "live_action", "二维": "animation_2d", "三维": "animation_3d", "混合": "hybrid"}[card["branches"][0]]
                extra = ["--branch", branch]
            elif medium == "混合":
                self.assertEqual(cli(*args, "--phase", "P10")[0], 2)
                extra = ["--hybrid-roles", json.dumps({"character": "二维线描", "background": "三维空间"})]
            results = {}
            for phase in ("P10", "P11", "P12", "P14"):
                code, out = cli(*args, "--phase", phase, *extra)
                self.assertEqual(code, 0, out)
                results[phase] = out["result"]
                self.assertEqual(out["result"]["version"], card["version"])
            base = results["P10"]["parameters"]
            self.assertEqual(len(base), 10)
            for phase in ("P11", "P12", "P14"):
                params = results[phase]["parameters"]
                self.assertEqual(len(params), 11)
                self.assertEqual({k: params[k] for k in base}, base)
            self.assertEqual(cli("extract", "--id", card["id"], "--version", "invalid", "--phase", "P10", *extra)[0], 1)

    def test_unknown_template(self):
        self.assertEqual(self.call("NOT-A-TEMPLATE")[0], 1)


if __name__ == "__main__":
    unittest.main()
