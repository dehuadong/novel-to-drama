"""Checks against the actual Markdown resources and both text compilation modes."""
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
import production  # Register specialist modules.
from production_compile import compile_prompt, compile_registered
from production_resources import resource
from production_state import ConfigError
from production_templates import check_image_body, compile_template, derivative_constraints

WHITE = ("WHITE-EMPTY", "WHITE-BLOCK")
FIXED = "n2d-p10-white-fixed"


def inputs(name, mode):
    data = dict(schema_version=1, template_id=name, creation_mode=mode, asset_id="ROOM-A")
    if mode == "base":
        slots = compile_template(name)["slots"]
        data["values"] = {s["name"]: "保留南门" for s in slots if s["required"]}
        if name == "WHITE-BLOCK":
            data["values"]["总人数"] = "二"
    else:
        data["references"] = [dict(asset="room", role="structure", status="planned",
                                   template_id="SCENE-MASTER", asset_id="ROOM-A")]
        data["values"] = dict(changes="保留南门", composition="从南侧观察", cutaway="移除屋顶")
        if name == "WHITE-BLOCK":
            data["values"].update(people_count="两人", blocking="蓝色在门内，红色在桌旁", prop_positions="北桌一杯")
    return data


class WhiteLayoutTests(unittest.TestCase):
    def test_white_material_prose_round_trips_without_professional_acceptance(self):
        from test_p12_deliverable_contract import WhiteBlockContractTests, WL
        case = WhiteBlockContractTests()
        self.addCleanup(case.doCleanups)
        case.setUp()

        def bind_images(obj):
            for row in obj["records"]:
                if row["kind"] == "image_target":
                    row["locator"]["block"] = 1

        case.rewrite("p10-scenes", mutate=bind_images)
        case.rewrite("p10-white", mutate=bind_images)
        original = case.paired_text("p10-white")

        def read(record):
            return compile_registered("image", case.config, WL, "p10-white", record)[0]

        records = ("SCENE-1-EMPTY", "SCENE-1-BLOCK")
        bodies = {record: read(record)["prompt"] for record in records}
        for name, record in zip(WHITE, records):

            def select_conversion(obj):
                for row in obj["records"]:
                    row["data"]["creation_mode"] = "derivative" if row["id"] == record else "base"

            body = bodies[record]
            data = inputs(name, "derivative")
            data["values"].update(composition="北侧门、西窗、中央木桌，两凳之间留通道", cutaway="移除屋顶与南侧近墙")
            if name == "WHITE-BLOCK":
                data["references"][0]["template_id"] = "WHITE-EMPTY"
                data["values"].update(blocking="青色坐在西窗与中央木桌之间，身头朝北侧门看灰褐色人偶；"
                                      "灰褐色站在北侧门与中央木桌之间，身头朝桌看青色人偶，相距两米无遮挡",
                                      prop_positions="一册账簿合拢在中央木桌桌面")
            for note in ("去除真实材质", "改用真实木纹和暖色夕照", "不保留真实材质"):
                with self.subTest(name=name, note=note):
                    data["values"]["changes"] = note
                    candidate = compile_prompt("image", data)
                    self.assertEqual(candidate["acceptance_status"], "NOT_ACCEPTED")
                    self.assertEqual(candidate["semantic_status"], "NEEDS_REVIEW")
                    prompt = candidate["prompt"]
                    self.assertIn(note, prompt)
                    case.rewrite("p10-white", md_text=original.replace(body, prompt), mutate=select_conversion)
                    result = read(record)
                    self.assertEqual(result["prompt"], prompt)
                    review = result["image_body_reviews"][0]
                    self.assertEqual(review["output_basis"], "conversion")
                    self.assertEqual(review["semantic_status"], "NEEDS_REVIEW")

    def test_free_text_cannot_repair_a_damaged_conversion(self):
        for name in WHITE:
            prompt = compile_prompt("image", inputs(name, "derivative"))["prompt"]
            for field in ("inherit", "surface"):
                fixed = prompt.splitlines()[1 if field == "inherit" else 2]
                damaged = prompt.replace(fixed, "另作调整。") + fixed
                with self.subTest(name=name, field=field), self.assertRaises(ConfigError) as caught:
                    check_image_body(damaged, name, "derivative")
                self.assertEqual(caught.exception.diagnostic["field"], "image_target." + field)
                check_image_body(prompt, name, "derivative")

    def test_same_block_retains_entry_facts_without_rebuilding_geometry(self):
        data = inputs("WHITE-BLOCK", "derivative")
        data["references"][0]["template_id"] = "WHITE-BLOCK"
        facts = dict(changes="先清空几面原灯位。", people_count="一人",
                     blocking="蓝色人偶站在几东，身向北，头朝西看灯。",
                     prop_positions="唯一一盏灯在蓝色人偶右手。")
        data["values"] = facts
        result = compile_prompt("image", data)
        self.assertEqual(result["prompt"], "\n".join(facts.values()))
        self.assertEqual(result["output_basis"], "delta")
        for key in facts:
            with self.subTest(key=key), self.assertRaises(ConfigError) as error:
                compile_prompt("image", dict(data, values={k: v for k, v in facts.items() if k != key}))
            self.assertEqual(error.exception.diagnostic["field"], "values." + key)
        data["references"][0]["template_id"] = "WHITE-EMPTY"
        with self.assertRaises(ConfigError):
            compile_prompt("image", data)
        facts.update(composition="从西南上方观察", cutaway="东墙保留门洞，近墙剖低")
        converted = compile_prompt("image", data)
        self.assertIn("平行投影", converted["prompt"])
        self.assertEqual(converted["output_basis"], "conversion")
        self.assertNotIn("不继承", converted["prompt"])

    def test_handoff_keeps_geometry_and_renders_only_the_selected_entry(self):
        for mode in ("base", "derivative"):
            data = inputs("WHITE-BLOCK", mode)
            values = data["values"]
            if mode == "base":
                values[next(k for k in values if k.startswith("逐人唯一颜色"))] = (
                    "青色坐在西窗与木桌之间，灰褐色站在北门与木桌之间，两人相向对视")
                key = next(k for k in values if k.startswith("关键道具"))
            else:
                values["blocking"] = "青色坐在西窗与木桌之间，灰褐色站在北门与木桌之间，两人相向对视"
                key = "prop_positions"

            def render(holder):
                values[key] = f"唯一一本合拢账簿由{holder}人偶双手托住"
                text = compile_prompt("image", data)["prompt"]
                self.assertEqual(text.count(values[key]), 1)
                return text

            old = render("青色")
            new = render("灰褐色")
            self.assertNotIn("由青色人偶", new)
            self.assertEqual(old, new.replace("由灰褐色人偶", "由青色人偶"))
            self.assertEqual(render("青色"), old)

    def test_empty_individual_and_grouped_positions(self):
        groups = "西区两人，东区三人"
        members = [("深蓝", "西门与西柱之间"), ("天蓝", "西柱与西窗之间"),
                   ("朱红", "东门与东柱之间"), ("橙黄", "东柱与东窗之间"), ("玫红", "东窗与北桌之间")]
        for mode in ("base", "derivative"):
            empty = compile_prompt("image", inputs("WHITE-EMPTY", mode))["prompt"]
            self.assertIn("无人偶", empty)
            self.assertNotIn("逐人唯一颜色", empty)
            for count, number in [(1, "一"), (5, "五")]:
                with self.subTest(mode=mode, count=count):
                    data = inputs("WHITE-BLOCK", mode)
                    values = data["values"]
                    positions = "，".join(f"{color}人偶站在{place}，身体与头朝北，望向北桌"
                                         for color, place in members[:count])
                    if mode == "base":
                        values["总人数"] = number
                        values[next(k for k in values if k.startswith("逐人唯一颜色"))] = positions
                        if count == 5:
                            values["必要群体分区人数"] = groups
                    else:
                        values.update(people_count=number + "人", blocking=positions + ("。" + groups if count == 5 else ""))
                    result = compile_prompt("image", data)
                    prompt = result["prompt"]
                    self.assertIn(positions, prompt)
                    self.assertEqual(groups in prompt, count == 5)
                    self.assertIn(number + ("名" if mode == "base" else "人"), prompt)
                    self.assertIn("纯白无缝背景", prompt)
                    self.assertNotIn("图外", prompt)
                    self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")

    def test_render_and_mode_contracts(self):
        for name in WHITE:
            rid = "n2d-p10-tpl-" + name.lower()
            entry = resource(rid)
            dep, = entry["resolved_dependencies"]
            self.assertEqual(dep["id"], FIXED)
            surface = dep["content"].split("```text\n")[1].split("```")[0].strip()
            for phrase in ("无纹理哑光浅灰白", "纯白无缝背景", "均匀中性光"):
                self.assertIn(phrase, surface)
            order = "view geometry surface" + (" positions" if name == "WHITE-BLOCK" else "") + " exclusions"
            self.assertEqual(re.findall(r"^@order (.+)$", entry["content"], re.M),
                             ["base " + order, "derivative view inherit surface exclusions"])
            for mode in ("base", "derivative"):
                data = inputs(name, mode)
                orig = compile_prompt("image", data)
                prompt = orig["prompt"]
                self.assertEqual(prompt.count(surface), 1)
                self.assertNotRegex(prompt, r"@|N2D-|〔|〕|图号|图外|ROOM-A")
                self.assertEqual(orig["acceptance_status"], "NOT_ACCEPTED")
                self.assertEqual(orig["semantic_status"], "NEEDS_REVIEW")
                if mode == "base":
                    self.assertEqual(prompt, compile_template(name, data["values"])["prompt"])
                else:
                    self.assertTrue(prompt.startswith(derivative_constraints(name)))
                    self.assertEqual(orig["master_dependency_status"], "DECLARED_ONLY")
                for target in ("surface", "base", "derivative"):
                    with self.subTest(name=name, mode=mode, change=target):
                        def mutate(key):
                            row = resource(key)
                            if target == "surface":
                                leaf, = row["resolved_dependencies"]
                                leaf["content"] = leaf["content"].replace(surface, surface + "隔离标记。")
                            else:
                                token = "@base geometry " if target == "base" else "@derive inherit "
                                row["content"] = row["content"].replace(token, token + "隔离标记。")
                            return row

                        with patch("production_templates.resource", side_effect=mutate) as read:
                            changed = compile_prompt("image", data)
                            read.assert_called_once_with(rid)
                            affected = target in ("surface", mode)
                            self.assertEqual(changed["prompt"].count("隔离标记。"), int(affected))
                            self.assertEqual(changed["prompt"].replace("隔离标记。", ""), prompt)
                            self.assertEqual(changed["sha256"] != orig["sha256"], affected)
                            self.assertEqual(changed["resource_versions"][0]["sha256"], changed["sha256"])
                            if mode == "derivative":
                                self.assertEqual(changed["base_template_sha256"] != orig["base_template_sha256"],
                                                 target != "derivative")
                            if affected:
                                with self.assertRaises(ConfigError) as error:
                                    compile_prompt("image", dict(data, template_sha256=orig["sha256"]))
                                self.assertEqual(error.exception.code, "STALE_TEMPLATE_VERSION")
                            restored = compile_prompt("image", dict(data, template_sha256=changed["sha256"]))
                            self.assertEqual(restored["prompt"], changed["prompt"])

    def test_input_controls_are_slot_errors(self):
        for mode, code in (("base", "INVALID_OR_MISSING_SLOT"), ("derivative", "INVALID_DERIVATIVE_VALUES")):
            data = inputs("WHITE-BLOCK", mode)
            key = next(iter(data["values"]))
            data["values"][key] = "@order base view"
            with self.assertRaises(ConfigError) as error:
                compile_prompt("image", data)
            self.assertEqual(error.exception.code, code)
            self.assertEqual(error.exception.diagnostic["field"], "values." + key)

    def test_invalid_layout_never_falls_back(self):
        for name in WHITE:
            data = inputs(name, "derivative")
            entry = resource("n2d-p10-tpl-" + name.lower())
            for old, new in (("@layout 1", ""), ("@layout 1", "@layout 2"),
                             ("@fixed view ", "@fixed view dup\n@fixed view "),
                             ("@use surface", "@use unknown"),
                             ("@fixed view ", "@fixed view @use "),
                             ("@derive inherit ", "@derive inherit 〔缺项〕"),
                             ("view inherit surface", "view inherit"),
                             ("view inherit surface", "view inherit surface surface"),
                             ("view inherit surface", "view geometry surface"),
                             ("view inherit surface", "view unknown surface"),
                             ("@order base", "@order base view\n@order base")):
                with self.subTest(name=name, change=new):
                    broken = dict(entry, content=entry["content"].replace(old, new))
                    with patch("production_templates.resource", return_value=broken):
                        with self.assertRaises(ConfigError):
                            compile_prompt("image", data)
            for field in ("layout", "dependencies", "resolved_dependencies"):
                broken = entry.copy()
                del broken[field]
                with patch("production_templates.resource", return_value=broken):
                    with self.assertRaises(ConfigError):
                        compile_template(name)
            leaf, = entry["resolved_dependencies"]
            for content in ("", "```text\n@use surface nested\n```", leaf["content"] * 2):
                broken = dict(entry, resolved_dependencies=[dict(leaf, content=content)])
                with patch("production_templates.resource", return_value=broken):
                    with self.assertRaises(ConfigError):
                        compile_prompt("image", data)
            self.assertIn("prompt", compile_prompt("image", data))
