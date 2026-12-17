import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_validation import check_prompt_references


class PromptReferences(unittest.TestCase):
    def test_planned_reference(self):
        ref = {"asset": "room", "role": "geometry", "status": "planned"}
        self.assertTrue(all(c["status"] == "PASS" for c in check_prompt_references("空间布局参考[REF:room]", [ref])))
        for prompt, refs in [("参考[REF:unknown]", [ref]), ("〔场景〕", [ref]),
                             ("参考[REF:room]", [{**ref, "slot": "@image1"}])]:
            self.assertIn("FAIL", {c["status"] for c in check_prompt_references(prompt, refs)})
    def test_no_reference(self):
        self.assertTrue(all(c["status"] == "PASS" for c in check_prompt_references("完整文字空间描述", [])))

    def test_public_cli_all_nine_examples(self):
        import json
        import subprocess
        import tempfile
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "tests/fixtures/p10_prompt_examples.json").read_text(encoding="utf-8"))["cases"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "record.json"
            def invoke(record, code, status):
                path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
                run = subprocess.run([sys.executable, str(root / ".agents/skills/storyboard-director/scripts/production.py"), "prompt-check", "--input", str(path)], capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stdout + run.stderr)
                result = json.loads(run.stdout)
                self.assertEqual(result["status"], status)
                return result
            for case in cases:
                with self.subTest(template=case["template"]):
                    record = {k: case[k] for k in ("prompt", "references")}
                    result = invoke(record, 0, "OK")
                    self.assertEqual(result["result"]["media_readiness"], "NOT_APPLICABLE")
                    if record["references"]:
                        ref = record["references"][0]["asset"]
                        invoke({**record, "prompt": record["prompt"] + " [REF:" + ref + "]"}, 0, "OK")
            invoke({"prompt": "参考[REF:missing]", "references": []}, 1, "ERROR")
            invoke({"prompt": "〔未填变量〕", "references": []}, 1, "ERROR")
            invoke({"prompt": "空间参考[REF:room]", "references": [{"asset": "room", "role": "geometry", "status": "planned", "slot": "@image1"}]}, 1, "ERROR")

    def test_unified_image_cli_reuses_all_locked_templates(self):
        import json
        import subprocess
        from production_templates import IDS, compile_template
        root = Path(__file__).resolve().parents[1]
        for template in sorted(IDS):
            with self.subTest(template=template):
                slots = compile_template(template)["slots"]
                values = {slot["name"]: "已确认专业描述" for slot in slots if slot["required"]}
                request = {"schema_version": 1, "template_id": template, "values": values}
                if template == "CHAR-8":
                    request.update(identity_id="person-1", references=[{"asset": "master-1", "role": "identity", "status": "planned", "template_id": "CHAR-4", "identity_id": "person-1"}])
                run = subprocess.run([sys.executable, str(root / ".agents/skills/storyboard-director/scripts/production.py"),
                                      "compile", "image", "--input", "-"],
                                     input=json.dumps(request, ensure_ascii=False),
                                     capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                result = json.loads(run.stdout)
                self.assertEqual(result["result"]["prompt"], compile_template(template, values)["prompt"])
                self.assertEqual(result["result"]["media_readiness"], "NOT_APPLICABLE")
                self.assertEqual(result["result"]["semantic_status"], "NEEDS_REVIEW")

    def test_unified_image_planned_reference_contract(self):
        from production_compile import compile_prompt
        from production_templates import compile_template
        from production_state import ConfigError
        slots = compile_template("CHAR-4")["slots"]
        values = {slot["name"]: "已确认描述" for slot in slots if slot["required"]}
        first = next(iter(values))
        values[first] = "保持所附人物的身份特征"
        data = {"schema_version": 1, "template_id": "CHAR-4", "values": values,
                "references": [{"asset": "character", "role": "identity", "status": "planned"}]}
        self.assertNotIn("[REF:", compile_prompt("image", data)["prompt"])
        values[first] = "参考[REF:character]"
        with self.assertRaises(ConfigError) as token_error:
            compile_prompt("image", data)
        self.assertEqual(token_error.exception.code, "IMAGE_REFERENCE_INVALID")
        values[first] = "保持所附人物的身份特征"
        data["references"][0]["slot"] = "@image1"
        with self.assertRaises(ConfigError) as error:
            compile_prompt("image", data)
        self.assertEqual(error.exception.code, "IMAGE_REFERENCE_INVALID")
        data["references"] = []
        values[first] = "参考[REF:character]"
        with self.assertRaises(ConfigError):
            compile_prompt("image", data)

    def test_detail_board_identity_master_contract(self):
        from production_compile import compile_prompt
        from production_templates import compile_template
        from production_state import ConfigError
        values = {s["name"]: "明确细节" for s in compile_template("CHAR-8")["slots"] if s["required"]}
        data = {"schema_version": 1, "template_id": "CHAR-8", "identity_id": "person-1", "values": values}
        master = {"asset": "master-1", "role": "identity", "status": "planned", "template_id": "CHAR-4", "identity_id": "person-1"}
        for refs in ([], [{**master, "identity_id": "person-2"}], [{**master, "template_id": "CHAR-8"}], [master, {**master, "asset": "master-2"}]):
            with self.subTest(refs=refs), self.assertRaises(ConfigError) as error:
                compile_prompt("image", {**data, "references": refs})
            self.assertEqual(error.exception.code, "IDENTITY_MASTER_REQUIRED")
        for status in ("planned", "available"):
            ref = {**master, "status": status}
            result = compile_prompt("image", {**data, "references": [ref]})
            self.assertEqual(result["references"], [ref])
            self.assertNotIn("master-1", result["prompt"])
            self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")

    def test_detail_board_resolves_project_master(self):
        import json
        import tempfile
        from production_compile import compile_prompt
        from production_templates import compile_template
        from production_state import ConfigError
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'demo', 'title': 'Demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}), encoding="utf-8")
            (root / "script.md").write_text("测试剧本", encoding="utf-8")
            artifact = {"artifact_id": "A1", "path": "assets.md", "revision": "1", "kind": "asset_inventory", "workline": "A"}
            def state():
                (root / "production-state.json").write_text(json.dumps({'artifacts': [artifact], 'schema_version': 2, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}), encoding="utf-8")
            record = {"id": "master-1", "kind": "image_target", "identity_id": "person-1", "template_id": "CHAR-4"}
            def save():
                (root / "assets.md").write_text("<!-- N2D-RECORD: master-1 -->\n\n```json\n" + json.dumps(record) + "\n```\n", encoding="utf-8")
            state()
            save()
            values = {s["name"]: "明确细节" for s in compile_template("CHAR-8")["slots"] if s["required"]}
            import subprocess
            data = {"schema_version": 1, "scope": {"project": "demo", "workline": "A"}, "template_id": "CHAR-8", "identity_id": "person-1", "values": values,
                    "references": [{"asset": "master-1", "role": "identity", "status": "planned", "template_id": "CHAR-4", "identity_id": "person-1",
                                    "ref": {"scope": {"project": "demo", "workline": "A"}, "artifact_id": "A1", "record_id": "master-1", "revision": "1"}}]}
            def invoke():
                run = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts/production.py"), "compile", "image", "--input", "-", "--config", str(config), "--workline", "A"], input=json.dumps(data), capture_output=True, text=True, encoding="utf-8")
                return run.returncode, json.loads(run.stdout)
            code, envelope = invoke()
            self.assertEqual(code, 0, envelope)
            self.assertEqual(envelope["result"]["identity_dependency_status"], "RECORD_MATCHED")
            self.assertEqual(envelope["result"]["identity_master_source"]["source_locator"]["artifact_id"], "A1")
            for key, wrong in (("identity_id", "person-2"), ("template_id", "CHAR-8")):
                original = record[key]
                record[key] = wrong
                save()
                code, envelope = invoke()
                self.assertNotEqual(code, 0)
                self.assertIn("IDENTITY_MASTER_MISMATCH", [d["code"] for d in envelope["diagnostics"]])
                record[key] = original
                save()
            artifact["workline"] = "B"
            data["references"][0]["ref"]["scope"]["workline"] = "B"
            state()
            self.assertNotEqual(invoke()[0], 0)
            artifact["shared_with"] = ["A"]
            state()
            self.assertNotEqual(invoke()[0], 0)
            data["references"][0]["shared"] = True
            code, envelope = invoke()
            self.assertEqual(code, 0, envelope)
            self.assertEqual(envelope["result"]["identity_dependency_status"], "RECORD_MATCHED")


    def test_derivative_contract_fingerprint(self):
        from unittest.mock import patch
        from production_compile import compile_prompt
        from production_templates import compile_template, derivative_constraints
        from production_state import ConfigError
        data = {"schema_version": 1, "template_id": "PROP-4",
                "creation_mode": "derivative",
                "values": {"changes": "铜扣改为银扣", "composition": "完整四格", "detail_target": "右下展示扣件连接", "marking": "无管理文字"},
                "asset_id": "prop", "references": [{"asset": "prop-master", "role": "structure", "status": "planned", "template_id": "PROP-4", "asset_id": "prop"}]}
        first = compile_prompt("image", data)
        self.assertEqual(first["base_template_sha256"], compile_template("PROP-4")["sha256"])
        self.assertNotEqual(first["sha256"], first["base_template_sha256"])
        self.assertEqual(first["resource_versions"][0]["sha256"], first["sha256"])
        fixed = derivative_constraints("PROP-4")
        with patch("production_templates.derivative_constraints", return_value=fixed + "新增确定性约束"):
            changed = compile_prompt("image", data)
            self.assertNotEqual(first["sha256"], changed["sha256"])
            with self.assertRaises(ConfigError) as error:
                compile_prompt("image", {**data, "template_sha256": first["sha256"]})
            self.assertEqual(error.exception.code, "STALE_TEMPLATE_VERSION")

    def test_derivative_prop_back_view_control(self):
        from production_compile import compile_prompt
        from production_state import ConfigError
        data = {"schema_version": 1, "template_id": "PROP-4",
                "creation_mode": "derivative",
                "values": {"changes": "铜扣改为银扣", "composition": "完整四格", "detail_target": "右下展示扣件连接", "marking": "无管理文字"},
                "asset_id": "prop", "references": [{"asset": "prop-master", "role": "structure", "status": "planned", "template_id": "PROP-4", "asset_id": "prop"}]}
        base = compile_prompt("image", data)
        for slot, removed, retained in (("右上", "右上45度侧向完整视图", "左下顶部俯视"),
                                        ("左下", "左下顶部俯视", "右上45度侧向完整视图")):
            result = compile_prompt("image", {**data, "back_view_slot": slot})
            self.assertIn(slot + "背面完整视图", result["prompt"])
            self.assertNotIn(removed, result["prompt"])
            self.assertIn(retained, result["prompt"])
            self.assertIn("左上正面完整视图", result["prompt"])
            self.assertIn("右下指定关键结构特写", result["prompt"])
            self.assertEqual(result["sha256"], base["sha256"])
        for request in ({**data, "back_view_slot": "左上"},
                        {**data, "template_id": "PROP-1", "back_view_slot": "右上",
                         "values": {"changes": "铜扣改为银扣", "composition": "完整居中", "camera_position": "水平平拍", "marking": "无管理文字"}}):
            with self.assertRaises(ConfigError) as error:
                compile_prompt("image", request)
            self.assertEqual(error.exception.code, "INVALID_BACK_VIEW_SLOT")


    def test_derivative_specific_inputs(self):
        from production_compile import compile_prompt
        from production_state import ConfigError
        cases = {
            "CHAR-4": {},
            "CHAR-8": {},
            "SCENE-MASTER": {"camera_position": "南门内侧", "view_direction": "朝北厅"},
            "SCENE-5": {"high_view": "南侧高角俯视", "front_view": "南门朝北", "rear_view": "北厅朝南", "left_view": "西廊朝东", "right_view": "东廊朝西", "physical_light": "东窗入光"},
            "PROP-1": {"camera_position": "水平平拍", "marking": "保留固有铭文"},
            "PROP-4": {"detail_target": "扣件连接", "marking": "无管理文字"},
            "GROUP-3": {"group_size": "十二名成员"},
            "WHITE-EMPTY": {"cutaway": "移除屋顶，保留四壁"},
            "WHITE-BLOCK": {"people_count": "两名人偶", "blocking": "红色门内朝北，蓝色厅前朝南", "prop_positions": "一桌位于厅东", "cutaway": "移除屋顶"},
        }
        for template, extra in cases.items():
            with self.subTest(template=template):
                master_type = {"CHAR-8": "CHAR-4", "SCENE-5": "SCENE-MASTER",
                               "WHITE-EMPTY": "SCENE-MASTER", "WHITE-BLOCK": "WHITE-EMPTY"}.get(template, template)
                ref = {"asset": "master", "role": "identity" if template.startswith("CHAR") else "structure",
                       "status": "planned", "template_id": master_type, "identity_id": "person", "asset_id": "entity"}
                values = {"changes": "保持参考主体，仅调整指定细节", "composition": "完整入画", **extra}
                data = {"schema_version": 1, "template_id": template, "creation_mode": "derivative",
                        "identity_id": "person", "asset_id": "entity", "references": [ref], "values": values}
                result = compile_prompt("image", data)
                for key, value in extra.items():
                    self.assertIn(value, result["prompt"])
                    with self.assertRaises(ConfigError) as error:
                        compile_prompt("image", {**data, "values": {k: v for k, v in values.items() if k != key}})
                    self.assertEqual(error.exception.code, "INVALID_DERIVATIVE_VALUES")


    def test_derivative_master_record_contract(self):
        from production_compile import compile_prompt
        from production_state import ConfigError
        ref = {"asset": "room-master", "role": "geometry", "status": "planned",
               "template_id": "SCENE-MASTER", "asset_id": "room"}
        data = {"schema_version": 1, "template_id": "WHITE-EMPTY", "creation_mode": "derivative",
                "asset_id": "room", "references": [ref],
                "values": {"changes": "改为灰白素模", "composition": "完整空间", "cutaway": "移除屋顶"}}
        self.assertEqual(compile_prompt("image", data)["master_dependency_status"], "DECLARED_ONLY")
        for wrong in ({**ref, "asset_id": "other"}, {**ref, "template_id": "PROP-1"}):
            with self.assertRaises(ConfigError) as error:
                compile_prompt("image", {**data, "references": [wrong]})
            self.assertEqual(error.exception.code, "DERIVATIVE_MASTER_REQUIRED")
        row = {"kind": "image_target", "payload": {"template_id": "SCENE-MASTER", "asset_id": "room"},
               "scope": {"project": "test"}, "source_locator": "assets.md", "version": {"revision": "1"}}
        self.assertEqual(compile_prompt("image", data, resolved_records=[(ref, row)])["master_dependency_status"], "RECORD_MATCHED")
        for records, code in (([], "DERIVATIVE_MASTER_UNRESOLVED"),
                              ([(ref, {**row, "payload": {**row["payload"], "asset_id": "other"}})], "DERIVATIVE_MASTER_MISMATCH")):
            with self.assertRaises(ConfigError) as error:
                compile_prompt("image", data, resolved_records=records)
            self.assertEqual(error.exception.code, code)


    def test_white_block_derivative_project_cli(self):
        import json
        import tempfile
        import subprocess
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'demo', 'title': 'Demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}), encoding="utf-8")
            (root / "script.md").write_text("测试剧本", encoding="utf-8")
            artifact = {"artifact_id": "A1", "path": "assets.md", "revision": "1", "kind": "asset_inventory", "workline": "A"}
            (root / "production-state.json").write_text(json.dumps({'artifacts': [artifact], 'schema_version': 2, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}), encoding="utf-8")
            record = {"id": "room-master", "kind": "image_target", "asset_id": "room", "template_id": "SCENE-MASTER"}
            def save():
                (root / "assets.md").write_text("<!-- N2D-RECORD: room-master -->\n\n```json\n" + json.dumps(record) + "\n```\n", encoding="utf-8")
            save()
            data = {"schema_version": 1, "scope": {"project": "demo", "workline": "A"},
                    "template_id": "WHITE-BLOCK", "creation_mode": "derivative", "asset_id": "room",
                    "references": [{"asset": "room-master", "role": "geometry", "status": "planned",
                                    "template_id": "SCENE-MASTER", "asset_id": "room",
                                    "ref": {"scope": {"project": "demo", "workline": "A"}, "artifact_id": "A1", "record_id": "room-master", "revision": "1"}}],
                    "values": {"changes": "建筑与固定陈设改为灰白素模，增加两名站位人偶",
                               "composition": "东南斜俯视，完整显示门至桌案的通道",
                               "people_count": "恰好两名人偶",
                               "blocking": "红色人偶站在南门内一米处，身体及头部朝北；蓝色人偶站在北侧桌案南缘，身体及头部朝南，两人相向站立",
                               "prop_positions": "一卷文书平放于北侧桌案中央",
                               "cutaway": "移除屋顶及南墙上部，保留门洞和其余墙体"}}
            def invoke():
                run = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts/production.py"), "compile", "image", "--input", "-", "--config", str(config), "--workline", "A"], input=json.dumps(data), capture_output=True, text=True, encoding="utf-8")
                return run.returncode, json.loads(run.stdout)
            code, envelope = invoke()
            self.assertEqual(code, 0, envelope)
            result = envelope["result"]
            self.assertEqual(result["master_dependency_status"], "RECORD_MATCHED")
            self.assertEqual(result["master_sources"][0]["source_locator"]["artifact_id"], "A1")
            self.assertEqual(result["media_readiness"], "NOT_APPLICABLE")
            for value in data["values"].values():
                self.assertIn(value, result["prompt"])
            for token in ("room-master", "N2D-", "[REF:", "图像输入侧"):
                self.assertNotIn(token, result["prompt"])
            record["asset_id"] = "other-room"
            save()
            code, envelope = invoke()
            self.assertNotEqual(code, 0)
            self.assertIn("DERIVATIVE_MASTER_MISMATCH", [d["code"] for d in envelope["diagnostics"]])
