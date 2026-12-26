import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = ("CHAR-8", "CHAR-4", "SCENE-MASTER", "SCENE-5", "PROP-1",
       "PROP-4", "GROUP-3", "WHITE-EMPTY", "WHITE-BLOCK")


from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register explicit production specialist module paths.
class TemplateTests(unittest.TestCase):
    def test_detail_variant_tracks_the_identity_source_separately(self):
        from production_compile import compile_prompt
        from production_state import ConfigError
        from production_templates import compile_template

        source = dict(asset="face", role="identity", status="planned", template_id="CHAR-4", identity_id="A")
        values = dict(changes="保留眉尾短痣，袖口改为靛蓝布面", composition="按固定格位展示袖口与手部")
        data = dict(schema_version=1, template_id="CHAR-8", creation_mode="derivative",
                    identity_id="A", references=[source], values=values)
        declared = compile_prompt("image", data)
        self.assertEqual(declared["identity_dependency_status"], "DECLARED_ONLY")
        self.assertNotIn("master_dependency_status", declared)
        self.assertNotEqual(declared["sha256"], compile_template("CHAR-8")["sha256"])
        row = dict(kind="image_target", payload=dict(template_id="CHAR-4", identity_id="A"),
                   scope=dict(project="test", workline="line-a"),
                   source_locator=dict(artifact_id="cast", record_id="face"), version=dict(revision="r2"))
        matched = compile_prompt("image", data, resolved_records=[(source, row)])
        self.assertEqual(matched["identity_dependency_status"], "RECORD_MATCHED")
        self.assertEqual(matched["identity_master_source"]["version"], row["version"])
        self.assertEqual(matched["prompt"], declared["prompt"])
        for other in (dict(identity_id="B"), dict(template_id="CHAR-8")):
            with self.subTest(other=other), self.assertRaises(ConfigError) as failure:
                bad = dict(row, payload={**row["payload"], **other})
                compile_prompt("image", data, resolved_records=[(source, bad)])
            self.assertEqual(failure.exception.code, "IDENTITY_MASTER_MISMATCH")
        self.assertEqual(compile_prompt("image", data, resolved_records=[(source, row)]), matched)

    def test_ledger_back_seal_replaces_top_and_recovers_without_a_fifth_cell(self):
        from production_compile import compile_prompt
        from production_state import ConfigError
        from production_templates import compile_template

        slots = [s["name"] for s in compile_template("PROP-4")["slots"]]
        values = dict(zip(slots, ["真人写实", "浅灰", "合拢的棕黄油纸账簿，左缘穿线，背面有朱印",
                                  "封底朱印右缘缺口", "左下", "无标注"], strict=True))
        payload = dict(schema_version=1, template_id="PROP-4", values=values)
        result = compile_prompt("image", payload)
        body = result["prompt"]
        self.assertIn("左下：背面完整视图", body)
        self.assertNotIn("顶部俯视", body)
        self.assertIn("右下：封底朱印右缘缺口", body)
        for invalid in ("第五格", "右下"):
            with self.assertRaises(ConfigError) as error:
                compile_prompt("image", dict(payload, values={**values, slots[4]: invalid}))
            self.assertEqual(error.exception.code, "INVALID_BACK_VIEW_SLOT")
            self.assertEqual(compile_prompt("image", payload), result)

    def test_cold_halo_without_layout_keeps_local_reflection(self):
        from production_compile import compile_prompt
        from production_state import ConfigError

        prompt = "单幅静态特效。桌沿上方半透明冷蓝微光，中心略亮，边缘渐淡，仅相邻木纹泛蓝。"
        payload = dict(schema_version=1, asset_type="static_vfx", prompt=prompt, references=[])
        result = compile_prompt("image", payload)
        self.assertNotIn("template_id", result)
        self.assertEqual(result["prompt"], prompt)
        with self.assertRaises(ConfigError):
            compile_prompt("image", dict(payload, prompt=prompt.replace("木纹", "〔受光面〕")))
        self.assertEqual(compile_prompt("image", payload), result)

    def test_all_layouts_require_source_for_both_modes(self):
        from unittest.mock import patch
        from production_resources import resource
        from production_state import ConfigError
        from production_templates import compile_template, derivative_constraints

        for name in IDS:
            with self.subTest(template=name):
                entry = resource("n2d-p10-tpl-" + name.lower())
                source = entry["content"]
                broken = source.replace("@layout 1", "")
                with patch("production_templates.resource", return_value=dict(entry, content=broken)):
                    for read in (compile_template, derivative_constraints):
                        with self.assertRaises(ConfigError) as error:
                            read(name)
                        self.assertEqual(error.exception.code, "TEMPLATE_CONTRACT_DRIFT")
                changed = source.replace("@fixed view ", "@fixed view 同源探针。")
                values = {s["name"]: "测试" for s in compile_template(name)["slots"] if s["required"]}
                with patch("production_templates.resource", return_value=dict(entry, content=changed)):
                    for prompt in (compile_template(name, values)["prompt"], derivative_constraints(name)):
                        self.assertEqual(prompt.count("同源探针"), 1)
                        self.assertNotRegex(prompt, r"@\w|〔|〕")

    def test_group_scale_change_without_costume_change(self):
        from production_compile import compile_prompt
        from production_templates import compile_template
        from production_state import ConfigError
        slots = [s["name"] for s in compile_template("GROUP-3")["slots"]]
        source = ["写实", "灰墙背景和柔光", "古代驿卒，青布短衣，束髻布鞋",
                  "成年男女，脸型和体态各异", "整装待值"]
        common = dict(schema_version=1, template_id="GROUP-3", asset_id="couriers")
        for size in ("三人", "十二人"):
            values = dict(zip(slots, source + [size], strict=True))
            base = compile_prompt("image", dict(common, values=values))["prompt"]
            self.assertIn("右格实际规模为" + size, base)
            self.assertIn("青布短衣", base)
        master = dict(asset="team", role="structure", status="planned",
                      template_id="GROUP-3", asset_id="couriers")
        values = dict(changes="只扩大队伍规模，制式不变。", group_size="右格共二十人。",
                      composition="右格分两列，远景保留全部成员。")
        request = dict(common, creation_mode="derivative", values=values, references=[master])
        result = compile_prompt("image", request)
        self.assertEqual(result["master_dependency_status"], "DECLARED_ONLY")
        for body in (base, result["prompt"]):
            self.assertRegex(body, r"中格：3至5名[^。]*不超过群体总人数")
            self.assertNotIn("#FFFFFF", body)
        self.assertIn("右格共二十人", result["prompt"])
        self.assertNotRegex(result["prompt"], "青布短衣|十二人|改穿")
        with self.assertRaises(ConfigError) as error:
            compile_prompt("image", dict(request, values=dict(values, group_size="")))
        self.assertEqual(error.exception.code, "INVALID_DERIVATIVE_VALUES")
        self.assertEqual(compile_prompt("image", request), result)

    def test_group_layout_scope_and_recovery(self):
        from unittest.mock import patch
        from production_compile import compile_prompt
        from production_resources import resource
        from production_state import ConfigError
        from production_templates import compile_template

        entry = resource("n2d-p10-tpl-group-3")
        source = entry["content"]
        common = dict(schema_version=1, template_id="GROUP-3", asset_id="驿卒")
        slots = [s["name"] for s in compile_template("GROUP-3")["slots"]]
        base = dict(common, creation_mode="base", values=dict(zip(slots, [
            "写实", "浅灰背景与柔光", "宋代驿卒青布衣", "高矮胖瘦不同", "待命", "十二人"], strict=True)))
        ref = dict(asset="master", role="structure", status="planned", template_id="GROUP-3", asset_id="驿卒")
        variant = dict(common, creation_mode="derivative", references=[ref],
                       values=dict(changes="改穿冬衣", composition="完整入画", group_size="十二人"))
        for request in (base, variant):
            initial = compile_prompt("image", request)
            prompt = initial["prompt"]
            self.assertRegex(prompt, r"(?s)左格：.*穿戴.*中格：3至5名.*完整体态.*右格：.*远景")
            self.assertIn("十二人", prompt)
            self.assertNotRegex(prompt, r"纯白|#FFFFFF")
            self.assertEqual(initial["acceptance_status"], "NOT_ACCEPTED")
            if request is variant:
                self.assertEqual(initial["master_dependency_status"], "DECLARED_ONLY")
                self.assertIn("沿用其背景和光影", prompt)
            else:
                self.assertIn("浅灰背景与柔光", prompt)
            for prefix, active in (("@fixed middle ", True), ("@base style ", request is base),
                                   ("@derive inherit ", request is variant)):
                changed = source.replace(prefix, prefix + "探针。")
                with patch("production_templates.resource", return_value=dict(entry, content=changed)):
                    result = compile_prompt("image", request)
                    self.assertEqual(result["prompt"].count("探针"), int(active))
                    self.assertEqual(result["sha256"] != initial["sha256"], active)
            broken = "\n".join(line.replace(" left middle right", " left right")
                               for line in source.splitlines() if not line.startswith("@fixed middle "))
            with patch("production_templates.resource", return_value=dict(entry, content=broken)):
                with self.assertRaises(ConfigError) as error:
                    compile_prompt("image", request)
                self.assertEqual(error.exception.code, "TEMPLATE_CONTRACT_DRIFT")
            self.assertEqual(compile_prompt("image", request), initial)
        for refs, code in [([], "DERIVATIVE_REFERENCE_REQUIRED"),
                           ([dict(ref, asset_id="其他")], "DERIVATIVE_MASTER_REQUIRED")]:
            with self.assertRaises(ConfigError) as error:
                compile_prompt("image", dict(variant, references=refs))
            self.assertEqual(error.exception.code, code)
        self.assertEqual(compile_prompt("image", variant), initial)

    def call(self, *args):
        p = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"),
                            "template", *args], capture_output=True, text=True, encoding="utf-8")
        return p.returncode, json.loads(p.stdout)


    def test_style_translation_evidence_and_media_decisions(self):
        import importlib.util
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        from production_templates import compile_template
        path = ROOT / ".agents/skills/visual-asset-prompt-design/scripts/style_library.py"
        spec = importlib.util.spec_from_file_location("style_evidence_test", path)
        library = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(library)
        card = library.query(library.LIB, "get", key="09")["card"]
        examples = [
            ("CHAR-4", "已选视觉风格", "真人写实，自然骨相，清晰面部轮廓", "form"),
            ("SCENE-MASTER", "选定视觉风格的完整成像描述", "数字高动态范围观感，木梁高光自然收敛", "imaging"),
            ("PROP-1", "完整视觉风格", "真人写实，铜扣呈冷硬金属高光", "materials"),
        ]
        for template, field, phrase, candidate_slot in examples:
            with self.subTest(template=template):
                values = {s["name"]: "测试事实" for s in compile_template(template)["slots"] if s["required"]}
                values[field] = phrase
                payload = {"schema_version": 1, "template_id": template, "values": values,
                           "style_ref": {"id": "09", "version": card["version"]}}
                self.assertEqual(compile_prompt("image", payload)["style_translation"]["status"], "EVIDENCE_MISSING")
                item = {"candidate_slot": candidate_slot,
                        "candidate": card["parameters"][candidate_slot]["baseline_candidate"],
                        "translated_text": phrase, "reason": "仅采用与当前静态资产相符的可见特征"}
                payload["style_translation"] = [item]
                result = compile_prompt("image", payload)
                self.assertEqual(result["style_translation"]["status"], "EVIDENCE_MATCHED")
                self.assertIn(phrase, result["prompt"])
                self.assertNotIn(item["reason"], result["prompt"])
                for key, bad in (("candidate", "不存在的候选"), ("translated_text", "未进入正文"), ("candidate_slot", "performance")):
                    original = item[key]
                    item[key] = bad
                    with self.assertRaises(ConfigError):
                        compile_prompt("image", payload)
                    item[key] = original
                del payload["style_translation"]
                for key in ("47", "28", "68"):
                    selected = library.query(library.LIB, "get", key=key)["card"]
                    payload["style_ref"] = {"id": key, "version": selected["version"]}
                    with self.assertRaises(ConfigError):
                        compile_prompt("image", payload)

    def test_style_reference_roles_and_conditional_exclusions(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        code, extracted = self.style_extract_09()
        self.assertEqual(code, 0, extracted)
        params = extracted["result"]["parameters"]
        role = "保持所附人物的脸型、发型及身份，不继承原图构图"
        exclusion = "避免塑胶质感与柔光美颜"
        values = {"changes": "换为深蓝交领棉布衣，保留原有身份。"+role,
                  "composition": "四格身份板，四个视图完整入画。"+exclusion}
        references = [{"asset": "CHAR-MASTER", "role": "身份、脸型、发型；不继承服饰或构图",
                       "status": "planned", "template_id": "CHAR-4", "identity_id": "PERSON-A"}]
        payload = {"schema_version": 1, "template_id": "CHAR-4", "creation_mode": "derivative",
                   "identity_id": "PERSON-A", "values": values, "references": references,
                   "style_ref": {"id": "09", "version": "1"},
                   "style_translation": [
                       {"candidate_slot": "reference_roles",
                        "candidate": params["reference_roles"]["baseline_candidate"],
                        "translated_text": role, "reason": "换装目标不继承旧服饰"},
                       {"candidate_slot": "negative_constraints",
                        "candidate": params["negative_constraints"]["optional_techniques"][0],
                        "translated_text": exclusion, "reason": "仅排除真人身份表现风险"}]}
        result = compile_prompt("image", payload)
        self.assertEqual(result["style_translation"]["status"], "EVIDENCE_MATCHED")
        self.assertEqual(result["references"], references)
        self.assertEqual(result["master_dependency_status"], "DECLARED_ONLY")
        self.assertIn("深蓝交领棉布衣", result["prompt"])
        self.assertNotRegex(result["prompt"], r"CHAR-MASTER|PERSON-A|兵器|体积雾|120fps|西式奇幻铠甲")
        self.assertTrue(params["vfx"]["conditions"])
        self.assertTrue(params["tone"]["conditions"])
        self.assertNotIn(params["tone"]["baseline_candidate"], result["prompt"])

    def test_static_vfx_coverage_cli(self):
        from contextlib import redirect_stdout
        from io import StringIO

        prompt = "单幅静态特效。桌沿上方半透明冷蓝微光，中心略亮，边缘渐淡，仅相邻木纹泛蓝。"
        from production_resources import resource
        method = resource("n2d-p10-m07")["content"]
        for key in ("prompt_blocks", "references", "reference_checks", "P10-STATIC-VFX-COVERAGE"):
            self.assertIn(key, method)
        planned = dict(asset="table", role="仅取桌沿木纹", status="planned")
        available = dict(asset="stone", role="仅取石面色调", status="available")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            target = path.with_name("out")
            args = ["compile", "image", "--input", str(path)]

            def run(extra, rc=0):
                stream = StringIO()
                with redirect_stdout(stream):
                    self.assertEqual(production.main(args + extra), rc, stream.getvalue())
                return stream.getvalue().rstrip("\n")

            for refs, count in (([], 2), ([planned], 4), ([planned, available], 5)):
                data = dict(schema_version=1, asset_type="static_vfx", prompt=prompt, references=refs)
                path.write_text(json.dumps(data), encoding="utf-8")
                out = json.loads(run(["--output", str(target)]))
                result = out["result"]
                expected = dict(kind="static_vfx", prompt_blocks=1, references=len(refs), reference_checks=count)
                self.assertEqual(out["coverage"], expected)
                self.assertEqual(result["coverage"], expected)
                self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["coverage"], expected)
                self.assertEqual(len(result["reference_checks"]), count)
                self.assertEqual(result["references"], refs)
                self.assertEqual(result["prompt"], prompt)
                self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")
                self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
                self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")
                self.assertEqual(run(["--format", "text", "--output", str(target)]), prompt)
                self.assertEqual(target.read_text(encoding="utf-8"), prompt)
            original = path.read_bytes()
            error = json.loads(run(["--format", "text", "--output", str(path)], 1))
            self.assertEqual(error["diagnostics"][0]["code"], "OUTPUT_OVERWRITES_INPUT")
            self.assertEqual(path.read_bytes(), original)
            for changes, code in [
                (dict(references=[dict(planned, role="")]), "IMAGE_REFERENCE_INVALID"),
                (dict(references=[dict(planned, slot=1)]), "IMAGE_REFERENCE_INVALID"),
                (dict(style_ref={"id": "12", "version": "0"}), "STALE_STYLE_VERSION"),
                (dict(style_source_ref={}), "STYLE_SOURCE_UNRESOLVED"),
                (dict(creation_mode="derivative"), "INVALID_STATIC_VFX_PROMPT"),
                (dict(template_id="PROP-1"), "INVALID_STATIC_VFX_PROMPT"),
                (dict(prompt="〔待定〕"), "INVALID_STATIC_VFX_PROMPT"),
            ]:
                path.write_text(json.dumps(dict(data, **changes)), encoding="utf-8")
                error = json.loads(run(["--format", "text"], 1))
                self.assertEqual(error["diagnostics"][0]["code"], code)
                self.assertIsNone(error["result"])
                path.write_bytes(original)
                self.assertEqual(run(["--format", "text"]), prompt)

    def test_static_vfx_invalid_return(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch
        from production_compile import compile_prompt

        data = dict(schema_version=1, asset_type="static_vfx", references=[],
                    prompt="单幅静态特效。桌沿上方半透明冷蓝微光，仅相邻木纹泛蓝。")
        valid = compile_prompt("image", data)
        expected = valid["coverage"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            target = path.with_name("out")
            target.write_text("保留", encoding="utf-8")
            args = ["compile", "image", "--input", str(path), "--output", str(target)]
            missing = dict(valid)
            del missing["coverage"]
            for bad in (missing, dict(valid, coverage={}), dict(valid, coverage=None),
                        dict(valid, coverage=dict(expected, slots=0)),
                        dict(valid, coverage=dict(expected, prompt_blocks=True)),
                        dict(valid, coverage=dict(expected, references=2)),
                        dict(valid, reference_checks=[], coverage=dict(expected, reference_checks=0))):
                for fmt in ("json", "text"):
                    stream = StringIO()
                    with patch("production_compile.compile_prompt", return_value=bad), redirect_stdout(stream):
                        self.assertEqual(production.main(args + ["--format", fmt]), 1)
                    out = json.loads(stream.getvalue())
                    self.assertEqual(out["status"], "ERROR")
                    self.assertIsNone(out["result"])
                    self.assertNotIn(data["prompt"], stream.getvalue())
                    self.assertEqual(target.read_text(encoding="utf-8"), "保留")
                    diag, = out["diagnostics"]
                    self.assertEqual(diag["code"], "STATIC_VFX_COVERAGE_INVALID")
                    self.assertEqual(diag["gate_id"], "P10-STATIC-VFX-COVERAGE")
                    self.assertEqual(diag["responsible_owner"], "storyboard-director")
                    self.assertEqual(diag["field"], "result.coverage")
                    self.assertEqual(diag["limit"], expected)
                    self.assertEqual(diag["status"], "FAIL")
                    self.assertIn("N2D-P10-M07", diag["requirement_source"])
                    self.assertIn("reference_checks", diag["limit"])
            with redirect_stdout(StringIO()):
                self.assertEqual(production.main(args + ["--format", "text"]), 0)
            self.assertEqual(target.read_text(encoding="utf-8"), data["prompt"])

    def test_static_vfx_independent_style_translation(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        code, extracted = self.style_extract_09()
        self.assertEqual(code, 0, extracted)
        params = extracted["result"]["parameters"]
        phrase = "淡金色细密光粒具有清晰层次与实体般的视觉重量"
        prompt = ("16:9横版单幅真人写实静态特效图，纯深灰背景。"
                  "一团直径约30厘米的半透明淡金色球状光团，中心较亮，边缘柔和半透明。"
                  + phrase + "，光团下方一块灰石表面有微弱暖金反光。"
                  "仅表现当前可见状态，无人物、文字、额外物体或分格。")
        payload = {"schema_version": 1, "asset_type": "static_vfx", "prompt": prompt,
                   "references": [], "style_ref": {"id": "09", "version": "1"},
                   "style_translation": [{"candidate_slot": "vfx",
                       "candidate": params["vfx"]["baseline_candidate"],
                       "translated_text": phrase,
                       "reason": "只采用静态粒子质感，不引入兵器阻挡机制或运动拖尾"}]}
        result = compile_prompt("image", payload)
        self.assertEqual(result["prompt"], prompt)
        self.assertEqual(result["style_translation"]["status"], "EVIDENCE_MATCHED")
        self.assertNotIn("template_id", result)
        self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
        self.assertNotRegex(result["prompt"], r"兵器|拖尾|120fps|N2D-")
        for bad in ("", "〔未填变量〕", "[REF:V-001]"):
            payload["prompt"] = bad
            with self.assertRaises(ConfigError):
                compile_prompt("image", payload)
        payload["prompt"] = prompt
        payload["style_translation"][0]["translated_text"] = "未写入正文的效果"
        with self.assertRaises(ConfigError):
            compile_prompt("image", payload)

    def test_reject_orphan_style_evidence_and_conflicting_vfx_modes(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        payload = {"schema_version": 1, "asset_type": "static_vfx",
                   "prompt": "单幅静态淡金色光团，纯灰背景。", "references": []}
        self.assertEqual(compile_prompt("image", payload)["prompt"], payload["prompt"])
        for extra in ({"style_translation": []}, {"template_id": "PROP-1"},
                      {"creation_mode": "derivative"}):
            with self.subTest(extra=extra):
                with self.assertRaises(ConfigError):
                    compile_prompt("image", dict(payload, **extra))

    def test_layout_body_round_trip(self):
        from production_templates import compile_template, check_image_body, derivative_constraints
        from production_state import ConfigError

        for template in IDS:
            slots = compile_template(template)["slots"]
            values = {s["name"]: "青铜旧纹" for s in slots if s["required"]}
            body = compile_template(template, values)["prompt"]
            fixed = derivative_constraints(template)
            with self.subTest(template=template):
                check_image_body(body.replace("\n", "  "), template, "base")
                check_image_body(fixed + "\n局部转暗，保留构图。", template, "derivative")
                for bad, mode in ((body.split("\n", 1)[1], "base"), (fixed, "derivative"),
                                  (body, "derivative"), (body.replace("青铜旧纹", "", 1), "base")):
                    with self.assertRaises(ConfigError) as error:
                        check_image_body(bad, template, mode)
                    self.assertEqual(error.exception.code, "IMAGE_BODY_INVALID")
        from test_p12_deliverable_contract import portrait
        body = portrait("林晚")
        for i, part in enumerate(("view", "studio", "style", "identity", "face", "exclusions")):
            lines = body.splitlines()
            lines.pop(i)
            with self.assertRaises(ConfigError, msg=part):
                check_image_body("\n".join(lines), "CHAR-4", "base")
        check_image_body("铜镜边沿一圈薄雾，只映亮桌面。", None, "base", evidence={"category": "static-vfx"})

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
            "无图面文字",
        ]
        self.assertEqual(len(slots), len(facts))
        values = dict(zip(["完整视觉风格","时代、地域、空间类型、完整空间事实：尺度、固定方向、边界、入口、层级、地标与固定陈设数量位置、材质及当前状态","按空间类型填写真实高角全景的机位、朝向、可见范围与地标关系","正向机位位置、观察方向、前中后景地标及遮挡关系","反向实际机位、回望方向、前中后景地标及遮挡关系","依据固定主轴的左侧观察机位、方向、可见地标及遮挡关系","依据固定主轴的右侧观察机位、方向、可见地标及遮挡关系","时段、世界坐标主光源、色彩、阴影及空气介质","选定图面标注规则"], facts))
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
            self.assertNotRegex(prompt, r"计划参考|图像输入侧|无可引用母版")

    def test_white_model_rejects_final_style_candidates(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_templates import compile_template
        from production_state import ConfigError
        code, extracted = self.style_extract_09()
        self.assertEqual(code, 0, extracted)
        for template in ("WHITE-EMPTY", "WHITE-BLOCK"):
            values = {s["name"]: "保留实际空间几何" for s in compile_template(template)["slots"] if s["required"]}
            payload = {"schema_version": 1, "template_id": template, "values": values,
                       "style_ref": {"id": "09", "version": "1"}}
            self.assertIn("正交轴测", compile_prompt("image", payload)["prompt"])
            for slot in ("imaging", "materials", "tone", "color", "vfx"):
                payload["style_translation"] = [{"candidate_slot": slot,
                    "candidate": extracted["result"]["parameters"][slot]["baseline_candidate"],
                    "translated_text": "保留实际空间几何", "reason": "测试隔离"}]
                with self.assertRaisesRegex(ConfigError, "white model"):
                    compile_prompt("image", payload)
            payload["style_translation"] = [{"candidate_slot": "negative_constraints",
                "candidate": extracted["result"]["parameters"]["negative_constraints"]["baseline_candidate"],
                "translated_text": "保留实际空间几何", "reason": "仅验证允许的证据类型，语义另审"}]
            self.assertEqual(compile_prompt("image", payload)["style_translation"]["status"], "EVIDENCE_MATCHED")

    def test_white_style_failure_routes_to_asset_method_and_recompiles(self):
        from production_templates import compile_template
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        code, extracted = self.style_extract_09()
        self.assertEqual(code, 0)
        parameters = extracted["result"]["parameters"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "image.json"
            for template in ("WHITE-EMPTY", "WHITE-BLOCK"):
                values = {s["name"]: "保持空间几何" for s in compile_template(template)["slots"]
                          if s["required"]}
                for slot, expected in (("color", 1), ("negative_constraints", 0)):
                    evidence = {"candidate_slot": slot, "candidate": parameters[slot]["baseline_candidate"],
                                "translated_text": "保持空间几何", "reason": "仅测试诊断与修后复验"}
                    payload = {"schema_version": 1, "template_id": template, "values": values,
                               "style_ref": {"id": "09", "version": "1"}, "style_translation": [evidence]}
                    path.write_text(json.dumps(payload), encoding="utf-8")
                    proc = subprocess.run([sys.executable, str(cli), "compile", "image", "--input", str(path)],
                                          capture_output=True, text=True, encoding="utf-8")
                    self.assertEqual(proc.returncode, expected, proc.stderr)
                    out = json.loads(proc.stdout)
                    if expected:
                        diag = out["diagnostics"][0]
                        self.assertEqual(diag["code"], "WHITE_MODEL_STYLE_TRANSLATION")
                        self.assertEqual(diag["responsible_owner"], "visual-asset-prompt-design")
                        self.assertIn("N2D-STYLE-TRANSLATE", diag["requirement_source"])
                        self.assertIn("N2D-P10-M08", diag["required_method"])
                    else:
                        result = out["result"]
                        self.assertEqual(result["style_translation"]["status"], "EVIDENCE_MATCHED")
                        self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")

    def test_white_model_base_geometry(self):
        for template in ("WHITE-EMPTY", "WHITE-BLOCK"):
            with self.subTest(template=template):
                _, data = self.call(template)
                slots = data["result"]["slots"]
                geometry = "东西宽6米、南北深8米，南门、北侧桌案，中央通道畅通"
                values = {s["name"]: "移除屋顶，保留门洞" for s in slots if s["required"]}
                key = next(s["name"] for s in slots if s["name"].startswith("空间边界"))
                values[key] = geometry
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "values.json"
                    path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
                    code, out = self.call(template, "--input", str(path))
                    self.assertEqual(code, 0, out)
                    prompt = out["result"]["prompt"]
                    self.assertIn(geometry, prompt)
                    self.assertIn("正交轴测", prompt)
                    self.assertNotRegex(prompt, r"计划参考|图像输入侧|无可引用母版|N2D-|〔|〕")
                    del values[key]
                    path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
                    self.assertEqual(self.call(template, "--input", str(path))[0], 1)

    def test_white_derivative_professional_fields(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        cases = {
            "WHITE-EMPTY": {
                "changes": "将东西宽6米、南北深8米的值房转换为无纹理浅灰白几何模型，保留北桌、东窗、西架和南门。",
                "composition": "从东南上方约45度斜俯视，正交平行投影，中央通道完整可见。",
                "cutaway": "移除屋顶及遮挡观察的南墙上部，保留南门洞和墙体基线。"},
            "WHITE-BLOCK": {
                "changes": "在同一值房加入两名简化无五官人偶，保持北桌、东窗、西架和南门位置。",
                "composition": "东南上方约45度正交轴测，浅灰白空间，均匀照明。",
                "people_count": "恰好两名人偶",
                "blocking": "蓝色甲位于北桌南侧坐姿，身体朝北，头朝东；橙色乙位于南门内站立，身体朝北，头朝甲。",
                "prop_positions": "一只杯位于北桌东缘，木匣位于桌面西缘，不遮挡通道。",
                "cutaway": "移除屋顶和南墙上部，保留南门洞及墙体基线。"},
        }
        for template, values in cases.items():
            with self.subTest(template=template):
                ref = {"asset": "ROOM-MASTER", "role": "继承空间几何，不继承材质或摄影光照",
                       "status": "planned", "template_id": "SCENE-MASTER", "asset_id": "ROOM-A"}
                payload = {"schema_version": 1, "template_id": template, "creation_mode": "derivative",
                           "asset_id": "ROOM-A", "references": [ref], "values": values}
                result = compile_prompt("image", payload)
                for value in values.values():
                    self.assertIn(value, result["prompt"])
                self.assertIn("平行投影", result["prompt"])
                self.assertIn("不继承真实材质及摄影透视", result["prompt"])
                self.assertNotRegex(result["prompt"], r"N2D-|ROOM-MASTER|\[REF:|〔|〕")
                self.assertEqual(result["master_dependency_status"], "DECLARED_ONLY")
                self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")
                for key in values:
                    incomplete = dict(values)
                    del incomplete[key]
                    with self.assertRaises(ConfigError):
                        compile_prompt("image", dict(payload, values=incomplete))
                ref["template_id"] = "PROP-1"
                with self.assertRaises(ConfigError):
                    compile_prompt("image", payload)

    def test_prop_derivative_professional_fields(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        cases = {
            "PROP-1": {"changes": "木匣闭合，右前角铜扣弯曲，露出浅色磨痕，其他部件完好。",
                       "composition": "单件完整居中，纯灰中性背景，均匀照明。",
                       "camera_position": "略高于匣体的正面三分之二观察角度",
                       "marking": "保留原有刻字，不新增管理文字"},
            "PROP-4": {"changes": "同一木匣闭合，后侧双铜铰链完整，前扣弯曲。",
                       "composition": "四格等大，统一纯灰背景及均匀照明。",
                       "detail_target": "右下特写前侧弯曲铜扣与木匣连接处",
                       "marking": "保留原有刻字，不新增管理文字"},
        }
        for template, values in cases.items():
            with self.subTest(template=template):
                ref = {"asset": "BOX-MASTER", "role": "保持实体结构、比例、材质及原有刻字",
                       "status": "planned", "template_id": "PROP-1", "asset_id": "BOX-A"}
                payload = {"schema_version": 1, "template_id": template, "creation_mode": "derivative",
                           "asset_id": "BOX-A", "references": [ref], "values": values}
                result = compile_prompt("image", payload)
                for value in values.values():
                    self.assertIn(value, result["prompt"])
                self.assertNotRegex(result["prompt"], r"N2D-|BOX-MASTER|\[REF:|〔|〕")
                self.assertEqual(result["master_dependency_status"], "DECLARED_ONLY")
                for key in values:
                    incomplete = dict(values)
                    del incomplete[key]
                    with self.assertRaises(ConfigError):
                        compile_prompt("image", dict(payload, values=incomplete))
                if template == "PROP-4":
                    for slot, removed in (("右上", "右上：45度侧向完整视图"), ("左下", "左下：顶部俯视")):
                        prompt = compile_prompt("image", dict(payload, back_view_slot=slot))["prompt"]
                        self.assertIn(slot + "：背面完整视图", prompt)
                        self.assertNotIn(removed, prompt)
                        self.assertIn("左上：正面完整视图", prompt)
                        self.assertIn("右下：指定关键结构特写", prompt)
                    with self.assertRaises(ConfigError):
                        compile_prompt("image", dict(payload, back_view_slot="右下"))
                ref["asset_id"] = "OTHER-BOX"
                with self.assertRaises(ConfigError):
                    compile_prompt("image", payload)

    def test_scene_layout_shared_and_private_edits(self):
        from unittest.mock import patch
        from production_compile import compile_prompt
        from production_resources import resource
        from production_state import ConfigError
        from production_templates import compile_template

        for name, fields in (
            ("SCENE-MASTER", dict(camera_position="南门内侧", view_direction="朝北桌观察")),
            ("SCENE-5", dict(high_view="南侧高位俯看北桌和中央通道", front_view="南门向北，北桌在后",
                             rear_view="北桌前向南，北桌在机后", left_view="东侧向西，木架遮住部分西墙",
                             right_view="西侧向东，窗在远处，木架在机后", physical_light="东窗入光，桌影向西")),
        ):
            rid = "n2d-p10-tpl-" + name.lower()
            entry = resource(rid)
            self.assertFalse(entry["resolved_dependencies"])
            orders = [line for line in entry["content"].splitlines() if line.startswith("@order ")]
            self.assertEqual(orders, {
                "SCENE-MASTER": ["@order base view style space camera light geometry exclusions",
                                 "@order derivative view inherit geometry exclusions"],
                "SCENE-5": ["@order base view style space high front rear left right light geometry lighting exclusions marking",
                            "@order derivative view inherit geometry lighting exclusions"],
            }[name])
            for mode in ("base", "derivative"):
                data = dict(schema_version=1, template_id=name, creation_mode=mode, asset_id="ROOM-A")
                if mode == "base":
                    data["values"] = {s["name"]: "值房" for s in compile_template(name)["slots"]}
                else:
                    data["values"] = dict(changes="午后转为清晨", composition="保留门洞和通道", **fields)
                    data["references"] = [dict(asset="room", role="structure", status="planned",
                                               template_id="SCENE-MASTER", asset_id="ROOM-A")]
                orig = compile_prompt("image", data)
                prompt = orig["prompt"]
                self.assertNotRegex(prompt, r"@|N2D-|〔|〕|纯白无缝背景|人偶|ROOM-A")
                self.assertEqual(orig["acceptance_status"], "NOT_ACCEPTED")
                self.assertEqual(orig["semantic_status"], "NEEDS_REVIEW")
                if name == "SCENE-MASTER":
                    self.assertIn("单幅无人场景母版，不分格", prompt)
                    self.assertIn("不为展示盲区而改变空间结构", prompt)
                    self.assertNotIn("五格", prompt)
                else:
                    for text in ("无黑边、无额外留白", "不随摄影机移动", "镜像翻转", "地标数量", "遮挡"):
                        self.assertEqual(prompt.count(text), 1)
                    if mode == "derivative":
                        offsets = [prompt.index(value) for value in fields.values()]
                        self.assertEqual(offsets, sorted(offsets))
                for prefix, applies in (("@fixed geometry ", True), ("@base style ", mode == "base"),
                                        ("@derive inherit ", mode == "derivative")):
                    with self.subTest(name=name, mode=mode, prefix=prefix):
                        edited = entry["content"].replace(prefix, prefix + "隔离标记。")
                        with patch("production_templates.resource", return_value=dict(entry, content=edited)) as read:
                            new = compile_prompt("image", data)
                            read.assert_called_once_with(rid)
                            self.assertEqual(new["prompt"].count("隔离标记。"), int(applies))
                            self.assertEqual(new["prompt"].replace("隔离标记。", ""), prompt)
                            self.assertEqual(new["sha256"] != orig["sha256"], applies)
                            if applies:
                                with self.assertRaises(ConfigError) as error:
                                    compile_prompt("image", dict(data, template_sha256=orig["sha256"]))
                                self.assertEqual(error.exception.code, "STALE_TEMPLATE_VERSION")
                            fixed = compile_prompt("image", dict(data, template_sha256=new["sha256"]))
                            self.assertEqual(fixed["prompt"], new["prompt"])

    def test_scene_contract_damage_is_not_repaired_by_variables(self):
        from unittest.mock import patch
        from production_resources import resource
        from production_state import ConfigError
        from production_templates import compile_template, derivative_constraints
        for name in ("SCENE-MASTER", "SCENE-5"):
            entry = resource("n2d-p10-tpl-" + name.lower())
            lines = entry["content"].splitlines()
            for key in (("geometry", "lighting") if name == "SCENE-5" else ("geometry",)):
                removed = "\n".join(line.replace(" " + key, "") if line.startswith("@order") else line
                                    for line in lines if not line.startswith("@fixed " + key + " "))
                for content in (removed, entry["content"].replace("@fixed view ", "@fixed view dup\n@fixed view "),
                                entry["content"].replace("view inherit", "view style")):
                    with patch("production_templates.resource", return_value=dict(entry, content=content)):
                        for render in (compile_template, derivative_constraints):
                            with self.assertRaises(ConfigError) as error:
                                render(name)
                            self.assertEqual(error.exception.code, "TEMPLATE_CONTRACT_DRIFT")

    def test_scene_derivative_professional_fields(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        examples = {
            "SCENE-MASTER": {
                "changes": "仅将午后改为夜间，东窗不再提供日光，北侧桌案油灯照亮桌面，阴影远离灯芯。",
                "composition": "保持原空间拓扑与固定陈设，不新增人物或无来源补光。",
                "camera_position": "南门内侧，离地1.5米",
                "view_direction": "朝北侧桌案观察，保留中央通道纵深"},
            "SCENE-5": {
                "changes": "同一院落，北门、南屋、东西廊与中央石井位置不变。",
                "composition": "左侧大格与右侧四格，画面填满，无管理文字。",
                "high_view": "北门上方斜俯视石井与两廊",
                "front_view": "北门朝南，石井中景，南屋远景",
                "rear_view": "南屋前朝北，石井中景，北门远景",
                "left_view": "西廊朝东，近处廊柱遮挡部分石井",
                "right_view": "东廊朝西，保留近处廊柱遮挡",
                "physical_light": "阴天漫射自然光，五格照度与湿润石材反射一致"},
        }
        for template, values in examples.items():
            with self.subTest(template=template):
                ref = {"asset": "SCENE-A-MASTER", "role": "固定空间与材质，不继承原机位或原光照",
                       "status": "planned", "template_id": "SCENE-MASTER", "asset_id": "SCENE-A"}
                payload = {"schema_version": 1, "template_id": template, "creation_mode": "derivative",
                           "asset_id": "SCENE-A", "references": [ref], "values": values}
                result = compile_prompt("image", payload)
                for value in values.values():
                    self.assertIn(value, result["prompt"])
                self.assertNotRegex(result["prompt"], r"N2D-|SCENE-A-MASTER|\[REF:|〔|〕")
                self.assertEqual(result["master_dependency_status"], "DECLARED_ONLY")
                for key in values:
                    incomplete = dict(values)
                    del incomplete[key]
                    with self.assertRaises(ConfigError):
                        compile_prompt("image", dict(payload, values=incomplete))
                for refs, expected in (([], "DERIVATIVE_REFERENCE_REQUIRED"),
                                       ([dict(ref, asset_id="OTHER")], "DERIVATIVE_MASTER_REQUIRED"),
                                       ([dict(ref, template_id="PROP-1")], "DERIVATIVE_MASTER_REQUIRED")):
                    with self.assertRaises(ConfigError) as error:
                        compile_prompt("image", dict(payload, references=refs))
                    self.assertEqual(error.exception.code, expected)
                    self.assertEqual(compile_prompt("image", payload)["prompt"], result["prompt"])

    def test_independent_professional_style_execution(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        fixture = json.loads((ROOT / "tests/fixtures/p10_style_translation_execution.json").read_text(encoding="utf-8"))
        self.assertEqual({c["id"] for c in fixture["cases"]}, {"C-01", "L-01-STUDY", "P-05", "V-01"})
        for case in fixture["cases"]:
            with self.subTest(asset=case["id"]):
                payload = case["payload"]
                result = compile_prompt("image", payload)
                self.assertEqual(result["style_translation"]["status"], "EVIDENCE_MATCHED")
                self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")
                for item in payload["style_translation"]:
                    self.assertIn(item["translated_text"], result["prompt"])
                    self.assertNotIn(item["reason"], result["prompt"])
                self.assertNotRegex(result["prompt"], r"120fps|体积雾|兵器阻挡|N2D-|〔|〕")
                invalid = json.loads(json.dumps(payload))
                invalid["style_translation"][0]["translated_text"] = "未进入正文的转译"
                with self.assertRaises(ConfigError):
                    compile_prompt("image", invalid)

    def test_continuous_scene_asset_identity_boundaries(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        # Decisions from p10_t01_execution.md; not automated narrative inference.
        cases = [
            ("CHAR-4", "identity_id", "C-01", "C-02",
             {"changes": "改为僧人造型，保留所附人物面部身份。",
              "composition": "人物四格视图完整入画。"}),
            ("CHAR-4", "identity_id", "C-04", "C-01",
             {"changes": "幼女独立肉身，不继承成年面貌。",
              "composition": "人物四格视图完整入画。"}),
            ("SCENE-MASTER", "asset_id", "L-01-STUDY", "L-01-YARD",
             {"changes": "窗纸烧损，保留未受损空间。",
              "composition": "无人室内。", "camera_position": "门内",
              "view_direction": "朝向窗户"}),
            ("SCENE-MASTER", "asset_id", "L-02", "L-01",
             {"changes": "新址独立空间。", "composition": "无人室内。",
              "camera_position": "门内", "view_direction": "朝向内室"}),
            ("PROP-1", "asset_id", "P-05", "P-02",
             {"changes": "杖端保留当前状态。", "composition": "单件木杖。",
              "camera_position": "正面平视", "marking": "无文字标注"}),
        ]
        for template, field, entity, wrong, values in cases:
            with self.subTest(entity=entity):
                ref = {"asset": wrong + "-MASTER", "role": "继承稳定视觉事实",
                       "status": "planned", "template_id": template, field: wrong}
                payload = {"schema_version": 1, "template_id": template,
                           "creation_mode": "derivative", field: entity,
                           "references": [ref], "values": values}
                with self.assertRaises(ConfigError):
                    compile_prompt("image", payload)
                ref.update({"asset": entity + "-MASTER", field: entity})
                result = compile_prompt("image", payload)
                self.assertEqual(result["master_dependency_status"], "DECLARED_ONLY")
                self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")

    def test_character_derivative_professional_fields(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from production_compile import compile_prompt
        from production_state import ConfigError
        examples = [
            ("CHAR-4", "identity_id", "PERSON-A", "CHAR-4",
             {"changes": "换为深靛蓝交领长衣，浅灰内领，哑光棉布，布带束腰，素木簪。",
              "composition": "四格人物视图完整入画，保留原人物身份。"}),
            ("CHAR-8", "identity_id", "PERSON-A", "CHAR-4",
             {"changes": "仅补充深靛蓝棉布及木簪的细节。",
              "composition": "左侧三格全身视图完整，右侧五个固定细节位清晰呈现。"}),
            ("GROUP-3", "asset_id", "GROUP-A", "GROUP-3",
             {"changes": "同一群驿卒换为灰蓝交领棉衣，保留自然高矮胖瘦及不同面孔。",
              "composition": "群体完整入画，整装待值。",
              "group_size": "十二名成年驿卒"}),
        ]
        for template, field, entity, master, values in examples:
            with self.subTest(template=template):
                ref = {"asset": "MASTER-A", "role": "继承身份与稳定特征，不继承旧服装",
                       "status": "planned", "template_id": master, field: entity}
                payload = {"schema_version": 1, "template_id": template,
                           "creation_mode": "derivative", field: entity,
                           "references": [ref], "values": values}
                result = compile_prompt("image", payload)
                for value in values.values():
                    self.assertIn(value, result["prompt"])
                self.assertNotRegex(result["prompt"], r"N2D-|MASTER-A|\[REF:|〔|〕")
                self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")
                status = "identity_dependency_status" if template == "CHAR-8" else "master_dependency_status"
                self.assertEqual(result[status], "DECLARED_ONLY")
                ref[field] = "WRONG-ENTITY"
                with self.assertRaises(ConfigError):
                    compile_prompt("image", payload)

    def test_character_medium_and_identity(self):
        examples = {
            "CHAR-4": ["二维水墨动画，细线勾勒与平涂",
                       "均匀墨色层次与布料线条", "成年男性驿卒，瘦长体态，七头身",
                       "长方脸、细眉、左眉尾小痣", "黑发束髻", "灰蓝交领布衣、布鞋"],
            "CHAR-8": ["发丝细节、衣料织纹与银质发簪特写"],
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
                    values = dict(zip({"CHAR-4":["已选视觉风格","适用媒介的静态材质表现","年龄、性别、身份可见特征、体态及头身比例","完整面部结构及识别点","发型发质","服装层次、材质、颜色、鞋袜及穿戴配饰"],"CHAR-8":["只写本次新增或变化的造型/细节目标及已选视觉风格中未被母版承载的部分"],"GROUP-3":["完整视觉风格","选定纯净背景及光影","群体身份、时代地域、统一服装制式、材质、发式、配饰","年龄性别构成、体态范围及自然个体差异","群体状态","实际需要的群体规模"]}[key], facts))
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
                        self.assertIn("保持所附人物的身份特征", prompt)
                        self.assertNotIn("四格母版", prompt)
                        self.assertNotIn("四格身份母版", prompt)
                        self.assertNotIn("完整人物身份", prompt)
                    else:
                        self.assertIn("不复制同一张脸", prompt)

    def style_extract_09(self):
        p = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "style", "extract",
                            "--id", "09", "--phase", "P10", "--version", "1"],
                           capture_output=True, text=True, encoding="utf-8")
        return p.returncode, json.loads(p.stdout)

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
                    if key in ("SCENE-MASTER", "PROP-1"):
                        sys.path.insert(0, str(ROOT / "scripts"))
                        from production_compile import compile_prompt
                        code, extracted = self.style_extract_09()
                        self.assertEqual(code, 0, extracted)
                        slot = "imaging" if key == "SCENE-MASTER" else "materials"
                        field = "选定视觉风格的完整成像描述" if key == "SCENE-MASTER" else "完整视觉风格"
                        phrase = ("真人写实，木梁高光自然收敛，灰砖保持自然质感" if key == "SCENE-MASTER"
                                  else "真人写实，铜扣呈冷硬金属高光")
                        values[field] = phrase
                        payload = {"schema_version": 1, "template_id": key, "values": values,
                                   "style_ref": {"id": "09", "version": "1"},
                                   "style_translation": [{"candidate_slot": slot,
                                       "candidate": extracted["result"]["parameters"][slot]["baseline_candidate"],
                                       "translated_text": phrase,
                                       "reason": "保留既定空间或道具结构及实际光源，仅转译成像或材质"}]}
                        result = compile_prompt("image", payload)
                        self.assertEqual(result["style_translation"]["status"], "EVIDENCE_MATCHED")
                        prompt = result["prompt"]
                        for value in values.values():
                            self.assertIn(value, prompt)
                        self.assertNotRegex(prompt, r"120fps|体积雾|N2D-|〔|〕")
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

    def test_prop_modes_and_unselected_options_are_versioned(self):
        from unittest.mock import patch
        from production_compile import compile_prompt
        from production_resources import resource
        from production_state import ConfigError
        from production_templates import compile_template
        for name in ("PROP-1", "PROP-4"):
            entry = resource("n2d-p10-tpl-" + name.lower())
            self.assertFalse(entry["resolved_dependencies"])
            fields = compile_template(name)["slots"]
            for mode in ("base", "derivative"):
                data = dict(schema_version=1, template_id=name, creation_mode=mode, asset_id="BOX")
                if mode == "base":
                    data["values"] = {slot["name"]: "闭合木匣" for slot in fields if slot["required"]}
                else:
                    data["references"] = [dict(asset="master", template_id="PROP-1", asset_id="BOX",
                                               role="structure", status="planned")]
                    data["values"] = dict(changes="铜扣弯曲", composition="完整入画", marking="保留铭文")
                    data["values"]["camera_position" if name == "PROP-1" else "detail_target"] = "正面铜扣"
                original = compile_prompt("image", data)
                self.assertIn("柔和均匀中性照明", original["prompt"])
                self.assertNotRegex(original["prompt"], "纯白无缝背景|@|〔|〕|N2D-")
                self.assertEqual(original["acceptance_status"], "NOT_ACCEPTED")
                edits = [("@fixed studio ", True, True), ("@base style ", mode == "base", mode == "base"),
                         ("@derive inherit ", mode == "derivative", mode == "derivative")]
                if name == "PROP-4":
                    edits += [("@back ", True, False), ("@choice side 右上 ", True, True),
                              ("@choice top 左下 ", True, True)]
                for token, versioned, visible in edits:
                    with self.subTest(template=name, mode=mode, token=token):
                        content = entry["content"].replace(token, token + "隔离标记。")
                        with patch("production_templates.resource", return_value=dict(entry, content=content)) as read:
                            result = compile_prompt("image", data)
                            read.assert_called_once()
                            self.assertEqual(result["prompt"].count("隔离标记。"), int(visible))
                            self.assertEqual(result["prompt"].replace("隔离标记。", ""), original["prompt"])
                            self.assertEqual(result["sha256"] != original["sha256"], versioned)
                            if versioned:
                                with self.assertRaises(ConfigError) as error:
                                    compile_prompt("image", dict(data, template_sha256=original["sha256"]))
                                self.assertEqual(error.exception.code, "STALE_TEMPLATE_VERSION")
                            restored = compile_prompt("image", dict(data, template_sha256=result["sha256"]))
                            self.assertEqual(restored["prompt"], result["prompt"])

    def test_prop_grid_controls_and_contract_failures(self):
        from unittest.mock import patch
        from production_compile import compile_prompt
        from production_resources import resource
        from production_state import ConfigError
        from production_templates import compile_template, derivative_constraints
        entry = resource("n2d-p10-tpl-prop-4")
        slots = compile_template("PROP-4")["slots"]
        control, = [s["name"] for s in slots if not s["required"]]
        base = dict(schema_version=1, template_id="PROP-4",
                    values={s["name"]: "铜扣" for s in slots if s["required"]})
        derived = dict(schema_version=1, template_id="PROP-4", creation_mode="derivative", asset_id="BOX",
                       references=[dict(asset="master", role="structure", status="planned",
                                        template_id="PROP-1", asset_id="BOX")],
                       values=dict(changes="铜扣弯曲", composition="完整入画", detail_target="铜扣", marking="保留铭文"))
        for target in (None, "右上", "左下"):
            for data in (dict(base, values={**base["values"], control: target}), dict(derived, back_view_slot=target)):
                result = compile_prompt("image", data)
                prompt = result["prompt"]
                for pos in ("左上", "右上", "左下", "右下"):
                    self.assertEqual(prompt.count(pos + "："), 1)
                self.assertEqual(prompt.count("背面完整视图"), int(target is not None))
                self.assertIn("左上：正面完整视图", prompt)
                self.assertIn("右上：" + ("背面完整视图" if target == "右上" else "45度侧向完整视图"), prompt)
                self.assertIn("左下：" + ("背面完整视图" if target == "左下" else "顶部俯视"), prompt)
                original = derived if "creation_mode" in data else base
                self.assertEqual(result["sha256"], compile_prompt("image", original)["sha256"])
        for invalid in (dict(base, back_view_slot="左下", values={**base["values"], control: "右上"}),
                        dict(derived, back_view_slot="左下", values={**derived["values"], control: "右上"}),
                        dict(base, template_id="PROP-1", back_view_slot="右上"),
                        dict(derived, back_view_slot=["右上", "左下"]),
                        dict(base, values={**base["values"], control: "左上"})):
            with self.assertRaises(ConfigError) as err:
                compile_prompt("image", invalid)
            self.assertEqual(err.exception.code, "INVALID_BACK_VIEW_SLOT")
        for old, new in (("@back ", "@back 重复\n@back "), ("@back 背面完整视图。", ""),
                         ("@choice side 右上", "@choice side 左下"), ("@choice top 左下", "@choice top 右下"),
                         ("@choice side 右上", "@choice side 右上 重复\n@choice side 右上"),
                         ("side top", "side side"), ("side top", "top side")):
            damaged = dict(entry, content=entry["content"].replace(old, new))
            with patch("production_templates.resource", return_value=damaged):
                for render in (compile_template, derivative_constraints):
                    with self.assertRaises(ConfigError) as err:
                        render("PROP-4")
                    self.assertEqual(err.exception.code, "TEMPLATE_CONTRACT_DRIFT")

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
            p = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), *args],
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
            sys.path.insert(0, str(ROOT / "scripts"))
            from production_compile import compile_prompt
            result = compile_prompt("image", {"schema_version": 1, "template_id": "CHAR-4",
                "values": values, "style_ref": {"id": "01", "version": "1"},
                "style_translation": [{"candidate_slot": "imaging",
                    "candidate": params["imaging"]["baseline_candidate"],
                    "translated_text": values["已选视觉风格"],
                    "reason": "保留中性照明与人物身份，仅采用成像色彩观感"}]})
            self.assertEqual(result["style_translation"]["status"], "EVIDENCE_MATCHED")
            prompt = result["prompt"]
            self.assertEqual(prompt, compiled["result"]["prompt"])
            for fact in values.values():
                self.assertIn(fact, prompt)
            self.assertIn("柔和、均匀的中性棚拍照明", prompt)
            self.assertNotRegex(prompt, r"张艺谋|N2D-|M07|1:8|暴雨|120fps|玄甲|〔|〕")
            path.write_text(json.dumps({"prompt": prompt, "references": []}, ensure_ascii=False), encoding="utf-8")
            code, checked = cli("prompt-check", "--input", str(path))
            self.assertEqual(code, 0, checked)
            self.assertEqual(checked["result"]["media_readiness"], "NOT_APPLICABLE")

    def test_shared_style_cross_phase_and_media_decisions(self):
        def cli(*args):
            p = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "style", *args],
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
