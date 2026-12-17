import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts/production.py"


from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_templates import compile_template, derivative_constraints, validate_character_board_values


class ProjectAssetTests(unittest.TestCase):
    def test_character_board_templates_freeze_background_and_layout(self):
        for template_id in ("CHAR-4", "CHAR-8"):
            definition = compile_template(template_id)
            slot_names = [slot["name"] for slot in definition["slots"]]
            values = {name: "人物身份与本次造型的具体可见描述" for name in slot_names}
            compiled = compile_template(template_id, values)["prompt"]
            self.assertIn("纯白无缝背景（#FFFFFF）", compiled)
            self.assertIn("均匀", compiled)
            self.assertNotIn("项目选定", compiled)
            self.assertNotIn("〔", compiled)
            self.assertNotIn("背景描述", slot_names)
            self.assertNotIn("项目选定的固定纯净无接缝背景", slot_names)
            if template_id == "CHAR-8":
                for detail in ("④前襟以上正面清晰面部特写", "⑤发型轮廓与发质细节",
                               "⑥眼眸与眉眼微距", "⑦双手与指节细节",
                               "⑧领口、配饰及衣料肌理细节"):
                    self.assertIn(detail, compiled)

        char4_slots = [slot["name"] for slot in compile_template("CHAR-4")["slots"]]
        char4_values = {name: "人物身份与造型描述" for name in char4_slots}
        char4_values["已选视觉风格"] = "深蓝渐变背景和强烈逆光"
        with self.assertRaises(Exception) as compile_error:
            compile_template("CHAR-4", char4_values)
        self.assertEqual(compile_error.exception.code, "CHARACTER_BOARD_FIXED_APPEARANCE")

        char8_slots = [slot["name"] for slot in compile_template("CHAR-8")["slots"]]
        self.assertNotIn("右侧五格内部布局", char8_slots)
        self.assertNotIn("detail_layout", char8_slots)
        self.assertNotIn("detail_targets", char8_slots)

        char4_constraints = derivative_constraints("CHAR-4")
        char8_constraints = derivative_constraints("CHAR-8")
        for constraints in (char4_constraints, char8_constraints):
            self.assertIn("纯白无缝背景（#FFFFFF）", constraints)
            self.assertIn("均匀", constraints)
            self.assertNotIn("继承所附参考的纯净背景", constraints)
        self.assertIn("④前襟以上正面清晰面部特写", char8_constraints)
        self.assertIn("⑤发型轮廓与发质细节", char8_constraints)
        self.assertIn("⑥眼眸与眉眼微距", char8_constraints)
        self.assertIn("⑦双手与指节细节", char8_constraints)
        self.assertIn("⑧领口、配饰及衣料肌理细节", char8_constraints)

    def test_character_board_agent_entry_does_not_offer_frozen_choices(self):
        root = Path(__file__).resolve().parents[1]
        skill = (root / ".agents/skills/visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        start = skill.index("### N2D-P10-T03 人物资产提示词")
        end = skill.index("### N2D-P10-T04", start)
        t03 = skill[start:end]
        for fixed_rule in ("16:9横版四格", "3:2横版八格", "纯白无缝背景（#FFFFFF）",
                           "均匀中性棚拍照明", "不询问用户", "不从参考图或风格卡改色/改光"):
            self.assertIn(fixed_rule, t03)
        for obsolete_choice in ("项目选定的固定纯净无接缝背景", "背景颜色待确认", "八格右侧内部布局待确认"):
            self.assertNotIn(obsolete_choice, t03)

        translation = (root / ".agents/skills/visual-asset-prompt-design/references/style-library-translation.md").read_text(encoding="utf-8")
        self.assertIn("固定背景与均匀照明不受肖像构图、剧情光覆盖", translation)
        self.assertIn("格位、纯净背景和均匀照明", translation)

    def test_character_board_variables_cannot_override_fixed_background(self):
        for template_id in ("CHAR-4", "CHAR-8"):
            with self.assertRaises(Exception) as error:
                validate_character_board_values(template_id, {"composition": "纯灰背景，改变背景颜色"})
            self.assertEqual(error.exception.code, "CHARACTER_BOARD_FIXED_APPEARANCE")
        with self.assertRaises(Exception) as lighting_error:
            validate_character_board_values("CHAR-8", {"changes": "改用强烈侧逆光与戏剧性光影"})
        self.assertEqual(lighting_error.exception.code, "CHARACTER_BOARD_FIXED_APPEARANCE")
        validate_character_board_values("SCENE-MASTER", {"composition": "灰色背景"})

    def test_scoped_queries(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 1, 'production_project_id': 'demo', 'title': 'Demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {}, 'state_file': 'production-state.json'}), encoding="utf-8")
            (root / "script.md").write_text("甲将玉佩交给乙。", encoding="utf-8")
            artifacts = []
            for i, line, shared, kind in [(1, "A", [], "asset_inventory"), (2, "B", [], "asset_inventory"),
                                          (3, "B", ["A"], "asset_supplement")]:
                path = f"asset{i}.md"
                record = {"id": f"P-{i}", "kind": "asset", "aliases": ["玉佩"], "scene_refs": ["S1"]}
                (root / path).write_text(f"<!-- N2D-RECORD: P-{i} -->\n\n```json\n"+json.dumps(record)+"\n```\n", encoding="utf-8")
                artifacts.append({"artifact_id": f"A{i}", "path": path, "revision": "1", "kind": kind,
                                  "workline": line, "shared_with": shared})
            (root / "production-state.json").write_text(json.dumps({'artifacts': artifacts, 'schema_version': 1, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}), encoding="utf-8")
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            def call(action, *args):
                proc = subprocess.run([sys.executable, str(CLI), "project", action, "--config", str(config),
                                       "--workline", "A", *args], capture_output=True, text=True)
                return proc.returncode, json.loads(proc.stdout)
            code, result = call("query", "--kind", "alias", "--id", "玉佩")
            self.assertEqual(code, 2)
            self.assertEqual({r["id"] for r in result["result"]["records"]}, {"P-1", "P-3"})
            self.assertIn("AMBIGUOUS_MATCH", [d["code"] for d in result["diagnostics"]])
            code, result = call("context")
            self.assertEqual(code, 0)
            self.assertEqual(result["result"]["script"]["content"], "甲将玉佩交给乙。")
            code, result = call("query", "--kind", "asset", "--id", "P-2")
            self.assertEqual(code, 2)
            self.assertEqual(result["result"]["records"], [])
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})
            # Explicit downstream dependency on A/P-1; B/P-2 remains isolated.
            payload = {"id": "V-3", "kind": "variant", "asset_ref": "P-3",
                       "uses": [{"scope": {"project": "demo", "workline": "A"}, "artifact_id": "A1", "record_id": "P-1", "revision": "1", "sha256": hashlib.sha256((root / "asset1.md").read_bytes()).hexdigest(), "shared": True}]}
            with (root / "asset3.md").open("a", encoding="utf-8") as stream:
                stream.write("\n<!-- N2D-RECORD: V-3 -->\n\n```json\n" + json.dumps(payload) + "\n```\n")
            change = root / "change.json"
            change.write_text(json.dumps({"artifact_id": "A1", "revision": "0", "sha256": "0" * 64}), encoding="utf-8")
            code, result = call("affected", "--input", str(change))
            self.assertEqual(code, 2)
            # B sharing its supplement with A does not grant B access to A's source.
            self.assertEqual({r["id"] for r in result["result"]["records"]}, {"P-1"})
            self.assertIn("CROSS_WORKLINE_REFERENCE", [d["code"] for d in result["diagnostics"]])
            artifacts[0]["shared_with"] = ["B"]
            (root / "production-state.json").write_text(json.dumps({'artifacts': artifacts, 'schema_version': 1, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}), encoding="utf-8")
            code, result = call("affected", "--input", str(change))
            self.assertEqual(code, 2)
            self.assertEqual({r["id"] for r in result["result"]["records"]}, {"P-1", "V-3"})
            self.assertIn("DEPENDENCY_COVERAGE_UNVERIFIED", [d["code"] for d in result["diagnostics"]])
            change.write_text(json.dumps({"artifact_id": "A3", "revision": "0", "sha256": "0" * 64,
                                          "record_id": "V-3"}), encoding="utf-8")
            code, result = call("affected", "--input", str(change))
            self.assertEqual(code, 2)
            self.assertEqual([r["id"] for r in result["result"]["records"]], ["V-3"])
            self.assertIn("SELECTOR_SCOPE_DECLARED", [d["code"] for d in result["diagnostics"]])
            with (root / "asset3.md").open("a", encoding="utf-8") as stream:
                payload = {"id": "V-4", "kind": "variant", "uses": [
                    {"scope": {"project": "demo", "workline": "A"}, "artifact_id": "A1", "record_id": "P-1", "revision": "0", "sha256": "0" * 64, "shared": True},
                    {"scope": {"project": "demo", "workline": "B"}, "artifact_id": "A2", "record_id": "P-2", "revision": "1", "sha256": hashlib.sha256((root / "asset2.md").read_bytes()).hexdigest()}]}
                stream.write("\n<!-- N2D-RECORD: V-4 -->\n\n```json\n" + json.dumps(payload) + "\n```\n")
            code, result = call("query", "--kind", "variant")
            self.assertEqual(code, 2)
            self.assertIn("STALE_REFERENCE", [d["code"] for d in result["diagnostics"]])
            self.assertIn("UNRESOLVED_REFERENCE", [d["code"] for d in result["diagnostics"]])
            change.write_text(json.dumps({"scope": {"project": "demo", "workline": "B"},
                "artifact_id": "A3", "revision": "0", "sha256": "0" * 64}), encoding="utf-8")
            code, result = call("affected", "--input", str(change))
            self.assertEqual(code, 2)
            self.assertEqual({r["id"] for r in result["result"]["records"]}, {"P-3", "V-3", "V-4"})
            change.write_text(json.dumps({"scope": {"project": "demo", "workline": "B"},
                "artifact_id": "A2", "revision": "0", "sha256": "0" * 64}), encoding="utf-8")
            code, result = call("affected", "--input", str(change))
            self.assertEqual(code, 2)
            self.assertEqual(result["result"]["records"], [])
            change.write_text(json.dumps({"scope": {"project": "other"},
                "artifact_id": "A1", "revision": "0", "sha256": "0" * 64}), encoding="utf-8")
            code, result = call("affected", "--input", str(change))
            self.assertEqual(code, 1)
            self.assertEqual(result["diagnostics"][0]["code"], "REFERENCE_SCOPE_MISMATCH")
            (root / "asset1.md").write_text("# legacy combined heading", encoding="utf-8")
            code, result = call("query", "--kind", "asset")
            self.assertEqual(code, 2)
            self.assertIn("UNINDEXED_SOURCE", [d["code"] for d in result["diagnostics"]])
            (root / "asset1.md").write_text("~~~~markdown\n<!-- N2D-RECORD: P-FAKE -->\n\n```json\n{\"id\":\"P-FAKE\",\"kind\":\"asset\"}\n```\n~~~~\n<!-- N2D-RECORD: BROKEN -->\n", encoding="utf-8")
            code, result = call("query", "--kind", "asset")
            self.assertEqual(code, 2)
            self.assertEqual([r["id"] for r in result["result"]["records"]], ["P-3"])
            self.assertIn("MALFORMED_RECORD", [d["code"] for d in result["diagnostics"]])


    def test_unified_reference_identity(self):
        import hashlib
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 1, 'production_project_id': 'demo', 'title': 'Demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {}, 'state_file': 'production-state.json'}), encoding="utf-8")
            (root / "script.md").write_text("甲持玉佩。", encoding="utf-8")
            def write(name, entries):
                (root / name).write_text("\n".join("<!-- N2D-RECORD: " + r["id"] + " -->\n\n```json\n" +
                    json.dumps(r) + "\n```\n" for r in entries), encoding="utf-8")
            write("base.md", [{"id": "P-1", "kind": "asset"}, {"id": "P-2", "kind": "asset"}])
            digest = hashlib.sha256((root / "base.md").read_bytes()).hexdigest()
            ref = {"scope": {"project": "demo"}, "artifact_id": "base", "revision": "1", "sha256": digest}
            entries = [
                {"id": "V-all", "kind": "variant", "uses": [ref]},
                {"id": "V-one", "kind": "variant", "uses": [{**ref, "record_id": "P-1", "scope": {"project": "demo", "workline": "A"}}]},
                {"id": "V-wrong", "kind": "variant", "uses": [{**ref, "artifact_id": "wrong", "record_id": "P-1"}]},
                {"id": "V-foreign", "kind": "variant", "uses": [{**ref, "scope": {"project": "other"}, "record_id": "P-1"}]},
                {"id": "V-selector", "kind": "variant", "uses": [{**ref, "record_id": "P-1", "selector": "material"}]},
                {"id": "V-other", "kind": "variant", "uses": [{**ref, "record_id": "P-2"}]},
            ]
            write("derived.md", entries)
            (root / "production-state.json").write_text(json.dumps({'artifacts': [{'artifact_id': name, 'path': name + '.md', 'revision': '1', 'kind': 'asset_inventory', 'workline': 'A'} for name in ('base', 'derived')], 'schema_version': 1, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}), encoding="utf-8")
            def call(action, *args):
                proc = subprocess.run([sys.executable, str(CLI), "project", action, "--config", str(config),
                    "--workline", "A", *args], capture_output=True, text=True)
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                return json.loads(proc.stdout)["result"]
            result = call("query", "--kind", "variant")
            self.assertEqual({(d["id"], d["code"]) for d in result["diagnostics"]}, {
                ("V-wrong", "REFERENCE_ARTIFACT_MISMATCH"), ("V-foreign", "UNRESOLVED_REFERENCE"),
                ("V-selector", "SELECTOR_COVERAGE_UNVERIFIED")})
            change = root / "change.json"
            change.write_text(json.dumps({"artifact_id": "base", "revision": "0", "sha256": "0" * 64,
                "record_id": "P-1"}), encoding="utf-8")
            result = call("affected", "--input", str(change))
            self.assertEqual({r["id"] for r in result["records"]},
                {"P-1", "V-all", "V-one", "V-selector"})

    def test_invalid_reference_without_scope(self):
        sys.path.insert(0, str(CLI.parent))
        from production_project import reference_targets
        from production_state import ConfigError
        with self.assertRaisesRegex(ConfigError, "canonical Ref"):
            reference_targets({"workline": "A", "id": "P-1"}, "demo", [])

    def test_integrated_professional_input(self):
        fixture = CLI.parents[4] / "tests/fixtures/p10_t01_execution.md"
        source = fixture.read_text(encoding="utf-8")
        script = source.split("## 输入：连续场景\n", 1)[1].split("## 输出：", 1)[0]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 1, 'production_project_id': 'demo', 'title': 'Demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'demo-v1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {}, 'state_file': 'production-state.json'}), encoding="utf-8")
            (root / "script.md").write_text(script, encoding="utf-8")
            artifacts = []
            for name, kind, workline, entries in [
                ("base", "asset_inventory", "A", [("C-01", ["阿青"]), ("C-02", ["真僧"]), ("C-03", ["管事"]),
                    ("L-01", ["东宅"]), ("P-01", ["玉佩"]), ("P-02", ["木杖"])]),
                ("supplement", "asset_supplement", "A", [("P-03", ["经书", "法册"])]),
                ("other", "asset_inventory", "B", [("P-99", ["玉佩"])])]:
                path = name + ".md"
                blocks = []
                for key, aliases in entries:
                    payload = {"id": key, "kind": "asset", "aliases": aliases}
                    blocks.append("<!-- N2D-RECORD: " + key + " -->\n\n```json\n" + json.dumps(payload) + "\n```\n")
                (root / path).write_text("\n".join(blocks), encoding="utf-8")
                artifacts.append({"artifact_id": name, "path": path, "revision": "1", "kind": kind, "workline": workline})
            (root / "production-state.json").write_text(json.dumps({'artifacts': artifacts, 'schema_version': 1, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'demo-v1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}), encoding="utf-8")
            def call(action, *args):
                proc = subprocess.run([sys.executable, str(CLI), "project", action, "--config", str(config),
                                       "--workline", "A", *args], capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                return json.loads(proc.stdout)["result"]
            p10_context = root / "p10-context.json"
            p10_context.write_text(json.dumps({"continuity_review": False}), encoding="utf-8")
            plan = subprocess.run([sys.executable, str(CLI), "task", "N2D-P10-T01", "--context", str(p10_context)], capture_output=True, text=True)
            self.assertEqual(plan.returncode, 0, plan.stdout + plan.stderr)
            self.assertIn("n2d-p10-m01", [r["id"] for r in json.loads(plan.stdout)["result"]["resources"]])
            context = call("context")
            self.assertEqual(context["script"]["content"], script)
            self.assertEqual(context["script"]["revision"], "demo-v1")
            self.assertEqual(len(context["records"]), 7)
            for alias, key in [("阿青", "C-01"), ("真僧", "C-02"), ("管事", "C-03"), ("东宅", "L-01"),
                               ("玉佩", "P-01"), ("木杖", "P-02"), ("法册", "P-03"), ("经书", "P-03")]:
                self.assertEqual([r["id"] for r in call("query", "--kind", "alias", "--id", alias)["records"]], [key])


            # Persist the reviewed case decisions, then query the actual records.
            decisions = [
                {"id": "C-01-DISGUISE", "kind": "variant", "asset_ref": "C-01", "appearance_reference": "C-02"},
                {"id": "C-04", "kind": "asset", "aliases": ["幼女"], "identity_id": "C-04", "reincarnation_of": "C-01"},
                {"id": "L-01-YARD", "kind": "asset", "parent_asset": "L-01"},
                {"id": "L-01-STUDY", "kind": "asset", "parent_asset": "L-01"},
                {"id": "L-01-FIRE", "kind": "variant", "asset_ref": "L-01"},
                {"id": "L-02", "kind": "asset", "aliases": ["西宅"]},
                {"id": "P-05", "kind": "asset", "aliases": ["另一根木杖"]},
                {"id": "P-04", "kind": "asset", "quantity": 10},
                {"id": "V-01", "kind": "asset", "effect_target": "P-05"},
                {"id": "C-04-MASTER", "kind": "image_target", "asset_ref": "C-04",
                 "identity_id": "C-04", "template_id": "CHAR-4", "status": "planned"},
            ]
            with (root / "supplement.md").open("a", encoding="utf-8") as stream:
                for row in decisions:
                    stream.write("\n<!-- N2D-RECORD: " + row["id"] + " -->\n\n```json\n" + json.dumps(row) + "\n```\n")
            for row in decisions:
                matches = call("query", "--kind", row["kind"], "--id", row["id"])["records"]
                self.assertEqual([m["payload"] for m in matches], [row])
            self.assertEqual([r["id"] for r in call("query", "--kind", "variant", "--id", "C-01")["records"]], ["C-01-DISGUISE"])
            self.assertEqual([r["id"] for r in call("query", "--kind", "alias", "--id", "木杖")["records"]], ["P-02"])


            master = call("query", "--kind", "image_target", "--id", "C-04-MASTER")["records"][0]
            ref = {"scope": master["scope"], "artifact_id": master["source_locator"]["artifact_id"],
                   "record_id": master["id"], **master["version"]}
            payload = {"schema_version": 1, "scope": {"project": "demo", "workline": "A"},
                       "template_id": "CHAR-8", "creation_mode": "derivative", "identity_id": "C-04",
                       "references": [{"asset": master["id"], "role": "继承幼女身份", "status": "planned",
                                       "template_id": "CHAR-4", "identity_id": "C-04", "ref": ref}],
                       "values": {"changes": "补充发丝和衣料细节", "composition": "三格全身视图比例统一、头顶至鞋底完整入画，右侧五个局部细节清晰分明"}}
            input_path = root / "image.json"
            def compile_image():
                input_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                proc = subprocess.run([sys.executable, str(CLI), "compile", "image", "--input", str(input_path),
                                       "--config", str(config), "--workline", "A"], capture_output=True, text=True)
                return proc.returncode, json.loads(proc.stdout)
            code, result = compile_image()
            self.assertEqual(code, 0, result)
            self.assertEqual(result["result"]["identity_dependency_status"], "RECORD_MATCHED")
            self.assertEqual(result["result"]["acceptance_status"], "NOT_ACCEPTED")
            self.assertIn("纯白无缝背景（#FFFFFF）", result["result"]["prompt"])
            self.assertIn("均匀的中性棚拍照明", result["result"]["prompt"])
            self.assertIn("④前襟以上正面清晰面部特写", result["result"]["prompt"])
            self.assertNotIn("纯灰背景", result["result"]["prompt"])
            payload["values"]["composition"] = "纯灰背景，改变背景颜色"
            code, result = compile_image()
            self.assertEqual(code, 1, result)
            self.assertIn("CHARACTER_BOARD_FIXED_APPEARANCE", str(result))
            payload["values"]["composition"] = "三格全身视图比例统一、头顶至鞋底完整入画，右侧五个局部细节清晰分明"
            payload["identity_id"] = "C-01"
            payload["references"][0]["identity_id"] = "C-01"
            code, result = compile_image()
            self.assertEqual(code, 1, result)
            payload["identity_id"] = "C-04"
            payload["references"][0]["identity_id"] = "C-04"
            ref["revision"] = "0"
            code, result = compile_image()
            self.assertEqual(code, 1, result)


if __name__ == "__main__":
    unittest.main()
