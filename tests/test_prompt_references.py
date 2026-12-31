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
    def test_m07_derivative_table_matches_compiler(self):
        from production_compile import compile_prompt, master_contract
        from production_resources import resource
        from production_state import ConfigError
        from production_templates import IDS

        body = resource("n2d-p10-m07")["content"]
        prefix = "N2D-P10-TPL-"
        rows = [line.strip("|").split("|") for line in body.splitlines() if line.startswith("| " + prefix)]
        self.assertCountEqual([row[0].strip() for row in rows], [prefix + name for name in IDS])
        for row in rows:
            name, extra, sources = (cell.strip() for cell in row)
            template = name.removeprefix(prefix)
            with self.subTest(template=template):
                field, allowed = master_contract(template)
                self.assertCountEqual(sources.split("、"), [prefix + key for key in allowed])
                keys = [] if extra == "无" else extra.split("、")
                values = dict(changes="局部变化", composition="完整入画")
                values.update(dict.fromkeys(keys, "测试内容"))
                self.assertEqual(len(values), 2 + len(keys))
                ref = dict(asset="master", status="planned", template_id=sorted(allowed)[0],
                           role="identity" if field == "identity_id" else "structure")
                data = dict(schema_version=1, template_id=template, creation_mode="derivative",
                            asset_id="entity", identity_id="person", references=[ref])
                ref[field] = data[field]
                compile_prompt("image", dict(data, values=values))
                for key in values:
                    incomplete = values.copy()
                    del incomplete[key]
                    if (ref["template_id"] == template and key != "changes"
                            and not (template == "SCENE-5" and key.endswith("_view"))):
                        result = compile_prompt("image", dict(data, values=incomplete))
                        self.assertEqual(result["output_basis"], "delta")
                        self.assertNotIn(key, [slot["name"] for slot in result["slots"] if slot["required"]])
                        continue
                    with self.assertRaises(ConfigError) as error:
                        compile_prompt("image", dict(data, values=incomplete))
                    self.assertEqual(error.exception.code, "INVALID_DERIVATIVE_VALUES")
                    self.assertEqual(error.exception.diagnostic["field"], "values." + key)

    def test_registered_image_is_not_a_recompile_of_a_derivative_request(self):
        import json
        import subprocess
        from test_p10_p12_artifact_routing_acceptance import P10P12ArtifactRoutingAcceptanceTests, WORKLINE
        from production_compile import compile_prompt
        from production_project import query
        from production_state import ConfigError

        sample = P10P12ArtifactRoutingAcceptanceTests()
        self.addCleanup(sample.doCleanups)
        fixture, prompts = sample.figure_project()
        before = fixture.compile_video()["result"]["prompt"]
        master, = query(fixture.config, WORKLINE, "image_target", "SCENE-1-T")["records"]
        ref = dict(asset=master["id"], template_id="SCENE-MASTER", asset_id="SCENE-1",
                   role="沿用茶棚门窗和木桌，不沿用暮色", status="planned")
        data = dict(schema_version=1, template_id="SCENE-MASTER", creation_mode="derivative",
                    asset_id="SCENE-1", references=[ref],
                    values=dict(changes="入夜后北门只透入微弱天光", composition="保留木桌与北门",
                                camera_position="南墙内侧", view_direction="朝北门平视"))
        declared = self.image_cli(data)
        self.assertEqual(declared["master_dependency_status"], "DECLARED_ONLY")
        matched = compile_prompt("image", data, resolved_records=[(ref, master)])
        self.assertEqual(matched["master_dependency_status"], "RECORD_MATCHED")
        self.assertEqual(matched["master_sources"][0]["version"], master["version"])
        self.assertEqual(matched["prompt"], declared["prompt"])
        wrong, = query(fixture.config, WORKLINE, "image_target", "PROP-1-T")["records"]
        with self.assertRaises(ConfigError) as error:
            compile_prompt("image", data, resolved_records=[(ref, wrong)])
        self.assertEqual(error.exception.code, "DERIVATIVE_MASTER_MISMATCH")

        args = [sys.executable, production.__file__, "compile", "image", "--config", str(fixture.config),
                "--workline", WORKLINE, "--artifact", "p10-scenes", "--record", master["id"]]
        mixed = subprocess.run(args + ["--input", "-"], input=json.dumps(data), capture_output=True, text=True)
        self.assertNotEqual(mixed.returncode, 0)
        self.assertEqual(json.loads(mixed.stdout)["diagnostics"][0]["code"], "INVALID_PROJECT_COMPILE")
        saved = json.loads(subprocess.check_output(args, encoding="utf-8"))["result"]
        self.assertEqual(saved["prompt"], prompts[master["source_locator"]["locator"]["heading"]])
        self.assertNotEqual(saved["prompt"], declared["prompt"])
        self.assertEqual(saved["sources"][0]["sha256"], master["version"]["sha256"])
        self.assertNotIn("master_dependency_status", saved)
        self.assertEqual(fixture.compile_video()["result"]["prompt"], before)

    def test_char8_repair_preserves_identity_and_fixed_layout(self):
        ref = dict(asset="face", role="identity", status="planned", template_id="CHAR-4", identity_id="A")
        values = dict(changes="领口改为青布包边", composition="全身完整入画")
        data = dict(schema_version=1, template_id="CHAR-8", creation_mode="derivative",
                    identity_id="A", references=[ref], values=values)
        for keys in [("detail_layout",), ("detail_targets",), ("detail_layout", "detail_targets")]:
            with self.subTest(keys=keys):
                bad = dict(values, **dict.fromkeys(keys, "指定特写"))
                diag = self.image_cli(dict(data, values=bad), "INVALID_DERIVATIVE_VALUES")
                self.assertEqual(diag["actual"], dict.fromkeys(keys, "unexpected"))
                self.assertIn("N2D-P10-M02", diag["required_method"])
                self.assertIn("N2D-P10-M10", diag["required_method"])
        wrong = self.image_cli(dict(data, references=[dict(ref, identity_id="B")]), "IDENTITY_MASTER_REQUIRED")
        self.assertIn("M07", wrong["required_method"])
        result = self.image_cli(data)
        self.assertEqual(result["identity_dependency_status"], "DECLARED_ONLY")
        self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")
        self.assertIn(values["changes"], result["prompt"])
        self.assertIn(values["composition"], result["prompt"])
        self.assertEqual([c for c in result["prompt"] if c in "①②③④⑤⑥⑦⑧"], list("①②③④⑤⑥⑦⑧"))

    def image_cli(self, payload, error=None):
        import json
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "image.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            proc = subprocess.run([sys.executable, production.__file__, "compile", "image", "--input", str(path)],
                                  capture_output=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 1 if error else 0, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        if not error:
            self.assertEqual(data["result"]["acceptance_status"], "NOT_ACCEPTED")
            return data["result"]
        diag, = data["diagnostics"]
        self.assertEqual((diag["code"], diag["status"]), (error, "FAIL"))
        self.assertIn("compile image", diag["required_method"])
        self.assertEqual(diag["responsible_owner"], "visual-asset-prompt-design")
        self.assertEqual(diag["evidence"]["template_id"], payload["template_id"])
        source, anchor = diag["requirement_source"].split("#")
        self.assertIn(anchor, (Path(__file__).resolve().parents[1] / ".agents/skills" / source).read_text(encoding="utf-8"))
        return diag

    def test_derivative_repair_and_resume(self):
        values = dict(changes="站位", composition="全景", people_count="两人", prop_positions="一桌", cutaway="去顶")
        ref = dict(asset="master", role="structure", status="planned", template_id="WHITE-EMPTY", asset_id="ROOM-A")
        data = dict(schema_version=1, template_id="WHITE-BLOCK", asset_id="ROOM-A",
                    creation_mode="derivative", values=values, references=[ref])
        diag = self.image_cli(data, "INVALID_DERIVATIVE_VALUES")
        self.assertEqual(diag, self.image_cli(data, "INVALID_DERIVATIVE_VALUES"))
        self.assertEqual(diag["actual"], {"blocking": "missing"})
        self.assertEqual(diag["field"], "values.blocking")
        self.assertIn("M08", diag["required_method"])
        self.assertNotIn("composition", diag["message"])
        bad = dict(data, values=dict(values, blocking=" ", changes=0, cutaway="〔未填〕", extra="x"))
        self.assertEqual(self.image_cli(bad, "INVALID_DERIVATIVE_VALUES")["actual"],
                         dict(changes="type", blocking="blank", cutaway="placeholder", extra="unexpected"))
        values["blocking"] = "两人站在门内"
        empty = self.image_cli(dict(data, references=[]), "DERIVATIVE_REFERENCE_REQUIRED")
        self.assertIn("WHITE-EMPTY", empty["limit"]["templates"])
        self.assertIn("M07", empty["required_method"])
        wrong = self.image_cli(dict(data, references=[dict(ref, asset_id="ROOM-B")]), "DERIVATIVE_MASTER_REQUIRED")
        self.assertEqual(wrong["actual"][0]["asset_id"], "ROOM-B")
        self.assertEqual(wrong["limit"]["asset_id"], "ROOM-A")
        self.assertEqual(wrong["field"], "references[0].asset_id")
        other = self.image_cli(dict(data, references=[dict(ref, template_id="PROP-1")]), "DERIVATIVE_MASTER_REQUIRED")
        self.assertEqual(other["field"], "references[0].template_id")
        missing = self.image_cli(dict(data, asset_id=""), "DERIVATIVE_MASTER_REQUIRED")
        self.assertEqual(missing["field"], "asset_id")
        result = self.image_cli(data)
        self.assertEqual(result["master_dependency_status"], "DECLARED_ONLY")
        stale = self.image_cli(dict(data, template_sha256=result["base_template_sha256"]), "STALE_TEMPLATE_VERSION")
        self.assertEqual(stale["limit"], result["sha256"])
        self.image_cli(dict(data, template_sha256=stale["limit"]))

    def test_identity_repair_locates_wrong_or_duplicate_master(self):
        ref = dict(asset="face", role="identity", status="planned", template_id="CHAR-4", identity_id="B")
        data = dict(schema_version=1, template_id="CHAR-8", identity_id="A", creation_mode="derivative",
                    values=dict(changes="局部", composition="八格"), references=[ref])
        self.image_cli(dict(data, references=[]), "DERIVATIVE_REFERENCE_REQUIRED")
        self.image_cli(dict(data, references=[dict(ref, template_id="CHAR-8", identity_id="A")]),
                       "IDENTITY_MASTER_REQUIRED")
        bad_slot = dict(data, values=dict(data["values"], detail_layout="任意重排"))
        self.image_cli(bad_slot, "IDENTITY_MASTER_REQUIRED")
        self.image_cli(dict(bad_slot, references=[dict(ref, identity_id="A")]), "INVALID_DERIVATIVE_VALUES")
        diag = self.image_cli(data, "IDENTITY_MASTER_REQUIRED")
        self.assertEqual(diag["field"], "references[0].identity_id")
        ref["identity_id"] = "A"
        other = dict(ref, asset="face2")
        duplicate = self.image_cli(dict(data, references=[ref, other]), "IDENTITY_MASTER_REQUIRED")
        self.assertEqual(duplicate["limit"]["matching_count"], 1)
        self.assertIn("重复", duplicate["reason"])
        self.assertEqual(self.image_cli(data)["identity_dependency_status"], "DECLARED_ONLY")

    def test_base_slot_repair(self):
        from production_templates import compile_template
        meta = compile_template("WHITE-BLOCK")
        data = dict(schema_version=1, template_id="WHITE-BLOCK", values={})
        keys = [s["name"] for s in meta["slots"] if s["required"]]
        diag = self.image_cli(data, "INVALID_OR_MISSING_SLOT")
        self.assertEqual(diag["actual"], dict.fromkeys(keys, "missing"))
        data["values"] = dict.fromkeys(keys, "空间示例")
        self.image_cli(data)

    def test_translation_repair_cannot_drop_evidence(self):
        import json
        path = Path(__file__).parent / "fixtures/p10_style_translation_execution.json"
        data = json.loads(path.read_text(encoding="utf-8"))["cases"][0]["payload"]
        items = data.pop("style_translation")
        bad = dict(data, style_translation=[dict(items[0], translated_text="未进入正文")])
        diag = self.image_cli(bad, "STYLE_TRANSLATION_NOT_IN_PROMPT")
        self.assertEqual(diag["field"], "style_translation[0].translated_text")
        self.assertEqual(diag["actual"], "未进入正文")
        self.assertEqual(diag["evidence"]["candidate_slot"], items[0]["candidate_slot"])
        self.assertEqual(diag["evidence"]["style_version"], data["style_ref"]["version"])
        self.assertEqual(self.image_cli(data)["style_translation"]["status"], "EVIDENCE_MISSING")
        self.assertEqual(self.image_cli(dict(data, style_translation=items))["style_translation"]["status"], "EVIDENCE_MATCHED")

    def test_external_image_mapping_without_inline_id(self):
        prompt = "保持参考人物的面貌和发型，外衣换成靛青棉衫。"
        ref = dict(asset="CHAR-1", role="identity", status="planned")

        def failures(**changes):
            checks = check_prompt_references(prompt, [dict(ref, **changes)])
            return {c["id"] for c in checks if c["status"] == "FAIL"}

        self.assertEqual(failures(), set())
        self.assertEqual(failures(status="available", file="portrait.png"), set())
        self.assertEqual(failures(status="bound", file="portrait.png", slot="2"), set())
        self.assertEqual(failures(file="portrait.png"), {"PLANNED_NOT_BOUND"})
        self.assertEqual(failures(status="bound", slot="2"), {"BOUND_METADATA"})
        self.assertEqual(failures(role=""), {"REFERENCE_RECORD"})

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
                if template == "SCENE-FUSED":
                    request.update(asset_id="room", references=[{"asset": "room-master", "role": "geometry",
                                   "status": "planned", "template_id": "SCENE-MASTER", "asset_id": "room"}])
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

    def test_disguise_reuses_wearers_board_not_the_person_impersonated(self):
        from production_compile import compile_prompt
        from production_state import ConfigError
        master = dict(asset="portrait", role="identity", template_id="CHAR-4",
                      identity_id="wearer", status="planned")
        values = dict(changes="仅加一件青色雨披。", composition="全身入画，肩部搭扣可见。")
        for template, code in (("CHAR-4", "DERIVATIVE_MASTER_REQUIRED"), ("CHAR-8", "IDENTITY_MASTER_REQUIRED")):
            payload = dict(schema_version=1, template_id=template, identity_id="wearer",
                           creation_mode="derivative", values=values)
            with self.subTest(template=template):
                other = dict(master, identity_id="impersonated")
                with self.assertRaises(ConfigError) as error:
                    compile_prompt("image", dict(payload, references=[other]))
                self.assertEqual(error.exception.code, code)
                result = compile_prompt("image", dict(payload, references=[master]))
                self.assertIn("青色雨披", result["prompt"])
                self.assertEqual("#FFFFFF" in result["prompt"], template == "CHAR-8")
                self.assertNotRegex(result["prompt"], "wearer|impersonated|替身|planned")
                self.assertEqual(result["references"], [master])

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

    def project_fixture(self, root):
        import json
        from test_production_layout_v2 import OUTPUTS
        cfg=root/"production-project.json"
        cfg.write_text(json.dumps({"schema_version":2,"production_project_id":"demo","title":"Demo",
            "production_root":".","scope":{"enabled_phases":["P10","P11","P12","P13","P14"]},
            "script_input":{"path":"script.md","revision":"1","scope":"all","external_read_only":False},
            "production_spec":{},"output_paths":OUTPUTS,"records_root":"records","state_file":"production-state.json"}))
        (root/"script.md").write_text("测试剧本",encoding="utf-8")
        state={"artifacts":[],"schema_version":2,"production_project_id":"demo","script_input":{"path":"script.md",
            "revision":"1","read_only":True},"phases":[{"phase":p,"lifecycle":"pending","review_status":"not_started"}
            for p in ("P10","P11","P12","P13","P14")],"range":"all","current_phase":"P10","status":"pending","open_questions":[]}
        return cfg,state

    def test_detail_board_resolves_project_master(self):
        import json,tempfile,subprocess
        from test_production_layout_v2 import pair,rec,ref
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            config,state=self.project_fixture(root)
            cat="protagonists"
            def asset(ident):
                return rec(ident,"asset",{"asset_id":"person-1","category":cat,"template_id":"CHAR-4",
                    "reference_roles":["identity"],"source_refs":[]})
            def target(ident,template,parent,sources):
                return rec(ident,"image_target",{"asset_id":"person-1","category":cat,"template_id":template,
                    "reference_roles":["identity"],"source_refs":sources,"asset_ref":parent})
            parent=asset("person-a")
            master=target("master-1","CHAR-4",ref("A1","person-a",wl="A"),[])
            detail=target("detail","CHAR-8",ref("A2","person-b",wl="A"),[ref("A1","master-1",wl="A")])
            from test_p12_deliverable_contract import image_body, portrait
            from test_production_layout_v2 import figure_inventory
            master["locator"]["heading"] = "图1｜林晚｜四格身份母版"
            detail["locator"]["heading"] = "图2｜林晚｜八格细节板"
            def invoke(master_line="A",shared=False):
                a=pair(root,"P10","asset_supplement","A1","characters/protagonists.md",[parent,master],wl=master_line,
                       prompt_text={"master-1": portrait("林晚")})
                if shared:
                    a["shared_with"]=["A"]
                b=pair(root,"P10","asset_supplement","A2","characters/recurring-supporting.md",
                    [asset("person-b"),detail],wl="A",prompt_text={"detail": image_body("CHAR-8", "补出木簪与布鞋针脚")})
                figures = [(2, "A2", "detail")]
                state["artifacts"]=[a,b]
                if master_line == "A":
                    figures.insert(0, (1, "A1", "master-1"))
                else:
                    inv = figure_inventory(root, master_line, [(1, "A1", "master-1")], dict(protagonists=1), ["person-1"])
                    if shared:
                        inv["shared_with"] = ["A"]
                    state["artifacts"].append(inv)
                state["artifacts"].append(figure_inventory(root, "A", figures, dict(protagonists=1), ["person-1"]))
                (root/"production-state.json").write_text(json.dumps(state))
                result=subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/".agents/skills/storyboard-director/scripts/production.py"),
                    "compile","image","--config",str(config),"--workline","A","--artifact","A2","--record","detail"],
                    capture_output=True,text=True)
                return result.returncode,json.loads(result.stdout)
            code,e=invoke()
            self.assertEqual(code,0,e)
            self.assertIn("master-1",{r["record_id"] for r in e["result"]["sources"]})
            master["data"]["template_id"]="PROP-4"
            code,e=invoke()
            self.assertNotEqual(code,0)
            self.assertIn("IDENTITY_MASTER_MISMATCH",[d["code"] for d in e["diagnostics"]])
            master["data"]["template_id"]="CHAR-4"
            master["data"]["asset_id"]="person-2"
            self.assertNotEqual(invoke()[0],0)
            master["data"]["asset_id"]="person-1"
            master["data"]["asset_ref"]["scope"]["workline"]="B"
            detail["data"]["source_refs"][0]["scope"]["workline"]="B"
            self.assertNotEqual(invoke("B")[0],0)
            self.assertNotEqual(invoke("B",True)[0],0)
            detail["data"]["source_refs"][0]["shared"]=True
            code,e=invoke("B",True)
            self.assertEqual(code,0,e)

    def test_derivative_contract_fingerprint(self):
        from unittest.mock import patch
        from production_compile import compile_prompt
        from production_templates import compile_template
        from production_resources import resource
        from production_state import ConfigError
        data = {"schema_version": 1, "template_id": "PROP-4",
                "creation_mode": "derivative",
                "values": {"changes": "铜扣改为银扣", "composition": "完整四格", "detail_target": "右下展示扣件连接", "marking": "无管理文字"},
                "asset_id": "prop", "references": [{"asset": "prop-master", "role": "structure", "status": "planned", "template_id": "PROP-4", "asset_id": "prop"}]}
        first = compile_prompt("image", data)
        self.assertEqual(first["base_template_sha256"], compile_template("PROP-4")["sha256"])
        self.assertNotEqual(first["sha256"], first["base_template_sha256"])
        self.assertEqual(first["resource_versions"][0]["sha256"], first["sha256"])
        entry = resource("n2d-p10-tpl-prop-4")
        edited = entry["content"].replace("@back ", "@back 新增确定性约束")
        with patch("production_templates.resource", return_value=dict(entry, content=edited)):
            changed = compile_prompt("image", data)
            self.assertEqual(first["prompt"], changed["prompt"])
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
        for slot, removed, retained in (("右上", "右上：45度侧向完整视图", "左下：顶部俯视"),
                                        ("左下", "左下：顶部俯视", "右上：45度侧向完整视图")):
            result = compile_prompt("image", {**data, "back_view_slot": slot})
            self.assertIn(slot + "：背面完整视图", result["prompt"])
            self.assertNotIn(removed, result["prompt"])
            self.assertNotIn(retained, result["prompt"])
            self.assertEqual(result["prompt"].count("背面完整视图"), 1)
            converted = dict(data, back_view_slot=slot, references=[dict(data["references"][0], template_id="PROP-1")])
            full = compile_prompt("image", converted)["prompt"]
            for part in (retained, "左上：正面完整视图", "右下：指定关键结构特写", slot + "：背面完整视图"):
                self.assertIn(part, full)
            self.assertNotIn(removed, full)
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
                    if master_type == template and template != "SCENE-MASTER":
                        shorter = compile_prompt("image", dict(data, values={k: v for k, v in values.items() if k != key}))
                        self.assertNotIn(value, shorter["prompt"])
                        continue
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
        import json,tempfile,subprocess
        from test_production_layout_v2 import pair,rec,ref
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            config,state=self.project_fixture(root)
            parent=rec("room","asset",{"asset_id":"room","category":"scenes","template_id":"SCENE-MASTER",
                "reference_roles":["geometry"],"source_refs":[]})
            parent_ref=ref("A1","room",wl="A")
            scene_ref=ref("A1","room-master",wl="A")
            master=rec("room-master","image_target",{"asset_id":"room","category":"scenes","template_id":"SCENE-MASTER",
                "reference_roles":["geometry"],"source_refs":[],"asset_ref":parent_ref})
            empty_ref=ref("WHITE","empty",wl="A")
            base={"scene_ref":scene_ref,"prop_refs":[],"base_white_ref":None,"state_key":"geometry",
                "geometry_anchors":["南门","北桌"],"occupants":[],"prop_positions":[]}
            def target(ident,template,white):
                return rec(ident,"image_target",{"asset_id":"room","category":"white-blocks","template_id":template,
                    "reference_roles":["geometry"],"source_refs":[scene_ref],"asset_ref":parent_ref,"white_block":white})
            empty=target("empty","WHITE-EMPTY",base)
            person=rec("person","asset",{"asset_id":"person","category":"protagonists","template_id":"CHAR-4",
                "reference_roles":["identity"],"source_refs":[]})
            person_ref=ref("CHAR","person",wl="A")
            occupant={"identity_ref":person_ref,"marker_color":"red","location_anchors":["南门","北桌"],
                "facing":"北","head_facing":"北","gaze_target":"北桌","pose":"站立","held_prop_refs":[]}
            standing=target("standing","WHITE-BLOCK",{**base,"base_white_ref":empty_ref,"state_key":"entry-1","occupants":[occupant]})
            from test_p12_deliverable_contract import image_body
            from test_production_layout_v2 import figure_inventory
            from production_compile import compile_prompt
            master["locator"]["heading"] = "图1｜厅堂｜场景母版"
            empty["locator"]["heading"] = "图2｜厅堂｜空场白模"
            standing["locator"]["heading"] = "图3｜厅堂｜初始站位白模"
            standing["data"]["creation_mode"] = "derivative"
            scene = image_body("SCENE-MASTER", "工笔淡彩", "江南木厅", "一层，南门入厅",
                               "北墙一桌，中间通道", "木墙青砖", "门内", "北桌", "整条过道",
                               "完整屋顶与木墙", "清晨南门透光", "暖灰")
            geometry = image_body("WHITE-EMPTY", "南门与北桌之间留出通道", "东南斜俯视，移除屋顶")
            text = compile_prompt("image", dict(schema_version=1, template_id="WHITE-BLOCK",
                creation_mode="derivative", asset_id="room", references=[dict(asset="empty",
                template_id="WHITE-EMPTY", role="geometry", status="planned", asset_id="room")],
                values=dict(changes="空场中增加红色人偶。", composition="东南斜俯视，灰白空间。",
                            people_count="一名简化人偶。", blocking="红色人偶面北站立在南门与北桌之间，目视北桌。",
                            prop_positions="北桌不动，无新增道具。", cutaway="保留门洞，移除屋顶。")))["prompt"]
            def invoke():
                state["artifacts"]=[pair(root,"P10","asset_supplement","A1","scenes.md",[parent,master],wl="A",prompt_text={"room-master":scene}),
                    pair(root,"P10","asset_supplement","CHAR","characters/protagonists.md",[person],wl="A"),
                    pair(root,"P10","asset_supplement","WHITE","white-blocks.md",[empty,standing],wl="A",prompt_text={"standing":text,"empty":geometry}),
                    figure_inventory(root, "A", [(1,"A1","room-master"),(2,"WHITE","empty"),(3,"WHITE","standing")],
                                     {"scenes":1,"protagonists":1,"white-blocks":2}, ["room","person"])]
                (root/"production-state.json").write_text(json.dumps(state))
                result=subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/".agents/skills/storyboard-director/scripts/production.py"),
                    "compile","image","--config",str(config),"--workline","A","--artifact","WHITE","--record","standing"],
                    capture_output=True,text=True)
                return result.returncode,json.loads(result.stdout)
            code,e=invoke()
            self.assertEqual(code,0,e)
            self.assertEqual(e["result"]["prompt"],text)
            master["data"]["template_id"]="PROP-4"
            code,e=invoke()
            self.assertNotEqual(code,0)
            self.assertIn("INVALID_WHITE_BLOCK_SOURCE",[d["code"] for d in e["diagnostics"]])
            master["data"]["template_id"]="SCENE-MASTER"
            standing["data"]["white_block"]["geometry_anchors"]=["西门","南桌"]
            code,e=invoke()
            self.assertNotEqual(code,0)
            self.assertIn("WHITE_BLOCK_GEOMETRY_MISMATCH",[d["code"] for d in e["diagnostics"]])
