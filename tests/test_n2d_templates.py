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
            "继承计划母版的布局、材质和状态，仅改变观察机位",
            "无图面文字，格位图外说明",
        ]
        self.assertEqual(len(slots), len(facts))
        values = dict(zip((s["name"] for s in slots), facts))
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
            "继承计划场景母版的空间布局、固定陈设与比例，不继承摄影机透视和材质",
            "东西宽6米、南北深8米、净高3.6米，南门、北侧一张桌案、东墙一扇窗、西墙一座木架，中央通道畅通",
            "从东南方向观察，移除屋顶及南侧近墙上部，保留门洞及其余墙体",
            "北侧桌案上一个闭合长方木匣，长30厘米、宽20厘米、高12厘米",
        ]
        self.assertEqual(len(slots), len(facts))
        values = dict(zip((s["name"] for s in slots), facts))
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
                    values = dict(zip((s["name"] for s in slots), facts))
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

    def test_unknown_template(self):
        self.assertEqual(self.call("NOT-A-TEMPLATE")[0], 1)


if __name__ == "__main__":
    unittest.main()
