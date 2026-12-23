import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts/production.py"


from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_templates import compile_template, derivative_constraints
from production_compile import compile_prompt
from production_resources import resource
from production_state import ConfigError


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

    def test_character_modes_share_only_fixed_fragments(self):
        master = dict(asset="face", template_id="CHAR-4", role="identity", status="planned", identity_id="A")
        for name in ("CHAR-4", "CHAR-8"):
            rid = "n2d-p10-tpl-" + name.lower()
            entry = resource(rid)
            self.assertFalse(entry["resolved_dependencies"])
            orders = [line for line in entry["content"].splitlines() if line.startswith("@order ")]
            self.assertEqual(orders, {
                "CHAR-4": ["@order base view studio style identity face exclusions",
                           "@order derivative view studio inherit face exclusions"],
                "CHAR-8": ["@order base view studio target full details exclusions",
                           "@order derivative view studio inherit full details exclusions"],
            }[name])
            slots = compile_template(name)["slots"]
            for mode in ("base", "derivative"):
                values = ({slot["name"]: "青灰交领布衣" for slot in slots} if mode == "base"
                          else dict(changes="仅换成青灰交领布衣", composition="完整入画"))
                payload = dict(schema_version=1, template_id=name, creation_mode=mode,
                               identity_id="A", values=values,
                               references=[] if name == "CHAR-4" and mode == "base" else [master])
                orig = compile_prompt("image", payload)
                prompt = orig["prompt"]
                self.assertEqual(prompt.count("纯白无缝背景（#FFFFFF）"), 1)
                self.assertIn("均匀的中性棚拍照明", prompt)
                self.assertNotRegex(prompt, r"@|N2D-|〔|〕|浅灰白模型|纯灰")
                self.assertEqual(orig["acceptance_status"], "NOT_ACCEPTED")
                if name == "CHAR-4":
                    self.assertIn("不遮挡、抹除头部或制造无脸怪异效果", prompt)
                    self.assertIn("头顶及鞋底基准对齐", prompt)
                    self.assertNotIn("五个局部特写", prompt)
                else:
                    self.assertIn("3:2", prompt)
                    self.assertNotIn("不刻画清晰五官", prompt)
                    self.assertEqual(orig["identity_dependency_status"], "DECLARED_ONLY")
                    marks = [prompt.index(c) for c in "①②③④⑤⑥⑦⑧"]
                    self.assertEqual(marks, sorted(marks))

                for prefix, applies in (("@fixed studio ", True), ("@derive inherit ", mode == "derivative"),
                                        ("@base style " if name == "CHAR-4" else "@base target ", mode == "base")):
                    with self.subTest(name=name, mode=mode, prefix=prefix):
                        content = entry["content"].replace(prefix, prefix + "隔离标记。")
                        with patch("production_templates.resource", return_value=dict(entry, content=content)) as read:
                            changed = compile_prompt("image", payload)
                            read.assert_called_once_with(rid)
                            self.assertEqual(changed["prompt"].count("隔离标记。"), int(applies))
                            self.assertEqual(changed["prompt"].replace("隔离标记。", ""), prompt)
                            self.assertEqual(changed["sha256"] != orig["sha256"], applies)
                            if applies:
                                with self.assertRaises(ConfigError) as err:
                                    compile_prompt("image", dict(payload, template_sha256=orig["sha256"]))
                                self.assertEqual(err.exception.code, "STALE_TEMPLATE_VERSION")
                            fixed = compile_prompt("image", dict(payload, template_sha256=changed["sha256"]))
                            self.assertEqual(fixed["prompt"], changed["prompt"])

    def test_character_layout_rejects_damaged_or_foreign_fragments(self):
        for name in ("CHAR-4", "CHAR-8"):
            entry = resource("n2d-p10-tpl-" + name.lower())
            for old, new in (("@layout 1", ""), ("@fixed studio ", "@fixed studio dup\n@fixed studio "),
                             ("view studio inherit", "view inherit"),
                             ("@fixed studio ", "@use studio n2d-p10-white-fixed "),
                             ("@order derivative", "@order derivative unknown")):
                with self.subTest(name=name, change=new):
                    damaged = dict(entry, content=entry["content"].replace(old, new))
                    with patch("production_templates.resource", return_value=damaged):
                        for render in (compile_template, derivative_constraints):
                            with self.assertRaises(ConfigError) as error:
                                render(name)
                            self.assertEqual(error.exception.code, "TEMPLATE_CONTRACT_DRIFT")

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

    def fixture(self,root,script,revision="1"):
        from test_production_layout_v2 import OUTPUTS
        config=root/"production-project.json"
        config.write_text(json.dumps({"schema_version":2,"production_project_id":"demo","title":"Demo","production_root":".",
            "scope":{"enabled_phases":["P10","P11","P12","P13","P14"]},"script_input":{"path":"script.md","revision":revision,
            "scope":"all","external_read_only":False},"production_spec":{},"output_paths":OUTPUTS,"records_root":"records",
            "state_file":"production-state.json"}))
        (root/"script.md").write_text(script,encoding="utf-8")
        state={"schema_version":2,"production_project_id":"demo","script_input":{"path":"script.md","revision":revision,"read_only":True},
            "phases":[{"phase":p,"lifecycle":"pending","review_status":"not_started"} for p in ("P10","P11","P12","P13","P14")],
            "range":"all","current_phase":"P10","status":"pending","open_questions":[],"artifacts":[]}
        def save():
            (root/"production-state.json").write_text(json.dumps(state))
        def call(action,*args):
            run=subprocess.run([sys.executable,str(CLI),"project",action,"--config",str(config),"--workline","A",*args],
                capture_output=True,text=True)
            return run.returncode,json.loads(run.stdout)
        return config,state,save,call

    def asset(self,ident,category="props",**extra):
        from test_production_layout_v2 import rec
        return rec(ident,"asset",{"asset_id":ident,"category":category,"template_id":"PROP-4" if category=="props" else
            ("SCENE-MASTER" if category=="scenes" else "CHAR-4"),"reference_roles":[],"source_refs":[],**extra})

    def test_scoped_queries(self):
        from test_production_layout_v2 import pair,rec,ref,digest
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            config,state,save,call=self.fixture(root,"甲将玉佩交给乙。")
            a1=pair(root,"P10","asset_supplement","A1","props.md",[self.asset("P-1",aliases=["玉佩"])],wl="A")
            a2=pair(root,"P10","asset_supplement","A2","scenes.md",[self.asset("P-2","scenes",aliases=["密室"])],wl="B")
            third=[self.asset("P-3",aliases=["玉佩"])]
            a3=pair(root,"P10","asset_supplement","A3","props.md",third,wl="B")
            a3["shared_with"]=["A"]
            state["artifacts"]=[a1,a2,a3];save()
            before={p:p.read_bytes() for p in root.rglob("*") if p.is_file()}
            code,result=call("query","--kind","alias","--id","玉佩")
            self.assertEqual(code,2)
            self.assertEqual({r["id"] for r in result["result"]["records"]},{"P-1","P-3"})
            self.assertIn("AMBIGUOUS_MATCH",[d["code"] for d in result["diagnostics"]])
            self.assertEqual(call("context")[1]["result"]["script"]["content"],"甲将玉佩交给乙。")
            self.assertEqual(call("query","--kind","asset","--id","P-2")[1]["result"]["records"],[])
            self.assertEqual(before,{p:p.read_bytes() for p in root.rglob("*") if p.is_file()})
            dependency=ref("A1","P-1",wl="A");dependency["shared"]=True
            v=rec("V-3","variant",{"asset_id":"P-3","category":"props","template_id":"PROP-4",
                "reference_roles":[],"source_refs":[],"parent_asset_ref":ref("A3","P-3",wl="B")})
            v["uses"]=[dependency];third.append(v)
            a3.update(pair(root,"P10","asset_supplement","A3","props.md",third,wl="B"));save()
            change=root/"change.json"
            change.write_text(json.dumps({"artifact_id":"A1","revision":"old","sha256":"0"*64}))
            def affected():
                return call("affected","--input",str(change))[1]["result"]
            result=affected()
            self.assertEqual({r["id"] for r in result["records"]},{"P-1"})
            self.assertIn("CROSS_WORKLINE_REFERENCE",[d["code"] for d in result["diagnostics"]])
            a1["shared_with"]=["B"];save()
            self.assertEqual({r["id"] for r in affected()["records"]},{"P-1","V-3"})
            change.write_text(json.dumps({"artifact_id":"A3","revision":"old","sha256":"0"*64,"record_id":"V-3"}))
            self.assertEqual([r["id"] for r in affected()["records"]],["V-3"])
            # Broken registered files fail rather than becoming unindexed legacy sources.
            (root/a1["path"]).write_text("<!-- N2D-RECORD: legacy -->")
            code,result=call("query","--kind","asset")
            self.assertEqual(code,1)
            self.assertIn("ARTIFACT_DIGEST_MISMATCH",[d["code"] for d in result["diagnostics"]])

    def test_unified_reference_identity(self):
        from test_production_layout_v2 import pair,rec,ref
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            _,state,save,call=self.fixture(root,"甲持玉佩。")
            base=pair(root,"P10","asset_supplement","base","props.md",
                [self.asset("P-1"),self.asset("P-2")],wl="A")
            r=ref("base","P-1",wl="A")
            entries=[]
            for ident,link in (("V-one",r),("V-wrong",{**r,"artifact_id":"wrong"}),
                ("V-foreign",{**r,"scope":{"project":"other","workline":"A"}}),("V-selector",{**r,"selector":"material"}),
                ("V-other",{**r,"record_id":"P-2"})):
                item=rec(ident,"variant",{"asset_id":"derived","category":"scenes","template_id":"SCENE-MASTER",
                    "reference_roles":[],"source_refs":[],"parent_asset_ref":link})
                entries.append(item)
            derived=pair(root,"P10","asset_supplement","derived","scenes.md",entries,wl="A")
            state["artifacts"]=[base,derived];save()
            code,e=call("query","--kind","variant")
            self.assertEqual(code,2,e)
            self.assertEqual({(d["id"],d["code"]) for d in e["diagnostics"]},
                {("V-wrong","REFERENCE_ARTIFACT_MISMATCH"),("V-foreign","UNRESOLVED_REFERENCE"),
                 ("V-selector","SELECTOR_COVERAGE_UNVERIFIED")})
            change=root/"change.json"
            change.write_text(json.dumps({"artifact_id":"base","revision":"old","sha256":"0"*64,"record_id":"P-1"}))
            code,e=call("affected","--input",str(change))
            self.assertEqual({r["id"] for r in e["result"]["records"]},{"P-1","V-one","V-selector"})
            # Artifact-wide refs lacking the stable record identity are not valid v2 references.
            entries[0]["data"]["parent_asset_ref"]={k:v for k,v in r.items() if k!="record_id"}
            derived.update(pair(root,"P10","asset_supplement","derived","scenes.md",entries,wl="A"));save()
            code,e=call("query","--kind","variant")
            self.assertEqual(code,1,e)

    def test_invalid_reference_without_scope(self):
        sys.path.insert(0, str(CLI.parent))
        from production_project import reference_targets
        from production_state import ConfigError
        with self.assertRaisesRegex(ConfigError, "canonical Ref"):
            reference_targets({"workline": "A", "id": "P-1"}, "demo", [])

    def test_integrated_professional_input(self):
        from test_production_layout_v2 import pair,rec,ref
        fixture=CLI.parents[4]/"tests/fixtures/p10_t01_execution.md"
        script=fixture.read_text(encoding="utf-8").split("## 输入：连续场景\n",1)[1].split("## 输出：",1)[0]
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            config,state,save,call=self.fixture(root,script,"demo-v1")
            people=[self.asset(i,"protagonists",aliases=[n]) for i,n in (("C-01","阿青"),("C-02","真僧"),("C-03","管事"))]
            scenes=[self.asset("L-01","scenes",aliases=["东宅"])]
            props=[self.asset(i,aliases=n) for i,n in (("P-01",["玉佩"]),("P-02",["木杖"]),("P-03",["经书","法册"]))]
            from test_p12_deliverable_contract import image_body
            from test_production_layout_v2 import figure_inventory
            prompts = {}
            def build():
                state["artifacts"]=[pair(root,"P10","asset_supplement","people","characters/protagonists.md",people,wl="A",
                                         prompt_text=prompts),
                    pair(root,"P10","asset_supplement","scenes","scenes.md",scenes,wl="A"),
                    pair(root,"P10","asset_supplement","props","props.md",props,wl="A"),
                    pair(root,"P10","asset_supplement","other","props.md",[self.asset("P-99",aliases=["玉佩"])],wl="B")]
                if prompts:
                    state["artifacts"].append(figure_inventory(root, "A",
                        [(1, "people", "C-04-MASTER"), (2, "people", "C-04-DETAIL")],
                        dict(protagonists=4, scenes=4, props=5),
                        [r["id"] for r in people + scenes + props if r["kind"] == "asset"]))
                save()
            build()
            self.assertEqual(call("context")[1]["result"]["script"]["content"],script)
            self.assertEqual(len(call("context")[1]["result"]["records"]),7)
            for alias,key in (("阿青","C-01"),("真僧","C-02"),("管事","C-03"),("东宅","L-01"),("玉佩","P-01"),("木杖","P-02"),("法册","P-03")):
                self.assertEqual([r["id"] for r in call("query","--kind","alias","--id",alias)[1]["result"]["records"]],[key])
            people += [rec("C-01-DISGUISE","variant",{"asset_id":"C-01","category":"protagonists","template_id":"CHAR-4",
                "reference_roles":[],"source_refs":[ref("people","C-02",wl="A")],"parent_asset_ref":ref("people","C-01",wl="A")}),
                self.asset("C-04","protagonists",aliases=["幼女"],reincarnation_of="C-01"),
                rec("C-04-MASTER","image_target",{"asset_id":"C-04","category":"protagonists","template_id":"CHAR-4",
                    "reference_roles":["identity"],"source_refs":[],"asset_ref":ref("people","C-04",wl="A")}),
                rec("C-04-DETAIL","image_target",{"asset_id":"C-04","category":"protagonists","template_id":"CHAR-8",
                    "reference_roles":["identity"],"source_refs":[ref("people","C-04-MASTER",wl="A")],"asset_ref":ref("people","C-04",wl="A")})]
            people[-2]["locator"]["heading"] = "图1｜幼女｜四格身份母版"
            people[-1]["locator"]["heading"] = "图2｜幼女｜八格细节板"
            prompts.update({"C-04-MASTER": image_body("CHAR-4", "工笔淡彩", "细线表现棉布纹理",
                "幼女，六岁，身形小巧，五头身", "圆脸短眉，杏眼小鼻，唇角有梨涡", "乌发双髻",
                "浅绿棉袄，深青长裤，白袜布鞋，发髻扎青带"),
                "C-04-DETAIL": image_body("CHAR-8", "补出双髻青带、棉袄盘扣和布鞋针脚")})
            scenes.extend([self.asset("L-01-YARD","scenes",parent_asset="L-01"),
                self.asset("L-01-STUDY","scenes",parent_asset="L-01"),
                self.asset("L-02","scenes",aliases=["西宅"]),
                rec("L-01-FIRE","variant",{"asset_id":"L-01","category":"scenes","template_id":"SCENE-MASTER",
                    "reference_roles":[],"source_refs":[],"parent_asset_ref":ref("scenes","L-01",wl="A")})])
            props.extend([self.asset("P-05",aliases=["另一根木杖"]),self.asset("P-04",quantity=10)])
            build()
            self.assertEqual([r["id"] for r in call("query","--kind","variant","--id","C-01")[1]["result"]["records"]],["C-01-DISGUISE"])
            for rows in (people,scenes,props):
                for row in rows:
                    code,e=call("query","--kind",row["kind"],"--id",row["id"])
                    self.assertEqual(code,0,e)
                    self.assertEqual(e["result"]["records"][0]["id"],row["id"])
            def compile_image():
                r=subprocess.run([sys.executable,str(CLI),"compile","image","--config",str(config),"--workline","A",
                    "--artifact","people","--record","C-04-DETAIL"],capture_output=True,text=True)
                return r.returncode,json.loads(r.stdout)
            code,e=compile_image()
            self.assertEqual(code,0,e)
            self.assertIn("C-04-MASTER",{r["record_id"] for r in e["result"]["sources"]})
            people[-1]["data"]["source_refs"][0]["revision"]="0";build()
            self.assertNotEqual(compile_image()[0],0)


if __name__ == "__main__":
    unittest.main()
