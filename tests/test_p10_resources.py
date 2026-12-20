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


class P10Resources(unittest.TestCase):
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
        for letter in "ABCDEF":
            section = body.split(f"示例{letter}：", 1)[1].split("\n#", 1)[0]
            self.assertIn("图外接线", section)
            self.assertIn("最终投喂正文", section)
            self.assertIn("```text\n", section)
        examples = [json.loads(block.split("```", 1)[0]) for block in body.split("```json\n")[1:]]
        self.assertEqual(examples[0]["status"], "planned")
        self.assertEqual(examples[0]["template_id"], "CHAR-4")
        self.assertEqual(examples[1]["template_id"], "SCENE-5")
        self.assertEqual(examples[1]["references"][0]["template_id"], "SCENE-MASTER")
        self.assertIn("多参考图的职责分配", body)
        self.assertIn("planned/available/bound状态、独立复制", body)

    def test_derivative_tasks_return_complete_resource_once_only_when_selected(self):
        body = resource("n2d-p10-m10")["content"]
        for n, base, flags in [
            (3, {"character_board": "char-4"}, ["appearance_variant"]),
            (3, {"character_board": "char-8", "identity_master_state": "existing"}, ["appearance_variant"]),
            (4, {"scene_five": True}, ["derivative_variants"]),
            (4, {"prop_four": True}, ["derivative_variants"]),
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
            self.assertFalse({rid, "n2d-p10-m07"} & {x["id"] for x in items})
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
