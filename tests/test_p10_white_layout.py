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
