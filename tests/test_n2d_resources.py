import hashlib
import itertools
import json
import re
import shutil
import subprocess
from anchor_utils import anchor_count, has_anchor, heading_anchors, section_by_anchor
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
from production_state import ConfigError
import production
from production_resources import condition, extract, task, dependency_order, resource, index


def task_context(task_id, context=None):
    """Supply explicit false/none decisions in tests; production callers must provide them."""
    values = {
        "N2D-P10-T01": {"continuity_review": False},
        "N2D-P10-T03": {"character_board": "none", "group_board": False, "appearance_variant": False},
        "N2D-P10-T04": {
            "scene_master": False, "scene_five": False, "prop_single": False,
            "prop_four": False, "empty_white": False, "standing_white": False, "scene_design": False,
            "prop_design": False, "static_vfx": False, "continuity_review": False,
            "state_variant": False, "complex_space": False, "derivative_variants": False,
        },
        "N2D-P13-T03": {"music_search": False, "original_music_prompt": False},
        "N2D-P13-T04": {"segment_audio": False, "music_cue": False},
        "N2D-P12-T04": {
            "model_capacity": False, "segment_boundaries": False, "reference_mapping": False,
            "seven_section_body": False,
            "cross_segment_continuity": False, "audio_dialogue_sync": False,
        },
        "N2D-P10-T05": {
            "character_board": "none", "group_board": False, "scene_master": False,
            "scene_five": False, "prop_single": False, "prop_four": False,
            "empty_white": False, "standing_white": False, "static_vfx": False, "continuity_review": False,
            "state_variant": False, "scene_design": False, "prop_design": False,
            "complex_space": False, "appearance_variant": False, "derivative_variants": False,
        },
    }
    result = dict(values.get(task_id, {}))
    result.update(context or {})
    if task_id in {"N2D-P12-T01", "N2D-P12-T02", "N2D-P12-T03", "N2D-P12-T04",
                   "N2D-P12-T05", "N2D-P14-T04"}:
        result.setdefault("model_adapter", "seedance25")
    return result


def task_with_context(task_id, context=None):
    return task(task_id, context=task_context(task_id, context))


class P0BAssemblyTests(unittest.TestCase):
    ids = tuple(f"N2D-P0B-T0{i}" for i in range(1, 6))
    skill = Path(production.__file__).resolve().parents[1]
    contract = "references/p0-production-contract.md"

    def check_sections(self, tid, rows):
        expected = [("production-delivery-contract", self.contract, "N2D-PRODUCTION-DELIVERY-CONTRACT")]
        if tid == self.ids[1]:
            expected.append(("video-model-reference", self.contract, "N2D-VIDEO-MODEL-REFERENCE"))
        self.assertEqual(rows[-1]["dependencies"], [rid for rid, _, _ in expected])
        expected.append((tid.lower(), "SKILL.md", tid))
        self.assertEqual(len(rows), len(expected))
        for row, (rid, path, anchor) in zip(rows, expected):
            self.assertEqual((row["id"], row["path"], row["anchor"]),
                             (rid, f"storyboard-director/{path}", anchor))
            source = (self.skill / path).read_text(encoding="utf-8")
            self.assertEqual(anchor_count(source, anchor), 1)
            self.assertEqual(row["content"], section_by_anchor(source, anchor))
            self.assertTrue(row["content"].partition("\n")[2].strip())
        body = rows[-1]["content"]
        if tid == self.ids[1]:
            for rule in ("默认展示真人写实", "两项均须用户明确选择", "未答留待决，不写默认值"):
                self.assertIn(rule, body)
        if tid == self.ids[2]:
            self.assertIn(f"{self.contract}#{rows[0]['anchor']}", body)

    def test_fresh_task_and_resource_from_unrelated_directory(self):
        with tempfile.TemporaryDirectory() as cwd:
            def read(command, key):
                data = subprocess.check_output([sys.executable, production.__file__, command, key], cwd=cwd)
                return json.loads(data)["result"]

            for tid in self.ids:
                with self.subTest(task=tid):
                    result = read("task", tid)
                    item = read("resource", tid.lower())
                    self.assertEqual(result, task(tid))
                    self.assertEqual(item, resource(tid.lower()))
                    dependencies = item.pop("resolved_dependencies")
                    self.assertEqual(dependencies + [item], result["resources"])
                    self.check_sections(tid, result["resources"])
            self.assertEqual(list(Path(cwd).iterdir()), [])

    def test_ordered_subsets_and_resume_preserve_complete_payloads(self):
        isolated = {tid: task(tid) for tid in self.ids}
        for size in range(1, len(self.ids) + 1):
            for subset in itertools.combinations(self.ids, size):
                unique = {}
                for tid in subset:
                    result = task(tid)
                    self.assertEqual(result, isolated[tid])
                    restored = []
                    for row in result["resources"]:
                        digest = hashlib.sha256(row["content"].encode()).digest()
                        key = (row["id"], row["version"], row["path"], row["anchor"], digest)
                        restored.append(unique.setdefault(key, row))
                    self.assertEqual(restored, isolated[tid]["resources"])
                self.assertEqual(len(unique), 1 + size + int(self.ids[1] in subset))
        for i in (4, 1, 3, 1, 4):
            self.assertEqual(task(self.ids[i]), isolated[self.ids[i]])
        downstream = task_with_context("N2D-P10-T01")
        self.assertEqual(downstream["dependency_order"], list(self.ids))
        self.assertFalse(set(self.ids).intersection(r["id"].upper() for r in downstream["resources"]))

    def test_relocated_root_rereads_version_and_same_version_content(self):
        tid = self.ids[1]
        original = task(tid)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy = root / "skills" / self.skill.name
            registry = "references/resource-registry.json"
            (copy / "references").mkdir(parents=True)
            for path in ("SKILL.md", self.contract, registry, "references/task-definitions.json"):
                shutil.copyfile(self.skill / path, copy / path)
            self.assertEqual(task(tid, root=root), original)
            data = json.loads((copy / registry).read_bytes())
            record = next(r for r in data["resources"] if r["id"] == "production-delivery-contract")
            record["version"] = str(int(record["version"]) + 1)
            (copy / registry).write_text(json.dumps(data), encoding="utf-8")
            changed = task(tid, root=root)["resources"][0]
            self.assertEqual(changed, dict(original["resources"][0], version=record["version"]))
            shutil.copyfile(self.skill / registry, copy / registry)
            source = (copy / self.contract).read_text(encoding="utf-8")
            before = original["resources"][0]["content"]
            after = before.replace("禁止路径覆盖", "禁止覆盖路径")
            self.assertNotEqual(before, after)
            (copy / self.contract).write_text(source.replace(before, after), encoding="utf-8")
            self.assertEqual(task(tid, root=root)["resources"][0], dict(original["resources"][0], content=after))
            self.assertEqual(task(tid), original)
            shutil.copyfile(self.skill / self.contract, copy / self.contract)
            self.assertEqual(task(tid, root=root), original)


class ResourceTests(unittest.TestCase):
    def test_figure_supplement_and_video_handoff_resources(self):
        def bodies(key, **context):
            return {item["id"]: item["content"] for item in task_with_context(key, context)["resources"]}

        assets = bodies("N2D-P10-T04", scene_design=True, empty_white=True, standing_white=True)
        board = bodies("N2D-P11-T02", complex_space=True)
        wiring = bodies("N2D-P12-T02")["n2d-p12-m03"]
        video = bodies("N2D-P12-T03")
        check = assets["n2d-p10-white-check"]
        self.assertEqual(check, board["n2d-p10-white-check"])
        self.assertIn("缺匹配目标由原任务调用 N2D-P10-T04 增补并登记", check)
        self.assertIn("大于历史最大已分配号", assets["n2d-p10-figure-register"])
        self.assertIn("entry_white_ref", video["n2d-p12-m06"])
        for body in (assets["n2d-p10-m07"], wiring, video["n2d-p12-m05"]):
            for term in ("@图片N", "actual_slot", "未挂载"):
                self.assertIn(term, body)
        self.assertIn("独立母版，无参考图", assets["n2d-p10-m07"])
        self.assertIn("仅当用户明确本工作线本次纯文生视频且不引用任何图像", assets["n2d-p10-m07"])
        self.assertIn("仅用户明确批准纯文生视频", video["n2d-p12-m05"])
        self.assertIn("已有图号不删除", video["n2d-p12-m05"])

    def test_white_check_shared_by_director_and_independent_block(self):
        rid = "n2d-p10-white-check"
        check = resource(rid)["content"]
        self.assertIn("WB06", check)
        self.assertIn(rid, task("N2D-P11-T01")["required_resources"])
        for key, flag in [("N2D-P11-T02", "complex_space")] + [
                (f"N2D-P11-BLOCK-T0{n}", "white_block") for n in range(1, 4)]:
            for value in (False, True):
                with self.subTest(task=key, enabled=value):
                    result = task(key, context={flag: value})
                    self.assertIn(rid, result["required_resources"])
                    items = result["resources"]
                    self.assertEqual([i["content"] for i in items if i["id"] == rid], [check])
                    ids = {i["id"] for i in items}
                    for conditional in ("n2d-p10-m08", "n2d-p10-tpl-white-block"):
                        self.assertEqual(conditional in ids, value)
        root = Path(__file__).resolve().parents[1] / ".agents/skills"
        for skill, flag in [("storyboard-development", "complex_space"),
                            ("scene-blocking-design", "white_block")]:
            entry = (root / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertLess(entry.index("resource " + rid), entry.index("再填 " + flag))
            self.assertNotIn("否则明确记录本场不需要白模", entry)
        self.assertNotIn("文字足够且无辅助图要求时可只做文字设计",
                         resource("n2d-p11-block-m02")["content"])
        for n in range(1, 4):
            for value in (False, True):
                edit = task(f"N2D-P11-EDIT-T0{n}", context={"white_block": value})
                self.assertNotIn(rid, {x["id"] for x in edit["resources"]})

    def test_heading_before_anchor(self):
        text = "## Title\n<!-- A -->\nbody\n### Child\nmore\n## Next\nend\n"
        self.assertEqual(extract(text, "A"), text.split("## Next")[0])

    def test_anchor_before_heading(self):
        text = "<!-- A -->\n## Title\nbody\n## Next\nend\n"
        self.assertEqual(extract(text, "A"), "<!-- A -->\n## Title\nbody\n")

    def test_anchor_before_child_heading_stops_at_next_anchor(self):
        text = (
            "## Task entry\n"
            "### N2D-P10-T01｜First task\n"
            "first body\n"
            "### N2D-P10-T02｜Second task\n"
            "second body\n"
        )
        result = extract(text, "N2D-P10-T01")
        self.assertIn("### N2D-P10-T01", result)
        self.assertIn("first body", result)
        self.assertNotIn("N2D-P10-T02", result)
        self.assertNotIn("Task entry", result)

    def test_fenced_anchor(self):
        text = "```md\n<!-- A -->\n```\n<!-- A -->\n## Real\nbody\n## Next\n"
        self.assertEqual(extract(text, "A"), "<!-- A -->\n## Real\nbody\n")

    def test_missing_and_duplicate(self):
        for text in ("none", "<!-- A -->\n<!-- A -->"):
            with self.assertRaises(ConfigError):
                extract(text, "A")

    def test_skill_task_and_module_anchors_are_markdown_headings(self):
        root = Path(__file__).resolve().parents[1]
        anchor_id = (r"N2D-(?:P\d+-(?:T|M)\d+"
                     r"|P11-(?:ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|DIR)-(?:T|M)\d+"
                     r"|ENTRY-P\d+-T\d+)\b")
        for path in (root / ".agents/skills").rglob("*.md"):
            lines = path.read_text(encoding="utf-8").splitlines()
            fence = None
            for line in lines:
                match = re.match(r"^\s*(`{3,}|~{3,})", line)
                if match:
                    token = match.group(1)
                    if fence is None:
                        fence = token
                    elif token[0] == fence[0] and len(token) >= len(fence):
                        fence = None
                    continue
                if fence is not None:
                    continue
                self.assertNotRegex(line, r"^\s*<!--\s*" + anchor_id, str(path) + ": " + line)
                self.assertNotRegex(line, r"^\s*锚点：\s*`?" + anchor_id, str(path) + ": " + line)

    def test_nested_module_anchors_are_included_only_when_declared(self):
        source = chr(10).join([
            '<!-- N2D-P12-M08 -->', '# Quality module', 'intro',
            '<!-- N2D-P12-CHECK-INPUT -->', '## Input check', 'full input rules',
            '<!-- N2D-P12-CHECK-SEGMENT -->', '## Segment check', 'full segment rules',
            '<!-- N2D-P12-M09 -->', '# Next module', 'not part of M08',
        ])
        default = extract(source, "N2D-P12-M08")
        complete = extract(source, "N2D-P12-M08", include_nested_anchors=True)
        self.assertNotIn("full input rules", default)
        self.assertIn("full input rules", complete)
        self.assertIn("full segment rules", complete)
        self.assertNotIn("Next module", complete)

    def test_horizontal_package_module_boundaries(self):
        packages = ("ACT", "CAM", "BLOCK", "EDIT", "REAL", "MARTIAL", "FANTASY", "DIR")
        for package in packages:
            source = "\n".join([
                f"<!-- N2D-P11-{package}-M01 -->",
                f"## {package} core",
                "core body",
                f"<!-- N2D-P11-{package}-M02 -->",
                f"## {package} next module",
                "next module body",
            ])
            with self.subTest(package=package):
                result = extract(source, f"N2D-P11-{package}-M01", include_nested_anchors=True)
                self.assertIn("core body", result)
                self.assertNotIn("next module body", result)
                self.assertNotIn(f"N2D-P11-{package}-M02", result)

    def test_horizontal_package_task_boundaries(self):
        packages = ("ACT", "CAM", "BLOCK", "EDIT", "REAL", "MARTIAL", "FANTASY", "DIR")
        for package in packages:
            source = "\n".join([
                f"<!-- N2D-P11-{package}-T01 -->",
                f"## {package} design task",
                "task body",
                f"<!-- N2D-P11-{package}-TPL-CHECK -->",
                "### nested task guidance",
                "nested guidance body",
                f"<!-- N2D-P11-{package}-T02 -->",
                f"## {package} review task",
                "next task body",
            ])
            with self.subTest(package=package):
                result = extract(source, f"N2D-P11-{package}-T01", include_nested_anchors=True)
                self.assertIn("task body", result)
                self.assertIn("nested guidance body", result)
                self.assertNotIn("next task body", result)
                self.assertNotIn(f"N2D-P11-{package}-T02", result)

    def test_adjacent_horizontal_packages_stop_at_next_package(self):
        source = "\n".join([
            "<!-- N2D-P11-ACT-M06 -->",
            "## Acting review",
            "acting review body",
            "<!-- N2D-P11-CAM-M01 -->",
            "## Camera core",
            "camera core body",
        ])
        result = extract(source, "N2D-P11-ACT-M06", include_nested_anchors=True)
        self.assertIn("acting review body", result)
        self.assertNotIn("N2D-P11-CAM-M01", result)
        self.assertNotIn("camera core body", result)

    def test_horizontal_and_vertical_anchors_bound_each_other(self):
        horizontal_then_vertical = "\n".join([
            "<!-- N2D-P11-ACT-M01 -->",
            "## Acting core",
            "acting body",
            "<!-- N2D-P11-TPL-STATE -->",
            "### nested state template",
            "state template body",
            "<!-- N2D-P11-M07 -->",
            "## Legacy storyboard module",
            "legacy module body",
        ])
        result = extract(horizontal_then_vertical, "N2D-P11-ACT-M01", include_nested_anchors=True)
        self.assertIn("state template body", result)
        self.assertNotIn("legacy module body", result)

        vertical_then_horizontal = "\n".join([
            "<!-- N2D-P11-M07 -->",
            "## Legacy storyboard module",
            "legacy body",
            "<!-- N2D-P11-EDIT-M01 -->",
            "## Editing core",
            "editing body",
        ])
        result = extract(vertical_then_horizontal, "N2D-P11-M07", include_nested_anchors=True)
        self.assertIn("legacy body", result)
        self.assertNotIn("editing body", result)

    def test_fenced_horizontal_anchor_is_not_a_boundary(self):
        source = "\n".join([
            "<!-- N2D-P11-ACT-M01 -->",
            "## Acting core",
            "acting body",
            "```md",
            "<!-- N2D-P11-ACT-M02 -->",
            "```",
            "body after fenced example",
            "<!-- N2D-P11-ACT-M02 -->",
            "## Next module",
            "next module body",
        ])
        result = extract(source, "N2D-P11-ACT-M01", include_nested_anchors=True)
        self.assertIn("body after fenced example", result)
        self.assertNotIn("next module body", result)

    def test_non_nested_horizontal_extraction_stops_at_nested_anchor(self):
        source = "\n".join([
            "<!-- N2D-P11-ACT-M01 -->",
            "## Acting core",
            "acting body",
            "<!-- N2D-P11-ACT-TPL-EXAMPLE -->",
            "### nested example",
            "nested example body",
            "<!-- N2D-P11-ACT-M02 -->",
            "## Next module",
            "next module body",
        ])
        result = extract(source, "N2D-P11-ACT-M01", include_nested_anchors=False)
        self.assertIn("acting body", result)
        self.assertNotIn("nested example body", result)
        self.assertNotIn("next module body", result)

    def test_legacy_phase_task_and_module_boundaries_remain_supported(self):
        for phase in range(15):
            for kind in ("T", "M"):
                first = f"N2D-P{phase}-{kind}01"
                second = f"N2D-P{phase}-{kind}02"
                source = "\n".join([
                    f"<!-- {first} -->",
                    "## First legacy section",
                    "first body",
                    f"<!-- {second} -->",
                    "## Second legacy section",
                    "second body",
                ])
                with self.subTest(phase=phase, kind=kind):
                    result = extract(source, first, include_nested_anchors=True)
                    self.assertIn("first body", result)
                    self.assertNotIn(second, result)
                    self.assertNotIn("second body", result)

    def test_registered_p11_p12_modules_include_their_internal_templates(self):
        for task_id, context, expected in (
            ("N2D-P11-T01", {}, ("n2d-p11-m01", "N2D-P11-TPL-BEAT")),
            ("N2D-P11-T04", {"storyboard_artifact": False}, ("n2d-p11-m07", "N2D-P11-TPL-SHOT")),
            ("N2D-P12-T01", {"model_adapter": "seedance25"}, ("n2d-p12-m01", "N2D-P12-TPL-MODEL")),
            ("N2D-P12-T02", {"model_adapter": "seedance25"}, ("n2d-p12-m03", "N2D-P12-TPL-WIRING")),
            ("N2D-P12-T03", {"model_adapter": "seedance25"}, ("n2d-p12-m05", "N2D-P12-TPL-VIDEO-7")),
            ("N2D-P12-T04", {"model_adapter": "seedance25", "model_capacity": False,
             "segment_boundaries": False, "reference_mapping": False,
             "seven_section_body": True, "cross_segment_continuity": False, "audio_dialogue_sync": False},
             ("n2d-p12-m08", "N2D-P12-CHECK-INPUT")),
        ):
            with self.subTest(task=task_id, expected=expected[1]):
                loaded = {r["id"]: r["content"] for r in task_with_context(task_id, context=context)["resources"]}
                self.assertIn(expected[0], loaded)
                self.assertIn(expected[1], loaded[expected[0]])
                self.assertGreater(len(loaded[expected[0]]), 200)
    def test_p12_capacity_findings_load_only_relevant_existing_methods(self):
        # T04's initially false flags do not suppress a newly observed hard deficit.
        task_id = "N2D-P12-T04"
        for demand, method, reason in (
            ({"planned_generation_duration_ms": 30001}, "n2d-p12-m02", "MODEL_DURATION_EXCEEDED"),
            ({"reference_counts": {"image": 31}}, "n2d-p12-m03", "MODEL_REFERENCE_COUNT_EXCEEDED"),
            ({"total_references": 51}, "n2d-p12-m03", "MODEL_TOTAL_REFERENCES_EXCEEDED"),
            ({"prompt_characters": 15001}, "n2d-p12-m05", "MODEL_TEXT_LIMIT_EXCEEDED"),
        ):
            with self.subTest(demand=demand):
                context = task_context(task_id, {"model_adapter": "seedance25", "video_requirements": demand})
                before = json.dumps(context, sort_keys=True)
                result = task(task_id, context=context)
                loaded = {r["id"]: r["content"] for r in result["resources"]}
                self.assertEqual(result["capacity_match"]["status"], "unmet")
                self.assertIn(reason, {d["code"] for d in result["capacity_match"]["diagnostics"]})
                self.assertEqual({k for k in loaded if k.startswith("n2d-p12-m")},
                                 {"n2d-p12-m01", method, "n2d-p12-m08", "n2d-p12-m04"})
                self.assertIn("既定模型内的调整与复核", loaded["n2d-p12-m01"])
                self.assertIn("三步复验", loaded["n2d-p12-m08"])
                self.assertEqual(json.dumps(context, sort_keys=True), before)
                self.assertEqual(result["adapter_selection"]["key"], "seedance25")

    def test_p12_duration_repair_uses_generation_plan_without_dispatching_director(self):
        for tid in ("N2D-P12-T01", "N2D-P12-T04", "N2D-P12-T05"):
            with self.subTest(task=tid):
                ctx = task_context(tid, {"video_requirements": {"planned_generation_duration_ms": 30001}})
                before = json.dumps(ctx, sort_keys=True)
                result = task(tid, context=ctx)
                self.assertEqual(result["capacity_match"]["status"], "unmet")
                self.assertEqual(json.dumps(ctx, sort_keys=True), before)
                loaded = {r["id"]: r["content"] for r in result["resources"]}
                self.assertNotIn("n2d-p11-t04", loaded)
                row, = (line for line in loaded["n2d-p12-m01"].splitlines()
                        if line.startswith("|单次生成时长超限|"))
                self.assertIn("generation-segment-planning.md#N2D-P12-M02", row)
                self.assertIn("shot-prompt-design", row)
                self.assertNotIn("N2D-P11-T04", row)
                planning = loaded["n2d-p12-m02"]
                self.assertRegex(planning, r"shot-prompt-design[^。]*重排分组")
                self.assertNotRegex(planning, r"交分镜[^。]*拆段")
                for guard in ("resume_ms", "speech", "protected", "keep_next", "4.5 字/秒", "6 字/秒"):
                    self.assertIn(guard, planning)
                if tid == "N2D-P12-T05":
                    self.assertIn("独审不写稿", loaded["n2d-p12-t05"])

    def test_p12_continuity_sound_and_review_consumers(self):
        def bodies(tid, **options):
            items = task_with_context(tid, options)["resources"]
            self.assertEqual(len(items), len({item["id"] for item in items}))
            return {item["id"]: item["content"] for item in items}

        writing = bodies("N2D-P12-T03")
        for key in ("n2d-p12-m06", "n2d-p12-m07"):
            method = writing[key]
            self.assertIn("generation-segment-planning.md#N2D-P12-M02", method)
            self.assertNotRegex(method, r"无法安全拆分时回")
        sound = writing["n2d-p12-m07"]
        self.assertIn("4.5 字/秒", sound)
        self.assertIn("6 字/秒", sound)
        self.assertEqual(bodies("N2D-P13-T04", segment_audio=True)["n2d-p12-m07"], sound)
        review = bodies("N2D-P12-T05")["n2d-p12-m08"]
        self.assertEqual(bodies("N2D-P14-T04")["n2d-p12-m08"], review)
        self.assertIn("audio-and-dialogue-sync.md#N2D-P12-M07", review)
        self.assertNotIn("ai-production-prompt-development", review)
        self.assertIn("storyboard-director", review)
        for text in (writing["n2d-p12-m05"], sound, review):
            self.assertRegex(text, r"纯旁白[^。]*空镜[^。]*不[^。]*闭口")

    def test_p12_capacity_resources_respect_unknown_missing_and_nonvideo(self):
        task_id = "N2D-P12-T04"
        for model, demand, status, expected in (
            ("seedance25", {}, "not_evaluated", {"n2d-p12-m08", "n2d-p12-m04"}),
            ("seedance25", {"planned_generation_duration_ms": 30000}, "partial", {"n2d-p12-m08", "n2d-p12-m04"}),
        ):
            with self.subTest(status=status):
                result = task_with_context(task_id, {"model_adapter": model, "video_requirements": demand})
                self.assertEqual(result["capacity_match"]["status"], status)
                self.assertEqual({r["id"] for r in result["resources"] if r["id"].startswith("n2d-p12-m")}, expected)
        with self.assertRaises(ConfigError) as error:
            task_with_context(task_id, {"model_adapter": "unregistered",
                                        "video_requirements": {"planned_generation_duration_ms": 90000}})
        self.assertEqual(error.exception.code, "NEEDS_DECISION")
        from production_resources import model_capability
        caps = {**model_capability("seedance25"), "model_key": "synthetic-unknown-text",
                "max_text_characters": None}
        caps["capability_evidence"] = {**caps["capability_evidence"], "max_text_characters": {"status": "unknown"}}
        with patch("production_resources.model_capability", return_value=caps):
            result = task_with_context(task_id, {"model_adapter": caps["model_key"],
                                                "video_requirements": {"prompt_characters": 15001}})
        self.assertEqual(result["capacity_match"]["status"], "unknown")
        self.assertEqual({r["id"] for r in result["resources"] if r["id"].startswith("n2d-p12-m")},
                         {"n2d-p12-m01", "n2d-p12-m08", "n2d-p12-m04"})
        demand = {"model_adapter": "seedance25", "video_requirements": {"planned_generation_duration_ms": 30001}}
        for task_id in ("N2D-P0B-T01", "N2D-P14-T04"):
            original = task_with_context(task_id)
            result = task_with_context(task_id, demand)
            self.assertEqual([r["id"] for r in result["resources"]], [r["id"] for r in original["resources"]])
        self.assertNotIn("capacity_match", task_with_context("N2D-P0B-T01", demand))

    def test_p12_capacity_resources_cover_simultaneous_deficits_and_unsupported_type(self):
        from production_resources import model_capability
        # Synthetic restricted capability only, no alteration to registry facts.
        caps = {**model_capability("seedance25"), "model_key": "synthetic-image-only",
                "reference_types": ["image"], "max_reference_counts": {"image": 30},
                "max_total_references": 30}
        caps["capability_evidence"] = {field: {"status": "user_provided_unverified",
            "recorded_on": "2026-12-17", "note": "Synthetic test fixture only"}
            for field in caps["capability_evidence"]}
        demand = {"model_adapter": caps["model_key"], "video_requirements": {
            "reference_types": ["audio"], "planned_generation_duration_ms": 31000,
            "prompt_characters": 15001}}
        with patch("production_resources.model_capability", return_value=caps):
            result = task_with_context("N2D-P12-T01", demand)
        loaded = [r["id"] for r in result["resources"]]
        self.assertEqual(len(loaded), len(set(loaded)))
        self.assertIn("MODEL_REFERENCE_TYPE_UNSUPPORTED",
                      {d["code"] for d in result["capacity_match"]["diagnostics"]})
        self.assertEqual({k for k in loaded if k.startswith("n2d-p12-m")},
                         {"n2d-p12-m01", "n2d-p12-m02", "n2d-p12-m03", "n2d-p12-m05", "n2d-p12-m08"})
        self.assertNotIn("n2d-p12-m04", loaded)

    def test_p11_standalone_templates_match_assembled_methods(self):
        parent = resource("n2d-p11-m07")["content"]
        for suffix, checks in {
            "shot": ("标点不计", "重叠动作不重复计时", "未知区间", "WHITE-EMPTY", "WHITE-BLOCK"),
            "state": ("接稳未松手", "不得部分应用", "承托面", "落点", "跨场"),
            "space": ("双地标", "真实光源", "遮挡", "未知", "不等于离场"),
        }.items():
            with self.subTest(suffix=suffix):
                standalone = resource("n2d-p11-tpl-" + suffix)["content"]
                self.assertEqual(parent.count(standalone), 1)
                for check in checks:
                    self.assertIn(check, standalone)
        shot = resource("n2d-p11-tpl-shot")["content"]
        headings = re.findall(r"^(\S+?)：", shot.split("```text", 1)[1].split("```", 1)[0], re.M)
        self.assertEqual(headings, "时间预算 叙事任务 摄影 构图 调度 表演与动作 光影 声音 台词 剪辑".split())
        for key, option in (("N2D-P11-T02", "complex_space"), ("N2D-P11-T04", "storyboard_artifact")):
            for enabled in (False, True):
                assembled = {r["id"]: r["content"] for r in task(key, context={option: enabled})["resources"]}
                self.assertEqual(assembled["n2d-p11-m07"], parent)
                self.assertIn("N2D-P11-WORLD-STATE-CONTRACT", assembled[key.lower()])
                self.assertIn("N2D-P11-TPL-STATE", assembled[key.lower()])
        contract = resource("n2d-p11-world-state-contract")["content"]
        for check in ("N2D-P11-M07", "N2D-P11-TPL-STATE", "无确认渠道", "project affected", "原镜"):
            self.assertIn(check, contract)

    def test_registered_p11_templates_are_extracted_and_reachable_from_consumers(self):
        root = Path(__file__).resolve().parents[1]
        resource_registry = index(root, "resource-registry.json", "resources")
        task_registry = index(root, "task-definitions.json", "tasks")
        templates = {
            rid: entry for rid, entry in resource_registry.items()
            if entry.get("anchor", "").startswith("N2D-P11-TPL-")
        }
        self.assertTrue(templates, "P11 template resources must be discoverable from the registry")

        for resource_id, entry in templates.items():
            with self.subTest(template=resource_id):
                source = (root / ".agents" / "skills" / entry["path"]).read_text(encoding="utf-8")
                extracted = resource(resource_id)["content"]
                expected = extract(
                    source,
                    entry["anchor"],
                    include_nested_anchors=entry.get("include_nested_anchors", False),
                )
                self.assertEqual(extracted, expected)
                self.assertIn(entry["anchor"], extracted)
                self.assertGreater(len(extracted.strip()), 40)

                consumers = []
                for task_id, definition in task_registry.items():
                    required = resource_id in definition.get("required_resources", [])
                    conditions = [
                        item["condition"]
                        for item in definition.get("conditional_resources", [])
                        if item.get("resource_id") == resource_id
                    ]
                    if required or conditions:
                        consumers.append((task_id, required, conditions))
                self.assertTrue(consumers, f"{resource_id} has no registered task consumer")

                for task_id, required, conditions in consumers:
                    task_entry = task_registry[task_id]
                    required_closure = set(dependency_order(
                        task_entry.get("required_resources", []),
                        resource_registry,
                        "RESOURCE_NOT_FOUND",
                        "RESOURCE_DEPENDENCY_CYCLE",
                    ))
                    choices = task_with_context(task_id)["optional_context_choices"]
                    off_context = dict.fromkeys(choices, False)
                    off_ids = {item["id"] for item in task_with_context(task_id, off_context)["resources"]}

                    if resource_id in required_closure:
                        # Required resources and their dependency closure remain present
                        # even when the optional condition for this template is disabled.
                        self.assertIn(resource_id, off_ids)
                    elif conditions:
                        # This is the actual negative assertion: it is not guarded by
                        # resource absence, so an accidental conditional inclusion fails.
                        self.assertNotIn(resource_id, off_ids)

                    for condition in conditions:
                        self.assertEqual(condition.get("op"), "eq")
                        key = condition["key"]
                        on_context = dict(off_context)
                        on_context[key] = condition["value"]
                        on_ids = {item["id"] for item in task_with_context(task_id, on_context)["resources"]}
                        self.assertIn(resource_id, on_ids)


    def test_p11_template_disabled_assertion_rejects_unexpected_inclusion(self):
        def assert_disabled_exclusion(resource_id, off_ids, required_closure):
            if resource_id in required_closure:
                self.assertIn(resource_id, off_ids)
            else:
                self.assertNotIn(resource_id, off_ids)

        # A non-inherited template accidentally present while its condition is off
        # must fail the assertion; a legitimate required dependency remains accepted.
        with self.assertRaises(AssertionError):
            assert_disabled_exclusion("n2d-p11-tpl-shot", {"n2d-p11-tpl-shot"}, set())
        assert_disabled_exclusion(
            "n2d-p11-tpl-space",
            {"n2d-p11-tpl-space"},
            {"n2d-p11-tpl-space"},
        )


    def test_p11_p12_nested_templates_are_loaded_with_their_parent_modules(self):
        cases = [
            ("N2D-P11-T04", {"storyboard_artifact": True},
             {"n2d-p11-m08": "N2D-P11-TPL-PANEL"}),
            ("N2D-P12-T01", {"model_adapter": "seedance25"},
             {"n2d-p12-m01": "N2D-P12-TPL-MODEL", "n2d-p12-m02": "N2D-P12-TPL-SEGMENT"}),
            ("N2D-P12-T03", {"model_adapter": "seedance25"},
             {"n2d-p12-m05": "N2D-P12-TPL-VIDEO-7", "n2d-p12-m06": "N2D-P12-TPL-BOUNDARY",
              "n2d-p12-m07": "N2D-P12-TPL-SOUND"}),
        ]
        for task_id, context, expected in cases:
            with self.subTest(task=task_id):
                loaded = {r["id"]: r["content"] for r in task_with_context(task_id, context=context)["resources"]}
                for resource_id, anchor in expected.items():
                    self.assertIn(anchor, loaded[resource_id])
                    self.assertGreater(len(loaded[resource_id]), 200)
        qc = task_with_context("N2D-P12-T04", context={
            "model_capacity": False, "segment_boundaries": False, "reference_mapping": False,
            "seven_section_body": True,
            "cross_segment_continuity": False, "audio_dialogue_sync": False,
        })
        qc_body = {r["id"]: r["content"] for r in qc["resources"]}["n2d-p12-m08"]
        video_template = {r["id"]: r["content"] for r in task_with_context(
            "N2D-P12-T05", context={"model_adapter": "seedance25"})["resources"]}["n2d-p12-m05"]
        for section in ("【画幅风格】", "【场景资产】", "【核心人物】", "【站位声明】",
                        "【时间轴分镜】", "【音效】", "【强制禁止项】"):
            self.assertIn(section, video_template)
        for anchor in ("N2D-P12-CHECK-INPUT", "N2D-P12-CHECK-SEGMENT",
                       "N2D-P12-CHECK-VISUAL", "N2D-P12-CHECK-AUDIO",
                       "N2D-P12-CHECK-ACTION", "N2D-P12-CHECK-DELIVERY",
                       "N2D-P12-QC-GATE", "N2D-P12-QC-RECHECK", "N2D-P12-QC-DIAGNOSE"):
            self.assertIn(anchor, qc_body)
    def test_white_context_repair_and_resume(self):
        import subprocess
        for tid in ("N2D-P10-T04", "N2D-P10-T05"):
            context = task_context(tid)
            del context["standing_white"]
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "context.json"
                def invoke(code):
                    path.write_text(json.dumps(context), encoding="utf-8")
                    proc = subprocess.run([sys.executable, production.__file__, "task", tid, "--context", str(path)],
                                          capture_output=True, encoding="utf-8")
                    self.assertEqual(proc.returncode, code, proc.stderr)
                    return json.loads(proc.stdout)
                diag, = invoke(1)["diagnostics"]
                self.assertEqual(diag["code"], "CONTEXT_REQUIRED")
                self.assertEqual(diag["field"], "context.standing_white")
                self.assertIn("N2D-P10-WHITE-CHECK", diag["requirement_source"])
                self.assertIn(tid, diag["required_method"])
                self.assertNotIn("storyboard_artifact", diag["required_method"])
                for flag in (True, False):
                    context["standing_white"] = flag
                    ids = {row["id"] for row in invoke(0)["result"]["resources"]}
                    self.assertIn("n2d-p10-white-check", ids)
                    self.assertEqual("n2d-p10-tpl-white-block" in ids, flag)

    def test_unknown_context_key_rejected_and_missing_optional_is_unknown(self):
        with self.assertRaises(ConfigError) as error:
            task("N2D-P11-T05", context={"unregistered_extra_key": 1})
        self.assertEqual(error.exception.code, "INVALID_TASK_CONTEXT")
        result = task("N2D-P11-T05", context={})
        self.assertEqual(result["warnings"][0]["code"], "OPTIONAL_CONTEXT_UNKNOWN")
        self.assertEqual(result["context_evaluations"][0]["status"], "unknown")
        self.assertFalse(result["context_evaluations"][0]["value"])

    def test_conditions(self):
        self.assertTrue(condition({"op": "eq", "key": "mode", "value": "r2v"}, {"mode": "r2v"}))
        self.assertFalse(condition({"op": "exists", "key": "mode"}, {}))
        self.assertTrue(condition({"op": "in", "key": "mode", "values": ["r2v"]}, {"mode": "r2v"}))
        with self.assertRaises(ConfigError):
            condition({"op": "eq", "key": "mode", "value": "r2v"}, {})

    def test_registered_p0(self):
        for i in range(1, 6):
            result = task(f"N2D-P0B-T{i:02d}")
            bodies = {item["id"]: item["content"] for item in result["resources"]}
            self.assertIn(f"N2D-P0B-T{i:02d}", bodies[f"n2d-p0b-t{i:02d}"])

    def test_recursive_dependencies(self):
        entries = {"a": {"dependencies": ["b", "c"]}, "b": {"dependencies": ["c"]}, "c": {}}
        self.assertEqual(dependency_order(["a"], entries, "MISSING", "CYCLE"), ["c", "b", "a"])
        entries["c"]["dependencies"] = ["a"]
        with self.assertRaises(ConfigError):
            dependency_order(["a"], entries, "MISSING", "CYCLE")
        with self.assertRaises(ConfigError) as missing:
            dependency_order(["unknown"], entries, "MISSING", "CYCLE")
        self.assertEqual(missing.exception.code, "MISSING")
        for malformed in (None, "b", {}, [None], [1]):
            entries = {"a": {"dependencies": malformed}}
            with self.subTest(dependencies=malformed):
                with self.assertRaises(ConfigError) as invalid:
                    dependency_order(["a"], entries, "MISSING", "CYCLE")
                self.assertEqual(invalid.exception.code, "INVALID_DEPENDENCIES")

    def test_p0_exact_task_section(self):
        for i in range(1, 6):
            key = f"N2D-P0B-T{i:02d}"
            result = task(key)
            bodies = {item["id"]: item["content"] for item in result["resources"]}
            content = bodies[f"n2d-p0b-t{i:02d}"]
            self.assertIn(key, content)
            self.assertEqual(content.count("### N2D-P0B-T"), 1)
            self.assertEqual(result["dependency_order"],
                             [f"N2D-P0B-T{j:02d}" for j in range(1, i)])
            expected = [f"n2d-p0b-t{i:02d}"]
            self.assertEqual(result["required_resources"], expected)
            actual_expected = ["production-delivery-contract"] + (["video-model-reference"] if i == 2 else []) + expected
            self.assertEqual([r["id"] for r in result["resources"]], actual_expected)
            if i == 2:
                for token in ("production_spec.video_model", "seedance25-v1", "authorization_id",
                              "decision_id", "建项不问选模"):
                    self.assertIn(token, bodies["video-model-reference"])
                self.assertIn("NEEDS_DECISION", bodies["video-model-reference"])
                self.assertNotIn("adapter_selection", result)

    def test_p10_actual_resource_selection(self):
        def selected(number, context=None):
            result = task_with_context(f"N2D-P10-T{number:02d}", context=context)
            return {r["id"] for r in result["resources"]}
        self.assertNotIn("n2d-p10-m06", selected(1))
        self.assertIn("n2d-p10-m06", selected(1, {"continuity_review": True}))
        self.assertTrue({"n2d-p10-m09", "n2d-p10-m03", "style-fit", "style-translation"} <= selected(2))
        for board in ("char-4", "char-8"):
            ids = selected(3, {"character_board": board, "identity_master_state": "planned", "group_board": False, "appearance_variant": False})
            self.assertIn("n2d-p10-tpl-" + board, ids)
            self.assertIn("n2d-p10-tpl-char-4", ids)
            if board == "char-4":
                self.assertNotIn("n2d-p10-tpl-char-8", ids)
            self.assertNotIn("n2d-p10-tpl-group-3", ids)
        self.assertNotIn("n2d-p10-m10", ids)
        variant_ids = selected(3, {"character_board": board, "identity_master_state": "planned", "group_board": False, "appearance_variant": True})
        self.assertIn("n2d-p10-m10", variant_ids)
        base = task_context("N2D-P10-T04")
        ids = selected(4, base)
        self.assertFalse(any("-tpl-" in x for x in ids))
        self.assertNotIn("n2d-p10-m08", ids)
        ids = selected(4, {**base, "scene_five": True})
        self.assertTrue({"n2d-p10-m08", "n2d-p10-tpl-scene-5"} <= ids)
        self.assertIn("n2d-p10-m10", selected(4, {**base, "derivative_variants": True}))
        for context, expected in (
            ({"character_board": "char-4"}, {"m02", "m09", "tpl-char-4"}),
            ({"group_board": True}, {"m02", "m09", "m06", "tpl-group-3"}),
            ({"scene_master": True}, {"m04", "tpl-scene-master"}),
            ({"scene_five": True}, {"m04", "m08", "tpl-scene-5"}),
            ({"empty_white": True}, {"m04", "m08", "tpl-white-empty"}),
            ({"prop_single": True}, {"m05", "tpl-prop-1"}),
            ({"prop_four": True}, {"m05", "tpl-prop-4"}),
            ({"static_vfx": True}, {"m05", "m06"}),
        ):
            with self.subTest(context=context):
                ids = selected(5, context)
                self.assertTrue({"n2d-p10-" + x for x in expected} <= ids)
                self.assertNotIn("n2d-p10-tpl-white-block", ids)
                self.assertEqual({x for x in ids if "-tpl-" in x},
                                 {"n2d-p10-" + x for x in expected if x.startswith("tpl-")})
        with self.assertRaises(ConfigError):
            selected(5, {"static_vfx": "true"})

    def test_p10_missing_decisions_block_assembly(self):
        for task_id in ("N2D-P10-T01", "N2D-P10-T03", "N2D-P10-T04", "N2D-P10-T05"):
            with self.subTest(task=task_id):
                with self.assertRaises(ConfigError) as error:
                    task(task_id, context={})
                self.assertEqual(error.exception.code, "CONTEXT_REQUIRED")

    def test_p12_p13_p14_task_and_module_registration(self):
        expected = {"P12": (5, 8), "P13": (4, 4), "P14": (5, 5)}
        root = Path(__file__).resolve().parents[1]
        task_registry = index(root, "task-definitions.json", "tasks")
        resource_registry = index(root, "resource-registry.json", "resources")
        for phase, (task_count, module_count) in expected.items():
            task_ids = [f"N2D-{phase}-T{i:02d}" for i in range(1, task_count + 1)]
            module_ids = [f"n2d-{phase.lower()}-m{i:02d}" for i in range(1, module_count + 1)]
            for task_id in task_ids:
                self.assertIn(task_id, task_registry)
                result = task_with_context(task_id)
                self.assertEqual(result["phase"], phase)
                task_resource = f"n2d-{phase.lower()}-t{int(task_id[-2:]):02d}"
                loaded = next(item for item in result["resources"] if item["id"] == task_resource)
                self.assertIn(task_id, loaded["content"])
            for resource_id in module_ids:
                self.assertIn(resource_id, resource_registry)
                loaded = resource(resource_id)
                self.assertIn(resource_registry[resource_id]["anchor"], loaded["content"])

    def test_p11_horizontal_routing_resources_are_registered_and_resolvable(self):
        root = Path(__file__).resolve().parents[1]
        registry = index(root, "resource-registry.json", "resources")
        for resource_id, anchor in (
            ("p11-horizontal-routing", "N2D-P11-HORIZONTAL-ROUTING"),
            ("p11-horizontal-call-contract", "N2D-P11-HORIZONTAL-CALL-CONTRACT"),
        ):
            with self.subTest(resource=resource_id):
                self.assertIn(resource_id, registry)
                loaded = resource(resource_id)
                self.assertIn(anchor, loaded["content"])
                self.assertEqual(registry[resource_id]["anchor"], anchor)

    def test_p11_t04_storyboard_artifact_condition_loads_registered_m08(self):
        root = Path(__file__).resolve().parents[1]
        resource_registry = index(root, "resource-registry.json", "resources")
        registered = resource_registry["n2d-p11-m08"]

        enabled = task("N2D-P11-T04", context={"storyboard_artifact": True})
        enabled_resources = {item["id"]: item["content"] for item in enabled["resources"]}
        self.assertIn("n2d-p11-m08", enabled_resources)
        self.assertIn(registered["anchor"], enabled_resources["n2d-p11-m08"])
        self.assertGreater(len(enabled_resources["n2d-p11-m08"]), 200)

        disabled = task("N2D-P11-T04", context={"storyboard_artifact": False})
        disabled_ids = {item["id"] for item in disabled["resources"]}
        self.assertNotIn("n2d-p11-m08", disabled_ids)

        with self.assertRaises(ConfigError) as error:
            task("N2D-P11-T04", context={})
        self.assertEqual(error.exception.code, "NEEDS_DECISION")

    def test_c_resource_assembly(self):
        def ids(key, context=None):
            return {r["id"] for r in task_with_context(key, context=context)["resources"]}
        self.assertNotIn("n2d-p10-m10", ids("N2D-P10-T03", {"character_board": "char-4", "group_board": False, "appearance_variant": False}))
        self.assertIn("n2d-p10-m10", ids("N2D-P10-T03", {"character_board": "char-4", "group_board": False, "appearance_variant": True}))
        self.assertNotIn("n2d-p10-m10", ids("N2D-P10-T05"))
        self.assertIn("n2d-p10-m10", ids("N2D-P10-T05", {"appearance_variant": True}))
        self.assertNotIn("n2d-p10-m10", ids("N2D-P10-T05"))
        self.assertIn("n2d-p10-m10", ids("N2D-P10-T05", {"appearance_variant": True}))
        self.assertIn("n2d-p11-m07", ids("N2D-P11-T02", {"complex_space": False}))
        self.assertIn("n2d-p10-m08", ids("N2D-P11-T02", {"complex_space": True}))
        self.assertIn("n2d-p10-tpl-white-block", ids("N2D-P11-T02", {"complex_space": True}))
        self.assertNotIn("n2d-p10-m08", ids("N2D-P11-T02", {"complex_space": False}))
        self.assertIn("style-fit", ids("N2D-P11-T03", {"real_action": False, "martial_action": False, "fantasy_action": False, "style_fit": True}))
        self.assertIn("n2d-p11-m08", ids("N2D-P11-T04", {"storyboard_artifact": True}))
        self.assertNotIn("n2d-p11-m08", ids("N2D-P11-T04", {"storyboard_artifact": False}))
        for task_id in ("N2D-P11-T02", "N2D-P11-T03", "N2D-P11-T04"):
            with self.subTest(task=task_id):
                with self.assertRaises(ConfigError) as error:
                    task(task_id, context={})
                self.assertEqual(error.exception.code, "NEEDS_DECISION" if task_id == "N2D-P11-T04" else "CONTEXT_REQUIRED")
        for key in ("N2D-P12-T01", "N2D-P14-T04"):
            self.assertEqual(task(key, context={"model_adapter": "seedance25"})["adapter_selection"]["status"], "registered")
        self.assertIn("n2d-p12-m05", ids("N2D-P14-T04"))
        self.assertIn("n2d-p12-m07", ids("N2D-P13-T04", {"segment_audio": True}))
        self.assertIn("n2d-p13-m03", ids("N2D-P13-T04", {"music_cue": True}))
        self.assertNotIn("n2d-p13-m03", ids("N2D-P13-T04"))
        base = task_context("N2D-P10-T04")
        scene = ids("N2D-P10-T04", {**base, "scene_master": True})
        prop = ids("N2D-P10-T04", {**base, "prop_single": True})
        self.assertIn("n2d-p10-m04", scene)
        self.assertNotIn("n2d-p10-m05", scene)
        self.assertIn("n2d-p10-m05", prop)
        self.assertNotIn("n2d-p10-m04", prop)

    def test_scene_prop_resource_condition_combinations(self):
        from itertools import product
        keys = ("scene_master", "scene_five", "prop_single", "prop_four",
                "empty_white", "static_vfx", "complex_space", "continuity_review")
        for values in product((False, True), repeat=len(keys)):
            context = dict(zip(keys, values))
            ids = {r["id"] for r in task_with_context("N2D-P10-T04", context=context)["resources"]}
            with self.subTest(context=context):
                self.assertEqual("n2d-p10-m04" in ids, any(context[k] for k in ("scene_master", "scene_five", "empty_white", "complex_space")))
                self.assertEqual("n2d-p10-m05" in ids, any(context[k] for k in ("prop_single", "prop_four", "static_vfx")))
                self.assertEqual("n2d-p10-m06" in ids, context["static_vfx"] or context["continuity_review"])
                self.assertEqual("n2d-p10-m08" in ids, any(context[k] for k in ("scene_five", "empty_white", "complex_space")))

    def test_design_objects_without_fixed_templates(self):
        base = task_context("N2D-P10-T04")
        cases = [
            ({}, set()),
            ({"scene_design": True}, {"n2d-p10-m04"}),
            ({"prop_design": True}, {"n2d-p10-m05"}),
            ({"complex_space": True}, {"n2d-p10-m04", "n2d-p10-m08"}),
            ({"scene_design": True, "prop_design": True},
             {"n2d-p10-m04", "n2d-p10-m05"}),
            ({"scene_design": False, "prop_design": False}, set()),
        ]
        methods = {"n2d-p10-m04", "n2d-p10-m05", "n2d-p10-m08"}
        for choices, expected in cases:
            with self.subTest(choices=choices):
                loaded = {r["id"]: r["content"] for r in task_with_context(
                    "N2D-P10-T04", context={**base, **choices})["resources"]}
                self.assertEqual(methods & loaded.keys(), expected)
                self.assertFalse(any(k.startswith("n2d-p10-tpl-") for k in loaded))
                if "n2d-p10-m04" in expected:
                    self.assertIn("唯一固定方向基准", loaded["n2d-p10-m04"])
                if "n2d-p10-m05" in expected:
                    self.assertIn("部件连接", loaded["n2d-p10-m05"])

    def test_state_variant_and_identity_master_assembly(self):
        base = dict(scene_master=False, scene_five=False, prop_single=False,
                    prop_four=False, empty_white=False)
        for task_id, context in (("N2D-P10-T04", base), ("N2D-P10-T05", task_context("N2D-P10-T05"))):
            for enabled in (False, True):
                loaded = {r["id"] for r in task_with_context(task_id, context={
                    **context, "state_variant": enabled})["resources"]}
                self.assertEqual("n2d-p10-m06" in loaded, enabled)
        for task_id, context in (("N2D-P10-T03", {"group_board": False, "appearance_variant": False}),
                                 ("N2D-P10-T05", task_context("N2D-P10-T05"))):
            for state in ("planned", "existing"):
                loaded = {r["id"] for r in task_with_context(task_id, context={
                    **context, "character_board": "char-8",
                    "identity_master_state": state})["resources"]}
                self.assertIn("n2d-p10-tpl-char-8", loaded)
                self.assertEqual("n2d-p10-tpl-char-4" in loaded, state == "planned")
                self.assertNotIn("n2d-p10-white-fixed", loaded)

    def test_model_capability_field_evidence_contract(self):
        from production_resources import model_capability, _validate_capability_evidence

        seed = model_capability("seedance25")
        happy = model_capability("happywan")
        self.assertEqual(seed["max_text_characters"], 15000)
        self.assertEqual(seed["capability_evidence"]["max_text_characters"]["status"], "user_confirmed")
        self.assertEqual(seed["capability_evidence"]["max_duration_seconds"]["status"], "vendor_published")
        self.assertEqual(seed["capability_evidence"]["max_reference_counts"]["status"], "vendor_published")
        self.assertEqual(seed["capability_evidence"]["max_total_references"]["status"], "derived")
        self.assertEqual(seed["max_total_references"], 50)
        self.assertEqual(
            seed["capability_evidence"]["max_total_references"]["derived_from"],
            ["max_reference_counts.image", "max_reference_counts.video", "max_reference_counts.audio"],
        )
        for field in ("reference_types", "max_reference_counts", "max_duration_seconds",
                      "max_total_references", "max_text_characters"):
            self.assertEqual(happy["capability_evidence"][field]["status"], "user_provided_unverified")
        self.assertIsNone(happy["evidence_url"])
        self.assertIsNone(happy["verified_on"])

        unknown = json.loads(json.dumps(happy))
        unknown["max_duration_seconds"] = None
        unknown["capability_evidence"]["max_duration_seconds"] = {
            "status": "unknown", "note": "当前没有可用证据。"
        }
        _validate_capability_evidence(unknown)
        from production_video import validate_model_capacity
        unknown_limits = json.loads(json.dumps(unknown))
        unknown_limits["reference_types"] = None
        unknown_limits["max_reference_counts"] = None
        unknown_limits["max_total_references"] = None
        unknown_limits["capability_evidence"]["max_total_references"] = {
            "status": "unknown", "note": "尚无证据。"
        }
        unknown_limits["capability_evidence"]["reference_types"] = {
            "status": "unknown", "note": "尚无证据。"
        }
        unknown_limits["capability_evidence"]["max_reference_counts"] = {
            "status": "unknown", "note": "尚无证据。"
        }
        _validate_capability_evidence(unknown_limits)
        diagnostics = validate_model_capacity(
            {"planned_generation_duration_ms": 10000,
             "reference_plan": [{"media_type": "image"}]},
            unknown_limits,
        )
        codes = {item["code"] for item in diagnostics}
        self.assertIn("MODEL_REFERENCE_TYPES_UNKNOWN", codes)
        self.assertIn("MODEL_DURATION_LIMIT_UNKNOWN", codes)
        self.assertIn("MODEL_TOTAL_REFERENCE_LIMIT_UNKNOWN", codes)
        self.assertNotIn("MODEL_REFERENCE_TYPE_UNSUPPORTED", codes)

        invalid = json.loads(json.dumps(seed))
        invalid["capability_evidence"]["max_duration_seconds"]["status"] = "unknown"
        with self.assertRaises(ConfigError) as error:
            _validate_capability_evidence(invalid)
        self.assertEqual(error.exception.code, "UNKNOWN_MODEL_CAPABILITY_HAS_VALUE")

        invalid = json.loads(json.dumps(seed))
        del invalid["capability_evidence"]["max_text_characters"]
        with self.assertRaises(ConfigError) as error:
            _validate_capability_evidence(invalid)
        self.assertEqual(error.exception.code, "INVALID_MODEL_EVIDENCE")

        invalid = json.loads(json.dumps(seed))
        invalid["capability_evidence"]["max_total_references"]["derived_from"] = []
        with self.assertRaises(ConfigError) as error:
            _validate_capability_evidence(invalid)
        self.assertEqual(error.exception.code, "MODEL_DERIVATION_REQUIRED")

        invalid = json.loads(json.dumps(seed))
        invalid["capability_evidence"]["max_text_characters"]["status"] = "vendor_published"
        with self.assertRaises(ConfigError) as error:
            _validate_capability_evidence(invalid)
        self.assertEqual(error.exception.code, "MODEL_EVIDENCE_SOURCE_REQUIRED")

        invalid = json.loads(json.dumps(seed))
        invalid["max_total_references"] = 49
        with self.assertRaises(ConfigError) as error:
            _validate_capability_evidence(invalid)
        self.assertEqual(error.exception.code, "MODEL_DERIVATION_VALUE_MISMATCH")

    def test_model_capability_resolution(self):
        for task_id in ("N2D-P12-T01", "N2D-P12-T02", "N2D-P12-T03",
                        "N2D-P12-T04", "N2D-P12-T05", "N2D-P14-T04"):
            with self.subTest(task=task_id):
                result = task_with_context(task_id, context={"model_adapter": "seedance25"})
                self.assertEqual(result["adapter_selection"]["status"], "registered")
                caps = result["adapter_selection"]["capabilities"]
                self.assertEqual(caps["max_duration_seconds"], 30)
                self.assertEqual(caps["max_reference_counts"], {"image": 30, "video": 10, "audio": 10})
                self.assertEqual(caps["max_text_characters"], 15000)
                self.assertIn("用户明确确认", caps["source_note"])
                bodies = {r["id"]: r["content"] for r in result["resources"]}
                self.assertNotIn("n2d-p12-adapter-seedance25", bodies)
            for key in ("example-model", None):
                with self.subTest(task=task_id, key=key), self.assertRaises(ConfigError) as error:
                    task_with_context(task_id, context={"model_adapter": key})
                self.assertEqual(error.exception.code, "NEEDS_DECISION")
            with self.assertRaises(ConfigError):
                task(task_id, context={"model_adapter": 42})

    def test_all_registered_video_tasks_inherit_project_model(self):
        from production_resources import model_capability
        project = {"production_project_id": "demo", "production_spec": {"video_model": {
            "model_key": "seedance25", "source": "confirmed", "decision_id": "D-VIDEO-MODEL"}}}
        decisions = [{"decision_id": "D-VIDEO-MODEL", "key": "video_model",
                      "value": {"model_key": "seedance25", "source": "confirmed"},
                      "scope": {"project": "demo"}, "source": "user",
                      "evidence": "用户确认使用 seedance25", "decided_at": "2026-12-20T00:00:00Z",
                      "revision": "1"}]
        for task_id in ("N2D-P12-T01", "N2D-P12-T02", "N2D-P12-T03",
                        "N2D-P12-T04", "N2D-P12-T05", "N2D-P14-T04"):
            with self.subTest(task_id=task_id):
                context = task_context(task_id, {"model_capacity": True} if task_id == "N2D-P12-T04" else {})
                context.pop("model_adapter", None)
                result = task(task_id, context=context, project_config=project, decisions=decisions)
                self.assertEqual(result["adapter_selection"]["capabilities"], model_capability("seedance25"))
                self.assertEqual(result["adapter_selection"]["sources"],
                                 [{"source": "project_confirmed", "key": "seedance25"}])
                ids = {r["id"] for r in result["resources"]}
                self.assertTrue({"video-model-reference", "video-model-cli"} <= ids)

    def test_registered_models_share_methods_and_differ_in_capacity(self):
        from production_resources import model_capability
        from production_video import validate_model_capacity
        seed = model_capability("seedance25")
        happy = model_capability("happywan")
        for task_id in ("N2D-P12-T01", "N2D-P12-T02", "N2D-P12-T03",
                        "N2D-P12-T04", "N2D-P12-T05", "N2D-P14-T04"):
            extra = {"model_capacity": True} if task_id == "N2D-P12-T04" else {}
            a = task_with_context(task_id, context={"model_adapter": "seedance25", **extra})
            b = task_with_context(task_id, context={"model_adapter": "happywan", **extra})
            self.assertEqual(a["resources"], b["resources"])
            self.assertIn("n2d-p12-m01", {r["id"] for r in b["resources"]})
            self.assertEqual(a["adapter_selection"]["capabilities"], seed)
            self.assertEqual(b["adapter_selection"]["capabilities"], happy)
            self.assertEqual(happy["max_text_characters"], 25000)
            self.assertIsNone(happy["evidence_url"])
            self.assertIsNone(happy["verified_on"])
        for caps, duration, images, expected in (
            (seed, 30000, 30, set()),
            (seed, 35000, 40, {"MODEL_DURATION_EXCEEDED", "MODEL_REFERENCE_COUNT_EXCEEDED"}),
            (happy, 35000, 40, set()),
            (happy, 45000, 50, set()),
            (happy, 45001, 51, {"MODEL_DURATION_EXCEEDED", "MODEL_REFERENCE_COUNT_EXCEEDED"}),
        ):
            segment = {"planned_generation_duration_ms": duration,
                       "reference_plan": [{"media_type": "image"} for _ in range(images)]}
            self.assertEqual({d["code"] for d in validate_model_capacity(segment, caps)}, expected)
        segment = {"planned_generation_duration_ms": 45000,
                   "reference_plan": [{"media_type": kind} for kind, count in
                                      (("image", 50), ("video", 10), ("audio", 10))
                                      for _ in range(count)]}
        self.assertEqual(validate_model_capacity(segment, happy), [])
        segment["reference_plan"].append({"media_type": "audio"})
        self.assertEqual({d["code"] for d in validate_model_capacity(segment, happy)},
                         {"MODEL_TOTAL_REFERENCES_EXCEEDED", "MODEL_REFERENCE_COUNT_EXCEEDED"})

    def test_p12_previsualization_module_is_always_required(self):
        ids = {item["id"] for item in task_with_context("N2D-P12-T02")["resources"]}
        self.assertIn("n2d-p12-m04", ids)
        with self.assertRaises(ConfigError) as error:
            task_with_context("N2D-P12-T02", {"storyboard_previsualization": False})
        self.assertEqual(error.exception.code, "INVALID_TASK_CONTEXT")
        for task_id in ("N2D-P12-T04", "N2D-P12-T05"):
            ids = {item["id"] for item in task_with_context(task_id)["resources"]}
            self.assertIn("n2d-p12-m04", ids)

    def test_p12_diagnostic_routes_require_explicit_object_decisions(self):
        choices = {
            "model_capacity": "n2d-p12-m01",
            "segment_boundaries": "n2d-p12-m02",
            "reference_mapping": "n2d-p12-m03",
            "seven_section_body": "n2d-p12-m05",
            "cross_segment_continuity": "n2d-p12-m06",
            "audio_dialogue_sync": "n2d-p12-m07",
        }
        with self.assertRaises(ConfigError) as error:
            task("N2D-P12-T04", context={})
        self.assertEqual(error.exception.code, "CONTEXT_REQUIRED")
        base = task_context("N2D-P12-T04")
        for key, resource_id in choices.items():
            with self.subTest(trigger=key):
                enabled = {item["id"] for item in task_with_context(
                    "N2D-P12-T04", context={**base, key: True})["resources"]}
                disabled = {item["id"] for item in task_with_context(
                    "N2D-P12-T04", context=base)["resources"]}
                self.assertIn(resource_id, enabled)
                self.assertNotIn(resource_id, disabled)

    def test_p12_delivery_always_reads_unique_seven_section_template(self):
        ids = {item["id"] for item in task_with_context("N2D-P12-T05")["resources"]}
        self.assertIn("n2d-p12-m05", ids)
        self.assertIn("n2d-p12-m08", ids)
    def test_p13_music_subtasks_require_explicit_decisions(self):
        choices = {"music_search", "original_music_prompt"}
        with self.assertRaises(ConfigError) as error:
            task("N2D-P13-T03", context={})
        self.assertEqual(error.exception.code, "CONTEXT_REQUIRED")
        for key in choices:
            with self.assertRaises(ConfigError) as missing:
                task("N2D-P13-T03", context={key: False})
            self.assertEqual(missing.exception.code, "CONTEXT_REQUIRED")
        for search, original in itertools.product((False, True), repeat=2):
            ctx = {"music_search": search, "original_music_prompt": original}
            with self.subTest(context=ctx):
                texts = {r["id"]: r["content"] for r in task("N2D-P13-T03", context=ctx)["resources"]}
                music = texts["n2d-p13-m03"]
                for term in ("不造空 Cue", "含单段", "同时提供中英文检索关键词及筛选条件、独立原创音乐文字提示词",
                             "已批准曲目", "授权状态与剪辑方式", "完整交付不得用开关省略任一项"):
                    self.assertIn(term, music)
                self.assertNotRegex(music, r"不要求同时|第\s*7\.4\s*节")

    def test_p13_editing_cross_stage_resources_fail_closed(self):
        for ctx in ({}, {"segment_audio": True}, {"music_cue": False}):
            with self.assertRaises(ConfigError) as error:
                task("N2D-P13-T04", context=ctx)
            self.assertEqual(error.exception.code, "CONTEXT_REQUIRED")
        for segment, cue in itertools.product((False, True), repeat=2):
            ctx = {"segment_audio": segment, "music_cue": cue}
            with self.subTest(context=ctx):
                texts = {r["id"]: r["content"] for r in task("N2D-P13-T04", context=ctx)["resources"]}
                self.assertEqual("n2d-p12-m07" in texts, segment)
                self.assertEqual("n2d-p13-m03" in texts, cue)
                self.assertIn("朗读原文：", texts["n2d-p13-m02"])
                self.assertIn("声音验收及未验证事项", texts["n2d-p13-m04"])

    def test_p14_quality_review_reuses_p12_single_source(self):
        result = task_with_context("N2D-P14-T04")
        ids = {item["id"] for item in result["resources"]}
        self.assertIn("n2d-p14-m04", ids)
        self.assertIn("n2d-p12-m08", ids)
        self.assertEqual(task("N2D-P13-T01")["dependencies"], ["N2D-P10-T03"])
        self.assertEqual(task("N2D-P14-T01")["dependencies"], ["N2D-P13-T04"])

    def test_all_registered_task_resource_references_resolve(self):
        root = Path(__file__).resolve().parents[1]
        task_registry = index(root, "task-definitions.json", "tasks")
        resource_registry = index(root, "resource-registry.json", "resources")
        for task_id, definition in task_registry.items():
            for resource_id in definition.get("required_resources", []):
                self.assertIn(resource_id, resource_registry, task_id)
            for item in definition.get("conditional_resources", []):
                self.assertIn(item["resource_id"], resource_registry, task_id)

    def test_p12_p13_p14_task_routes_match_module_responsibilities(self):
        routes = {
            "N2D-P12-T01": {"n2d-p12-m01", "n2d-p12-m02"},
            "N2D-P12-T02": {"n2d-p12-m03"},
            "N2D-P12-T03": {"n2d-p12-m05", "n2d-p12-m06", "n2d-p12-m07"},
            "N2D-P12-T04": {"n2d-p12-m08"},
            "N2D-P12-T05": {"n2d-p12-m05", "n2d-p12-m08"},
            "N2D-P13-T01": {"n2d-p13-m01"},
            "N2D-P13-T02": {"n2d-p13-m02"},
            "N2D-P13-T03": {"n2d-p13-m03"},
            "N2D-P13-T04": {"n2d-p13-m04"},
            "N2D-P14-T01": {"n2d-p14-m01"},
            "N2D-P14-T02": {"n2d-p14-m02"},
            "N2D-P14-T03": {"n2d-p14-m03"},
            "N2D-P14-T04": {"n2d-p14-m04", "n2d-p12-m08"},
            "N2D-P14-T05": {"n2d-p14-m05"},
        }
        for task_id, expected in routes.items():
            actual = {item["id"] for item in task_with_context(task_id)["resources"]}
            self.assertTrue(expected <= actual, task_id)

    def test_p14_review_scope_and_professional_sources(self):
        tid = "N2D-P14-T03"
        for target in ("image", "video", "audio", "all"):
            ctx = {"review_target": target, "model_adapter": "seedance25"}
            with self.subTest(target=target):
                texts = {r["id"]: r["content"] for r in task(tid, context=ctx)["resources"]}
                for kind, key in (("image", "n2d-p10-m08"), ("video", "n2d-p12-m03"), ("audio", "n2d-p13-m03")):
                    self.assertEqual(key in texts, target in ("all", kind))
                for term in ("single", "separate", "fused", "取声范围", "独立取出", "辅助平面图不能自动替代"):
                    self.assertIn(term, texts["n2d-p14-m03"])
        with self.assertRaises(ConfigError) as bad:
            task(tid, context={"review_target": "bad"})
        self.assertEqual(bad.exception.code, "INVALID_CONTEXT")
        for task_id, context in ((tid, {"review_target": "video"}), ("N2D-P14-T04", {})):
            with self.assertRaises(ConfigError) as missing:
                task(task_id, context=context)
            self.assertEqual(missing.exception.code, "NEEDS_DECISION")
        review = {r["id"]: r["content"] for r in task_with_context("N2D-P14-T04")["resources"]}
        for key in ("n2d-p12-m08", "n2d-p12-m04", "n2d-p13-m03"):
            self.assertEqual(review[key], resource(key)["content"])
        for term in ("终稿人工预演不得挂入模型槽", "听者反应", "发声窗不足", "中英文检索", "独立原创文字"):
            self.assertIn(term, review["n2d-p14-m04"])

    def test_p14_delivery_module_contains_source_and_execution_contract(self):
        delivery = resource("n2d-p14-m05")["content"]
        self.assertIn("可维护源稿", delivery)
        self.assertIn("独立执行稿", delivery)
        self.assertIn("临时输出", delivery)
        self.assertIn("不部分覆盖", delivery)
        review = resource("n2d-p14-m04")["content"]
        self.assertIn("视频提示词审查", review)
        self.assertIn("跨阶段声音与剪辑终审", review)

    def test_workflow_navigation_lists_complete_task_ranges(self):
        root = Path(__file__).resolve().parents[1]
        anchors = (root / ".agents/skills/storyboard-director/references/production-workflow-anchors.md").read_text(encoding="utf-8")
        for phase, last in (("P12", 5), ("P13", 4), ("P14", 5)):
            self.assertIn(f"N2D-{phase}-T01—T{last:02d}", anchors)

    def test_p14_entry_does_not_require_p9_phase_acceptance(self):
        root = Path(__file__).resolve().parents[1]
        skill = (root / ".agents/skills/ai-production-prompt-development/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("P0-B确认的可用只读剧本", skill)
        self.assertIn("不擅自修改正式剧本", skill)
        self.assertNotIn("P9", skill)
        self.assertNotIn("READY_FOR_HANDOFF", skill)


    def test_act_tasks_are_registered_independently_with_complete_module_anchors(self):
        root = Path(__file__).resolve().parents[1]
        task_registry = index(root, "task-definitions.json", "tasks")
        resource_registry = index(root, "resource-registry.json", "resources")
        for number in range(1, 4):
            task_id = f"N2D-P11-ACT-T{number:02d}"
            resource_id = f"n2d-p11-act-t{number:02d}"
            self.assertIn(task_id, task_registry)
            definition = task_registry[task_id]
            self.assertEqual(definition["phase"], "P11")
            self.assertEqual(definition["entry"], "N2D-ENTRY-P11-ACT")
            self.assertEqual(definition["dependencies"], [])
            self.assertIn(resource_id, definition["required_resources"])
            self.assertIn("n2d-p11-act-m01", definition["required_resources"])
            self.assertIn("n2d-p11-act-m06", definition["required_resources"])
            assembled = task(task_id)
            ids = {item["id"] for item in assembled["resources"]}
            self.assertTrue({resource_id, "n2d-p11-act-m01", "n2d-p11-act-m06"} <= ids)
            self.assertEqual("n2d-p11-professional-review-evidence" in ids, number >= 2)
            task_body = next(item["content"] for item in assembled["resources"] if item["id"] == resource_id)
            self.assertTrue(has_anchor(task_body, task_id))
            self.assertNotIn(f"N2D-P11-ACT-T{number + 1:02d}", task_body) if number < 3 else None
        for number in range(1, 7):
            resource_id = f"n2d-p11-act-m{number:02d}"
            self.assertIn(resource_id, resource_registry)
            body = resource(resource_id)["content"]
            self.assertTrue(has_anchor(body, f"N2D-P11-ACT-M{number:02d}"))
            self.assertGreater(len(body), 500)

    def test_act_entry_slices_and_delivery_match_actual_consumers(self):
        root = Path(__file__).resolve().parents[1] / ".agents/skills/acting-performance-design"
        skill = (root / "SKILL.md").read_text(encoding="utf-8")
        delivery = (root / "references/templates-and-review.md").read_text(encoding="utf-8")
        self.assertEqual(resource("n2d-p11-act-m06")["content"], delivery)
        self.assertEqual(resource("p11-act-entry")["content"],
                         skill[skill.index("# N2D-ENTRY-P11-ACT"):].split("\n## ", 1)[0] + "\n")
        for number, criteria in enumerate((
            ("剧本定位", "场稿", "可见"),
            ("诊断只读", "明确授权", "复验"),
            ("只读", "独立登记", "未验"),
        ), 1):
            tid = f"N2D-P11-ACT-T{number:02d}"
            rid = tid.lower()
            expected = skill[skill.index("## " + tid):].split("\n## ", 1)[0] + "\n"
            self.assertEqual(resource(rid)["content"], expected)
            for criterion in criteria:
                self.assertIn(criterion, "".join(expected.split()))
            result = task(tid)
            for key, body in ((rid, expected), ("n2d-p11-act-m06", delivery)):
                self.assertEqual([r["content"] for r in result["resources"] if r["id"] == key], [body])
            if number == 1:
                for complex_space in (False, True):
                    scene = task("N2D-P11-T02", context={"complex_space": complex_space})
                    self.assertEqual([r["content"] for r in scene["resources"] if r["id"] == rid], [expected])

    def test_act_dialogue_and_emotion_keep_decision_boundaries(self):
        for suffix, filename, criteria in (
            ("m03", "dialogue-and-reaction.md", (
                "说话人.*逐字保留.*标点.*复拼必须与原文一致", "内心声不能.*旁人听到",
                "沉默不补词", "此前知情依据.*最早.*辨清姓名后才可.*已知来者可先准备",
                "评估.*消化.*无外显.*保持", "听者不做说话人口型.*画外.*只接连续性",
                "抢话.*原文.*关键词.*不添.*吞字", "并行动作不重复计时", "不删词",
            )),
            ("m04", "emotion-and-choreography.md", (
                "高压对峙.*通读", "触发.*初反.*掩饰.*泄露.*控制变化.*余韵",
                "突发冲击.*延迟消化.*克制到底.*反复控制.*喜悦.*反差",
                "重叠区间只计一次.*转身另留时间.*急答不强插留白",
                "非对抗演武.*实际交锋", "支撑脚.*眼神.*头颈.*躯干.*四肢",
                "旋转.*轴.*支撑.*方向.*角度.*速度.*出口朝向.*间距",
                "未换手.*仍由角色右手持灯.*不重举", "切镜.*不重置余态",
            )),
        ):
            path = Path(__file__).resolve().parents[1] / ".agents/skills/acting-performance-design/references"
            body = resource("n2d-p11-act-" + suffix)["content"]
            self.assertEqual(body, (path / filename).read_text(encoding="utf-8"))
            text = "".join(body.split())
            for pattern in (*criteria, "未测只报预算", "镜内不足交.*storyboard-development",
                            "诊断与独审只读原稿.*另登记证据.*明确授权修订必读",
                            "更新版本.*projectaffected.*邻镜.*复验后返回原任务"):
                with self.subTest(method=suffix, criterion=pattern):
                    self.assertRegex(text, pattern)


    def test_act_conditional_resources_have_trigger_and_nontrigger_paths(self):
        cases = {
            "character_profile": "n2d-p11-act-m02",
            "dialogue_or_listening": "n2d-p11-act-m03",
            "emotional_arc_or_choreography": "n2d-p11-act-m04",
            "facs_detail": "n2d-p11-act-m05",
            "world_state": "n2d-p11-world-state-contract",
            "cross_professional_review": "n2d-p11-professional-review-contract",
            "crowd_behavior": "n2d-p11-block-m04",
            "beat_template": "n2d-p11-tpl-beat",
            "shot_template": "n2d-p11-tpl-shot",
            "state_template": "n2d-p11-tpl-state",
            "space_template": "n2d-p11-tpl-space",
            "camera_focus": "n2d-p11-cam-m03",
            "camera_movement": "n2d-p11-cam-m04",
        }
        for number in range(1, 4):
            task_id = f"N2D-P11-ACT-T{number:02d}"
            for key, resource_id in cases.items():
                with self.subTest(task=task_id, condition=key):
                    off = {item["id"] for item in task(task_id, context={key: False})["resources"]}
                    on = {item["id"] for item in task(task_id, context={key: True})["resources"]}
                    self.assertNotIn(resource_id, off)
                    self.assertIn(resource_id, on)
        with self.assertRaises(ConfigError) as error:
            task("N2D-P11-ACT-T01", context={"facs_detail": "yes"})
        self.assertEqual(error.exception.code, "INVALID_CONTEXT")

    def test_act_facs_trigger_keeps_reference_navigation_distinct_from_complete_sources(self):
        for number in range(1, 4):
            task_id = f"N2D-P11-ACT-T{number:02d}"
            choices = task(task_id)["optional_context_choices"]
            off_context = dict.fromkeys(choices, False)
            off_ids = {item["id"] for item in task(task_id, context=off_context)["resources"]}
            on_context = dict(off_context)
            on_context["facs_detail"] = True
            on_ids = {item["id"] for item in task(task_id, context=on_context)["resources"]}
            self.assertNotIn("n2d-p11-act-m05", off_ids)
            self.assertIn("n2d-p11-act-m05", on_ids)

        facs = resource("n2d-p11-act-m05")["content"]
        for target in ("facs-au-dictionary.md#N2D-P11-ACT-AU-DICTIONARY",
                       "facs-emotion-recipes.md#N2D-P11-ACT-EMOTION-RECIPES"):
            self.assertIn(target, facs)
        compact = "".join(facs.split())
        self.assertRegex(compact, r"逐(?:码|项)核对.{0,20}兼容")
        self.assertRegex(compact, r"禁止.{0,10}AU编号.{0,30}强度.{0,30}分析表.{0,15}投喂")

    def test_act_facial_lookup_content_and_unknown_conditions(self):
        keys = ("facs_detail", "au_dictionary_lookup", "emotion_recipe_lookup")
        ids = ("n2d-p11-act-m05", "n2d-p11-act-au-dictionary", "n2d-p11-act-emotion-recipes")
        root = Path(__file__).resolve().parents[1] / ".agents/skills"
        sources = {}
        for rid in ids:
            item = resource(rid)
            sources[rid] = (root / item["path"]).read_text(encoding="utf-8")
            self.assertTrue(sources[rid].strip())
            self.assertEqual(item["content"], sources[rid])
        for number in range(1, 4):
            tid = f"N2D-P11-ACT-T{number:02d}"
            defaults = dict.fromkeys(task(tid)["optional_context_choices"], False)
            for values in itertools.product((True, False, None), repeat=3):
                with self.subTest(task=tid, values=values):
                    context = {**defaults, **dict(zip(keys, values))}
                    result = task(tid, context={k: v for k, v in context.items() if v is not None})
                    expected = [rid for rid, value in zip(ids, values) if value]
                    actual = [r for r in result["resources"] if r["id"] in ids]
                    self.assertEqual([r["id"] for r in actual], expected)
                    for item in actual:
                        self.assertEqual(item["content"], sources[item["id"]])
                    missing = sorted(k for k, v in context.items() if v is None)
                    self.assertEqual([(w["key"], w["code"]) for w in result["warnings"]],
                                     [(k, "OPTIONAL_CONTEXT_UNKNOWN") for k in missing])

    def test_act_au_dictionary_is_registered_and_conditionally_assembled(self):
        root = Path(__file__).resolve().parents[1]
        registry = index(root, "resource-registry.json", "resources")
        task_registry = index(root, "task-definitions.json", "tasks")
        rid = "n2d-p11-act-au-dictionary"
        path = "acting-performance-design/references/facs-au-dictionary.md"
        self.assertIn(rid, registry)
        entry = registry[rid]
        self.assertEqual(entry["path"], path)
        self.assertEqual(entry["anchor"], "N2D-P11-ACT-AU-DICTIONARY")
        self.assertEqual(entry["kind"], "markdown")
        self.assertFalse(entry.get("dependencies"))
        self.assertEqual(sum(item["path"] == path for item in registry.values()), 1)
        self.assertEqual(sum(item.get("anchor") == "N2D-P11-ACT-AU-DICTIONARY"
                             for item in registry.values()), 1)

        source = (root / ".agents" / "skills" / path).read_text(encoding="utf-8")
        extracted = extract(source, "N2D-P11-ACT-AU-DICTIONARY")
        loaded = resource(rid, root=root)
        self.assertEqual(loaded["content"], extracted)
        self.assertIn("## 一、上半脸", loaded["content"])
        self.assertIn("## 五、易混 AU 对照", loaded["content"])
        self.assertNotIn("来源与许可记录", loaded["content"])
        self.assertNotIn("MIT License", loaded["content"])
        self.assertNotIn("lixiaoxiao9888-create", loaded["content"])
        self.assertNotIn("Copyright (c)", loaded["content"])

        for number in range(1, 4):
            task_id = f"N2D-P11-ACT-T{number:02d}"
            definition = task_registry[task_id]
            self.assertEqual(definition["optional_context_choices"]["au_dictionary_lookup"],
                             [True, False])
            matches = [item for item in definition["conditional_resources"]
                       if item["resource_id"] == rid]
            self.assertEqual(len(matches), 1)
            self.assertEqual(matches[0]["condition"],
                             {"op": "eq", "key": "au_dictionary_lookup",
                              "value": True, "optional": True})

            default_ids = [item["id"] for item in task(task_id)["resources"]]
            false_ids = [item["id"] for item in task(
                task_id, context={"au_dictionary_lookup": False})["resources"]]
            true_ids = [item["id"] for item in task(
                task_id, context={"au_dictionary_lookup": True})["resources"]]
            self.assertNotIn(rid, default_ids)
            self.assertNotIn(rid, false_ids)
            self.assertEqual(true_ids.count(rid), 1)

            # AU lookup is independent from the FACS detail trigger in both directions.
            facs_only = {item["id"] for item in task(
                task_id, context={"facs_detail": True,
                                  "au_dictionary_lookup": False})["resources"]}
            au_only = {item["id"] for item in task(
                task_id, context={"facs_detail": False,
                                  "au_dictionary_lookup": True})["resources"]}
            self.assertIn("n2d-p11-act-m05", facs_only)
            self.assertNotIn(rid, facs_only)
            self.assertNotIn("n2d-p11-act-m05", au_only)
            self.assertIn(rid, au_only)

            with self.assertRaises(ConfigError) as error:
                task(task_id, context={"au_dictionary_lookup": "true"})
            self.assertEqual(error.exception.code, "INVALID_CONTEXT")

    def test_act_crowd_resource_loads_its_declared_shared_dependencies(self):
        ids = {item["id"] for item in task(
            "N2D-P11-ACT-T01", context={"crowd_behavior": True})["resources"]}
        self.assertTrue({
            "n2d-p11-block-m04", "n2d-p11-block-m01", "n2d-p11-block-m03",
            "n2d-p11-cam-m01", "n2d-p11-cam-m02", "n2d-p11-cam-m05",
            "n2d-p11-world-state-contract", "n2d-p11-m07",
            "n2d-p11-tpl-state", "n2d-p11-tpl-space",
        } <= ids)

    def test_act_tasks_do_not_change_vertical_p11_task_chain(self):
        root = Path(__file__).resolve().parents[1]
        vertical = index(root, "task-definitions.json", "tasks")
        vertical_p11 = [key for key in vertical if re.fullmatch(r"N2D-P11-T\d{2}", key)]
        self.assertEqual([f"N2D-P11-T{i:02d}" for i in range(1, 6)], vertical_p11)
        self.assertTrue(all(f"N2D-P11-ACT-T{i:02d}" in vertical for i in range(1, 4)))

    def test_act_resource_fail_closed_for_missing_or_invalid_dependencies_and_anchors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry_dir = root / '.agents/skills/storyboard-director/references'
            registry_dir.mkdir(parents=True)
            source = root / 'act.md'
            registry_path = registry_dir / 'resource-registry.json'

            def write_source(lines):
                source.write_text(chr(10).join(lines) + chr(10), encoding='utf-8')

            def write_registry(resources):
                registry_path.write_text(
                    json.dumps({'schema_version': 1, 'resources': resources}),
                    encoding='utf-8',
                )

            base = {
                'id': 'n2d-p11-act-m01', 'path': 'act.md', 'kind': 'markdown',
                'version': '1', 'anchor': 'N2D-P11-ACT-M01',
            }
            write_source(['<!-- N2D-P11-ACT-M01 -->', '# Core', 'body'])
            write_registry([base])
            self.assertIn('body', resource('n2d-p11-act-m01', root=root)['content'])

            write_source(['# Core', 'body'])
            with self.assertRaises(ConfigError) as missing_anchor:
                resource('n2d-p11-act-m01', root=root)
            self.assertEqual(missing_anchor.exception.code, 'ANCHOR_MISSING')

            write_source(['<!-- N2D-P11-ACT-M01 -->', '# Core',
                          '<!-- N2D-P11-ACT-M01 -->', '# Duplicate'])
            with self.assertRaises(ConfigError) as duplicate_anchor:
                resource('n2d-p11-act-m01', root=root)
            self.assertEqual(duplicate_anchor.exception.code, 'ANCHOR_AMBIGUOUS')

            write_registry([{**base, 'dependencies': ['missing-resource']}])
            with self.assertRaises(ConfigError) as missing_dependency:
                resource('n2d-p11-act-m01', root=root)
            self.assertEqual(missing_dependency.exception.code, 'RESOURCE_NOT_FOUND')

            write_registry([{**base, 'dependencies': ['n2d-p11-act-m01']}])
            with self.assertRaises(ConfigError) as dependency_cycle:
                resource('n2d-p11-act-m01', root=root)
            self.assertEqual(dependency_cycle.exception.code, 'RESOURCE_DEPENDENCY_CYCLE')

    def test_cam_tasks_are_registered_independently_with_complete_module_anchors(self):
        root = Path(__file__).resolve().parents[1]
        task_registry = index(root, "task-definitions.json", "tasks")
        resource_registry = index(root, "resource-registry.json", "resources")
        for number in range(1, 4):
            task_id = f"N2D-P11-CAM-T{number:02d}"
            resource_id = f"n2d-p11-cam-t{number:02d}"
            self.assertIn(task_id, task_registry)
            definition = task_registry[task_id]
            self.assertEqual(definition["phase"], "P11")
            self.assertEqual(definition["entry"], "N2D-ENTRY-P11-CAM")
            self.assertEqual(definition["dependencies"], [])
            self.assertIn(resource_id, definition["required_resources"])
            self.assertIn("n2d-p11-cam-m01", definition["required_resources"])
            self.assertIn("n2d-p11-cam-m07", definition["required_resources"])
            assembled = task_with_context(task_id)
            ids = {item["id"] for item in assembled["resources"]}
            self.assertTrue({resource_id, "n2d-p11-cam-m01", "n2d-p11-cam-m07", "n2d-p11-tpl-shot"} <= ids)
            task_body = next(item["content"] for item in assembled["resources"] if item["id"] == resource_id)
            self.assertTrue(has_anchor(task_body, task_id))
            self.assertNotIn(f"N2D-P11-CAM-T{number + 1:02d}", task_body) if number < 3 else None
        for number in range(1, 8):
            resource_id = f"n2d-p11-cam-m{number:02d}"
            self.assertIn(resource_id, resource_registry)
            body = resource(resource_id)["content"]
            self.assertTrue(has_anchor(body, f"N2D-P11-CAM-M{number:02d}"))
            self.assertGreater(len(body), 500)

    def test_camera_framing_and_light_have_independent_triggers(self):
        folder = Path(__file__).resolve().parents[1] / ".agents/skills/cinematography-design/references"
        modules = {1: "camera-core", 2: "camera-geometry-and-axis",
                   5: "composition-and-framing", 6: "lighting-color-and-texture"}
        expected = {f"n2d-p11-cam-m{i:02d}": (folder / (name + ".md")).read_text(encoding="utf-8")
                    for i, name in modules.items()}

        def check(rows, numbers):
            ids = [f"n2d-p11-cam-m{i:02d}" for i in numbers]
            self.assertEqual([(r["id"], r["content"]) for r in rows if r["id"] in expected],
                             [(key, expected[key]) for key in ids])

        for number, order in ((5, [1, 2, 5]), (6, [1, 6])):
            single = resource(f"n2d-p11-cam-m{number:02d}")
            check(single["resolved_dependencies"] + [single], order)
        for number, framing, light in itertools.product(range(1, 4), (False, True), (False, True)):
            context = {"composition_and_framing": framing, "lighting_color_and_texture": light}
            with self.subTest(task=number, context=context):
                rows = task(f"N2D-P11-CAM-T{number:02d}", context=context)["resources"]
                check(rows, [1] + ([2, 5] if framing else []) + ([6] if light else []))

    def test_camera_optics_and_movement_are_directional_dependencies(self):
        folder = Path(__file__).resolve().parents[1] / ".agents/skills/cinematography-design/references"
        names = ("camera-geometry-and-axis", "optics-and-focus", "camera-movement")
        expected = [(f"n2d-p11-cam-m{i:02d}", (folder / (name + ".md")).read_text(encoding="utf-8"))
                    for i, name in enumerate(names, 2)]
        keys = dict(expected)

        def check(rows, count):
            self.assertEqual([(r["id"], r["content"]) for r in rows if r["id"] in keys], expected[:count])

        for count in (2, 3):
            single = resource(expected[count - 1][0])
            check(single["resolved_dependencies"] + [single], count)
        for number, optics, movement in itertools.product(range(1, 4), (False, True), (False, True)):
            context = {"optics_and_focus": optics, "camera_movement": movement}
            with self.subTest(task=number, context=context):
                result = task(f"N2D-P11-CAM-T{number:02d}", context=context)
                check(result["resources"], 3 if movement else 2 if optics else 0)

    def test_camera_geometry_dependency_order_and_payload_through_indirect_routes(self):
        root = Path(__file__).resolve().parents[1] / ".agents/skills/cinematography-design/references"
        core = "n2d-p11-cam-m01"
        geometry = "n2d-p11-cam-m02"
        dependencies = [core, "n2d-p11-world-state-contract", "n2d-p11-m07",
                        "n2d-p11-tpl-state", "n2d-p11-tpl-space"]
        single = resource(geometry)
        self.assertEqual([r["id"] for r in single["resolved_dependencies"]], dependencies)
        chain = dependencies + [geometry]
        expected = {key: resource(key)["content"] for key in chain}
        expected[core] = (root / "camera-core.md").read_text(encoding="utf-8")
        expected[geometry] = (root / "camera-geometry-and-axis.md").read_text(encoding="utf-8")
        for number in range(1, 4):
            name = f"N2D-P11-CAM-T{number:02d}"
            for key in ("camera_geometry", "optics_and_focus", "camera_movement",
                        "composition_and_framing", "spatial_layout", "crowd_behavior"):
                with self.subTest(task=name, trigger=key):
                    rows = task(name, context={key: True})["resources"]
                    self.assertEqual([(r["id"], r["content"]) for r in rows if r["id"] in chain],
                                     [(k, expected[k]) for k in chain])
            light = task(name, context={"lighting_color_and_texture": True})
            self.assertNotIn(geometry, [r["id"] for r in light["resources"]])

    def test_cam_conditional_resources_have_trigger_and_nontrigger_paths(self):
        cases = {
            "camera_geometry": "n2d-p11-cam-m02",
            "optics_and_focus": "n2d-p11-cam-m03",
            "camera_movement": "n2d-p11-cam-m04",
            "composition_and_framing": "n2d-p11-cam-m05",
            "lighting_color_and_texture": "n2d-p11-cam-m06",
            "world_state": "n2d-p11-world-state-contract",
            "spatial_layout": "n2d-p11-block-m02",
            "crowd_behavior": "n2d-p11-block-m04",
            "cross_professional_review": "n2d-p11-professional-review-contract",
            "space_template": "n2d-p11-tpl-space",
            "world_state_space": "n2d-p11-tpl-state",
            "storyboard_previsualization": "n2d-p11-tpl-panel",
            "upstream_recovery": "n2d-p11-professional-review-contract",
        }
        root = Path(__file__).resolve().parents[1]
        definitions = index(root, "task-definitions.json", "tasks")
        folder = root / ".agents/skills/cinematography-design/references"
        methods = {f"n2d-p11-cam-m{i:02d}": (folder / (name + ".md")).read_text(encoding="utf-8")
                   for i, name in enumerate(("camera-core", "camera-geometry-and-axis", "optics-and-focus",
                                             "camera-movement", "composition-and-framing",
                                             "lighting-color-and-texture", "templates-and-review"), 1)}
        for number in range(1, 4):
            task_id = f"N2D-P11-CAM-T{number:02d}"
            self.assertEqual(set(definitions[task_id]["optional_context_choices"]), set(cases))
            for key, resource_id in cases.items():
                with self.subTest(task=task_id, condition=key):
                    off = {item["id"] for item in task_with_context(task_id, {key: False})["resources"]}
                    rows = task_with_context(task_id, {key: True})["resources"]
                    on = [row["id"] for row in rows]
                    self.assertNotIn(resource_id, off)
                    self.assertIn(resource_id, on)
                    self.assertEqual(len(on), len(set(on)))
                    for row in rows:
                        if row["id"] in methods:
                            self.assertEqual(row["content"], methods[row["id"]])
                    if key == "camera_movement":
                        expected = [f"n2d-p11-cam-m{i:02d}" for i in range(1, 5)]
                        self.assertEqual([item for item in on if item in expected], expected)
        with self.assertRaises(ConfigError) as error:
            task("N2D-P11-CAM-T01", context={"camera_geometry": "yes"})
        self.assertEqual(error.exception.code, "INVALID_CONTEXT")

    def test_scene_review_requires_more_than_a_narrative_entry(self):
        key = "director_narrative_review"
        for flag in (None, False, True):
            result = task("N2D-P11-T05", context={} if flag is None else {key: flag})
            parts = {item["id"]: item["content"] for item in result["resources"]}
            self.assertEqual("n2d-p11-dir-t03" in parts, flag is True)
            self.assertEqual([w["key"] for w in result["warnings"]], [key] if flag is None else [])
            self.assertNotIn("n2d-p11-dir-m10", parts)
            if flag is True:
                self.assertEqual(parts["n2d-p11-dir-t03"], resource("n2d-p11-dir-t03")["content"])
            review = parts["n2d-p11-m09"]
            self.assertIn("resource n2d-p11-professional-review-contract", review)
            self.assertIn("director-narrative-design/references/narrative-review-and-cases.md#N2D-P11-DIR-M10", review)
            domains = re.findall(r"^\| \*\*(\d+)\.", review, re.M)
            self.assertEqual(domains, list("123456789"))
            panel = next(line for line in review.splitlines() if "8. 面板与映射" in line)
            self.assertIn("并集", panel)
            self.assertIn("每格", panel)
            self.assertNotIn("逐格 `source_refs` 覆盖全部", review)
        with self.assertRaises(ConfigError) as caught:
            task("N2D-P11-T05", context={"cross_professional_review": True})
        self.assertEqual(caught.exception.code, "INVALID_TASK_CONTEXT")

    def test_audience_information_review_loads_method_and_preserves_read_only_boundary(self):
        flags = dict.fromkeys(("perspective", "dramatic_beats", "audience_tension", "narrative_time_space",
                               "visual_rhetoric", "genre_medium", "vo_os"), False)
        for trigger in ({}, {"cross_professional_review": True}, {"upstream_recovery": True}):
            result = task("N2D-P11-DIR-T03", context=dict(flags, audience_information=True, **trigger))
            parts = {item["id"]: item["content"] for item in result["resources"]}
            for suffix in ("m02", "m03", "m10"):
                rid = "n2d-p11-dir-" + suffix
                self.assertEqual(parts[rid], resource(rid)["content"])
            full = "n2d-p11-professional-review-contract"
            self.assertEqual(full in parts, bool(trigger))
            if trigger:
                self.assertIn("director-narrative-design/references/narrative-review-and-cases.md#N2D-P11-DIR-M10",
                              parts[full])
                self.assertEqual(parts[full], resource(full)["content"])
                contract = parts[full]
                self.assertIn("调用 `director-narrative-design`", contract)
                self.assertIn("project affected", contract)
                self.assertNotIn("使用前自检", contract)
                self.assertIn("只读", contract)
                self.assertIn(parts["n2d-p11-professional-review-evidence"], contract)

    def test_cam_review_evidence_is_required_and_full_collaboration_is_conditional(self):
        evidence_id = "n2d-p11-professional-review-evidence"
        review_id = "n2d-p11-professional-review-contract"
        for number in (2, 3):
            task_id = f"N2D-P11-CAM-T{number:02d}"
            for context in ({}, {"cross_professional_review": False}):
                result = task(task_id, context=context)
                ids = [item["id"] for item in result["resources"]]
                self.assertEqual(ids.count(evidence_id), 1)
                self.assertNotIn(review_id, ids)
                self.assertEqual(result["dependencies"], [])
            result = task(task_id, context={"cross_professional_review": True})
            ids = [item["id"] for item in result["resources"]]
            self.assertEqual(ids.count(evidence_id), 1)
            self.assertEqual(ids.count(review_id), 1)
            self.assertEqual(result["resources"][[item["id"] for item in result["resources"]].index(review_id)]["content"],
                             resource(review_id)["content"])
            recovered = task(task_id, context={"upstream_recovery": True})
            recovered_ids = [item["id"] for item in recovered["resources"]]
            self.assertIn(review_id, recovered_ids)
            self.assertNotIn("workflow-anchors", recovered_ids)
        for invalid in (1, "true"):
            with self.assertRaises(ConfigError) as error:
                task("N2D-P11-CAM-T02", context={"cross_professional_review": invalid})
            self.assertEqual(error.exception.code, "INVALID_CONTEXT")
        design_ids = [item["id"] for item in task("N2D-P11-CAM-T01")["resources"]]
        self.assertNotIn(evidence_id, design_ids)
        self.assertNotIn(review_id, design_ids)

    def test_cam_crowd_resource_loads_its_declared_shared_dependencies(self):
        ids = {item["id"] for item in task(
            "N2D-P11-CAM-T01", context={"crowd_behavior": True})["resources"]}
        self.assertTrue({
            "n2d-p11-block-m04", "n2d-p11-block-m01", "n2d-p11-block-m03",
            "n2d-p11-cam-m01", "n2d-p11-cam-m02", "n2d-p11-cam-m05",
            "n2d-p11-world-state-contract", "n2d-p11-m07",
            "n2d-p11-tpl-state", "n2d-p11-tpl-space",
        } <= ids)

    def test_cam_tasks_do_not_change_vertical_p11_task_chain(self):
        root = Path(__file__).resolve().parents[1]
        vertical = index(root, "task-definitions.json", "tasks")
        vertical_p11 = [key for key in vertical if re.fullmatch(r"N2D-P11-T\d{2}", key)]
        self.assertEqual([f"N2D-P11-T{i:02d}" for i in range(1, 6)], vertical_p11)
        self.assertTrue(all(f"N2D-P11-CAM-T{i:02d}" in vertical for i in range(1, 4)))

    def test_cam_resource_fail_closed_for_missing_or_invalid_dependencies_and_anchors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry_dir = root / '.agents/skills/storyboard-director/references'
            registry_dir.mkdir(parents=True)
            source = root / 'cam.md'
            registry_path = registry_dir / 'resource-registry.json'

            def write_source(lines):
                source.write_text(chr(10).join(lines) + chr(10), encoding='utf-8')

            def write_registry(resources):
                registry_path.write_text(
                    json.dumps({'schema_version': 1, 'resources': resources}),
                    encoding='utf-8',
                )

            base = {
                'id': 'n2d-p11-cam-m01', 'path': 'cam.md', 'kind': 'markdown',
                'version': '1', 'anchor': 'N2D-P11-CAM-M01',
            }
            write_source(['<!-- N2D-P11-CAM-M01 -->', '# Core', 'body'])
            write_registry([base])
            self.assertIn('body', resource('n2d-p11-cam-m01', root=root)['content'])

            write_source(['# Core', 'body'])
            with self.assertRaises(ConfigError) as missing_anchor:
                resource('n2d-p11-cam-m01', root=root)
            self.assertEqual(missing_anchor.exception.code, 'ANCHOR_MISSING')

            write_source(['<!-- N2D-P11-CAM-M01 -->', '# Core',
                          '<!-- N2D-P11-CAM-M01 -->', '# Duplicate'])
            with self.assertRaises(ConfigError) as duplicate_anchor:
                resource('n2d-p11-cam-m01', root=root)
            self.assertEqual(duplicate_anchor.exception.code, 'ANCHOR_AMBIGUOUS')

            write_registry([{**base, 'dependencies': ['missing-resource']}])
            with self.assertRaises(ConfigError) as missing_dependency:
                resource('n2d-p11-cam-m01', root=root)
            self.assertEqual(missing_dependency.exception.code, 'RESOURCE_NOT_FOUND')

            write_registry([{**base, 'dependencies': ['n2d-p11-cam-m01']}])
            with self.assertRaises(ConfigError) as dependency_cycle:
                resource('n2d-p11-cam-m01', root=root)
            self.assertEqual(dependency_cycle.exception.code, 'RESOURCE_DEPENDENCY_CYCLE')

    def test_cam_compound_conditions_and_previsualization(self):
        for number in range(1, 4):
            task_id = f"N2D-P11-CAM-T{number:02d}"
            for context, expected in (
                ({"camera_geometry": True, "lighting_color_and_texture": True},
                 {"n2d-p11-cam-m02", "n2d-p11-cam-m06"}),
                ({"camera_movement": True, "composition_and_framing": True,
                  "optics_and_focus": True},
                 {"n2d-p11-cam-m02", "n2d-p11-cam-m03", "n2d-p11-cam-m04", "n2d-p11-cam-m05"}),
                ({"storyboard_previsualization": True},
                 {"n2d-p11-m08", "n2d-p11-tpl-panel"}),
                ({"world_state_space": True},
                 {"n2d-p11-world-state-contract", "n2d-p11-m07",
                  "n2d-p11-tpl-state", "n2d-p11-tpl-space"}),
            ):
                with self.subTest(task=task_id, context=context):
                    result = task_with_context(task_id, context)
                    ids = [item["id"] for item in result["resources"]]
                    self.assertTrue(expected <= set(ids))
                    self.assertEqual(len(ids), len(set(ids)))
            for key, absent in (
                ("storyboard_previsualization", {"n2d-p11-m08", "n2d-p11-tpl-panel"}),
                ("world_state_space", {"n2d-p11-world-state-contract", "n2d-p11-tpl-space"}),
            ):
                ids = {item["id"] for item in task_with_context(task_id, {key: False})["resources"]}
                self.assertFalse(ids & absent)

    def test_cam_collaboration_does_not_execute_other_professional_tasks(self):
        for number in range(1, 4):
            result = task(f"N2D-P11-CAM-T{number:02d}", context={
                "spatial_layout": True, "crowd_behavior": True,
                "cross_professional_review": True,
            })
            ids = {item["id"] for item in result["resources"]}
            self.assertTrue({"n2d-p11-block-m02", "n2d-p11-block-m04",
                             "n2d-p11-professional-review-contract"} <= ids)
            self.assertFalse(any(re.fullmatch(r"n2d-p11-(block|act|real|martial|fantasy|edit)-t[0-9]+", x)
                                 for x in ids))
            self.assertEqual(result["dependencies"], [])


    def test_block_independent_tasks_and_complete_modules(self):
        for n in range(1, 4):
            task_id = f"N2D-P11-BLOCK-T{n:02d}"
            result = task(task_id)
            ids = {x["id"] for x in result["resources"]}
            self.assertEqual(result["dependencies"], [])
            self.assertTrue({task_id.lower(), "n2d-p11-block-m01",
                             "n2d-p11-block-m07", "n2d-p11-world-state-contract",
                             "n2d-p11-m07", "n2d-p11-tpl-state", "n2d-p11-tpl-space"} <= ids)
            self.assertEqual("n2d-p11-block-m06" in ids, n in (1, 3))
            self.assertEqual("n2d-p11-m09" in ids, n in (2, 3))
            self.assertTrue(has_anchor(resource(task_id.lower())["content"], task_id))
            if n < 3:
                self.assertFalse(has_anchor(resource(task_id.lower())["content"], f"N2D-P11-BLOCK-T{n+1:02d}"))
        for n in range(1, 8):
            rid = f"n2d-p11-block-m{n:02d}"
            body = resource(rid)["content"]
            self.assertTrue(has_anchor(body, rid.upper()))
            self.assertGreater(len(body), 500)

    def test_block_conditional_assembly_and_inherited_dependencies(self):
        cases = {
            "spatial_layout": {"n2d-p11-block-m02"},
            "relationship_geometry": {"n2d-p11-block-m03", "n2d-p11-block-m02"},
            "crowd_behavior": {"n2d-p11-block-m04", "n2d-p11-block-m03"},
            "prop_interaction": {"n2d-p11-block-m05"},
            "spatial_continuity": {"n2d-p11-block-m06"},
            "white_block": {"n2d-p10-m08", "n2d-p10-tpl-white-block"},
            "camera_geometry": {"n2d-p11-cam-m02"},
            "camera_composition": {"n2d-p11-cam-m05"},
            "acting_dialogue": {"n2d-p11-act-m01", "n2d-p11-act-m03"},
            "acting_emotion": {"n2d-p11-act-m01", "n2d-p11-act-m04"},
            "cross_professional_review": {"n2d-p11-professional-review-contract"},
            "upstream_recovery": {"n2d-p11-professional-review-contract"},
            "director_review": {"n2d-p11-m09"},
            "beat_template": {"n2d-p11-tpl-beat"},
            "shot_template": {"n2d-p11-tpl-shot"},
            "storyboard_previsualization": {"n2d-p11-m08", "n2d-p11-tpl-panel"},
            "segment_boundary": {"n2d-p11-block-m06", "n2d-p12-m06", "n2d-p12-tpl-boundary"},
        }
        folder = Path(__file__).resolve().parents[1] / ".agents/skills/scene-blocking-design/references"
        files = ("core", "spatial-layout-and-paths", "power-geometry-and-relationships",
                 "crowd-behavior-direction", "prop-interaction-and-state",
                 "spatial-continuity-and-review", "blocking-templates-and-review")
        bodies = {f"n2d-p11-block-m{i:02d}": (folder / (name + ".md")).read_text(encoding="utf-8")
                  for i, name in enumerate(files, 1)}

        def checked_ids(result):
            rows = result["resources"]
            ids = [row["id"] for row in rows]
            self.assertEqual(len(ids), len(set(ids)))
            for row in rows:
                if row["id"] in bodies:
                    self.assertEqual(row["content"], bodies[row["id"]])
                for dependency in row.get("dependencies", []):
                    self.assertLess(ids.index(dependency), ids.index(row["id"]))
            return set(ids)

        for n in range(1, 4):
            task_id = f"N2D-P11-BLOCK-T{n:02d}"
            baseline = {x["id"] for x in task(task_id)["resources"]}
            for key, expected in cases.items():
                with self.subTest(task=task_id, condition=key):
                    off = checked_ids(task(task_id, context={key: False}))
                    on = checked_ids(task(task_id, context={key: True}))
                    self.assertEqual(off, baseline)
                    self.assertTrue(expected <= on)
                    self.assertFalse((expected - baseline) & off)
            with self.assertRaises(ConfigError) as err:
                task(task_id, context={"white_block": "yes"})
            self.assertEqual(err.exception.code, "INVALID_CONTEXT")

    def test_block_relationship_and_crowd_are_directional_dependencies(self):
        relation, crowd = "n2d-p11-block-m03", "n2d-p11-block-m04"
        layout = "n2d-p11-block-m02"
        for rid in (relation, crowd):
            deps = [row["id"] for row in resource(rid)["resolved_dependencies"]]
            self.assertIn(layout, deps)
            self.assertNotIn(crowd, deps)
            self.assertEqual(deps.count(relation), int(rid == crowd))
            self.assertNotIn("n2d-p11-block-m07", deps)
        keys = ("relationship_geometry", "crowd_behavior", "acting_dialogue")
        for n in range(1, 4):
            tid = f"N2D-P11-BLOCK-T0{n}"
            for values in itertools.product((True, False, None), repeat=3):
                ctx = {k: v for k, v in zip(keys, values) if v is not None}
                with self.subTest(task=tid, context=ctx):
                    result = task(tid, context=ctx)
                    ids = [row["id"] for row in result["resources"]]
                    expected = [layout]
                    if ctx.get("relationship_geometry") or ctx.get("crowd_behavior"):
                        expected.append(relation)
                    if ctx.get("crowd_behavior"):
                        expected.append(crowd)
                    self.assertEqual([k for k in ids if k in (layout, relation, crowd)], expected)
                    self.assertEqual("n2d-p11-act-m03" in ids, bool(ctx.get("acting_dialogue")))
                    unknown = {w["key"] for w in result["warnings"] if w["key"] in keys}
                    self.assertEqual(unknown, set(keys) - ctx.keys())

    def test_block_compound_assembly_and_professional_boundary(self):
        for n in range(1, 4):
            result = task(f"N2D-P11-BLOCK-T{n:02d}", context={
                "crowd_behavior": True, "prop_interaction": True,
                "acting_dialogue": True, "camera_composition": True,
                "segment_boundary": True, "storyboard_previsualization": True,
                "cross_professional_review": True,
            })
            ids = [x["id"] for x in result["resources"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue({"n2d-p11-block-m04", "n2d-p11-block-m05",
                             "n2d-p11-act-m03", "n2d-p11-cam-m05",
                             "n2d-p12-m06", "n2d-p12-tpl-boundary",
                             "n2d-p11-m08", "n2d-p11-tpl-panel",
                             "n2d-p11-professional-review-contract"} <= set(ids))
            self.assertNotIn("n2d-p10-tpl-white-block", ids)
            self.assertFalse(any(re.fullmatch(r"n2d-p11-(act|cam|real|martial|fantasy|edit)-t[0-9]+", x)
                                 for x in ids))
            self.assertEqual(result["dependencies"], [])

    def test_block_review_evidence_is_required_but_full_collaboration_is_conditional(self):
        evidence_id = "n2d-p11-professional-review-evidence"
        collaboration_id = "n2d-p11-professional-review-contract"
        evidence = resource(evidence_id)["content"]
        self.assertIn("N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE", evidence)
        self.assertIn("professional_review", evidence)
        self.assertNotIn("## 1. 触发与必读", evidence)
        full_contract = resource(collaboration_id)["content"]
        self.assertIn("## 1. 触发与必读", full_contract)
        self.assertIn("N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE", full_contract)

        for number in (2, 3):
            task_id = f"N2D-P11-BLOCK-T{number:02d}"
            for context in ({}, {"cross_professional_review": False},
                            {"cross_professional_review": True}):
                with self.subTest(task=task_id, context=context):
                    result = task(task_id, context=context)
                    ids = [item["id"] for item in result["resources"]]
                    self.assertEqual(ids.count(evidence_id), 1)
                    loaded = next(item for item in result["resources"] if item["id"] == evidence_id)
                    self.assertEqual(loaded["content"], evidence)
                    self.assertEqual(collaboration_id in ids, context.get("cross_professional_review") is True)
                    self.assertEqual(ids.count(collaboration_id), int(context.get("cross_professional_review") is True))
                    self.assertEqual(result["definition_version"], "3")

        design_off = {item["id"] for item in task("N2D-P11-BLOCK-T01")["resources"]}
        design_on = {item["id"] for item in task(
            "N2D-P11-BLOCK-T01", context={"cross_professional_review": True})["resources"]}
        self.assertNotIn(evidence_id, design_off)
        self.assertNotIn(collaboration_id, design_off)
        self.assertNotIn(evidence_id, design_on)
        self.assertIn(collaboration_id, design_on)

    def test_block_skill_condition_matrix_matches_registered_task_resources(self):
        root = Path(__file__).resolve().parents[1]
        entry = (root / ".agents/skills/scene-blocking-design/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("\\n", entry)
        # Keyed rows, independent of table captions, column labels and following prose.
        rows = re.findall(r"^\|\s*`([a-z_]+)`\s*\|(.+)$", entry, re.M)
        matrix = dict(rows)
        self.assertEqual(len(rows), len(matrix))
        tasks = index(root, "task-definitions.json", "tasks")
        resources = index(root, "resource-registry.json", "resources")
        for number in range(1, 4):
            tid = f"N2D-P11-BLOCK-T{number:02d}"
            definition = tasks[tid]
            self.assertEqual(set(matrix), set(definition["optional_context_choices"]))
            for item in definition["conditional_resources"]:
                key = item["condition"]["key"]
                target = resources[item["resource_id"]]
                path = target["path"].removeprefix("scene-blocking-design/")
                with self.subTest(task=tid, key=key, path=path):
                    self.assertIn(f"`{path}#{target['anchor']}`", matrix[key])
            for rid, required in (("n2d-p11-block-m06", number != 2),
                                  ("n2d-p11-m09", number != 1),
                                  ("n2d-p11-professional-review-evidence", number != 1)):
                self.assertEqual(rid in definition["required_resources"], required)
                self.assertIn(resources[rid]["anchor"], entry)
        self.assertRegex(matrix["spatial_continuity"], r"设计与独审(?:常读|必读)")
        self.assertRegex(matrix["director_review"], r"诊改及独审(?:常读|必读)")

    def test_block_collaboration_and_recovery_are_independent(self):
        contract = "n2d-p11-professional-review-contract"
        keys = ("cross_professional_review", "upstream_recovery")
        for number in range(1, 4):
            for values in itertools.product((None, False, True), repeat=2):
                context = {k: v for k, v in zip(keys, values) if v is not None}
                with self.subTest(number=number, context=context):
                    result = task(f"N2D-P11-BLOCK-T{number:02d}", context=context)
                    ids = [r["id"] for r in result["resources"]]
                    self.assertEqual(ids.count(contract), int(any(values)))
                    self.assertEqual(ids.count("n2d-p11-professional-review-evidence"), int(number != 1))
                    self.assertEqual({w["key"] for w in result["warnings"]} & set(keys), set(keys) - context.keys())

    def test_block_vertical_and_existing_professional_regression(self):
        root = Path(__file__).resolve().parents[1]
        registry = index(root, "task-definitions.json", "tasks")
        self.assertEqual([f"N2D-P11-T{i:02d}" for i in range(1, 6)],
                         [k for k in registry if re.fullmatch(r"N2D-P11-T\d{2}", k)])
        for package in ("ACT", "CAM", "BLOCK"):
            for n in range(1, 4):
                self.assertEqual(task_with_context(f"N2D-P11-{package}-T{n:02d}")["dependencies"], [])


    def test_edit_independent_tasks_and_full_module_extraction(self):
        for n in range(1, 4):
            tid = f"N2D-P11-EDIT-T{n:02d}"
            result = task(tid)
            ids = {item["id"] for item in result["resources"]}
            self.assertEqual(result["dependencies"], [])
            self.assertTrue({tid.lower(), "n2d-p11-edit-m01", "n2d-p11-edit-m06",
                             "n2d-p11-m01", "n2d-p11-tpl-beat", "n2d-p11-tpl-shot",
                             "n2d-p11-m07", "n2d-p11-tpl-state",
                             "n2d-p11-world-state-contract"} <= ids)
            self.assertEqual("n2d-p11-m09" in ids, n > 1)
            self.assertEqual("n2d-p11-professional-review-evidence" in ids, n > 1)
            self.assertNotIn("n2d-p11-professional-review-contract", ids)
            body = resource(tid.lower())["content"]
            self.assertTrue(has_anchor(body, tid))
            if n < 3:
                self.assertFalse(has_anchor(body, f"N2D-P11-EDIT-T{n+1:02d}"))
        for n in range(1, 7):
            rid = f"n2d-p11-edit-m{n:02d}"
            body = resource(rid)["content"]
            self.assertTrue(has_anchor(body, rid.upper()))
            self.assertGreater(len(body), 500)

    def test_edit_conditional_assembly_and_inherited_dependencies(self):
        cases = {
            "shot_assembly": {"n2d-p11-edit-m02"},
            "transition_design": {"n2d-p11-edit-m03"},
            "continuity_boundary": {"n2d-p11-edit-m04", "n2d-p11-edit-m02",
                                    "n2d-p12-m02", "n2d-p12-m06",
                                    "n2d-p12-tpl-segment", "n2d-p12-tpl-boundary"},
            "audiovisual_editing": {"n2d-p11-edit-m05"},
            "camera_geometry": {"n2d-p11-cam-m02"},
            "camera_movement": {"n2d-p11-cam-m04"},
            "spatial_layout": {"n2d-p11-block-m02", "n2d-p11-block-m06"},
            "spatial_reconstruction": {"n2d-p11-cam-m02", "n2d-p11-cam-m04",
                                       "n2d-p11-block-m02", "n2d-p11-block-m06"},
            "prop_interaction": {"n2d-p11-block-m05"},
            "acting_dialogue": {"n2d-p11-act-m01", "n2d-p11-act-m03"},
            "acting_emotion": {"n2d-p11-act-m01", "n2d-p11-act-m04"},
            "segment_audio": {"n2d-p11-edit-m05", "n2d-p12-m07", "n2d-p12-tpl-sound"},
            "music_cue": {"n2d-p11-edit-m05", "n2d-p12-m07", "n2d-p13-m03"},
            "post_audio": {"n2d-p11-edit-m05", "n2d-p13-m04", "n2d-p13-t04"},
            "storyboard_previsualization": {"n2d-p11-m08", "n2d-p11-tpl-panel"},
            "white_block": {"n2d-p10-m08", "n2d-p10-tpl-white-block"},
            "director_review": {"n2d-p11-m09"},
            "cross_professional_review": {"n2d-p11-professional-review-contract"},
            "upstream_recovery": {"n2d-p11-professional-review-contract"},
        }
        root = Path(__file__).resolve().parents[1]
        registry = index(root, "resource-registry.json", "resources")

        def dependency_closure(resource_ids):
            closure = set()
            pending = list(resource_ids)
            while pending:
                rid = pending.pop()
                if rid in closure:
                    continue
                self.assertIn(rid, registry, f"unregistered resource: {rid}")
                closure.add(rid)
                pending.extend(registry[rid].get("dependencies", []))
            return closure

        originals = {}

        def checked_ids(rows):
            ids = [row["id"] for row in rows]
            self.assertEqual(len(ids), len(set(ids)), ids)
            seen = set()
            for row in rows:
                rid = row["id"]
                if rid not in originals:
                    originals[rid] = resource(rid)
                expected = originals[rid]
                self.assertTrue(row["content"].strip(), rid)
                self.assertEqual(row["content"], expected["content"], rid)
                self.assertEqual(row["version"], expected["version"], rid)
                self.assertTrue(set(registry[rid].get("dependencies", [])) <= seen, rid)
                seen.add(rid)
            return seen

        for n in range(1, 4):
            tid = f"N2D-P11-EDIT-T{n:02d}"
            baseline = checked_ids(task(tid)["resources"])
            for condition, expected_direct in cases.items():
                with self.subTest(task=tid, condition=condition):
                    on = checked_ids(task(tid, context={condition: True})["resources"])
                    off = checked_ids(task(tid, context={condition: False})["resources"])
                    expected = dependency_closure(expected_direct) - baseline
                    self.assertEqual(off, baseline)
                    self.assertEqual(on - baseline, expected)
                    self.assertEqual(on, baseline | expected)
            combined = checked_ids(task(tid, context=dict.fromkeys(cases, True))["resources"])
            self.assertEqual(combined, baseline | dependency_closure(set().union(*cases.values())))
            with self.assertRaises(ConfigError) as err:
                task(tid, context={"transition_design": "yes"})
            self.assertEqual(err.exception.code, "INVALID_CONTEXT")

    def test_edit_task_conditions_match_skill_matrix_and_registry(self):
        root = Path(__file__).resolve().parents[1]
        skill_path = root / ".agents/skills/editing-and-transition-design/SKILL.md"
        skill = skill_path.read_text(encoding="utf-8")
        registry = index(root, "resource-registry.json", "resources")
        anchor_to_id = {
            item["anchor"]: rid for rid, item in registry.items()
            if item.get("anchor")
        }

        matrix = {}
        for line in skill.splitlines():
            cells = [cell.strip() for cell in line.split("|")]
            if len(cells) < 3 or not re.fullmatch(r"[a-z_]+", cells[1]):
                continue
            condition = cells[1]
            detail = cells[2]
            self.assertNotIn(condition, matrix)
            links = re.findall(r"([a-zA-Z0-9_./-]+\.md)#(N2D-[A-Z0-9-]+)", detail)
            self.assertTrue(links, condition)
            matrix[condition] = set()
            for path, anchor in links:
                self.assertIn(anchor, anchor_to_id, condition)
                rid = anchor_to_id[anchor]
                expected = registry[rid]["path"].removeprefix("editing-and-transition-design/")
                self.assertEqual(path, expected, (condition, anchor))
                matrix[condition].add(rid)

        task_maps = []
        for n in range(1, 4):
            tid = f"N2D-P11-EDIT-T{n:02d}"
            definition = task(tid)
            direct = {}
            for item in definition["conditional_resources"]:
                direct.setdefault(item["condition"]["key"], set()).add(item["resource_id"])
            task_maps.append(direct)
            self.assertEqual(set(direct), set(matrix))
            for condition, resource_ids in direct.items():
                # The SKILL matrix names condition-triggered entry resources.
                # Transitive resources are supplied by the registry dependency graph
                # and are checked separately by the exact-closure test above.
                self.assertEqual(resource_ids, matrix[condition], condition)

            for condition, resource_ids in direct.items():
                for rid in resource_ids:
                    self.assertIn(rid, registry)
                    resource_item = registry[rid]
                    anchor = resource_item.get("anchor")
                    if rid == "workflow-anchors":
                        anchor = "N2D-P11-HORIZONTAL-CALL-CONTRACT"
                    if anchor:
                        source_path = root / ".agents/skills" / resource_item["path"]
                        source = source_path.read_text(encoding="utf-8")
                        self.assertEqual(anchor_count(source, anchor), 1, rid)
                        self.assertIn(anchor, skill, f"{condition}: {rid} missing from SKILL matrix")

        self.assertEqual(task_maps[0], task_maps[1])
        self.assertEqual(task_maps[1], task_maps[2])

    def test_edit_hard_cut_does_not_require_audio_or_generation(self):
        for n in range(1, 4):
            result = task(f"N2D-P11-EDIT-T{n:02d}", context={
                "transition_design": True, "shot_assembly": True,
                "audiovisual_editing": False, "segment_audio": False,
                "music_cue": False, "post_audio": False,
            })
            ids = {x["id"] for x in result["resources"]}
            self.assertTrue({"n2d-p11-edit-m02", "n2d-p11-edit-m03"} <= ids)
            self.assertFalse({"n2d-p11-edit-m05", "n2d-p12-m07", "n2d-p13-m03",
                              "n2d-p13-m04", "n2d-p12-m02", "n2d-p12-m06"} & ids)
            self.assertEqual(result["dependencies"], [])

    def test_edit_compound_boundary_and_audio_are_not_other_task_execution(self):
        for n in range(1, 4):
            result = task(f"N2D-P11-EDIT-T{n:02d}", context={
                "continuity_boundary": True, "transition_design": True,
                "spatial_reconstruction": True, "prop_interaction": True,
                "segment_audio": True, "post_audio": True, "music_cue": True,
                "storyboard_previsualization": True, "upstream_recovery": True,
            })
            ids = [x["id"] for x in result["resources"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue({"n2d-p11-edit-m02", "n2d-p11-edit-m03",
                             "n2d-p11-edit-m04", "n2d-p11-edit-m05",
                             "n2d-p12-tpl-boundary", "n2d-p12-tpl-segment",
                             "n2d-p12-tpl-sound", "n2d-p13-t04",
                             "n2d-p11-block-m05", "n2d-p11-cam-m04",
                             "n2d-p11-tpl-panel", "n2d-p11-professional-review-contract",
                             "p11-horizontal-call-contract"} <= set(ids))
            self.assertNotIn("workflow-anchors", ids)
            self.assertFalse(any(re.fullmatch(r"n2d-p11-(act|cam|block|real|martial|fantasy)-t[0-9]+", x)
                                 for x in ids))
            self.assertEqual(result["dependencies"], [])
        for rid in ("n2d-p12-tpl-segment", "n2d-p12-tpl-sound", "n2d-p12-tpl-boundary"):
            self.assertTrue(has_anchor(resource(rid)["content"], rid.upper()))

    def test_edit_preserves_existing_p11_task_chains(self):
        root = Path(__file__).resolve().parents[1]
        registry = index(root, "task-definitions.json", "tasks")
        self.assertEqual([f"N2D-P11-T{i:02d}" for i in range(1, 6)],
                         [k for k in registry if re.fullmatch(r"N2D-P11-T\d{2}", k)])
        for pack in ("ACT", "CAM", "BLOCK", "EDIT"):
            for n in range(1, 4):
                self.assertEqual(task_with_context(f"N2D-P11-{pack}-T{n:02d}")["dependencies"], [])

    def test_p11_act_cam_block_edit_modules_match_complete_source_files(self):
        root = Path(__file__).resolve().parents[1]
        registry = index(root, "resource-registry.json", "resources")
        targets = [
            item for item in registry.values()
            if re.fullmatch(r"n2d-p11-(act|cam|block|edit)-m\d{2}", item["id"])
        ]
        self.assertEqual(len(targets), 26)
        expected_counts = {"act": 6, "cam": 7, "block": 7, "edit": 6}
        actual_counts = {name: 0 for name in expected_counts}

        for item in targets:
            package = re.fullmatch(r"n2d-p11-(act|cam|block|edit)-m\d{2}", item["id"]).group(1)
            actual_counts[package] += 1
            with self.subTest(resource=item["id"]):
                self.assertIs(item.get("include_nested_anchors"), True)
                anchor = item.get("anchor")
                self.assertTrue(anchor)
                source = (root / ".agents" / "skills" / item["path"]).read_text(encoding="utf-8")
                self.assertEqual(anchor_count(source, anchor), 1)
                self.assertEqual(len(re.findall(r"(?m)^# .+$", source)), 1)
                module_markers = [x for x in heading_anchors(source)
                                  if re.fullmatch(r"N2D-P11-(?:ACT|CAM|BLOCK|EDIT)-M\d{2}", x)]
                self.assertEqual(module_markers, [anchor])
                # These 26 registered module files each contain exactly one module
                # anchor and no following registered module/task boundary. The
                # independently read source file is therefore the full expected
                # payload; do not derive expected content through extract/resource.
                expected = source
                actual = resource(item["id"])["content"]
                self.assertEqual(actual, expected)

        self.assertEqual(actual_counts, expected_counts)

    def test_p11_module_source_equality_rejects_truncation_and_boundary_leak(self):
        root = Path(__file__).resolve().parents[1]
        item = index(root, "resource-registry.json", "resources")["n2d-p11-act-m01"]
        expected = (root / ".agents" / "skills" / item["path"]).read_text(encoding="utf-8")
        actual = resource(item["id"])["content"]
        self.assertEqual(actual, expected)
        with self.assertRaises(AssertionError):
            self.assertEqual(actual[:-1], expected)
        with self.assertRaises(AssertionError):
            self.assertEqual(actual + "\n<!-- N2D-P11-ACT-M99 -->\nleaked next module\n", expected)

    def test_real_independent_tasks_and_exact_module_extraction(self):
        root = Path(__file__).resolve().parents[1]
        for n in range(1, 4):
            tid = f"N2D-P11-REAL-T{n:02d}"
            result = task(tid)
            self.assertEqual(result["dependency_order"], [])
            ids = {r["id"] for r in result["resources"]}
            self.assertEqual({rid for rid in ids if "-real-" in rid},
                             {tid.lower(), "n2d-p11-real-m01", "n2d-p11-real-m06"})
            self.assertIn("n2d-p11-tpl-shot", ids)
            self.assertEqual("n2d-p11-m09" in ids, n > 1)
            self.assertEqual("n2d-p11-professional-review-evidence" in ids, n > 1)
            self.assertNotIn("n2d-p11-professional-review-contract", ids)
            body = resource(tid.lower())["content"]
            self.assertEqual([x for x in heading_anchors(body) if re.fullmatch(r"N2D-P11-REAL-T\d+", x)], [tid])
        for n in range(1, 7):
            item = resource(f"n2d-p11-real-m{n:02d}")
            source = (root / ".agents" / "skills" / item["path"]).read_text(encoding="utf-8")
            self.assertEqual(item["content"].strip(), source.strip())

    def test_real_conditions_and_absent_branches(self):
        cases = {
            "body_motion": "real-m02", "dynamic_state": "m07 tpl-state world-state-contract real-m02",
            "motion_continuity": "real-m02 tpl-state", "action_camera": "real-m03 real-m02 cam-m01",
            "style_signature": "real-m04", "multi_person": "real-m05",
            "complex_action": "combat-construction-and-load", "camera_geometry": "cam-m02",
            "camera_optics": "cam-m03", "camera_movement": "cam-m04", "camera_framing": "cam-m05",
            "acting_reaction": "act-m02 act-m04", "acting_dialogue": "act-m03",
            "spatial_layout": "block-m02 block-m06", "crowd_layout": "real-m05 block-m04",
            "prop_interaction": "block-m05 real-m02", "shot_assembly": "edit-m02",
            "transition_design": "edit-m03", "continuity_boundary": "edit-m04",
            "cross_professional_review": "professional-review-contract",
            "upstream_recovery": "professional-review-contract",
        }
        tid = "N2D-P11-REAL-T01"
        self.assertEqual(set(task(tid)["optional_context_choices"]), set(cases))
        baseline = {r["id"] for r in task(tid, context=dict.fromkeys(cases, False))["resources"]}
        for key, names in cases.items():
            with self.subTest(key=key):
                ids = {r["id"] for r in task(tid, context={key: True})["resources"]}
                self.assertTrue({("workflow-anchors" if name == "workflow-anchors" else "n2d-p11-" + name) for name in names.split()} <= ids - baseline)
                self.assertEqual("n2d-p11-real-m05" in ids, key in {"multi_person", "crowd_layout"})
                self.assertEqual("n2d-p11-real-m04" in ids, key == "style_signature")
        style = resource("n2d-p11-real-m04")
        self.assertTrue(style["path"].endswith("/realistic-combat-style-index.md"))
        self.assertIn("速查索引", style["content"])
        self.assertIn("风格详解卡：统一写作结构", style["content"])
        self.assertNotIn("n2d-p11-real-m03", baseline)

    def test_real_composite_does_not_execute_other_tasks(self):
        for n in range(1, 4):
            tid = f"N2D-P11-REAL-T{n:02d}"
            context = dict.fromkeys(task(tid)["optional_context_choices"], True)
            result = task(tid, context=context)
            ids = [r["id"] for r in result["resources"]]
            self.assertEqual(result["dependency_order"], [])
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual([rid for rid in ids if re.search(r"-t\d+$", rid)], [tid.lower()])
            for pack in ("act", "cam", "block", "edit"):
                self.assertIn(f"p11-{pack}-entry", ids)
            for m in range(1, 7):
                self.assertIn(f"n2d-p11-real-m{m:02d}", ids)
            self.assertLess(ids.index("n2d-p11-real-m02"), ids.index("n2d-p11-real-m03"))

    def test_real_invalid_context_anchors_and_dependencies(self):
        for invalid in ("true", 1, None, []):
            with self.assertRaises(ConfigError) as error:
                task("N2D-P11-REAL-T02", context={"action_camera": invalid})
            self.assertEqual(error.exception.code, "INVALID_CONTEXT")
        rid = "n2d-p11-real-m04"
        item = resource(rid)
        for source, code in [(item["content"], "ANCHOR_MISSING"),
                             (item["content"] * 2, "ANCHOR_AMBIGUOUS")]:
            with self.assertRaises(ConfigError) as error:
                extract(source, item["anchor"] if code == "ANCHOR_AMBIGUOUS" else "WRONG")
            self.assertEqual(error.exception.code, code)
        for dep, code in [("missing", "RESOURCE_NOT_FOUND"), (rid, "RESOURCE_DEPENDENCY_CYCLE")]:
            with self.assertRaises(ConfigError) as error:
                dependency_order([rid], {rid: {"dependencies": [dep]}},
                                 "RESOURCE_NOT_FOUND", "RESOURCE_DEPENDENCY_CYCLE")
            self.assertEqual(error.exception.code, code)

    def test_martial_tasks_and_complete_sources(self):
        root = Path(__file__).resolve().parents[1]
        for n in range(1, 4):
            tid = f"N2D-P11-MARTIAL-T{n:02d}"
            result = task(tid)
            self.assertEqual(result["dependency_order"], [])
            resources = {r["id"]: r["content"] for r in result["resources"]}
            self.assertEqual([x for x in heading_anchors(resources[tid.lower()]) if re.fullmatch(r"N2D-P11-MARTIAL-T\d+", x)], [tid])
            self.assertEqual({i for i in resources if "-martial-" in i},
                             {tid.lower(), "n2d-p11-martial-m01", "n2d-p11-martial-m06"})
            self.assertIn("n2d-p11-tpl-shot", resources)
            self.assertEqual("n2d-p11-combat-construction-and-load" in resources, n == 1)
            self.assertEqual("n2d-p11-m09" in resources, n > 1)
            self.assertEqual("n2d-p11-professional-review-contract" in resources, False)
            self.assertEqual("n2d-p11-professional-review-evidence" in resources, n > 1)
            if n == 3:
                self.assertTrue({"n2d-p11-tpl-space", "n2d-p11-tpl-state"} <= resources.keys())
        for suffix in [f"m{i:02d}" for i in range(1, 7)] + ["character-styles", "scene-presets"]:
            item = resource("n2d-p11-martial-" + suffix)
            self.assertEqual(item["content"].strip(), (root / ".agents" / "skills" / item["path"]).read_text(encoding="utf-8").strip())

    def test_martial_preset_selection_is_independent_and_ordered(self):
        prefix = "n2d-p11-martial-"
        for n in range(1, 4):
            for character in (False, True):
                for scene in (False, True):
                    result = task(f"N2D-P11-MARTIAL-T{n:02d}", context={
                        "character_style": character, "scene_preset": scene})
                    paths = {r["id"]: r["path"] for r in result["resources"]}
                    self.assertEqual(prefix + "m04" in paths, character or scene)
                    for enabled, suffix, filename in (
                        (character, "character-styles", "character-martial-styles.md"),
                        (scene, "scene-presets", "scene-and-visual-style-presets.md"),
                    ):
                        self.assertEqual(prefix + suffix in paths, enabled)
                        if enabled:
                            self.assertLess(list(paths).index(prefix + "m04"), list(paths).index(prefix + suffix))
                            self.assertEqual(Path(paths[prefix + suffix]), Path(paths[prefix + "m04"]).with_name(filename))

    def test_martial_conditional_methods_and_shared_contracts(self):
        cases = {
            "body_motion": "martial-m02", "motion_continuity": "martial-m02 tpl-state",
            "dynamic_state": "m07 tpl-state world-state-contract", "action_camera": "martial-m03 cam-m01",
            "multi_person": "martial-m05 block-m04 cam-m01 tpl-space tpl-state combat-construction-and-load",
            "camera_geometry": "cam-m02", "camera_optics": "cam-m03", "camera_movement": "cam-m04",
            "camera_framing": "cam-m05", "complex_action": "combat-construction-and-load",
            "acting_reaction": "act-m02 act-m04", "acting_dialogue": "act-m03",
            "spatial_layout": "block-m02 block-m06 tpl-space", "prop_interaction": "block-m05 martial-m02",
            "shot_assembly": "edit-m02", "transition_design": "edit-m03", "continuity_boundary": "edit-m04",
            "mixed_mechanism": "martial-m04", "vfx_handoff": "tpl-vfx",
            "storyboard_previsualization": "m08 tpl-panel", "character_style": "martial-character-styles",
            "scene_preset": "martial-scene-presets", "cross_professional_review": "professional-review-contract",
            "upstream_recovery": "professional-review-contract",
        }
        tid = "N2D-P11-MARTIAL-T02"
        self.assertEqual(set(task(tid)["optional_context_choices"]), set(cases))
        base = {r["id"] for r in task(tid, context=dict.fromkeys(cases, False))["resources"]}
        for key, names in cases.items():
            with self.subTest(key=key):
                ids = {r["id"] for r in task(tid, context={key: True})["resources"]}
                self.assertTrue({("workflow-anchors" if name == "workflow-anchors" else "n2d-p11-" + name) for name in names.split()} <= ids)
                self.assertEqual("n2d-p11-martial-m05" in ids, key == "multi_person")
                self.assertEqual("n2d-p11-martial-m04" in ids, key in {"character_style", "scene_preset", "mixed_mechanism"})
                if key in {"multi_person", "action_camera"}:
                    self.assertNotIn("n2d-p11-martial-m02", ids)
                self.assertTrue(ids - base)
        for n in range(1, 4):
            tid = f"N2D-P11-MARTIAL-T{n:02d}"
            result = task(tid, context=dict.fromkeys(cases, True))
            ids = [r["id"] for r in result["resources"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual([i for i in ids if re.search(r"-t\d+$", i)], [tid.lower()])
            self.assertTrue({f"n2d-p11-martial-m{i:02d}" for i in range(1, 7)} <= set(ids))
            self.assertEqual(result["dependency_order"], [])

    def test_martial_rejects_invalid_context_and_broken_resources(self):
        for invalid in (None, 1, "false", []):
            with self.assertRaises(ConfigError) as error:
                task("N2D-P11-MARTIAL-T01", context={"character_style": invalid})
            self.assertEqual(error.exception.code, "INVALID_CONTEXT")
        item = resource("n2d-p11-martial-m04")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = root / ".agents/skills/storyboard-director/references/resource-registry.json"
            registry.parent.mkdir(parents=True)
            source = root / "index.md"
            for content, deps, code in (
                (None, [], "RESOURCE_UNREADABLE"), ("# Missing", [], "ANCHOR_MISSING"),
                (item["content"] * 2, [], "ANCHOR_AMBIGUOUS"),
                (item["content"], ["missing"], "RESOURCE_NOT_FOUND"),
                (item["content"], [item["id"]], "RESOURCE_DEPENDENCY_CYCLE"),
            ):
                entry = {"id": item["id"], "path": source.name, "kind": "markdown",
                         "anchor": item["anchor"], "dependencies": deps}
                registry.write_text(json.dumps({"schema_version": 1, "resources": [entry]}), encoding="utf-8")
                if content is not None:
                    source.write_text(content, encoding="utf-8")
                with self.assertRaises(ConfigError) as error:
                    resource(item["id"], root=root)
                self.assertEqual(error.exception.code, code)

class FantasyResourceTests(unittest.TestCase):
    prefix = "n2d-p11-fantasy-"

    def assemble(self, number=1, **context):
        tid = f"N2D-P11-FANTASY-T{number:02d}"
        result = task(tid, context=context)
        self.assertEqual(result["dependency_order"], [])
        ids = [r["id"] for r in result["resources"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([i for i in ids if re.search(r"-t\d+$", i)], [tid.lower()])
        return {r["id"]: r["content"] for r in result["resources"]}

    def test_independent_tasks_and_source_coverage(self):
        root = Path(__file__).resolve().parents[1]
        for n in range(1, 4):
            tid = f"N2D-P11-FANTASY-T{n:02d}"
            base = self.assemble(n)
            expected_base = {tid.lower(), self.prefix + "m01", self.prefix + "m07", "n2d-p11-m01",
                             "p11-horizontal-call-contract", "production-delivery-contract"}
            if n >= 2:
                expected_base.add("n2d-p11-professional-review-evidence")
            self.assertEqual(set(base), expected_base)
            self.assertEqual([x for x in heading_anchors(base[tid.lower()]) if re.fullmatch(r"N2D-P11-FANTASY-T\d+", x)], [tid])
            keys = task(tid)["optional_context_choices"]
            self.assertEqual(base, self.assemble(n, **dict.fromkeys(keys, False)))
            combined = self.assemble(n, **dict.fromkeys(keys, True))
            self.assertTrue({self.prefix + f"m{i:02d}" for i in range(1, 8)} <= combined.keys())
            self.assertTrue({f"p11-{pack}-entry" for pack in ("act", "cam", "block", "edit")} <= combined.keys())
        # Reassemble each segmented file in source order to detect gaps and overlap.
        files = {}
        for rid, entry in index(root, "resource-registry.json", "resources").items():
            if (rid.startswith(self.prefix) or rid == "n2d-p11-tpl-vfx") and "/references/" in entry["path"]:
                files.setdefault(entry["path"], []).append(combined[rid])
        self.assertEqual(len(files), 11)
        for path, fragments in files.items():
            source = (root / ".agents" / "skills" / path).read_text(encoding="utf-8")
            self.assertEqual("".join(sorted(fragments, key=source.index)), source, path)

    def test_camera_section_boundaries(self):
        for key, expected in (("action_camera", "12367"), ("protective_feedback", "123567"),
                              ("close_action", "1234567")):
            data = self.assemble(**{key: True})
            self.assertTrue({"p11-cam-entry", "n2d-p11-cam-m01", "n2d-p11-tpl-shot"} <= data.keys())
            sections = [s for rid, body in data.items()
                        if rid == self.prefix + "m03" or rid.startswith(self.prefix + "camera-")
                        for s in re.findall(r"^#{2,3}\s+(?:N2D-[A-Za-z0-9-]+｜)?(\d+)\.", body, re.M)]
            self.assertEqual(sorted(sections), list(expected))
        remote = self.assemble(2, persistent_effect=True, camera_optics=True)
        self.assertNotIn(self.prefix + "camera-close", remote)
        self.assertNotIn(self.prefix + "camera-feedback", remote)
        self.assertIn("n2d-p11-cam-m03", remote)

    def test_presets_and_artifact_are_independent(self):
        choices = {"character_signature": "preset-character", "scene_preset": "preset-scene",
                   "visual_style": "preset-style", "artifact_design": "m06"}
        for mask in range(16):
            ctx = {key: bool(mask & (1 << i)) for i, key in enumerate(choices)}
            data = self.assemble(3, **ctx)
            for key, suffix in choices.items():
                self.assertEqual(self.prefix + suffix in data, ctx[key])
            self.assertEqual(self.prefix + "presets" in data, bool(mask & 7))
            self.assertEqual(self.prefix + "m02" in data, ctx["artifact_design"])

    def test_scale_and_battlefield_branches(self):
        cases = {
            "scale_domain": "m04", "formations": "m04 formations", "ink_vfx": "m02 m04 ink",
            "ultimate_arrays": "m04 formations arrays",
            "battlefield": "m05 battle-color battle-scale battle-background",
            "continuous_motion": "m05 battle-motion", "form_change": "m02 m05 battle-change m06",
            "long_take_battle": "m03 m05 battle-color battle-scale battle-background",
        }
        scope = set(" ".join(cases.values()).split())
        for key, names in cases.items():
            data = self.assemble(**{key: True})
            self.assertEqual({s for s in scope if self.prefix + s in data}, set(names.split()), key)
        data = self.assemble(2, ultimate_arrays=True, ink_vfx=True, long_take_battle=True)
        self.assertTrue({"n2d-p11-block-m04", "n2d-p11-cam-m04", "n2d-p11-tpl-space",
                         "n2d-p11-combat-construction-and-load", self.prefix + "arrays",
                         self.prefix + "ink", self.prefix + "formations"} <= data.keys())
        self.assertNotIn(self.prefix + "camera-close", data)

    def test_state_review_and_recovery(self):
        for key in ("persistent_effect", "dynamic_state", "continuous_motion", "form_change"):
            data = self.assemble(2, **{key: True})
            self.assertTrue({"n2d-p11-m07", "n2d-p11-tpl-state", "n2d-p11-world-state-contract"} <= data.keys())
        data = self.assemble(3, upstream_recovery=True, director_review=True, complex_action=True,
                             dynamic_cast=True, storyboard_previsualization=True)
        self.assertTrue({"n2d-p11-professional-review-contract", "n2d-p11-m09",
                         "n2d-p11-tpl-panel", "p11-horizontal-call-contract"} <= data.keys())
        self.assertNotIn("workflow-anchors", data)

    def test_invalid_decisions_and_broken_section_links(self):
        for invalid in (1, "true", None, []):
            with self.assertRaises(ConfigError) as err:
                self.assemble(close_action=invalid)
            self.assertEqual(err.exception.code, "INVALID_CONTEXT")
        rid = self.prefix + "camera-close"
        item = resource(rid)
        for content, code in [("", "ANCHOR_MISSING"), (item["content"] * 2, "ANCHOR_AMBIGUOUS")]:
            with self.assertRaises(ConfigError) as err:
                extract(content, item["anchor"])
            self.assertEqual(err.exception.code, code)
        for dep, code in [("missing", "RESOURCE_NOT_FOUND"), (rid, "RESOURCE_DEPENDENCY_CYCLE")]:
            with self.assertRaises(ConfigError) as err:
                dependency_order([rid], {rid: {"dependencies": [dep]}},
                                 "RESOURCE_NOT_FOUND", "RESOURCE_DEPENDENCY_CYCLE")
            self.assertEqual(err.exception.code, code)


    def test_act_au_dictionary_covers_au_inventory_without_provenance_material(self):
        root = Path(__file__).resolve().parents[1]
        path = root / ".agents" / "skills" / "acting-performance-design/references/facs-au-dictionary.md"
        self.assertTrue(path.is_file(), "ACT-M05 complete AU dictionary must exist")
        content = path.read_text(encoding="utf-8")
        for section in (
            "## 一、上半脸", "## 二、下半脸", "## 三、眼睑与眨眼补充",
            "## 四、头位、视线与自主神经信号（非 AU）",
            "## 五、易混 AU 对照", "## 查阅与使用规则",
        ):
            with self.subTest(section=section):
                self.assertIn(section, content)
        expected_aus = (
            1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18,
            19, 20, 22, 23, 24, 25, 26, 27, 28, 43, 44, 45, 46,
        )
        for au in expected_aus:
            with self.subTest(au=au):
                self.assertRegex(content, rf"(?m)^\| AU{au} \|")
        for pair in ("AU6 与 AU7", "AU10 与 AU15", "AU12 与 AU14",
                     "AU23 与 AU24", "AU25、AU26 与 AU27", "AU1 与 AU2",
                     "惊讶与恐惧", "真笑与社交笑"):
            with self.subTest(pair=pair):
                self.assertIn(pair, content)
        self.assertIn("不是 AU", content)
        self.assertIn("不得", content)
        self.assertIn("眨眼频率不得用于推断说谎、紧张或真实情绪", content)
        self.assertNotIn("来源与许可记录", content)
        self.assertNotIn("MIT License", content)
        self.assertNotIn("lixiaoxiao9888-create", content)
        self.assertNotIn("Copyright (c)", content)
        self.assertNotIn("<!-- N2D-P11-ACT-M06 -->", content)


class ActM01ObjectiveActionContractTests(unittest.TestCase):
    """Regression protection for ACT-M01 method text; not an automated acting-quality evaluator."""

    def test_act_m01_resource_is_the_registered_complete_method_source(self):
        root = Path(__file__).resolve().parents[1]
        rid = "n2d-p11-act-m01"
        registry = index(root, "resource-registry.json", "resources")
        self.assertIn(rid, registry)
        entry = registry[rid]
        self.assertEqual(
            entry["path"],
            "acting-performance-design/references/core.md",
        )
        self.assertEqual(entry["anchor"], "N2D-P11-ACT-M01")
        self.assertTrue(entry["include_nested_anchors"])

        source = (root / ".agents" / "skills" / entry["path"]).read_text(encoding="utf-8")
        loaded = resource(rid, root=root)
        self.assertEqual(loaded["content"], extract(source, entry["anchor"]))
        self.assertEqual(loaded["content"], source)

    def test_act_m01_five_pillars_ground_choices_in_script_and_visible_results(self):
        content = resource("n2d-p11-act-m01")["content"]
        rows = dict(re.findall(r"^\|\s*([^|]+?)\s*\|([^|]+)\|", content, re.M))
        for key, pattern in {
            "目标": r"动作.*情绪.*长期.*剧本依据",
            "障碍与代价": r"妨碍.*失去.*已知.*待核.*不虚构威胁",
            "战术": r"声量.*姿态.*视线.*反馈.*坚持.*调整.*放弃",
            "节拍": r"达成.*失效.*新信息.*关系.*触发.*前后.*可见",
            "潜台词": r"原话.*追求.*掩饰.*无据不.*不改原词",
        }.items():
            with self.subTest(key=key):
                self.assertRegex("".join(rows.get(key, "").split()), pattern)
        text = "".join(content.split())
        self.assertRegex(text, r"获准剧本.*设定.*角色.*入口状态")
        self.assertRegex(text, r"刺激.*行动.*反馈.*余态")
        self.assertRegex(text, r"不.{0,5}背景人物强加冲突")

    def test_act_m01_low_pressure_and_listener_alternatives(self):
        text = "".join(resource("n2d-p11-act-m01")["content"].split())
        for pattern in (r"独处抄[书写].{0,16}不补对手", r"延期.{0,18}遭拒.{0,16}仍可坚持",
                        r"静候.{0,12}不添小动作.{0,10}不.{0,10}恐惧",
                        r"未辨清不能先认人.{0,10}听清.{0,6}停笔",
                        r"已有知情依据可提前准备.{0,6}不能预演未知结局",
                        r"评估.*继续手中事.*消化.*延后反应.*保持不动.*保持节奏"):
            self.assertRegex(text, pattern)

    def test_act_m01_body_signals_do_not_determine_intent_or_status(self):
        text = "".join(resource("n2d-p11-act-m01")["content"].split())
        for pattern in (r"低重心不等于服从", r"快未必紧张", r"不能由抱臂推断敌意",
                        r"不凭.{0,5}呼吸判断心理", r"移近.{0,12}不能.{0,6}认定亲密",
                        r"低声.{0,10}不足以定地位"):
            self.assertRegex(text, pattern)


class ActEmotionRecipeTests(unittest.TestCase):
    def test_emotion_recipe_resource_preserves_recipe_inventory_without_provenance_material(self):
        root = Path(__file__).resolve().parents[1]
        rid = "n2d-p11-act-emotion-recipes"
        path = "acting-performance-design/references/facs-emotion-recipes.md"
        registry = index(root, "resource-registry.json", "resources")
        self.assertIn(rid, registry)
        entry = registry[rid]
        self.assertEqual(entry["path"], path)
        self.assertEqual(entry["anchor"], "N2D-P11-ACT-EMOTION-RECIPES")
        self.assertEqual(entry["kind"], "markdown")
        self.assertFalse(entry.get("dependencies"))
        self.assertEqual(sum(item["path"] == path for item in registry.values()), 1)
        self.assertEqual(sum(item.get("anchor") == entry["anchor"] for item in registry.values()), 1)

        source = (root / ".agents" / "skills" / path).read_text(encoding="utf-8")
        loaded = resource(rid, root=root)
        self.assertEqual(loaded["content"], extract(source, entry["anchor"]))
        text = loaded["content"]
        self.assertIn("## 按条件查找", text)
        sections = re.split(r"(?m)^## ", text)[1:]
        self.assertEqual(len(sections), 6)
        for group, count, section in zip("ABCDE", (7, 4, 5, 5, 5), sections):
            with self.subTest(group=group):
                self.assertTrue(section.startswith(group + "."))
                rows = re.findall(r"^\|\s*([A-E]\d+)\s+[^|]+\|([^|]+)\|([^|]+)\|", section, re.M)
                self.assertEqual([key for key, _, _ in rows], [f"{group}{i+1}" for i in range(count)])
                for key, action, alternative in rows:
                    self.assertTrue(action.strip() and alternative.strip(), key)
        self.assertNotIn("来源与许可记录", loaded["content"])
        self.assertNotIn("MIT License", loaded["content"])
        self.assertNotIn("Copyright (c)", loaded["content"])

    def test_emotion_recipe_lookup_is_independent_across_all_act_tasks(self):
        root = Path(__file__).resolve().parents[1]
        registry = index(root, "resource-registry.json", "resources")
        task_registry = index(root, "task-definitions.json", "tasks")
        rid = "n2d-p11-act-emotion-recipes"
        for number in range(1, 4):
            task_id = f"N2D-P11-ACT-T{number:02d}"
            definition = task_registry[task_id]
            self.assertEqual(definition["optional_context_choices"]["emotion_recipe_lookup"], [True, False])
            matches = [x for x in definition["conditional_resources"] if x["resource_id"] == rid]
            self.assertEqual(len(matches), 1)
            self.assertEqual(matches[0]["condition"],
                             {"op": "eq", "key": "emotion_recipe_lookup", "value": True, "optional": True})
            default_ids = [x["id"] for x in task(task_id)["resources"]]
            false_ids = [x["id"] for x in task(task_id, context={"emotion_recipe_lookup": False})["resources"]]
            true_ids = [x["id"] for x in task(task_id, context={"emotion_recipe_lookup": True})["resources"]]
            self.assertNotIn(rid, default_ids)
            self.assertNotIn(rid, false_ids)
            self.assertEqual(true_ids.count(rid), 1)

            # Each lookup trigger must be independent; all six combinations are explicit.
            for facs, au, recipes in ((True, False, False), (False, True, False),
                                      (False, False, True), (True, True, False),
                                      (True, False, True), (False, True, True),
                                      (True, True, True), (False, False, False)):
                ctx = {"facs_detail": facs, "au_dictionary_lookup": au,
                       "emotion_recipe_lookup": recipes}
                ids = {x["id"] for x in task(task_id, context=ctx)["resources"]}
                self.assertEqual("n2d-p11-act-m05" in ids, facs)
                self.assertEqual("n2d-p11-act-au-dictionary" in ids, au)
                self.assertEqual(rid in ids, recipes)
            for invalid in ("true", 1, None, []):
                with self.assertRaises(ConfigError) as error:
                    task(task_id, context={"emotion_recipe_lookup": invalid})
                self.assertEqual(error.exception.code, "INVALID_CONTEXT")

    def test_act_skill_explains_independent_recipe_lookup(self):
        root = Path(__file__).resolve().parents[1]
        skill = (root / ".agents/skills/acting-performance-design/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("emotion_recipe_lookup=true", skill)
        self.assertIn("配方仅为候选", skill)
        self.assertIn("au_dictionary_lookup=true", skill)

class HorizontalDispatchTests(unittest.TestCase):
    def test_controller_examples_resolve_without_vertical_task_execution(self):
        root = Path(__file__).resolve().parents[1]
        controller = (root / ".agents/skills/storyboard-director/references/p11-horizontal-routing.md").read_text(encoding="utf-8")
        rows = [line for line in controller.splitlines() if line.startswith("|") and "N2D-ENTRY-P11-" in line]
        cases = {"ACT": ("dialogue_or_listening", "act-m03"), "CAM": ("optics_and_focus", "cam-m03"),
                 "BLOCK": ("spatial_layout", "block-m02"), "EDIT": ("shot_assembly", "edit-m02"),
                 "REAL": ("body_motion", "real-m02"), "MARTIAL": ("character_style", "martial-character-styles"),
                 "FANTASY": ("protective_feedback", "fantasy-camera-feedback"),
                  "DIR": ("perspective", "dir-m02")}
        seen = set()
        for row in rows:
            for tid in re.findall(r"N2D-P11-[A-Z]+-T\d+", row):
                key, suffix = cases[tid.split("-")[2]]
                context = {key: True}
                if key == "perspective":
                    context.update({
                        "audience_information": True, "dramatic_beats": False,
                        "audience_tension": False, "narrative_time_space": False,
                        "visual_rhetoric": False, "genre_medium": False, "vo_os": False,
                    })
                with self.subTest(tid=tid):
                    result = task_with_context(tid, context)
                    self.assertEqual(result["dependency_order"], [])
                    ids = [x["id"] for x in result["resources"]]
                    self.assertIn("n2d-p11-" + suffix, ids)
                    self.assertIn(tid.lower(), ids)
                    self.assertFalse(any(re.fullmatch(r"n2d-p11-t\d+", i) for i in ids))
                    if key in {"dialogue_or_listening", "optics_and_focus", "spatial_layout"}:
                        self.assertFalse(any(re.match(r"n2d-p11-(real|martial|fantasy)-", i) for i in ids))
                    if key == "protective_feedback":
                        self.assertNotIn("n2d-p11-fantasy-camera-close", ids)
                    seen.add(tid)
        self.assertEqual(len(seen), 24)

    def test_vertical_director_tasks_load_dir_handoffs_without_vertical_dependencies(self):
        t01 = task("N2D-P11-T01")
        self.assertIn("n2d-p11-dir-t01", [item["id"] for item in t01["resources"]])
        t05 = task("N2D-P11-T05", context={"director_narrative_review": True})
        self.assertIn("n2d-p11-dir-t03", [item["id"] for item in t05["resources"]])
        without_review = task("N2D-P11-T05", context={"director_narrative_review": False})
        self.assertNotIn("n2d-p11-dir-t03", [item["id"] for item in without_review["resources"]])
        self.assertEqual(t01["dependencies"], ["N2D-P10-T05", "N2D-P13-T01"])
        self.assertEqual(t05["dependencies"], ["N2D-P11-T04"])
        self.assertEqual(without_review["dependencies"], ["N2D-P11-T04"])

    def test_scene_entry_prechecks_voice_before_direction(self):
        rows = {r["id"]: r["content"] for r in task("N2D-P11-T01")["resources"]}
        entry = rows["n2d-p11-t01"]
        preflight, design = entry.split("整场新建", 1)
        for required in ("声景", "固定声线锁版本", "空镜", "不造说话人", "回原场",
                         "调用 `audio-editing-design`", "audio-editing-design/SKILL.md#N2D-P13-T01"):
            self.assertIn(required, preflight)
        self.assertIn("director-narrative-design/SKILL.md#N2D-P11-DIR-T01", design)
        self.assertIn("WB01—WB07", design)
        self.assertIn("N2D-P11-TPL-BEAT", rows["n2d-p11-m01"])

    def test_extracted_director_tasks_preserve_specialist_handoffs(self):
        for number, packs in [(2, ("ACT", "BLOCK")), (3, ("CAM", "REAL", "MARTIAL", "FANTASY")),
                              (4, ("EDIT",)), (5, ("ACT", "BLOCK", "CAM", "REAL", "MARTIAL", "FANTASY", "EDIT"))]:
            content = resource(f"n2d-p11-t{number:02d}")["content"]
            suffix = "T03" if number == 5 else "T01"
            for pack in packs:
                self.assertIn(f"N2D-P11-{pack}-{suffix}", content)
                if number != 5:
                    self.assertIn(f"N2D-P11-{pack}-T02", content)
                    self.assertIn("纯诊断不写回", content)
                    self.assertIn("恢复原任务", content)


class SharedActionResourceTests(unittest.TestCase):
    def test_method_and_template_cover_the_source_without_overlap(self):
        method = resource("n2d-p11-combat-construction-and-load")
        template = resource("n2d-p11-tpl-action")
        source = (Path(__file__).resolve().parents[1] / ".agents/skills" / method["path"]).read_text(
            encoding="utf-8")
        body = method["content"]
        self.assertEqual(method["path"], template["path"])
        self.assertEqual(len(body + template["content"]), len(source))
        self.assertEqual(body + template["content"], source)
        self.assertLessEqual(len(body), 3998)
        self.assertNotIn("### N2D-P11-TPL-ACTION", body)
        self.assertNotRegex(source, r"来源迁移|覆盖追溯|Blob SHA|固定参考库")
        # Pin the independent template including its LF terminator.
        self.assertIn("N2D-P11-TPL-STATE", template["content"])
        self.assertIn("摄影与镜头语言", template["content"])
        self.assertEqual(len(template["content"]), 470)
        self.assertEqual(hashlib.sha256(template["content"].encode()).hexdigest(),
                         "f93317bcee7e48551e04bb2ee5756a2a37dff335b4a4a04b8413bd145c20ce03")


class P11LegacyModuleCutoverTests(unittest.TestCase):
    def test_legacy_p11_modules_are_retired_and_templates_have_unique_sources(self):
        root = Path(__file__).resolve().parents[1]
        registry = index(root, "resource-registry.json", "resources")

        for resource_id in ("n2d-p11-m02", "n2d-p11-m03", "n2d-p11-m04",
                            "n2d-p11-m05", "n2d-p11-m06"):
            with self.subTest(resource_id=resource_id):
                self.assertNotIn(resource_id, registry)

        retired_paths = (
            ".agents/skills/storyboard-development/references/blocking-and-spatial-design.md",
            ".agents/skills/storyboard-development/references/acting-and-action-design.md",
            ".agents/skills/storyboard-development/references/cinematic-shot-design.md",
            ".agents/skills/storyboard-development/references/action-and-combat-design.md",
            ".agents/skills/storyboard-development/references/spell-and-vfx-design.md",
        )
        for relative in retired_paths:
            with self.subTest(path=relative):
                self.assertFalse((root / relative).exists())

        action_entry = registry["n2d-p11-tpl-action"]
        self.assertEqual(
            action_entry["path"],
            "storyboard-development/references/combat-construction-and-load.md",
        )
        self.assertEqual(action_entry["anchor"], "N2D-P11-TPL-ACTION")
        self.assertEqual(sum(item.get("anchor") == "N2D-P11-TPL-ACTION" for item in registry.values()), 1)
        shared_action = resource("n2d-p11-combat-construction-and-load", root=root)
        self.assertNotIn("<!-- N2D-P11-TPL-ACTION -->", shared_action["content"])
        self.assertIn("n2d-p11-tpl-action",
                      [item["id"] for item in shared_action["resolved_dependencies"]])
        action = resource("n2d-p11-tpl-action", root=root)
        self.assertIn("动作任务｜剧本依据｜参与者与动机", action["content"])
        self.assertIn("摄影可见范围｜节奏及声音｜后态事件", action["content"])

        vfx_entry = registry["n2d-p11-tpl-vfx"]
        self.assertEqual(
            vfx_entry["path"],
            "fantasy-combat-design/references/templates-and-review.md",
        )
        self.assertEqual(vfx_entry["anchor"], "N2D-P11-TPL-VFX")
        self.assertFalse(vfx_entry.get("include_nested_anchors", False))
        self.assertEqual(sum(item.get("anchor") == "N2D-P11-TPL-VFX" for item in registry.values()), 1)
        vfx = resource("n2d-p11-tpl-vfx", root=root)
        self.assertIn("剧本机制及定位", vfx["content"])
        self.assertIn("持续/消散及后态", vfx["content"])

        # FANTASY-M07 and its nested template are extracted as disjoint resources.
        fantasy_review = resource("n2d-p11-fantasy-m07", root=root)
        self.assertNotIn("<!-- N2D-P11-TPL-VFX -->", fantasy_review["content"])
        dependency_ids = [item["id"] for item in fantasy_review["resolved_dependencies"]]
        self.assertNotIn("n2d-p11-tpl-vfx", dependency_ids)
        fantasy_plain = task("N2D-P11-FANTASY-T01", root=root, context={"spell_energy": False})
        self.assertNotIn("n2d-p11-tpl-vfx", [item["id"] for item in fantasy_plain["resources"]])
        fantasy_vfx = task("N2D-P11-FANTASY-T01", root=root, context={"spell_energy": True})
        self.assertIn("n2d-p11-tpl-vfx", [item["id"] for item in fantasy_vfx["resources"]])

    def test_p11_t02_and_t03_assemble_only_new_specialist_routes(self):
        root = Path(__file__).resolve().parents[1]
        t02 = task("N2D-P11-T02", root=root, context={"complex_space": False})
        t02_ids = [item["id"] for item in t02["resources"]]
        self.assertIn("n2d-p11-block-t01", t02_ids)
        self.assertIn("n2d-p11-act-t01", t02_ids)
        for legacy in ("n2d-p11-m02", "n2d-p11-m03"):
            self.assertNotIn(legacy, t02_ids)

        camera_only = task(
            "N2D-P11-T03", root=root,
            context={"real_action": False, "martial_action": False,
                     "fantasy_action": False, "style_fit": False},
        )
        camera_ids = [item["id"] for item in camera_only["resources"]]
        self.assertIn("n2d-p11-cam-t01", camera_ids)
        for specialist in ("n2d-p11-real-t01", "n2d-p11-martial-t01",
                           "n2d-p11-fantasy-t01"):
            self.assertNotIn(specialist, camera_ids)

        mixed = task(
            "N2D-P11-T03", root=root,
            context={"real_action": True, "martial_action": True,
                     "fantasy_action": True, "style_fit": False},
        )
        mixed_ids = [item["id"] for item in mixed["resources"]]
        self.assertIn("n2d-p11-cam-t01", mixed_ids)
        for specialist in ("n2d-p11-real-t01", "n2d-p11-martial-t01",
                           "n2d-p11-fantasy-t01"):
            self.assertIn(specialist, mixed_ids)
        for legacy in ("n2d-p11-m04", "n2d-p11-m05", "n2d-p11-m06"):
            self.assertNotIn(legacy, mixed_ids)
