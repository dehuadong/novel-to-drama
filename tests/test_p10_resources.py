import json
import subprocess
import sys
import unittest
from pathlib import Path
from anchor_utils import anchor_count, has_anchor, heading_anchors

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
from production_resources import index, resource, task
from production_state import ConfigError


def p10_context(task_id, context=None):
    defaults = {
        "N2D-P10-T01": {"continuity_review": False},
        "N2D-P10-T03": {"character_board": "none", "group_board": False, "appearance_variant": False},
        "N2D-P10-T04": {"scene_master": False, "scene_five": False, "prop_single": False, "prop_four": False,
            "empty_white": False, "standing_white": False, "scene_design": False, "prop_design": False, "static_vfx": False,
            "continuity_review": False, "state_variant": False, "complex_space": False, "derivative_variants": False},
        "N2D-P10-T05": {"character_board": "none", "group_board": False, "scene_master": False, "scene_five": False,
            "prop_single": False, "prop_four": False, "empty_white": False, "standing_white": False, "static_vfx": False,
            "continuity_review": False, "state_variant": False, "scene_design": False, "prop_design": False,
            "complex_space": False, "appearance_variant": False, "derivative_variants": False},
    }
    result = dict(defaults.get(task_id, {}))
    result.update(context or {})
    return result


def impact_versions():
    """Read the version column from the actual inventory task, not a copied example."""
    rows = task("N2D-P10-T01", context=p10_context("N2D-P10-T01"))["resources"]
    method, = [row["content"] for row in rows if row["id"] == "n2d-p10-m01"]
    fields = [line.strip("|").split("|") for line in method.splitlines()
              if line.startswith(("|普通资产|", "|剧本|"))]
    return {source: version for source, scope, artifact, version, record in fields}


class P10Resources(unittest.TestCase):
    def test_fused_scene_isolated_assembly(self):
        import shutil
        import os
        import tempfile
        opening = next(r["content"] for r in task("N2D-P0B-T02")["resources"] if r["id"] == "n2d-p0b-t02")
        self.assertIn("scene_scheme", opening)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skills = root / "installed"
            shutil.copytree(ROOT / ".agents/skills", skills, ignore=shutil.ignore_patterns("__pycache__"))
            cli = skills / "storyboard-director/scripts/production.py"
            for tid in ("N2D-P10-T04", "N2D-P10-T05"):
                context = p10_context(tid, dict(scene_fused=True))
                expected = task(tid, context=context)["resources"]
                ids = [r["id"] for r in expected]
                for method in ("m03", "m04", "m07", "m08", "white-check", "tpl-scene-fused"):
                    self.assertIn("n2d-p10-" + method, ids)
                self.assertLess(ids.index("n2d-p10-m04"), ids.index("n2d-p10-tpl-scene-fused"))
                self.assertNotIn("n2d-p10-white-fixed", ids)
                path = root / "context.json"
                path.write_text(json.dumps(context), encoding="utf-8")
                result = subprocess.run([sys.executable, str(cli), "task", tid, "--context", str(path)],
                                        cwd=root, env=dict(os.environ, N2D_REPOSITORY_ROOT=str(root), PYTHONPATH=""), capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout[:500] + result.stderr[-800:])
                self.assertEqual(json.loads(result.stdout)["result"]["resources"], expected)
                with self.assertRaises(ConfigError):
                    task(tid, context=dict(context, standing_white=True))

    def test_scene_selection_precedes_layout_and_cup_transfer_tracks_instances(self):
        def decisions(body, columns):
            rows = {}
            for line in body.splitlines():
                fields = tuple(cell.strip() for cell in line.strip("|").split("|"))
                if line.startswith("|") and len(fields) == 3 and fields[0] in columns:
                    self.assertNotIn(fields[0], rows)
                    rows[fields[0]] = fields[1:]
            return rows

        scenes = {"单向空镜": "否", "单场门后揭示": "是", "非核心楼梯追逐": "是"}
        transfers = {"中断": ("桌角", "原持者"), "完成": ("桌角", "接收者")}
        for key in ("N2D-P10-T04", "N2D-P10-T05"):
            def assemble(**flags):
                return {i["id"]: i["content"] for i in task(key, context=p10_context(key, flags))["resources"]}

            initial = assemble(scene_design=True)
            self.assertNotIn("n2d-p10-m08", initial)
            rows = decisions(initial["n2d-p10-m04"], scenes)
            self.assertEqual({k: result for k, (result, _) in rows.items()}, scenes)
            self.assertTrue(all(reason for _, reason in rows.values()))
            for case, choice in scenes.items():
                with self.subTest(task=key, case=case):
                    selected = assemble(scene_design=True, scene_master=True, scene_five=choice == "是")
                    self.assertEqual("n2d-p10-m08" in selected, choice == "是")
                    self.assertEqual("n2d-p10-tpl-scene-5" in selected, choice == "是")
            cups = assemble(prop_design=True, prop_single=True, continuity_review=True)
            self.assertIn("n2d-p10-tpl-prop-1", cups)
            self.assertNotIn("n2d-p10-tpl-prop-4", cups)
            self.assertEqual(decisions(cups["n2d-p10-m06"], transfers), transfers)

    def test_impact_source_scope_and_missing_baseline(self):
        import re
        import shlex

        entry = resource("p10-entry")["content"]
        method = resource("n2d-p10-m01")["content"]
        guide = (ROOT / ".agents/skills/visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        lookup = guide.split("### 已有资产查找顺序", 1)[1].split("###", 1)[0]
        self.assertIn("需要分析影响时必读 `references/image-prompt-delivery.md#N2D-P10-M01`", lookup)
        self.assertRegex(lookup, r"普通资产[^。]*变更前版本与摘要，剧本传当前获准版本与摘要")
        self.assertIn("script-input、当前 revision 和 sha256", entry)
        self.assertEqual(impact_versions(), {"普通资产": "变更前", "剧本": "当前获准"})
        self.assertIn("|普通资产|project、源 workline|原登记 ID|", method)
        self.assertIn("|剧本|仅 project|script-input|当前获准|SCRIPT|", method)
        self.assertRegex(method, "缺旧值[^。]*未证[^。]*回查[^。]*不得用新值")
        self.assertIn("未选范围及细粒度覆盖未证", method)
        self.assertIn("DEPENDENCY_COVERAGE_UNVERIFIED", method)
        command, = re.findall(r'`(python "[^"]+" project affected [^`]+)`', method)
        self.assertEqual(shlex.split(command)[2:], ["project", "affected", "--config", "CONFIG",
                                                   "--workline", "LINE", "--input", "CHANGE"])

    def test_review_authority_and_return_to_original_segment(self):
        guide = (ROOT / ".agents/skills/visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        entry = resource("p10-entry")["content"]
        tid = "N2D-P10-T05"
        review, = [r["content"] for r in task(tid, context=p10_context(tid))["resources"]
                   if r["id"] == tid.lower()]
        self.assertEqual(review, resource(tid.lower())["content"])
        self.assertRegex(entry, "只诊断[^。]*独立审查[^。]*不写回")
        self.assertRegex(review, "独审[^。]*证据[^。]*建议[^。]*不写回")
        self.assertRegex(review, r"(?:获授权才|仅在获授权后)修正指定提示词并复测，用户验收后进入`storyboard-development`")
        recovery = guide.split("### 机械检查失败后的返修与恢复", 1)[1].split("\n#", 1)[0]
        for rule in ("重开已验收版本或改变风格须用户确认", "授权已撤回只交候选", "先留存旧基线",
                     "不提前套用未生效事件", "按授权复验", "回原任务的原镜、原段"):
            self.assertIn(rule, recovery)

    def test_project_image_compile_guidance_reaches_design_and_delivery(self):
        entry = (ROOT / ".agents/skills/visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        method = resource("n2d-p10-m07")["content"]
        for guide in (entry, method):
            self.assertNotIn("开发夹具", guide)
            self.assertNotIn("compile image --input", guide)
        self.assertIn("template <模板短ID> --input", entry)
        self.assertIn("compile image --config FILE --workline WL --artifact ARTIFACT_ID --record TARGET_ID", method)
        for tid in ("N2D-P10-T03", "N2D-P10-T04", "N2D-P10-T05"):
            items = task(tid, context=p10_context(tid))["resources"]
            self.assertEqual([item["content"] for item in items if item["id"] == "n2d-p10-m07"], [method], tid)

    def test_visible_identity_decisions_reach_creation_and_review(self):
        # Read the decisions, not the example's wording or the order of the rows.
        def decisions(body):
            table = {}
            self.assertIn("|允许相似|共用身份母版|", body.replace(" ", ""))
            for line in body.splitlines():
                if line.startswith("|"):
                    fields = [cell.strip() for cell in line.strip("|").split("|")]
                    if len(fields) == 4 and fields[1] in ("是", "否"):
                        self.assertNotIn(fields[0], table)
                        table[fields[0]] = tuple(fields[1:3])
            return table

        expected = {"亲缘姐妹": ("是", "否"), "制服同僚": ("是", "否"),
                    "不同个体扮作替身": ("是", "否"), "同人只换外衣": ("是", "是")}
        method = resource("n2d-p10-m02")["content"]
        self.assertEqual(decisions(method), expected)
        self.assertEqual(decisions(method.replace("平眉杏眼", "眉形相近")), expected)
        for key in ("N2D-P10-T03", "N2D-P10-T05"):
            for context in ({"character_board": "char-4"}, {"group_board": True},
                            {"character_board": "char-8", "identity_master_state": "planned"}):
                with self.subTest(task=key, context=context):
                    rows = task(key, context=p10_context(key, context))["resources"]
                    body, = [r["content"] for r in rows if r["id"] == "n2d-p10-m02"]
                    self.assertEqual(decisions(body), expected)

    def test_group_derivative_method_is_reachable_without_false_appearance_flag(self):
        import re

        method = resource("n2d-p10-m10")["content"]
        for key in ("N2D-P10-T03", "N2D-P10-T05"):
            cases = [({}, False), ({"appearance_variant": True}, True),
                     ({"character_board": "char-4", "appearance_variant": True}, True)]
            if key == "N2D-P10-T05":
                cases.extend([({"derivative_variants": True}, True),
                              ({"appearance_variant": True, "derivative_variants": True}, True)])
            for flags, automatic in cases:
                with self.subTest(task=key, flags=flags):
                    ctx = p10_context(key, dict(group_board=True, **flags))
                    items = task(key, context=ctx)["resources"]
                    group, = [i["content"] for i in items if i["id"] == "n2d-p10-m06"]
                    self.assertIn("n2d-p10-tpl-group-3", [i["id"] for i in items])
                    self.assertEqual([i["content"] for i in items if i["id"] == "n2d-p10-m10"],
                                     [method] if automatic else [])
                    self.assertIn("仅改变规模或构图", group)
                    self.assertIn("appearance_variant", group)
                    self.assertIn("group_size", group)
                    if not automatic:
                        # Follow the documented supplement only for a derivative, never for the base.
                        rid, = re.findall(r"`resource (n2d-p10-m10)`", group)
                        proc = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"),
                                               "resource", rid], capture_output=True, encoding="utf-8", check=True)
                        self.assertEqual(json.loads(proc.stdout)["result"]["content"], method)

    def test_visual_context_diagnostics_and_same_task_recovery(self):
        import tempfile

        entries = index(ROOT, "task-definitions.json", "tasks")
        methods = {
            "M02": ("character_board",),
            "M03": ("scene_master", "scene_five", "prop_single", "prop_four"),
            "M04": ("scene_design",),
            "M05": ("prop_design", "static_vfx"),
            "M06": ("group_board", "continuity_review", "state_variant"),
            "M08": ("complex_space",),
            "M10": ("appearance_variant", "derivative_variants"),
            "WHITE-CHECK": ("empty_white", "standing_white"),
        }
        sources = {key: resource("n2d-p10-" + method.lower())
                   for method, keys in methods.items() for key in keys}
        cli = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "CONTEXT.json"

            def invoke(tid, context, expected):
                path.write_text(json.dumps(context), encoding="utf-8")
                proc = subprocess.run([sys.executable, str(cli), "task", tid, "--context", path.name],
                                      cwd=tmp, capture_output=True, encoding="utf-8")
                self.assertEqual(proc.returncode, expected, proc.stderr or proc.stdout[:500])
                return json.loads(proc.stdout)

            for tid in ("N2D-P10-T03", "N2D-P10-T04", "N2D-P10-T05"):
                base = p10_context(tid)
                choices = entries[tid]["context_choices"]
                self.assertEqual(base.keys(), choices.keys())
                for key, allowed in choices.items():
                    source = sources[key]
                    for missing in (True, False):
                        with self.subTest(task=tid, key=key, missing=missing):
                            context = dict(base)
                            if missing:
                                del context[key]
                            else:
                                context[key] = "invalid"
                            diag, = invoke(tid, context, 1)["diagnostics"]
                            self.assertEqual(diag["code"], "CONTEXT_REQUIRED" if missing else "INVALID_CONTEXT")
                            self.assertEqual(diag["status"], "FAIL")
                            self.assertEqual(diag["field"], "context." + key)
                            self.assertEqual(diag["actual_status"], "missing" if missing else "reported")
                            self.assertEqual(diag["actual"], context.get(key))
                            self.assertEqual(diag["limit"], allowed)
                            self.assertEqual(diag["evidence"]["task_id"], tid)
                            self.assertEqual(diag["responsible_owner"], "visual-asset-prompt-design")
                            self.assertTrue(diag["gate_id"])
                            self.assertIn(key, diag["reason"])
                            self.assertEqual(diag["requirement_source"], source["path"] + "#" + source["anchor"])
                            method = diag["required_method"]
                            self.assertIn("resource " + source["id"], method)
                            self.assertIn(f"task {tid} --context CONTEXT.json", method)
                            self.assertNotIn("storyboard_artifact", method)
                    fixed = {**base, key: "char-4" if key == "character_board" else True}
                    result = invoke(tid, fixed, 0)["result"]
                    self.assertEqual(result["resources"], task(tid, context=fixed)["resources"], (tid, key))

            tid = "N2D-P10-T03"
            for invalid in (None, 0, "false", {"code": "invalid"}):
                context = p10_context(tid, {"group_board": invalid})
                diag, = invoke(tid, context, 1)["diagnostics"]
                self.assertEqual(diag["code"], "INVALID_CONTEXT")
                self.assertEqual(diag["actual_status"], "reported")
                self.assertEqual(diag["actual"], invalid)

    def test_m01_documented_task_and_continuity_repair(self):
        import re
        import shlex
        import tempfile

        method = resource("n2d-p10-m01")["content"]
        command, = re.findall(r'`(python "[^"]+" task [^`]+)`', method)
        args = shlex.split(command)
        self.assertEqual(args, ["python", "<SKILLS_DIR>/storyboard-director/scripts/production.py",
                                "task", "N2D-P10-T01", "--context", "CONTEXT.json"])
        args[0] = sys.executable
        args[1] = args[1].replace("<SKILLS_DIR>", str(ROOT / ".agents/skills"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / args[-1]

            def run(argv, error=None):
                proc = subprocess.run(argv, cwd=tmp, capture_output=True, encoding="utf-8")
                self.assertEqual(proc.returncode, 1 if error else 0, proc.stderr or proc.stdout[:500])
                out = json.loads(proc.stdout)
                if not error:
                    return {i["id"]: i["content"] for i in out["result"]["resources"]}
                diag, = out["diagnostics"]
                self.assertEqual((diag["code"], diag["status"]), (error, "FAIL"))
                self.assertEqual(diag["responsible_owner"], "visual-asset-prompt-design")
                self.assertIn("N2D-P10-M01", diag["requirement_source"])
                self.assertIn("task N2D-P10-T01 --context CONTEXT.json", diag["required_method"])
                self.assertIn("continuity_review", diag["required_method"])
                self.assertNotIn("storyboard_artifact", diag["required_method"])
                return diag

            wrong = "visual-asset-prompt-design/SKILL.md#N2D-P10-T01"
            path.write_text("{}", encoding="utf-8")
            for argv in (args[:-2], args):
                diag = run([*argv[:3], wrong, *argv[4:]], "TASK_NOT_FOUND")
                self.assertEqual((diag["field"], diag["actual"], diag["limit"]), ("task_id", wrong, args[3]))
                diag = run(argv, "CONTEXT_REQUIRED")
                self.assertEqual(diag["field"], "context.continuity_review")
                self.assertEqual(diag["actual_status"], "missing")
                self.assertIsNone(diag["actual"])
                self.assertCountEqual(diag["limit"], [True, False])
            path.write_text('{"continuity_review":"false"}', encoding="utf-8")
            diag = run(args, "INVALID_CONTEXT")
            self.assertEqual(diag["actual"], "false")
            for flag in (True, False):
                path.write_text(json.dumps({"continuity_review": flag}), encoding="utf-8")
                bodies = run(args)
                self.assertEqual(bodies["n2d-p10-m01"], method)
                self.assertEqual("n2d-p10-m06" in bodies, flag)
                if flag:
                    self.assertEqual(bodies["n2d-p10-m06"], resource("n2d-p10-m06")["content"])

    def test_standing_color_method_reaches_design_and_review(self):
        for key in ("N2D-P10-T04", "N2D-P10-T05"):
            items = task(key, context=p10_context(key, dict(standing_white=True)))["resources"]
            method, = [i["content"] for i in items if i["id"] == "n2d-p10-m08"]
            self.assertIn("组色只限定分区色系", method)
            self.assertIn("全图逐人唯一", method)
            self.assertIn("图外逐人登记颜色、身份与所属分组", method)
        path = ROOT / ".agents/skills/visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md"
        supplement = path.read_text(encoding="utf-8").split("## 白模参考与状态增补", 1)[1]
        self.assertIn("按 N2D-P10-M08", supplement)
        self.assertNotIn("群体用灰白/组色", supplement)

    def test_scene_master_method_conditions_in_design_and_review(self):
        master = "n2d-p10-tpl-scene-master"
        for key in ("N2D-P10-T04", "N2D-P10-T05"):
            for trigger, extra in [(None, None), ("scene_five", "scene-5"), ("complex_space", None),
                                   ("empty_white", "white-empty"), ("standing_white", "white-block")]:
                with self.subTest(task=key, trigger=trigger):
                    flags = dict(scene_design=True, scene_master=True)
                    if trigger:
                        flags[trigger] = True
                    items = task(key, context=p10_context(key, flags))["resources"]
                    bodies = {i["id"]: i["content"] for i in items}
                    self.assertIn("resource n2d-p10-white-check", bodies[key.lower()])
                    self.assertIn("n2d-p10-white-check", bodies)
                    self.assertIn("n2d-p10-m04", bodies)
                    self.assertEqual("n2d-p10-m08" in bodies, bool(trigger))
                    expected = [master] + (["n2d-p10-tpl-" + extra] if extra else [])
                    self.assertCountEqual([i["id"] for i in items if i["id"].startswith("n2d-p10-tpl-")], expected)
                    for rid in expected:
                        self.assertEqual(bodies[rid], resource(rid)["content"])
                    rules = bodies[master].split("```text", 1)[0]
                    self.assertIn("普通单空间仅做母版且未触发白模时，不调用 N2D-P10-M08", rules)
                    self.assertIn("制作五宫格、涉及复杂空间或触发白模时，必须", rules)
                    self.assertIn("N2D-P10-M08 核对轴线与机位", rules)

    def test_group_board_loads_exact_source_on_demand(self):
        group = "n2d-p10-tpl-group-3"
        for key in ("N2D-P10-T03", "N2D-P10-T05"):
            for enabled in (False, True):
                items = task(key, context=p10_context(key, dict(group_board=enabled)))["resources"]
                self.assertEqual([i["content"] for i in items if i["id"] == group],
                                 [resource(group)["content"]] if enabled else [])
                if enabled:
                    self.assertIn("n2d-p10-m06", [i["id"] for i in items])

    def test_scene_file_delivery_keeps_white_targets_in_p10(self):
        path = ROOT / ".agents/skills/visual-asset-prompt-design/references/scene-prop-vfx-assets.md"
        source = path.read_text(encoding="utf-8")
        self.assertNotIn("站位白模归 `storyboard-development`", source)
        self.assertNotIn("选择唯一模板", source)
        delivery = source.split("## 4. 交付与检查", 1)[1]
        for rule in (
            "N2D-P10-M09", "N2D-P10-M03", "N2D-P10-M07", "N2D-P10-M08",
            "无适用模板时不强制宫格", "逐场按 N2D-P10-WHITE-CHECK 筛查",
            "只交空场时交 WHITE-EMPTY", "完整场段命中站位条件仍须 WHITE-BLOCK",
            "空场白模与站位白模均由 N2D-P10-T04 登记目标、编写独立提示词，N2D-P10-T05 验收",
            "P11 只提供空间调度与入口站位事实",
            "空间方向与数量", "光源逻辑", "时代依据", "实体唯一性与实际数量",
            "互斥状态", "群像职责", "静态与动态边界", "提示词独立性", "未生成图像只进行文本验证",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, delivery)
        for module in ("m04", "m05", "m06"):
            self.assertNotIn("交付与检查", resource("n2d-p10-" + module)["content"])

    def test_template_rules_belong_to_the_selected_object(self):
        import production  # Register specialist modules for standalone test discovery.
        from production_templates import IDS, compile_template
        rules = {
            "SCENE-FUSED": "场景模板编译规则",
            "CHAR-4": "四格单脸规则", "CHAR-8": "八格右侧五格",
            "GROUP-3": "不复制同一张脸",
            "SCENE-MASTER": "场景模板编译规则", "SCENE-5": "场景模板编译规则",
            "PROP-1": "道具模板编译规则", "PROP-4": "道具模板编译规则",
            "WHITE-EMPTY": "白模编译规则", "WHITE-BLOCK": "白模编译规则",
        }
        details = {
            "CHAR-4": "不刻画清晰五官", "CHAR-8": "⑦双手与指节",
            "SCENE-FUSED": "可替换色标",
            "GROUP-3": "群像三格", "SCENE-MASTER": "单幅空间",
            "SCENE-5": "可见范围及遮挡", "PROP-1": "按结构和信息面选单幅",
            "PROP-4": "关键背面替换一个格位", "WHITE-EMPTY": "空场无人",
            "WHITE-BLOCK": "动态路径图外记录",
        }
        self.assertEqual(set(rules), IDS)
        for name, own in rules.items():
            with self.subTest(template=name):
                body = resource("n2d-p10-tpl-" + name.lower())["content"]
                for marker in set(rules.values()) - {own}:
                    self.assertNotIn(marker, body)
                self.assertIn(own, body)
                self.assertIn(details[name], body)
                self.assertEqual(body.count("```text"), 1)
                self.assertTrue(compile_template(name)["slots"])
                if name.startswith("WHITE"):
                    self.assertIn("N2D-P10-WHITE-CHECK", body)
                    self.assertRegex(body, r"N2D-P10-T04\s*出稿、N2D-P10-T05\s*验收必读")

    def test_context_fields_match_production_task_definitions(self):
        import re

        guide = (ROOT / ".agents/skills/visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        section = guide.split("## 任务前资源完整读取阻断", 1)[1].split("\n1.", 1)[0]
        definitions = index(ROOT, "task-definitions.json", "tasks")
        fields = {}
        for number in range(1, 6):
            tid = f"N2D-P10-T0{number}"
            line, = [row for row in section.splitlines() if row.startswith("- " + tid)]
            keys = set(re.findall(r"`([a-z_]+)`", line))
            for parent in re.findall(r"N2D-P10-T0[1-5]", line)[1:]:
                keys.update(fields[parent])
            spec = definitions[tid]
            required = set(spec.get("context_choices") or {})
            optional = set(spec.get("optional_context_choices") or {})
            self.assertEqual(keys, required | optional, tid)
            self.assertEqual(set(p10_context(tid)), required, tid)
            fields[tid] = keys

    def test_white_task_references_resolve_to_their_own_slices(self):
        for tid, role in (("N2D-P10-T04", "出稿"), ("N2D-P10-T05", "验收")):
            for flag, suffix in (("empty_white", "empty"), ("standing_white", "block")):
                with self.subTest(task=tid, flag=flag):
                    rows = task(tid, context=p10_context(tid, {flag: True}))["resources"]
                    template = "n2d-p10-tpl-white-" + suffix
                    for rid in (tid.lower(), template, "n2d-p10-m08"):
                        body, = [row["content"] for row in rows if row["id"] == rid]
                        self.assertEqual(body, resource(rid)["content"])
                    self.assertIn(role, resource(tid.lower())["content"])
                    self.assertRegex(resource(template)["content"], tid + r"\s*" + role)

    def test_white_surface_is_loaded_once_and_only_with_white_templates(self):
        key = "n2d-p10-white-fixed"
        surface = resource(key)["content"]
        for tid in ("N2D-P10-T04", "N2D-P10-T05"):
            for empty, standing in ((False, False), (True, False), (False, True), (True, True)):
                context = p10_context(tid, dict(empty_white=empty, standing_white=standing))
                rows = task(tid, context=context)["resources"]
                self.assertEqual([r["content"] for r in rows if r["id"] == key],
                                 [surface] if empty or standing else [])
                ids = [r["id"] for r in rows]
                for row in rows:
                    if row["id"].startswith("n2d-p10-tpl-white-"):
                        self.assertLess(ids.index(key), ids.index(row["id"]))
                        self.assertEqual(row["content"], resource(row["id"])["content"])

    def test_p11_white_block_reads_standing_rules_directly(self):
        cases = [("N2D-P11-T02", "complex_space")]
        cases.extend((f"N2D-P11-{pack}-T0{n}", "white_block")
                     for pack in ("BLOCK", "EDIT") for n in (1, 2, 3))
        for key, flag in cases:
            for enabled in (False, True):
                with self.subTest(task=key, enabled=enabled):
                    items = task(key, context={flag: enabled})["resources"]
                    bodies = {i["id"]: i["content"] for i in items if i["id"].startswith("n2d-p10-tpl-")}
                    self.assertEqual(set(bodies), {"n2d-p10-tpl-white-block"} if enabled else set())
                    if enabled:
                        self.assertIn("动态路径图外记录", bodies["n2d-p10-tpl-white-block"])

    def test_layout_review_static_and_mixed_routes(self):
        for n in (4, 5):
            key = f"N2D-P10-T0{n}"
            for flags, templates in [
                ({}, set()), ({"static_vfx": True}, set()),
                ({"scene_master": True}, {"scene-master"}),
                ({"scene_five": True}, {"scene-5"}),
                ({"scene_master": True, "scene_five": True}, {"scene-master", "scene-5"}),
                ({"prop_single": True}, {"prop-1"}),
                ({"prop_four": True}, {"prop-4"}),
                ({"empty_white": True}, {"white-empty"}),
                ({"standing_white": True}, {"white-block"}),
                ({"scene_five": True, "prop_four": True, "empty_white": True, "standing_white": True},
                 {"scene-5", "prop-4", "white-empty", "white-block"}),
            ]:
                with self.subTest(task=key, flags=flags):
                    items = task(key, context=p10_context(key, flags))["resources"]
                    prefix = "n2d-p10-tpl-"
                    self.assertCountEqual([i["id"][len(prefix):] for i in items if i["id"].startswith(prefix)],
                                          templates)
                    bodies = {i["id"]: i["content"] for i in items}
                    common = bodies["n2d-p10-m03"]
                    self.assertIn("出稿核对", common)
                    self.assertNotIn("八格右侧五格", common)
                    if flags.get("static_vfx"):
                        self.assertIn("不强制宫格", common)
                        self.assertIn("环境反馈", bodies["n2d-p10-m05"])
            ctx = p10_context(key)
            del ctx["prop_single"]
            with self.assertRaises(ConfigError):
                task(key, context=ctx)

    def test_style_and_identity_sections_reach_their_own_end(self):
        path = ROOT / ".agents/skills/visual-asset-prompt-design/references/visual-style-and-character-assets.md"
        source = path.read_text(encoding="utf-8")
        start = source.index("## N2D-P10-M09")
        split = source.index("## N2D-P10-M02")
        for rid, expected, terms in [
            ("n2d-p10-m09", source[start:split],
             ("光线的写法", "确认风格来源与适用媒介", "视觉执行基准（八项）",
              "表演与动作执行基准（四项）", "白模：独立灰白", "二维水墨示范")),
            ("n2d-p10-m02", source[split:],
             ("专业设计顺序", "核心主角", "常驻重要配角", "阶段性/单集功能角色",
              "群像角色", "群演/背景角色", "四格是人物身份母版", "八格是补充细节板",
              "服饰/造型变体", "角色年龄、服装与特殊形态", "每条人物图像提示词的结构",
              "模板调用", "实际图像缺失只做文本验证")),
        ]:
            with self.subTest(resource=rid):
                body = resource(rid)["content"]
                self.assertEqual(body, expected)
                for term in terms:
                    self.assertIn(term, body)

    def test_style_and_identity_are_independently_routed(self):
        style, identity = "n2d-p10-m09", "n2d-p10-m02"

        def check(key, context, expected):
            with self.subTest(task=key, context=context):
                items = task(key, context=context)["resources"]
                selected = [x for x in items if x["id"] in (style, identity)]
                self.assertCountEqual([x["id"] for x in selected], expected)
                for item in selected:
                    self.assertEqual(item["content"], resource(item["id"])["content"])
                if identity not in expected:
                    self.assertFalse(any("人物资产等级与母版建立策略" in x["content"] for x in items))

        check("N2D-P10-T02", {}, [style])
        check("N2D-P10-T03", p10_context("N2D-P10-T03"), [style, identity])
        check("N2D-P10-T04", p10_context("N2D-P10-T04", {"scene_design": True}), [style])
        review = "N2D-P10-T05"
        check(review, p10_context(review), [])
        for flags in [{"character_board": "char-4"}, {"group_board": True},
                      {"character_board": "char-8", "identity_master_state": "existing"},
                      {"character_board": "char-4", "group_board": True, "scene_design": True}]:
            check(review, p10_context(review, flags), [style, identity])
        check("N2D-P11-T01", {}, [style])
        actions = dict(real_action=False, martial_action=False, fantasy_action=False)
        for enabled in (False, True):
            check("N2D-P11-T03", dict(actions, style_fit=enabled), [style] if enabled else [])
        with self.assertRaises(ConfigError):
            task("N2D-P11-T03", context=actions)

    def test_derivative_resource_contains_methods_examples_and_review(self):
        body = resource("n2d-p10-m10")["content"]
        path = ROOT / ".agents/skills/visual-asset-prompt-design/references/master-reference-derivative-prompt-examples.md"
        source = path.read_text(encoding="utf-8")
        self.assertIn("不重新抄写整份母版", body)
        self.assertEqual(body, source[source.index("## N2D-P10-M10 "):])
        for n, topic in enumerate(("人物造型", "人物年龄阶段", "场景昼夜", "场景天气",
                                   "道具状态", "场景多视角"), 1):
            self.assertIn(f"3.{n} {topic}", body)
        methods, examples = body.split("#### 3.7 ", 1)
        self.assertNotIn("```text", methods.split("### 3. ", 1)[1])
        guide = examples.split("##### 示例A：", 1)[0]
        for marker in ("单幅", "四格", "八格", "changes", "composition", "prompt"):
            self.assertIn(marker, guide)
        for letter in "ABCDEF":
            section = body.split(f"示例{letter}：", 1)[1].split("\n#", 1)[0]
            self.assertEqual(section.count("```text"), 1, letter)
            before, fence, rest = section.partition("```text\n")
            self.assertTrue(fence)
            self.assertIn("图外接线", before)
            prompt, end, _ = rest.partition("```")
            self.assertTrue(end)
            self.assertTrue(prompt.strip())
            self.assertNotRegex(prompt, r"图外接线|CHAR-|N2D-|planned|changes|composition|〔|〕")
            if letter in "AB":
                self.assertNotIn("最终投喂正文", before)
                self.assertIn("不作资产板交付", before)
                if letter == "B":
                    self.assertIn("不同肉身", before)
            else:
                self.assertIn("最终投喂正文", before)
        examples = [json.loads(block.split("```", 1)[0]) for block in body.split("```json\n")[1:]]
        self.assertEqual(examples[0]["status"], "planned")
        self.assertEqual(examples[0]["template_id"], "CHAR-4")
        self.assertEqual(examples[1]["template_id"], "SCENE-5")
        self.assertEqual(examples[1]["references"][0]["template_id"], "SCENE-MASTER")
        self.assertIn("多参考图的职责分配", body)
        self.assertIn("planned/available/bound状态、独立复制", body)

    def test_courtyard_example_is_the_actual_five_view_output(self):
        import production  # Register image compilation modules for standalone runs.
        from production_compile import compile_prompt
        from production_state import ConfigError

        method = resource("n2d-p10-m10")["content"]
        example, inputs = method.split("##### 示例F：", 1)[1].split("#### 3.8 ", 1)
        shown = example.split("```text\n", 1)[1].split("```", 1)[0].strip()
        data = json.loads(inputs.split("```json\n", 1)[1].split("```", 1)[0])
        result = compile_prompt("image", data)
        self.assertEqual(result["prompt"], shown)
        self.assertEqual(result["master_dependency_status"], "DECLARED_ONLY")
        self.assertNotIn(data["asset_id"], shown)
        for key in ("high_view", "front_view", "rear_view", "left_view", "right_view", "physical_light"):
            with self.subTest(key=key):
                fields = data["values"]
                self.assertEqual(shown.count(fields[key]), 1)
                with self.assertRaises(ConfigError) as fault:
                    compile_prompt("image", dict(data, values={**fields, key: " "}))
                self.assertEqual(fault.exception.diagnostic["field"], "values." + key)
        old = data["values"]["front_view"]
        alternate = old.replace("从北门朝南", "在北门向南望")
        self.assertNotEqual(old, alternate)
        variant = dict(data, values=dict(data["values"], front_view=alternate))
        self.assertEqual(compile_prompt("image", variant)["prompt"], shown.replace(old, alternate))
        self.assertEqual(compile_prompt("image", data), result)

    def test_derivative_tasks_return_complete_resource_once_only_when_selected(self):
        body = resource("n2d-p10-m10")["content"]
        for n, base, flags in [
            (3, {"character_board": "char-4"}, ["appearance_variant"]),
            (3, {"character_board": "char-8", "identity_master_state": "existing"}, ["appearance_variant"]),
            (4, {"scene_five": True}, ["derivative_variants"]),
            (4, {"prop_four": True}, ["derivative_variants"]),
            (5, {"character_board": "char-4"}, ["appearance_variant"]),
            (5, {"character_board": "char-8", "identity_master_state": "existing"}, ["appearance_variant"]),
            (5, {}, ["appearance_variant", "derivative_variants"]),
        ]:
            key = f"N2D-P10-T0{n}"
            for mask in range(1 << len(flags)):
                ctx = p10_context(key, base)
                ctx.update({flag: bool(mask & (1 << i)) for i, flag in enumerate(flags)})
                with self.subTest(task=key, context=ctx):
                    items = task(key, context=ctx)["resources"]
                    self.assertEqual([i["content"] for i in items if i["id"] == "n2d-p10-m10"],
                                     [body] if mask else [])
            for flag in flags:
                ctx = p10_context(key, base)
                del ctx[flag]
                with self.subTest(task=key, missing=flag), self.assertRaises(ConfigError):
                    task(key, context=ctx)

    def test_inventory_to_image_block_method_is_assembled(self):
        for key, rid, terms in [
            ("N2D-P10-T01", "n2d-p10-m01", ("required_assets --at", "两位主角计2", "同人多图只计1")),
            ("N2D-P10-T05", "n2d-p10-figure-register", ("类别相对路径和完整目标标题",)),
            ("N2D-P10-T05", "n2d-p10-m07", ("image_target_ref", "source_locator.path", "实体章节可用 block=0",
                                            "block=1", "逐字比对该块", "拒绝悬空或停用图号")),
        ]:
            rows = task(key, context=p10_context(key))["resources"]
            body, = [r["content"] for r in rows if r["id"] == rid]
            self.assertEqual(body, resource(rid)["content"])
            for term in terms:
                self.assertIn(term, body)

    def test_figure_register_is_separate_from_delivery_and_style(self):
        rid = "n2d-p10-figure-register"
        rules = resource(rid)["content"]
        delivery = resource("n2d-p10-m07")["content"]
        for rule in ("先匹配已有目标", "场景母版及五宫格→人物", "同人四格→八格→已知造型变体",
                     "四格/八格不按小格编号", "同名不同实体", "修订沿用原号",
                     "大于历史最大已分配号", "停用或删除不回收", "image_figures",
                     "唯一 image_target Ref", "唯一 panel Ref",
                     "图号｜资产类别｜中文资产名称｜模板/造型/状态名称｜目标状态｜出图提示词位置"):
            self.assertIn(rule, rules)
        self.assertNotIn("独立母版，无参考图", rules)
        self.assertNotIn("同人四格→八格", delivery)
        for n in (1, 2):
            key = f"N2D-P10-T0{n}"
            items = task(key, context=p10_context(key))["resources"]
            self.assertEqual({rid, "n2d-p10-m07"} & {x["id"] for x in items}, {rid} if n == 1 else set())
            if n == 1:
                self.assertEqual([x["content"] for x in items if x["id"] == rid], [rules])
                self.assertIn("parent_asset_ref", rules)
            self.assertNotIn("独立母版，无参考图", "".join(x["content"] for x in items))

    def test_figure_and_reference_rules_reach_each_delivery_branch(self):
        rid = "n2d-p10-figure-register"
        register = resource(rid)["content"]
        for n in (3, 4, 5):
            key = f"N2D-P10-T0{n}"
            cases = [{}]
            if n != 4:
                cases += [{"character_board": "char-4"}, {"character_board": "char-8",
                          "identity_master_state": "planned"}]
            if n != 3:
                cases += [{"scene_five": True}, {"empty_white": True, "standing_white": True}]
            for context in cases:
                with self.subTest(task=key, context=context):
                    items = task(key, context=p10_context(key, context))["resources"]
                    ids = [x["id"] for x in items]
                    self.assertEqual(ids.count(rid), 1)
                    self.assertLess(ids.index(rid), ids.index("n2d-p10-m07"))
                    bodies = {x["id"]: x["content"] for x in items}
                    self.assertEqual(bodies[rid], register)
                    self.assertIn("N2D-P10-FIGURE-REGISTER", bodies[key.lower()])
                    for rule in ("### 图N｜中文名称｜模板/造型名称", "目标图号与参考源图号分列",
                                 "独立母版，无参考图", "未上传仍属计划参考", "母版变体按源图号锁定身份",
                                 "同号 `@图片N`", "未挂载也保留别名", "核实平台语法和实际挂载槽后登记 actual_slot",
                                 "纯文生视频且不引用任何图像", "保留已有正式目标和图号"):
                        self.assertIn(rule, bodies["n2d-p10-m07"])

    def test_published_figure_identity_retirement_and_append(self):
        from unittest.mock import patch
        import production_records as records

        def figure(number, target, state="active", revision="r1"):
            return {"figure_number": number, "state": state,
                    "image_target_ref": {"scope": {"workline": "A"}, "artifact_id": "cast",
                                         "record_id": target, "revision": revision}}

        def pair(figures):
            return ("", {"records": [{"data": {"image_figures": figures}}]})

        old = [figure(1, "master"), figure(3, "costume", "retired")]
        artifacts = [{"workline": "A", "kind": "asset_inventory"}]

        def verify(new):
            with patch.object(records, "read_pair", side_effect=[pair(old), pair(new)]):
                records.verify_figure_history("old", artifacts, "new", artifacts)

        verify([figure(1, "master", revision="r2"), old[1], figure(4, "detail")])
        verify([figure(1, "master", "retired"), old[1]])
        for new, code in [
            ([old[0]], "FIGURE_HISTORY_LOST"),
            ([old[0], figure(3, "costume")], "FIGURE_HISTORY_LOST"),
            ([figure(1, "other"), old[1]], "FIGURE_HISTORY_LOST"),
            (old + [figure(2, "detail")], "FIGURE_NUMBER_REUSED"),
        ]:
            with self.subTest(new=new), self.assertRaises(records.Error) as error:
                verify(new)
            self.assertEqual(error.exception.code, code)

    def test_white_supplement_is_resolvable_outside_the_screening_slice(self):
        import re

        check = resource("n2d-p10-white-check")
        method = resource("n2d-p10-m08")
        self.assertEqual(check["path"], method["path"])
        source = ROOT / ".agents/skills" / check["path"]
        link, = re.findall(r"`(references/[^`]+)`[^。]*?「([^」]+)」", check["content"])
        self.assertEqual(source.parent.parent / link[0], source)
        heading = "## " + link[1]
        before, supplement = source.read_text(encoding="utf-8").split(heading)
        self.assertIn(check["anchor"], before)
        self.assertIn(method["anchor"], before)
        for leaf in (check, method):
            self.assertIn(link[1], leaf["content"])
            self.assertNotIn(heading, leaf["content"])
        for fact in ("缺前版", "历史最大已分配号", "沿号升版", "N2D-P10-T05", "预演"):
            self.assertIn(fact, supplement)

        for key in ("N2D-P10-T04", "N2D-P10-T05"):
            for empty, block in ((False, False), (True, False), (False, True), (True, True)):
                with self.subTest(task=key, empty=empty, block=block):
                    ctx = p10_context(key, dict(empty_white=empty, standing_white=block))
                    rows = task(key, context=ctx)["resources"]
                    ids = [r["id"] for r in rows]
                    self.assertEqual(len(ids), len(set(ids)))
                    self.assertEqual(ids.count(check["id"]), 1)
                    self.assertFalse(any(heading in r["content"] for r in rows))
                    self.assertEqual(method["id"] in ids, empty or block)
                    for kind, enabled in (("empty", empty), ("block", block)):
                        rid = "n2d-p10-tpl-white-" + kind
                        self.assertEqual(rid in ids, enabled)
                        if enabled:
                            self.assertLess(ids.index("n2d-p10-white-fixed"), ids.index(rid))
                            self.assertIn(link[1], rows[ids.index(rid)]["content"])
                            for part in ("m03", "m07", "m08"):
                                name = "n2d-p10-" + part
                                self.assertEqual(rows[ids.index(name)]["content"], resource(name)["content"])

    def test_white_check_before_context_and_trigger_boundaries(self):
        # Inspect the standalone payload, not the whole Markdown file.
        check = resource("n2d-p10-white-check")["content"]
        rows = [line.split("|")[1:3] for line in check.splitlines() if line.startswith("| WB")]
        boundaries = [
            ("少于三名但同等复杂交叉/围堵亦命中", "普通双人静止对话不单独触发"),
            ("至少五名", "不含远景不可辨纯背景纹理人群"),
            ("直接影响动作/叙事", "纯布景分区不算"),
            ("改变交流轴", "常规同轴正反打不独立触发"),
            ("目标空间变化", "仅静态特效不算"),
            ("关键道具落点/持有者改变", "仅镜头观看角度不算"),
            ("用户明确要求空间白模", "未要求仍须核对前六项"),
        ]
        self.assertEqual(len(rows), len(boundaries))
        for i, ((code, rule), (positive, negative)) in enumerate(zip(rows, boundaries), 1):
            with self.subTest(code=code):
                self.assertEqual(code.strip(), f"WB{i:02d}")
                self.assertIn(positive, rule)
                self.assertIn(negative, rule)
        for term in ("required=false、trigger_codes=[]", "不能以文字足够",
                     "只交空场时按请求交 WHITE-EMPTY", "完整场段同时命中站位仍须 WHITE-BLOCK",
                     "同一入口复用", "关键道具换手须匹配新入口", "缺导演事实回",
                     "N2D-P10-T04 增补并登记，复验后恢复原任务"):
            self.assertIn(term, check)
        self.assertNotIn("正交平行投影", check)
        self.assertNotIn("WB06", resource("n2d-p10-m08")["content"])

    def test_white_check_is_available_without_selecting_a_template(self):
        rid = "n2d-p10-white-check"
        for n in range(1, 6):
            key = f"N2D-P10-T0{n}"
            result = task(key, context=p10_context(key))
            bodies = {x["id"]: x["content"] for x in result["resources"]}
            self.assertEqual(rid in bodies, n >= 4)
            if n < 4:
                continue
            self.assertIn(rid, result["required_resources"])
            self.assertIn("resource " + rid, bodies[key.lower()])
            self.assertNotIn("n2d-p10-m08", bodies)
            self.assertFalse(any("tpl-white" in i for i in bodies))
            for flags, targets in [
                ({"scene_five": True}, set()),
                ({"empty_white": True}, {"empty"}),
                ({"standing_white": True}, {"block"}),
                ({"empty_white": True, "standing_white": True}, {"empty", "block"}),
            ]:
                with self.subTest(task=key, flags=flags):
                    selected = task(key, context=p10_context(key, flags))["resources"]
                    self.assertEqual([x["content"] for x in selected if x["id"] == rid], [bodies[rid]])
                    ids = {x["id"] for x in selected}
                    self.assertIn("n2d-p10-m08", ids)
                    self.assertEqual({i for i in ids if "tpl-white" in i},
                                     {"n2d-p10-tpl-white-" + t for t in targets})

    def test_registered_resources(self):
        for key in index(ROOT, "resource-registry.json", "resources"):
            with self.subTest(key=key):
                self.assertTrue(resource(key)["content"].strip())

    def test_review_resource_routes(self):
        def ids(task_id, context=None):
            return {r["id"] for r in task(task_id, context=p10_context(task_id, context))["resources"]}
        self.assertNotIn("n2d-p10-m06", ids("N2D-P10-T01"))
        self.assertIn("n2d-p10-m06", ids("N2D-P10-T01", {"continuity_review": True}))
        base = ids("N2D-P10-T05")
        self.assertIn("n2d-p10-m07", base)
        self.assertFalse(any("-tpl-" in key for key in base))
        for board in ("char-4", "char-8"):
            selected = ids("N2D-P10-T05", {"character_board": board, "identity_master_state": "planned"})
            self.assertIn("n2d-p10-tpl-" + board, selected)
            self.assertIn("n2d-p10-tpl-char-4", selected)
            self.assertEqual(sum("-tpl-char-" in key for key in selected), 2 if board == "char-8" else 1)
        for context in ({"scene_five": True}, {"prop_single": True}, {"character_board": "none"}):
            selected = ids("N2D-P10-T05", {**context, "identity_master_state": "planned"})
            self.assertNotIn("n2d-p10-tpl-char-4", selected)
        selected = ids("N2D-P10-T05", {"scene_five": True})
        self.assertIn("n2d-p10-tpl-scene-5", selected)
        self.assertIn("n2d-p10-m08", selected)
        self.assertNotIn("n2d-p10-tpl-white-block", selected)
        with self.assertRaises(ConfigError):
            ids("N2D-P10-T05", {"character_board": "both"})
        with self.assertRaises(ConfigError):
            ids("N2D-P10-T01", {"continuity_review": 1})

    def test_board_selection(self):
        for board in ("char-4", "char-8", "none"):
            result = task("N2D-P10-T03", context=p10_context("N2D-P10-T03", {"character_board": board, "identity_master_state": "planned", "group_board": False}))
            ids = {r["id"] for r in result["resources"]}
            self.assertEqual("n2d-p10-tpl-char-4" in ids, board != "none")
            self.assertEqual("n2d-p10-tpl-char-8" in ids, board == "char-8")
            self.assertFalse(any("P9" in x for x in result["dependency_order"]))
        with self.assertRaises(ConfigError):
            task("N2D-P10-T03", context={})
        with self.assertRaises(ConfigError):
            task("N2D-P10-T03", context=p10_context("N2D-P10-T03", {"character_board": "both"}))

    def test_detail_board_requires_identity_master(self):
        for key in ("N2D-P10-T03", "N2D-P10-T05"):
            context = p10_context(key, {"character_board": "char-8", "group_board": False})
            with self.assertRaises(ConfigError):
                task(key, context=p10_context(key, context))
            for state in ("existing", "planned"):
                result = task(key, context=p10_context(key, {**context, "identity_master_state": state}))
                self.assertIn("n2d-p10-tpl-char-8", {r["id"] for r in result["resources"]})

    def test_scene_selection(self):
        result = task("N2D-P10-T04", context=p10_context("N2D-P10-T04", {"scene_master": True, "scene_five": True}))
        ids = {r["id"] for r in result["resources"]}
        self.assertIn("n2d-p10-tpl-scene-5", ids)
        self.assertIn("n2d-p10-m08", ids)
        self.assertNotIn("n2d-p10-tpl-prop-4", ids)

    def test_style_cli(self):
        run = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "style",
            "extract", "--id", "09", "--phase", "P10"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["status"], "OK")
        self.assertNotIn("performance", result["result"]["parameters"])


    def test_style_cli_status_contract(self):
        cases = [
            (["list"], 0, "OK", None),
            (["search", "--query", "无匹配测试词XYZ"], 2, "PARTIAL", "NO_MATCH"),
            (["extract", "--id", "47", "--phase", "P10"], 2, "NEEDS_DECISION", "MEDIA_BRANCH_REQUIRED"),
            (["extract", "--id", "28", "--phase", "P10"], 2, "NEEDS_DECISION", "HYBRID_ROLES_REQUIRED"),
            (["extract", "--id", "47", "--phase", "P10", "--branch", "live_action"], 0, "OK", None),
            (["extract", "--id", "09", "--phase", "P10", "--version", "999"], 1, "ERROR", "EXECUTION_ERROR"),
            (["get", "--id", "999"], 1, "ERROR", "EXECUTION_ERROR"),
        ]
        for args, code, status, diagnostic in cases:
            with self.subTest(args=args):
                run = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "style", *args],
                    capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stdout + run.stderr)
                result = json.loads(run.stdout)
                self.assertEqual(result["status"], status)
                if diagnostic:
                    self.assertEqual(result["diagnostics"][0]["code"], diagnostic)
                self.assertEqual(set(result), {"schema_version", "operation", "scope",
                    "input_versions", "status", "result", "diagnostics", "coverage"})


    def test_group_module_and_task_boundaries(self):
        result = task("N2D-P10-T03", context=p10_context("N2D-P10-T03", {"character_board": "none", "group_board": True}))
        ids = {r["id"] for r in result["resources"]}
        self.assertIn("n2d-p10-m06", ids)
        self.assertIn("n2d-p10-tpl-group-3", ids)
        for i in range(1, 6):
            key = f"n2d-p10-t0{i}"
            content = resource(key)["content"]
            self.assertTrue(has_anchor(content, key.upper()))
            for other in range(1, 6):
                if other != i:
                    self.assertFalse(has_anchor(content, f"N2D-P10-T0{other}"))
            self.assertIn("输出：", content)

    def test_style_public_query_operations(self):
        for args in (["search", "--query", "张艺谋"], ["filter", "--media", "live_action"],
                     ["get", "--id", "09"], ["recommend", "--media", "live_action", "--prefer-tag", "史诗尺度"]):
            with self.subTest(args=args):
                run = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "style", *args],
                    capture_output=True, text=True)
                result = json.loads(run.stdout)
                self.assertIn(result["status"], ("OK", "NEEDS_DECISION"), run.stdout)
                self.assertGreater(result["coverage"]["cards"], 0)
