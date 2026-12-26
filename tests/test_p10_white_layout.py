"""Checks against the actual Markdown resources and both text compilation modes."""
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
import production  # Register specialist modules.
from production_compile import compile_prompt
from production_resources import resource
from production_state import ConfigError
from production_templates import compile_template, derivative_constraints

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

    def test_person_variant_is_not_its_parent_or_figure(self):
        from production_records import person_figures
        from production_storyboard import check_entry_identities
        scope = dict(project="bridge", workline="line")
        def link(ident,revision):
            return dict(scope=scope,artifact_id="cast",record_id=ident,revision=revision)
        def row(kind,ident,revision,**data):
            return dict(scope=scope, kind=kind, id=ident, source_locator=dict(artifact_id="cast"),
                        version=dict(revision=revision), payload=dict(category="protagonists",**data))
        base,variant,view = link("J","a"),link("J-WET","b"),link("FIG","c")
        rows = [row("asset","J","a",asset_id="J"),
                row("variant","J-WET","b",asset_id="wet",parent_asset_ref=base,unit_ids=["EP0002"]),
                row("image_target","FIG","c",asset_ref=variant,asset_id="wet",template_id="CHAR-4")]
        inv = dict(unit_ids=["EP0001","EP0002"],image_figures=[
            dict(state="active",figure_number=3,image_target_ref=view)])
        def check(ref,unit="EP0002",**extra):
            board = dict(scene_id="SC000002",blocking_draft="first:one",uses=[view],
                         entry_state=dict(occupants=[dict(identity_ref=ref)]),**extra)
            check_entry_identities(board, person_figures(rows,inv,"line"), unit, cited={3})
        check(variant)
        for bad in (base,view,dict(variant, revision="c"),dict(variant,scope=dict(scope,workline="other"))):
            with self.assertRaises(ConfigError):
                check(bad)
        with self.assertRaises(ConfigError):
            check(variant,"EP0001")
        for field in ("from","to"):
            change = {"from":variant,"to":variant,field:view}
            with self.assertRaises(ConfigError):
                check(variant,state_events=[dict(id="drop",instance_ref="basket",changes=dict(holder_ref=change))])
        rows[1]["payload"]["parent_asset_ref"] = dict(base,revision="stale")
        with self.assertRaises(ConfigError):
            check(variant)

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
