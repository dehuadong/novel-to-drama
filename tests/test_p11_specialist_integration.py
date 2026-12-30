import re
import unittest
from pathlib import Path
from anchor_utils import anchor_count, has_anchor, heading_anchors

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
from production_resources import ConfigError, authority_method, index, resource, task


ROOT = Path(__file__).resolve().parents[1]


def ids(result):
    return {item["id"] for item in result["resources"]}


class P11SpecialistIntegrationTests(unittest.TestCase):
    """End-to-end contracts through the production task/resource assembler."""

    def test_retired_review_read_is_not_permission_to_execute(self):
        from production_records import RETIRED_ACTION_TASKS, validate_data
        from audit_contract import replay_requests
        from production_state import _horizontal_definition
        for tid in sorted(RETIRED_ACTION_TASKS):
            with self.subTest(task=tid):
                text = f'# 登记\n### {tid} · 复验 · 记录\n复算输入 · {{"context":{{}}}}'
                frozen = replay_requests(text, {}, history_only=True)
                self.assertEqual([key[0] for key in frozen], [tid])
                with self.assertRaises(ConfigError) as error:
                    replay_requests(text, {})
                self.assertEqual(error.exception.code, "HISTORICAL_TASK_UNVERIFIED")
                with self.assertRaises(ConfigError):
                    _horizontal_definition(tid, {})
                if tid.endswith("T01"):
                    continue
                payload = dict(instance_id="original", task_id=tid, definition_version="1",
                               mode="review" if tid.endswith("T03") else "diagnosis",
                               range="EP0001", target_locator="SC000001", script_revision="v1",
                               script_sha256="a"*64, findings=[], conclusion="未修改",
                               source_refs=[dict(artifact_id="scene", revision="v1", sha256="b"*64)])
                validate_data("professional_review", payload)
                for change in (dict(definition_version="2"), dict(task_id="N2D-P11-UNKNOWN-T03"),
                               dict(instance_id=""), dict(script_sha256="")):
                    with self.assertRaises(ConfigError):
                        validate_data("professional_review", dict(payload, **change))

    def test_embedded_templates_keep_exact_scope_and_body(self):
        registry = index(ROOT, "resource-registry.json", "resources")
        tasks = index(ROOT, "task-definitions.json", "tasks")
        for pack, flag, template in (("ACT", "world_state", "state"),
                                     ("ACT", "state_template", "state"),
                                     ("ACT", "shot_template", "shot"),
                                     ("CAM", "world_state", "state"),
                                     ("CAM", "space_template", "space"),
                                     ("CAM", "storyboard_previsualization", "panel"),
                                     ("BLOCK", "storyboard_previsualization", "panel"),
                                     ("BLOCK", "world_state", "state"),
                                     ("BLOCK", "space_template", "space"),
                                     ("BLOCK", "shot_template", "shot"),
                                     ("EDIT", "storyboard_previsualization", "panel")):
            tid = f"N2D-P11-{pack}-T01"
            owner = registry[tid.lower()]["path"].split("/")[0]
            key = "n2d-p11-tpl-" + template
            row = resource(key)
            args = tasks, registry, owner, tid, row["path"], row["anchor"]
            with self.subTest(task=tid, template=template):
                rows = task(tid, context={flag: True})["resources"]
                self.assertEqual(sum(r["content"].count(row["content"]) for r in rows), 1)
                claim = authority_method(*args, root=ROOT, contexts=[{flag: True}])
                self.assertEqual((claim["resource"], claim["source"], claim["size"]),
                                 (key, "conditional", len(row["content"])))
                with self.assertRaises(ConfigError) as error:
                    authority_method(*args, root=ROOT, contexts=[{flag: False}])
                self.assertEqual(error.exception.code, "CONDITION_NOT_MET")

        # State verification needs neither main-shot methods nor permission to claim them.
        tid = "N2D-P11-ACT-T01"
        context = {"world_state": True, "shot_template": False}
        shot = resource("n2d-p11-tpl-shot")
        rows = task(tid, context=context)["resources"]
        self.assertEqual(sum(r["content"].count(shot["content"]) for r in rows), 0)
        with self.assertRaises(ConfigError) as error:
            authority_method(tasks, registry, "acting-performance-design", tid, shot["path"],
                             shot["anchor"], root=ROOT, contexts=[context])
        self.assertEqual(error.exception.code, "CONDITION_NOT_MET")

    def test_nested_templates_once_in_tasks_and_independent_dependencies(self):
        templates = {name: resource("n2d-p11-tpl-" + name)["content"]
                     for name in ("shot", "space", "state", "panel")}

        def check(rows, names):
            for name in names:
                self.assertEqual(sum(row["content"].count(templates[name]) for row in rows), 1, name)
                self.assertNotIn("n2d-p11-tpl-" + name, {row["id"] for row in rows})

        self.assertEqual(resource("n2d-p11-edit-m01")["resolved_dependencies"], [])
        for n in range(1, 8):
            rows = resource(f"n2d-p11-block-m{n:02d}")["resolved_dependencies"]
            self.assertEqual([r["id"] for r in rows], ["n2d-p11-block-m01"] if n > 1 else [])
        for pack in ("CAM", "BLOCK", "EDIT"):
            for n in range(1, 4):
                tid = f"N2D-P11-{pack}-T0{n}"
                context = {"storyboard_previsualization": True}
                if pack == "CAM":
                    context["world_state_space"] = True
                elif pack == "BLOCK":
                    context.update(world_state=True, space_template=True)
                with self.subTest(task=tid):
                    rows = task(tid, context=context)["resources"]
                    if pack in ("CAM", "BLOCK"):
                        check(rows, ("panel",))
                        for name in ("space", "state"):
                            self.assertEqual(sum(r["content"].count(templates[name]) for r in rows), 1)
                        self.assertFalse(any(templates["shot"] in r["content"] for r in rows))
                    else:
                        check(rows, ("panel",))
                        for name in ("shot", "state", "space"):
                            self.assertFalse(any(templates[name] in r["content"] for r in rows))

    def test_scene_method_requires_actual_call_owner_and_anchor(self):
        from production_provenance import _authority
        header = ("权威源：storyboard-development / N2D-P11-T01 → "
                  "storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01；")

        def check(claim, calls):
            return _authority(header + claim, "storyboard", "", contexts=calls, installation=None,
                              project=None, state=None, workline=None, rows=[], evidence=[])

        for owner, tid, method in (
            ("visual-effects-design", "N2D-P11-VFX-T01", "SKILL.md#N2D-P11-TPL-VFX"),
            ("fight-scene-director", "N2D-P11-FIGHT-T01", "references/choreography-and-camera.md#N2D-P11-FIGHT-M02"),
            ("fight-scene-director", "N2D-P11-FIGHT-T01", "references/output-format.md#N2D-P11-FIGHT-M03"),
        ):
            claim = f"{owner} / {tid} → {owner}/{method}"
            calls = {tid: [{}]}
            self.assertEqual(check(claim, calls), [])
            self.assertTrue(check(claim, {}))
            self.assertTrue(check(claim.replace(owner, "storyboard-development", 1), calls))
            self.assertTrue(check(claim + "-MISSING", calls))
            self.assertTrue(check(claim.replace(method, "SKILL.md#" + tid), calls))

    def test_vfx_provenance_requires_method_not_another_section(self):
        from unittest.mock import patch
        from production_provenance import _authority
        from production_state import _snapshot

        registry = index(ROOT, "resource-registry.json", "resources")
        entry = registry["n2d-p11-tpl-vfx"]
        expected = _snapshot(resource(entry["id"])["content"])

        def check(tid):
            header = ("权威源：storyboard-development / N2D-P11-T01 → "
                      "storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01；"
                      f"visual-effects-design / {tid} → visual-effects-design/SKILL.md#N2D-P11-TPL-VFX")
            evidence = []
            errors = _authority(header, "storyboard", "", contexts={tid: [{}]}, installation=None,
                                project=None, state=None, workline=None, rows=[], evidence=evidence)
            return errors, evidence[-1].get("revision")

        for mode in range(1, 4):
            tid = f"N2D-P11-VFX-T0{mode}"
            self.assertEqual(check(tid), ([], expected))
        with patch("production_resources.index", side_effect=lambda root, name, key:
                   registry if key == "resources" else index(root, name, key)):
            for title in ("视觉特效设计", "请求路由", "按效果选择关键细节", "铜镜显形", "剑气撞盾", "水墨转场"):
                with self.subTest(title=title), patch.dict(entry, heading=title):
                    errors, revision = check("N2D-P11-VFX-T01")
                    self.assertIn("expected the registered VFX method", str(errors))
                    self.assertIsNone(revision)
            self.assertEqual(check("N2D-P11-VFX-T01"), ([], expected))

    def test_whole_method_requires_unique_identity_and_actual_task_use(self):
        from production_resources import authority_method
        from production_state import _snapshot
        tasks = index(ROOT, "task-definitions.json", "tasks")
        registry = index(ROOT, "resource-registry.json", "resources")
        key = "n2d-p11-fight-m02"
        row = registry[key]

        def resolve(entries, path=row["path"], anchor=key.upper()):
            return authority_method(tasks, entries, "fight-scene-director", "N2D-P11-FIGHT-T01",
                                    path, anchor, root=ROOT)

        self.assertNotIn("anchor", row)
        unused = "n2d-p11-fight-m06"
        with self.assertRaises(ConfigError) as error:
            resolve(registry, registry[unused]["path"], unused.upper())
        self.assertEqual(error.exception.code, "TASK_RESOURCE_MISMATCH")
        for entries, path in (
            (registry, registry[unused]["path"]),
            ({**registry, key: dict(row, heading="missing")}, row["path"]),
            ({**registry, key: dict(row, anchor="N2D-P11-OTHER")}, row["path"]),
            ({**registry, "other": dict(row, id="other", anchor=key.upper())}, row["path"]),
        ):
            with self.assertRaises(ConfigError) as error:
                resolve(entries, path)
            self.assertEqual(error.exception.code, "METHOD_LOCATION_MISMATCH")
        result = resolve(registry)
        self.assertEqual(result["resource"], key)
        content = (ROOT / ".agents/skills" / row["path"]).read_text(encoding="utf-8")
        self.assertEqual(result["revision"], _snapshot(content))
        self.assertEqual(result["size"], len(content))

    def test_only_local_files_are_needed_for_action_and_effect_methods(self):
        import tempfile
        import shutil
        for slug, owner, required in (
            ("fight-scene-director", "FIGHT", ["references/choreography-and-camera.md",
                                               "references/output-format.md"]),
            ("visual-effects-design", "VFX", []),
        ):
            with tempfile.TemporaryDirectory() as tmp:
                package = Path(tmp) / slug
                shutil.copytree(ROOT / ".agents" / "skills" / slug, package)
                entry = (package / "SKILL.md").read_text(encoding="utf-8")
                links = re.findall(r"\]\(([^)]+)\)", entry)
                for path in links:
                    self.assertTrue((package / path).resolve().is_relative_to(package))
                    self.assertTrue((package / path).read_text(encoding="utf-8").strip())
                self.assertFalse(set(required) - set(links))
                if not required:
                    self.assertEqual(list(package.rglob("*")), [package / "SKILL.md"])
                for mode in (1, 2, 3):
                    rows = task(f"N2D-P11-{owner}-T0{mode}")["resources"]
                    self.assertEqual({r["path"] for r in rows if r["path"].startswith(slug + "/")},
                                     {slug + "/" + f for f in ["SKILL.md", *required]})
                    for row in rows:
                        if row["path"].startswith(slug + "/"):
                            self.assertIn(row["content"], (Path(tmp) / row["path"]).read_text(encoding="utf-8"))

    def test_act_dialogue_and_emotion_content_across_consumers(self):
        dialogue, emotion = "n2d-p11-act-m03", "n2d-p11-act-m04"
        shot = "n2d-p11-tpl-shot"
        sources = {key: resource(key)["content"] for key in (dialogue, emotion, shot)}
        self.assertIn("发音字数", sources[shot])
        self.assertIn("重叠动作不重复计时", sources[shot])
        for owner in ("ACT", "BLOCK", "EDIT"):
            if owner == "ACT":
                keys = ("dialogue_or_listening", "emotional_arc_or_choreography")
            else:
                keys = ("acting_dialogue", "acting_emotion" if owner in ("BLOCK", "EDIT") else "acting_reaction")
            for number in range(1, 4):
                tid = f"N2D-P11-{owner}-T{number:02d}"
                for flags in ((False, False), (True, False), (False, True), (True, True)):
                    context = dict(zip(keys, flags))
                    expected = dict(zip((dialogue, emotion), flags))
                    expected[shot] = False
                    for budget in ((False, True) if owner in ("ACT", "BLOCK") else (False,)):
                        if budget:
                            context["shot_template"] = True
                            expected[shot] = True
                        with self.subTest(task=tid, flags=flags, budget=budget):
                            items = task(tid, context=context)["resources"]
                            for key, required in expected.items():
                                count = sum(r["content"].count(sources[key]) for r in items)
                                self.assertEqual(count, int(required), key)


    def test_act_core_and_profile_reach_direct_and_external_consumers_intact(self):
        root = ROOT / ".agents/skills/acting-performance-design/references"
        core, profile = "n2d-p11-act-m01", "n2d-p11-act-m02"
        sources = {core: (root / "core.md").read_text(encoding="utf-8"),
                   profile: (root / "character-performance.md").read_text(encoding="utf-8")}
        for rid, body in sources.items():
            self.assertTrue(body.strip())
            self.assertEqual(resource(rid)["content"], body)

        def check(tid, context, expected):
            with self.subTest(task=tid, context=context):
                items = task(tid, context=context)["resources"]
                self.assertEqual([(r["id"], r["content"]) for r in items if r["id"] in sources],
                                 [(rid, sources[rid]) for rid in expected])

        for number in range(1, 4):
            tid = f"N2D-P11-ACT-T{number:02d}"
            check(tid, {}, [core])
            check(tid, {"character_profile": True}, [core, profile])
            for owner in ("BLOCK", "EDIT"):
                external = f"N2D-P11-{owner}-T{number:02d}"
                check(external, {"acting_dialogue": True}, [core])
                if owner in ("BLOCK", "EDIT"):
                    check(external, {"acting_emotion": True}, [core])
                else:
                    check(external, {"acting_reaction": True}, [core, profile])


    def test_dir_all_three_tasks_load_exact_core_and_condition_closure(self):
        # Expected module membership is explicit, independent of registry definitions.
        cases = {
            "perspective": {2},
            "audience_information": {2, 3},
            "dramatic_beats": {4},
            "audience_tension": {5},
            "narrative_time_space": {6},
            "visual_rhetoric": {7},
            "genre_medium": {8},
            "vo_os": {9},
        }
        def check_contents(result):
            for item in result["resources"]:
                self.assertTrue(item["content"].strip(), item["id"])
                self.assertEqual(item["content"], resource(item["id"])["content"], item["id"])

        off = dict.fromkeys(cases, False)
        def module_ids(nums):
            return {f"n2d-p11-dir-m{n:02d}" for n in nums}
        for n in range(1, 4):
            tid = f"N2D-P11-DIR-T{n:02d}"
            required = {tid.lower(), "p11-horizontal-call-contract",
                        "n2d-p11-dir-output-templates"} | module_ids({1} if n == 1 else {1, 10})
            if n >= 2:
                required.add("n2d-p11-professional-review-evidence")
            with self.subTest(task=tid, case="all false"):
                result = task(tid, context=off)
                self.assertEqual(result["dependencies"], [])
                self.assertEqual(result["dependency_order"], [])
                self.assertEqual(ids(result), required)
                check_contents(result)
                text = next(r["content"] for r in result["resources"] if r["id"] == tid.lower())
                self.assertNotIn(tid, text)
                self.assertEqual(resource(tid.lower())["anchor"], tid)
                self.assertIn("请求路由", text)
            for key, expected in cases.items():
                with self.subTest(task=tid, case=key):
                    result = task(tid, context=dict(off, **{key: True}))
                    self.assertEqual(ids(result), required | module_ids(expected))
                    self.assertEqual(len(result["resources"]), len(ids(result)))
                    check_contents(result)
            for enabled in (("audience_information", "audience_tension"),
                            ("perspective", "vo_os"), tuple(cases)):
                with self.subTest(task=tid, case=enabled):
                    result = task(tid, context=dict(off, **dict.fromkeys(enabled, True)))
                    expected = set().union(*(cases[key] for key in enabled))
                    self.assertEqual(ids(result), required | module_ids(expected))
                    self.assertEqual(len(result["resources"]), len(ids(result)))
                    check_contents(result)
            for key in cases:
                with self.subTest(task=tid, missing=key):
                    with self.assertRaises(ConfigError) as error:
                        task(tid, context={k: v for k, v in off.items() if k != key})
                    self.assertEqual(error.exception.code, "CONTEXT_REQUIRED")
                for invalid in (None, 1, "false"):
                    with self.subTest(task=tid, invalid=key, value=invalid):
                        with self.assertRaises(ConfigError) as error:
                            task(tid, context=dict(off, **{key: invalid}))
                        self.assertEqual(error.exception.code, "INVALID_CONTEXT")

    def test_framing_through_crowd_and_action_tasks(self):
        folder = ROOT / ".agents/skills/cinematography-design/references"
        framing = (folder / "composition-and-framing.md").read_text(encoding="utf-8")
        cases = {"CAM": ("crowd_behavior",),
                 "BLOCK": ("camera_composition",),
                 }
        for owner, keys in cases.items():
            for key in keys:
                for number in range(1, 4):
                    with self.subTest(owner=owner, key=key, number=number):
                        rows = task(f"N2D-P11-{owner}-T{number:02d}", context={key: True})["resources"]
                        self.assertEqual([r["content"] for r in rows if r["id"] == "n2d-p11-cam-m05"], [framing])
                        self.assertNotIn("n2d-p11-cam-m06", [r["id"] for r in rows])

    def test_framing_and_light_preserve_conditional_exceptions(self):
        context = {"composition_and_framing": True, "lighting_color_and_texture": True}
        rows = task("N2D-P11-CAM-T03", context=context)["resources"]
        bodies = {r["id"]: re.sub(r"\s+", "", r["content"]) for r in rows}
        # Check selected directions in the assembled methods, not whether a shot actually works.
        for rule in (
            r"被挡(?:不等于|不代表|不能视为)离场",
            r"前肩挡[^。]*?先[^。]*?(?:侧移|升降)",
            r"遮罩未知[^。]*?(?:待证|待核)",
            r"全程[^。]*?安全区[^。]*?可辨时(?:允许|可以|可)裁切",
        ):
            with self.subTest(rule=rule):
                self.assertRegex(bodies["n2d-p11-cam-m05"], rule)
        for rule in (
            r"仅换机位[^。]*?世界光源(?:不动|不变|保持原位)",
            r"只辨姿态[^。]*?可(?:以)?留黑",
            r"须读眼神[^。]*?眼区无细节[^。]*?(?:不成立|不可用)",
            r"(?:不得|禁止|不能)无源增灯",
            r"切镜(?:不|不能|不得)重置介质",
        ):
            with self.subTest(rule=rule):
                self.assertRegex(bodies["n2d-p11-cam-m06"], rule)

    def test_focus_and_motion_payloads_through_external_tasks(self):
        folder = ROOT / ".agents/skills/cinematography-design/references"
        optics = (folder / "optics-and-focus.md").read_text(encoding="utf-8")
        movement = (folder / "camera-movement.md").read_text(encoding="utf-8")
        cases = [("EDIT", "spatial_reconstruction"), ("EDIT", "camera_movement")]
        for owner, key in cases:
            for number in range(1, 4):
                with self.subTest(owner=owner, number=number, key=key):
                    rows = task(f"N2D-P11-{owner}-T{number:02d}", context={key: True})["resources"]
                    self.assertEqual([r["content"] for r in rows if r["id"] == "n2d-p11-cam-m03"], [optics])
                    self.assertEqual([r["content"] for r in rows if r["id"] == "n2d-p11-cam-m04"],
                                     [] if key in ("camera_focus", "camera_optics") else [movement])

    def test_camera_sources_keep_external_scope_without_dispatch(self):
        tasks = index(ROOT, "task-definitions.json", "tasks")
        registry = index(ROOT, "resource-registry.json", "resources")
        for n in range(1, 4):
            for pack, owner, method, flags in (
                ("BLOCK", "scene-blocking-design", 1, [{"camera_geometry": True}]),
                ("EDIT", "editing-and-transition-design", 3,
                 [{"camera_movement": True}, {"spatial_reconstruction": True}]),
            ):
                tid = f"N2D-P11-{pack}-T{n:02d}"
                key = f"n2d-p11-cam-m{method:02d}"
                args = tasks, registry, owner, tid, registry[key]["path"], key.upper()
                for flag in flags:
                    claim = authority_method(*args, root=ROOT, contexts=[flag])
                    self.assertEqual(claim["resource"], key)
                    self.assertEqual(claim["size"], len(resource(key)["content"]))
                with self.assertRaises(ConfigError) as error:
                    authority_method(*args, root=ROOT, contexts=[{}])
                self.assertEqual(error.exception.code, "CONDITION_NOT_MET")

    def test_optics_and_motion_keep_distinct_failure_conditions(self):
        rows = task("N2D-P11-CAM-T03", context={"camera_movement": True, "optics_and_focus": True})["resources"]
        bodies = {r["id"]: re.sub(r"\s+", "", r["content"]) for r in rows}
        optics = bodies["n2d-p11-cam-m03"]
        motion = bodies["n2d-p11-cam-m04"]
        # Guard selected rule directions. Actual shot visibility still requires review.
        for pattern in (
            r"同一观察点仅变焦[^。]*?不(?:改变|影响)前后景相对透视",
            r"靠近主体时缩短焦距，远离时加长焦距",
            r"同时可读时，(?:不能|不得|不可)用先后移焦替代",
            r"交点越出有效镜面[^。]*?(?:看不到|无法看到)该点的反射",
        ):
            with self.subTest(rule=pattern):
                self.assertRegex(optics, pattern)
        for pattern in (
            r"主体移动(?:可|可以)跟焦",
            r"中途穿墙仍(?:不可用|不可行|须拒用)",
            r"变焦(?:不能|无法)使受阻路径成立",
            r"撤去[^。]*?重查[^。]*?关键手位",
        ):
            with self.subTest(rule=pattern):
                self.assertRegex(motion, pattern)

    def test_camera_methods_reach_external_consumers_without_dispatch(self):
        folder = ROOT / ".agents/skills/cinematography-design/references"
        core = (folder / "camera-core.md").read_text(encoding="utf-8")
        geometry = (folder / "camera-geometry-and-axis.md").read_text(encoding="utf-8")
        cases = [("BLOCK", {"camera_geometry": True}), ("EDIT", {"spatial_reconstruction": True})]
        for owner, context in cases:
            for number in range(1, 4):
                with self.subTest(owner=owner, number=number, context=context):
                    rows = task(f"N2D-P11-{owner}-T{number:02d}", context=context)["resources"]
                    self.assertEqual([r["content"] for r in rows if r["id"] == "n2d-p11-cam-m01"], [core])
                    self.assertEqual([r["content"] for r in rows if r["id"] == "n2d-p11-cam-m02"],
                                     [] if "action_camera" in context else [geometry])
                    self.assertFalse(any(r["id"].startswith("n2d-p11-cam-t") for r in rows))

    def test_camera_geometry_keeps_directional_safeguards_in_review(self):
        rows = task("N2D-P11-CAM-T03", context={"camera_geometry": True})["resources"]
        bodies = {r["id"]: re.sub(r"\s+", "", r["content"]) for r in rows}
        core = bodies["n2d-p11-cam-m01"]
        for axis in ("景别轴", "机位轴", "焦段轴", "运镜轴"):
            self.assertIn(axis, core)
        self.assertRegex(core, r"固定镜[也仍须需应要]*(?:检查|核对)主体移动")
        geometry = bodies["n2d-p11-cam-m02"]
        # These check selected rule directions, not physical feasibility of a shot.
        for pattern in (
            r"中途穿墙(?:仍|也)?(?:不可达|不可通行|不能通过)",
            r"净空未知[，、](?:暂停|暂缓)",
            r"(?:画外|出框)、(?:被挡|遮挡)或失焦(?:不改变|不影响)在场与持有",
            r"(?:正对|面向)镜头[，其]*右肩(?:在|位于)画面左侧[，。]背对镜头(?:则)?(?:在|位于)画面右侧",
            r"完全重叠时[，]?后方目标(?:不可见|看不见)",
            r"无关细节(?:本身)?(?:不足以|不能)换侧",
        ):
            with self.subTest(rule=pattern):
                self.assertRegex(geometry, pattern)
        for kind, evidence in (("连续过轴", "可达路径"), ("中立观察", "参照"),
                               ("人物换位", "证实位移")):
            self.assertRegex(geometry, rf"\|[^|]*{kind}[^|]*\|[^|]*{evidence}")

    def test_camera_slices_match_source_across_direct_and_external_calls(self):
        source = (ROOT / ".agents/skills/cinematography-design/SKILL.md").read_text(encoding="utf-8")
        start = source.index("## 请求路由")
        self.assertEqual(resource("p11-cam-entry")["content"], source[source.index("# 摄影"):])
        expected = source[start:]
        for i in range(1, 4):
            rows = task(f"N2D-P11-CAM-T{i:02d}")["resources"]
            self.assertEqual([r["content"] for r in rows if r["id"] == f"n2d-p11-cam-t{i:02d}"], [expected])
        vertical = task("N2D-P11-T03", context={"style_fit": False})
        self.assertNotIn("n2d-p11-cam-t01", ids(vertical))
        for owner in ("FIGHT", "VFX"):
            self.assertNotIn("p11-cam-entry", ids(task(f"N2D-P11-{owner}-T01")))

    def test_camera_review_permissions_and_recovery_in_assembled_delivery(self):
        for i in (2, 3):
            rows = task(f"N2D-P11-CAM-T{i:02d}")["resources"]
            body = next(row["content"] for row in rows if row["id"] == "n2d-p11-cam-m07")
            sections = re.split(r"(?m)^## ", body)
            review, repair = [re.sub(r"\s+", "", part) for part in sections[-2:]]
            self.assertRegex(review, r"diagnosis.{1,12}review[`均都]*(?:不得|禁止|不可)(?:改写|修改|写回)被审稿")
            self.assertRegex(review, r"追加.{0,8}professional_review[`，、并]*(?:保留|保全|保存)历史")
            self.assertRegex(repair, r"(?:只在|仅在|须获)明确授权后[才方可以`]*revision[`可]*(?:修改|修订)指定摄影源")
            self.assertRegex(repair, r"[，。](?:保留|保存)原版")
            self.assertRegex(repair, r"projectaffected.*[，。后](?:重跑|重新执行)原失败检查.*通过后[，才方可]*(?:恢复|续接)原任务")

    def test_block_method_sources_follow_the_actual_request(self):
        tasks = index(ROOT, "task-definitions.json", "tasks")
        registry = index(ROOT, "resource-registry.json", "resources")
        flags = (None, "spatial_layout", "relationship_geometry", "crowd_behavior",
                 "prop_interaction", "spatial_continuity", None)
        for number in range(1, 4):
            tid = f"N2D-P11-BLOCK-T{number:02d}"
            for n, flag in enumerate(flags, 1):
                key = f"n2d-p11-block-m{n:02d}"
                path = registry[key]["path"]
                args = tasks, registry, "scene-blocking-design", tid, path, key.upper()
                with self.subTest(task=tid, method=key):
                    context = {flag: True} if flag else {}
                    claim = authority_method(*args, root=ROOT, contexts=[context])
                    source = (ROOT / ".agents/skills" / path).read_text(encoding="utf-8")
                    self.assertEqual((claim["resource"], claim["size"]), (key, len(source)))
                    if flag:
                        with self.assertRaises(ConfigError) as error:
                            authority_method(*args, root=ROOT, contexts=[{flag: False}])
                        self.assertEqual(error.exception.code, "CONDITION_NOT_MET")

    def test_block_core_and_layout_through_external_consumers(self):
        core, layout, delivery = (f"n2d-p11-block-m{n:02d}" for n in (1, 2, 7))
        folder = ROOT / ".agents/skills/scene-blocking-design/references"
        bodies = {core: (folder / "core.md").read_text(encoding="utf-8"),
                  layout: (folder / "spatial-layout-and-paths.md").read_text(encoding="utf-8")}
        for rid, body in bodies.items():
            item = resource(rid)
            self.assertEqual(item["content"], body)
            deps = {row["id"] for row in item["resolved_dependencies"]}
            self.assertNotIn(delivery, deps)
            self.assertEqual(core in deps, rid == layout)
            self.assertEqual(deps, {core} if rid == layout else set())
        tasks = index(ROOT, "task-definitions.json", "tasks")
        registry = index(ROOT, "resource-registry.json", "resources")
        space = resource("n2d-p11-tpl-space")
        for owner, key, needs_layout in (
            ("EDIT", "spatial_layout", True),
            ("EDIT", "spatial_reconstruction", True), ("EDIT", "prop_interaction", False),
        ):
            for n in range(1, 4):
                tid = f"N2D-P11-{owner}-T0{n}"
                for context in ({}, {key: False}, {key: True}):
                    with self.subTest(task=tid, context=context):
                        rows = task(tid, context=context)["resources"]
                        self.assertNotIn(delivery, {row["id"] for row in rows})
                        self.assertEqual(sum(r["content"].count(space["content"]) for r in rows), int(bool(context.get(key))))
                        camera = {r["id"] for r in rows if r["id"].startswith("n2d-p11-cam-")}
                        expected_cam = {f"n2d-p11-cam-m0{i}" for i in range(1, 5)}
                        self.assertEqual(camera, expected_cam if key == "spatial_reconstruction" and context.get(key) else set())
                        args = tasks, registry, "editing-and-transition-design", tid, space["path"], space["anchor"]
                        if context.get(key):
                            source = authority_method(*args, root=ROOT, contexts=[context])
                            self.assertEqual(source["resource"], space["id"])
                        else:
                            with self.assertRaises(ConfigError) as error:
                                authority_method(*args, root=ROOT, contexts=[context])
                            self.assertEqual(error.exception.code, "CONDITION_NOT_MET")
                        selected = [(r["id"], r["content"]) for r in rows if r["id"] in bodies]
                        expected = [core, layout] if needs_layout else [core]
                        self.assertEqual(selected, [(k, bodies[k]) for k in expected]
                                         if context.get(key) else [])

    def test_prop_method_reaches_external_consumers_without_block_delivery(self):
        rid = "n2d-p11-block-m05"
        path = ROOT / ".agents/skills/scene-blocking-design/references/prop-interaction-and-state.md"
        body = path.read_text(encoding="utf-8")
        standalone = resource(rid)
        self.assertEqual(standalone["content"], body)
        dependencies = {row["id"] for row in standalone["resolved_dependencies"]}
        self.assertEqual(dependencies, {"n2d-p11-block-m01"})
        self.assertNotIn("n2d-p11-block-m07", dependencies)
        for owner in ("EDIT",):
            for n in range(1, 4):
                tid = f"N2D-P11-{owner}-T0{n}"
                for ctx in ({}, {"prop_interaction": False}, {"prop_interaction": True}):
                    with self.subTest(task=tid, context=ctx):
                        rows = task(tid, context=ctx)["resources"]
                        self.assertEqual([r["content"] for r in rows if r["id"] == rid],
                                         [body] if ctx.get("prop_interaction") else [])
                        self.assertNotIn("n2d-p11-block-m07", {r["id"] for r in rows})

    def test_director_boundaries_and_actual_mapping(self):
        cfg = {"production_spec":{"planning_contract":"director_segments_v1"}}
        def load(tid, **kwargs):
            return [r["id"] for r in task(tid,context=kwargs,project_config=cfg)["resources"]]
        for owner in ("BLOCK","EDIT"):
            for n in range(1,4):
                tid = f"N2D-P11-{owner}-T0{n}"
                self.assertNotIn("n2d-p11-m10-boundary",load(tid))
                source = load(tid,segment_boundary=True)
                self.assertEqual(source.count("n2d-p11-m10-boundary"),1)
                self.assertNotIn("n2d-p12-m06",source)
                if owner == "EDIT":
                    self.assertIn("n2d-p12-m07",load(tid,segment_audio=True))
                    self.assertNotIn("n2d-p12-m07",load(tid,segment_boundary=True,downstream_mapping=True))
                self.assertNotIn("n2d-p11-m10",source)
                self.assertIn("n2d-p12-m06",load(tid,segment_boundary=True,downstream_mapping=True))
        with self.assertRaisesRegex(ValueError,"segment_boundary"):
            load("N2D-P11-CAM-T02",segment_boundary=True)

    def test_spatial_continuity_body_and_boundary_consumers(self):
        from itertools import product

        rid = "n2d-p11-block-m06"
        path = ROOT / ".agents/skills/scene-blocking-design/references/spatial-continuity-and-review.md"
        body = path.read_text(encoding="utf-8")
        item = resource(rid)
        self.assertEqual(item["content"], body)
        deps = {row["id"] for row in item["resolved_dependencies"]}
        self.assertEqual(deps, {"n2d-p11-block-m01"})
        self.assertNotIn("n2d-p11-block-m07", deps)
        consumers = {
            "BLOCK": ("spatial_continuity", "segment_boundary"),
            "EDIT": ("spatial_layout", "spatial_reconstruction"),
        }
        for owner, keys in consumers.items():
            for n in range(1, 4):
                tid = f"N2D-P11-{owner}-T0{n}"
                for values in product((None, False, True), repeat=len(keys)):
                    ctx = {k: v for k, v in zip(keys, values) if v is not None}
                    with self.subTest(task=tid, context=ctx):
                        rows = task(tid, context=ctx)["resources"]
                        loaded = any(values)
                        self.assertEqual([r["content"] for r in rows if r["id"] == rid],
                                         [body] if loaded else [])
                        order = [r["id"] for r in rows]
                        if loaded:
                            self.assertTrue(deps <= set(order[:order.index(rid)]))
                        if owner == "BLOCK":
                            enabled = bool(ctx.get("segment_boundary"))
                            self.assertEqual(order.count("n2d-p12-m06"), int(enabled))
                            child = resource("n2d-p12-tpl-boundary")
                            self.assertNotIn(child["id"], order)
                            self.assertEqual(sum(r["content"].count(child["content"]) for r in rows), int(enabled))
                        else:
                            self.assertNotIn("n2d-p11-block-m07", order)

    def test_block_boundary_source_requires_real_segment_even_after_compaction(self):
        tasks = index(ROOT, "task-definitions.json", "tasks")
        registry = index(ROOT, "resource-registry.json", "resources")
        child = resource("n2d-p12-tpl-boundary")
        for number in range(1, 4):
            tid = f"N2D-P11-BLOCK-T{number:02d}"
            args = tasks, registry, "scene-blocking-design", tid, child["path"], child["anchor"]
            claim = authority_method(*args, root=ROOT, contexts=[{"segment_boundary": True}])
            self.assertEqual((claim["resource"], claim["source"], claim["size"]),
                             (child["id"], "conditional", len(child["content"])))
            for context in ({}, {"spatial_continuity": True, "segment_boundary": False}):
                with self.assertRaises(ConfigError) as error:
                    authority_method(*args, root=ROOT, contexts=[context])
                self.assertEqual(error.exception.code, "CONDITION_NOT_MET")

    def test_camera_uses_existing_layout_without_blocking_methods(self):
        for n in range(1, 4):
            tid = f"N2D-P11-CAM-T0{n}"
            for key in ("spatial_layout", "crowd_behavior"):
                for ctx in ({}, {key: False}, {key: True}):
                    with self.subTest(task=tid, context=ctx):
                        selected = ids(task(tid, context=ctx))
                        self.assertFalse(any(k.startswith("n2d-p11-block-") for k in selected))
                        self.assertEqual("n2d-p11-cam-m02" in selected, bool(ctx.get(key)))
                        self.assertEqual("n2d-p11-cam-m05" in selected, key == "crowd_behavior" and bool(ctx.get(key)))

    def test_block_information_and_crowd_constraints_in_assembled_methods(self):
        rows = task("N2D-P11-BLOCK-T03", context={"crowd_behavior": True, "relationship_geometry": True})["resources"]
        methods = {row["id"]: re.sub(r"\s+", "", row["content"]) for row in rows}
        relation = methods["n2d-p11-block-m03"]
        crowd = methods["n2d-p11-block-m04"]
        self.assertIn("诊断只读", methods["n2d-p11-block-t03"])
        self.assertIn("回原实例原位置重验", methods["n2d-p11-block-m07"])
        self.assertIn("未获信息者不得提前反应", methods["n2d-p11-block-m01"])
        self.assertRegex(relation, r"未(?:获知|得知|收到)[^。]*(?:不得|不能|不可)提前[^。]*(?:权限|授权)")
        self.assertRegex(relation, r"低位(?:不等于|不代表|并非)失权")
        self.assertRegex(relation, r"接近(?:不等于|不代表|并非)同意")
        for rule in (
            r"共同提示[^。]*可以同步",
            r"不必恢复",
            r"具名[^。]*有台词[^。]*(?<!不)(?:保留|保持)独立(?:角色)?身份",
            r"不能把必要反馈降成背景",
            r"(?<!不)(?:保留|继承)画外在场者",
            r"(?:只有|仅在|只在)[^。；]*(?:接收|任务|传播)[^。；]*?"
            r"(?:(?<!没)有差异|不同|不一致)(?:时|才|时才)(?:安排|采用|考虑)错峰",
            r"净初态[^。]*起始[^。]*时间轴[^。]*变化",
            r"内部分类[^。]*(?:不得|禁止|不能)投喂",
        ):
            self.assertRegex(crowd, rule)
        self.assertNotRegex(crowd, r"七段式|(?:^|[。；，|])(?:必须|强制)(?:全员)?错峰")

    def test_block_spatial_constraints_in_consumed_methods(self):
        rows = task("N2D-P11-BLOCK-T02", context={"spatial_layout": True})["resources"]
        methods = {r["id"]: re.sub(r"\s+", "", r["content"]) for r in rows}
        core = methods["n2d-p11-block-m01"]
        layout = methods["n2d-p11-block-m02"]
        for rule in (
            r"初建[^。]*(?:无需|不要求)旧镜号",
            r"能听见(?:不等于|不能证明)已经知情",
        ):
            self.assertRegex(core, rule)
        self.assertIn("正式入口、事件及出口由阶段确认", methods["n2d-p11-block-m07"])
        self.assertIn("不自行改写冻结记录", methods["n2d-p11-block-m07"])
        # Check the direction of constraints in this method, not examples in delivery.
        for rule in (
            r"单地标(?:只限|仅限)[^。]*临时推演[^。]*正式空间模板[^。]*双地标",
            r"封墙(?:不可|不得|不能|禁止)穿",
            r"普通跨层(?:必须|须|需要)有?真实连接和承托",
            r"后肩退距[^。]*(?:不|不得|禁止)为过肩移人",
            r"入口实变(?:停用|禁用|不得使用)不匹配的旧图",
            r"换持者(?:即使原地也|仍|也)?命中WB06",
            r"逐人(?:核|检查|核对)(?:至少|不少于)两个可见锚点",
            r"动态路径另记[^。]*图内(?:不|禁止)画路线",
        ):
            self.assertRegex(layout, rule)

    def test_block_delivery_permissions_and_handoff_in_assembled_methods(self):
        entry = (ROOT / ".agents/skills/scene-blocking-design/SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(entry, r"任一(?:成立|触发)(?:即读|必读|就读)完整协作契约")
        for number in range(1, 4):
            context = {"prop_interaction": True, "segment_boundary": True, "upstream_recovery": True}
            tid = f"N2D-P11-BLOCK-T{number:02d}"
            rows = task(tid, context=context)["resources"]
            methods = {r["id"]: r["content"] for r in rows}
            self.assertEqual(len(methods), len(rows))
            self.assertIn("诊断只读", methods[tid.lower()])
            delivery = methods["n2d-p11-block-m07"]
            for point in ("保留原稿和独立证据", "获准后只改指定调度源", "按旧引用", "回原实例原位置重验"):
                self.assertIn(point, delivery)
            self.assertRegex(delivery, r"(?:后拍|下一拍)[^。]*(?:不|禁止)(?:再)?(?:重演|重复)")
            prop = methods["n2d-p11-block-m05"]
            self.assertRegex(prop, r"双方(?:承重|承托)[^。]*(?:同一件|同一物件|同一实例)(?:共同持有|共持)")
            self.assertRegex(prop, r"交方(?:松开|释放)后(?:才由受方|受方才)(?:单持|独自承托)")
            self.assertRegex(prop, r"中止(?:就|时)?(?:按|沿用|停在)(?:最后可证的?|当前|实际)(?:支撑|承托|相位)")
            continuity = methods["n2d-p11-block-m06"]
            self.assertRegex(continuity, r"(?<!不)(?:保留源稿|保持源稿不变)[，,](?:只修|指出|标明)[^。]*派生区间")
            contract = methods["n2d-p11-professional-review-contract"]
            for point in ("追加 professional_review", "保留历史", "project affected", "续接"):
                self.assertIn(point, contract)

    def test_all_seven_horizontal_tasks_share_review_evidence_and_recovery_contract(self):
        definitions = index(ROOT, "task-definitions.json", "tasks")
        packages = {
            "ACT": "acting-performance-design",
            "CAM": "cinematography-design",
            "BLOCK": "scene-blocking-design",
            "EDIT": "editing-and-transition-design",
            "FIGHT": "fight-scene-director",
            "VFX": "visual-effects-design",
            "DIR": "director-narrative-design",
        }
        for package, slug in packages.items():
            skill = (ROOT / ".agents" / "skills" / slug / "SKILL.md").read_text(encoding="utf-8")
            task_definitions = [definitions[f"N2D-P11-{package}-T{number:02d}"] for number in range(1, 4)]
            condition_keys = {
                key
                for definition in task_definitions
                for key in (
                    list(definition.get("context_choices", {}))
                    + list(definition.get("optional_context_choices", {}))
                )
            }
            if package in ("DIR", "ACT", "CAM", "BLOCK", "EDIT"):
                skill += resource("p11-horizontal-call-contract")["content"]
            if package in ("FIGHT", "VFX"):
                skill = resource("p11-horizontal-call-contract")["content"]
            self.assertTrue(condition_keys <= set(re.findall(r"[a-z][a-z0-9_]+", skill)))
            self.assertIn("professional-review-evidence", skill)
            self.assertIn("cross_professional_review", skill)
            self.assertIn("upstream_recovery", skill)
            for number in range(1, 4):
                task_id = f"N2D-P11-{package}-T{number:02d}"
                definition = definitions[task_id]
                context = {
                    **{key: False for key in definition.get("context_choices", {})},
                    **{key: False for key in definition.get("optional_context_choices", {})},
                }
                with self.subTest(task=task_id, mode="base"):
                    base_ids = ids(task(task_id, context=context))
                    self.assertIn("p11-horizontal-call-contract", base_ids)
                    self.assertNotIn("production-delivery-contract", base_ids)
                    self.assertEqual("n2d-p11-professional-review-evidence" in base_ids, number >= 2)
                    self.assertNotIn("n2d-p11-professional-review-contract", base_ids)
                    self.assertNotIn("workflow-anchors", base_ids)
                with self.subTest(task=task_id, mode="cross-professional"):
                    cross_ids = ids(task(task_id, context={**context, "cross_professional_review": True}))
                    self.assertIn("n2d-p11-professional-review-contract", cross_ids)
                    self.assertNotIn("workflow-anchors", cross_ids)
                with self.subTest(task=task_id, mode="upstream-recovery"):
                    recovery_ids = ids(task(task_id, context={**context, "upstream_recovery": True}))
                    self.assertIn("n2d-p11-professional-review-contract", recovery_ids)
                    self.assertNotIn("workflow-anchors", recovery_ids)

    def test_review_evidence_is_returned_once_without_extending_design_authority(self):
        definitions = index(ROOT, "task-definitions.json", "tasks")
        registry = index(ROOT, "resource-registry.json", "resources")
        evidence = resource("n2d-p11-professional-review-evidence")
        contract = resource("n2d-p11-professional-review-contract")
        for pack in ("ACT", "BLOCK", "CAM", "DIR", "EDIT", "FIGHT", "VFX"):
            for number in (1, 2, 3):
                tid = f"N2D-P11-{pack}-T0{number}"
                context = {k: k == "perspective" for k in definitions[tid].get("context_choices", {})}
                for cross, recovery in ((False, False), (True, False), (False, True), (True, True)):
                    with self.subTest(task=tid, cross=cross, recovery=recovery):
                        ctx = dict(context, cross_professional_review=cross, upstream_recovery=recovery)
                        rows = task(tid, context=ctx)["resources"]
                        texts = [r["content"] for r in rows if r["path"] == evidence["path"]]
                        expected = [contract["content"]] if cross or recovery else (
                            [evidence["content"]] if number != 1 else [])
                        self.assertEqual(texts, expected)
                        self.assertEqual(sum(t.count(evidence["content"]) for t in texts), int(bool(expected)))
                owner = registry[tid.lower()]["path"].split("/")[0]
                args = definitions, registry, owner, tid, evidence["path"], evidence["anchor"]
                if number == 1:
                    with self.assertRaises(ConfigError) as err:
                        authority_method(*args, root=ROOT, contexts=[ctx])
                    self.assertEqual(err.exception.code, "TASK_RESOURCE_MISMATCH")
                else:
                    resolved = authority_method(*args, root=ROOT, contexts=[ctx])
                    self.assertEqual(resolved["resource"], evidence["id"])
                    self.assertEqual(resolved["size"], len(evidence["content"]))

    def test_dir_registered_method_payloads_match_i01_files(self):
        names = ("script-interpretation.md", "narrative-perspective.md",
                 "audience-information-and-suspense.md", "dramatic-action-and-beats.md",
                 "audience-emotion-and-tension.md", "narrative-time-and-space.md",
                 "visual-narrative-and-rhetoric.md", "genre-and-medium-strategy.md",
                 "vo-os-narrative-information.md", "narrative-review-and-cases.md")
        registry = index(ROOT, "resource-registry.json", "resources")
        self.assertEqual({key for key in registry if key.startswith("n2d-p11-dir-")},
                         {f"n2d-p11-dir-m{n:02d}" for n in range(1, 11)}
                         | {f"n2d-p11-dir-t{n:02d}" for n in range(1, 4)}
                         | {"n2d-p11-dir-output-templates"})
        for number, name in enumerate(names, 1):
            resource_id = f"n2d-p11-dir-m{number:02d}"
            entry = registry[resource_id]
            source = ROOT / ".agents/skills/director-narrative-design/references" / name
            with self.subTest(resource=resource_id):
                self.assertEqual(entry["path"], f"director-narrative-design/references/{name}")
                if number == 1:
                    self.assertEqual(entry["anchor"], resource_id.upper())
                    self.assertEqual("# " + entry["heading"], source.read_text().splitlines()[0])
                else:
                    self.assertNotIn("anchor", entry)
                    self.assertNotIn("heading", entry)
                self.assertEqual(resource(resource_id)["content"], source.read_text(encoding="utf-8"))

    def test_vertical_t02_coordinates_block_and_act_and_complex_space_is_conditional(self):
        base = task("N2D-P11-T02", context={"complex_space": False})
        base_ids = ids(base)
        self.assertTrue({
            "n2d-p11-t02",
            "n2d-p10-m04", "n2d-p10-m06", "n2d-p11-m07",
        } <= base_ids)
        self.assertFalse({"n2d-p10-m08", "n2d-p10-tpl-white-block"} & base_ids)

        complex_space = task("N2D-P11-T02", context={"complex_space": True})
        complex_ids = ids(complex_space)
        self.assertTrue({"n2d-p10-m08", "n2d-p10-tpl-white-block"} <= complex_ids)
        self.assertEqual(base["dependencies"], ["N2D-P11-T01"])
        for loaded in (base_ids, complex_ids):
            self.assertFalse({"n2d-p11-block-t01", "n2d-p11-act-t01"} & loaded)
        listening = ids(task("N2D-P11-ACT-T01", context={"dialogue_or_listening": True}))
        self.assertIn("n2d-p11-act-m03", listening)
        self.assertNotIn("n2d-p11-block-t01", listening)

        # Coordinator anchors are routing handoffs; the independently selected
        # specialist tasks perform the complete professional resource assembly.
        block = task("N2D-P11-BLOCK-T01", context={
            "spatial_layout": True, "crowd_behavior": True,
            "acting_dialogue": True, "camera_geometry": True,
        })
        self.assertTrue({
            "n2d-p11-block-m01", "n2d-p11-block-m02",
            "n2d-p11-block-m04", "n2d-p11-act-m01",
            "n2d-p11-act-m03", "n2d-p11-cam-m02",
        } <= ids(block))
        acting = task("N2D-P11-ACT-T01", context={
            "dialogue_or_listening": True, "crowd_behavior": True,
            "world_state": True, "cross_professional_review": True,
        })
        self.assertTrue({
            "n2d-p11-act-m01", "n2d-p11-act-m03", "n2d-p11-world-state-contract",
            "n2d-p11-professional-review-contract",
        } <= ids(acting))

        self.assertIn("n2d-p11-tpl-state", ids(acting))
        self.assertFalse({"n2d-p11-block-m04", "n2d-p11-m07"} & ids(acting))

    def test_act_whole_files_and_legacy_sources_are_scoped_to_selected_task(self):
        registry = index(ROOT, "resource-registry.json", "resources")
        tasks = index(ROOT, "task-definitions.json", "tasks")
        methods = {"m01": None, "m02": "character_profile", "m03": "dialogue_or_listening",
                   "m04": "emotional_arc_or_choreography", "m05": "facs_detail", "m06": None,
                   "au-dictionary": "au_dictionary_lookup", "emotion-recipes": "emotion_recipe_lookup"}
        for n in range(1, 4):
            tid = f"N2D-P11-ACT-T0{n}"
            for suffix, flag in methods.items():
                key = "n2d-p11-act-" + suffix
                path = registry[key]["path"]
                args = tasks, registry, "acting-performance-design", tid, path, key.upper()
                with self.subTest(task=tid, method=key):
                    claim = authority_method(*args, root=ROOT, contexts=[{flag: True}] if flag else [])
                    self.assertEqual(claim["resource"], key)
                    self.assertEqual(claim["size"], len((ROOT / ".agents/skills" / path).read_text()))
                    self.assertEqual(claim["definition_version"], tasks[tid]["definition_version"])
                    if flag:
                        with self.assertRaises(ConfigError) as error:
                            authority_method(*args, root=ROOT, contexts=[{flag: False}])
                        self.assertEqual(error.exception.code, "CONDITION_NOT_MET")

    def test_act_uses_observation_facts_without_external_method_chains(self):
        for n in range(1, 4):
            tid = f"N2D-P11-ACT-T0{n}"
            base = ids(task(tid))
            self.assertNotIn("production-delivery-contract", base)
            self.assertFalse(any(k.startswith(("n2d-p11-cam-", "n2d-p11-block-")) for k in base))
            for key, evidence in (("crowd_behavior", "先后听见不能无因齐动"),
                                  ("camera_focus", "焦点移来前"), ("camera_movement", "不在重现时重演")):
                for value in (True, False):
                    result = task(tid, context={key: value})
                    self.assertEqual(ids(result), base)
                    self.assertIn({"key": key, "status": "provided", "value": value}, result["context_evaluations"])
                    self.assertIn(evidence, next(r["content"] for r in result["resources"] if r["id"] == "n2d-p11-act-m01"))

    def test_request_driven_action_selection(self):
        for key in ("real_action", "martial_action", "fantasy_action"):
            for value in (True, False):
                with self.assertRaises(ConfigError):
                    task("N2D-P11-T03", context={key: value, "style_fit": False})
        for owner in ("FIGHT", "VFX"):
            for mode in (1, 2, 3):
                items = task(f"N2D-P11-{owner}-T0{mode}")["resources"]
                self.assertEqual(len(items), len({i["id"] for i in items}))
                self.assertFalse(any(i["path"].split("/")[0] in {
                    "acting-performance-design", "editing-and-transition-design",
                    "cinematography-design", "scene-blocking-design",
                    "visual-effects-design" if owner == "FIGHT" else "fight-scene-director"
                } for i in items))

    def test_specialist_tasks_load_their_actual_core_and_conditional_methods(self):
        camera = task("N2D-P11-CAM-T01", context={
            "camera_geometry": True, "camera_movement": True,
            "lighting_color_and_texture": True, "world_state": True,
            "spatial_layout": True,
        })
        self.assertTrue({
            "n2d-p11-cam-m01", "n2d-p11-cam-m02",
            "n2d-p11-cam-m04", "n2d-p11-cam-m06",
            "n2d-p11-world-state-contract", "n2d-p11-tpl-state",
        } <= ids(camera))
        self.assertFalse({"n2d-p11-block-m02", "n2d-p11-m07"} & ids(camera))
        state = resource("n2d-p11-tpl-state")["content"]
        self.assertEqual(sum(r["content"].count(state) for r in camera["resources"]), 1)

        self.assertTrue({"n2d-p11-fight-m01", "n2d-p11-fight-m02", "n2d-p11-fight-m03"}
                        <= ids(task("N2D-P11-FIGHT-T01")))
        self.assertTrue({"n2d-p11-vfx-m01", "n2d-p11-tpl-vfx"} <= ids(task("N2D-P11-VFX-T01")))

    def test_static_vfx_asset_and_ordinary_action_do_not_trigger_fantasy_or_combat(self):
        # Static visual-asset work stays in P10. It is not evidence of a
        # dynamic supernatural mechanism in P11.
        p10_context = {
            "scene_master": False, "scene_five": False,
            "prop_single": False, "prop_four": False, "empty_white": False, "standing_white": False,
            "scene_design": False, "prop_design": False, "static_vfx": True,
            "continuity_review": False, "state_variant": False,
            "complex_space": False, "derivative_variants": False,
        }
        p10_ids = ids(task("N2D-P10-T04", context=p10_context))
        self.assertTrue({"n2d-p10-m05", "n2d-p10-m06"} <= p10_ids)
        self.assertFalse(any(x.startswith("n2d-p11-fantasy-") for x in p10_ids))

        ordinary = task("N2D-P11-T03", context={
            "style_fit": False,
        })
        self.assertFalse({
            "n2d-p11-real-t01", "n2d-p11-martial-t01",
            "n2d-p11-fantasy-t01",
        } & ids(ordinary))

    def test_shared_action_consumers_receive_the_method_and_only_one_template(self):
        method = "n2d-p11-combat-construction-and-load"
        template = "n2d-p11-tpl-action"
        body = resource(method)["content"]
        fields = resource(template)["content"]

        self.assertNotIn(fields, body)
        self.assertEqual([r["id"] for r in resource(method)["resolved_dependencies"]], [template])
        for number in (1, 2, 3):
            for package in ("FIGHT", "VFX"):
                self.assertFalse({method, template} & ids(task(f"N2D-P11-{package}-T{number:02}")))
            rows = task(f"N2D-P11-ACT-T{number:02}", context={"action_template": True})["resources"]
            self.assertEqual([(r["id"], r["content"]) for r in rows if r["id"] in (method, template)],
                             [(template, fields)])

    def test_action_and_vfx_templates_have_single_extractable_sources_and_real_consumers(self):
        registry = index(ROOT, "resource-registry.json", "resources")
        action = resource("n2d-p11-tpl-action")
        vfx = resource("n2d-p11-tpl-vfx")
        self.assertEqual(registry["n2d-p11-tpl-action"]["path"],
                         "storyboard-development/references/combat-construction-and-load.md")
        self.assertEqual(registry["n2d-p11-tpl-action"]["anchor"], "N2D-P11-TPL-ACTION")
        self.assertEqual(registry["n2d-p11-tpl-vfx"]["path"],
                         "visual-effects-design/SKILL.md")
        self.assertEqual(registry["n2d-p11-tpl-vfx"]["anchor"], "N2D-P11-TPL-VFX")
        self.assertTrue(action["content"].startswith("# 动作记录\n"))
        source = (ROOT / ".agents/skills" / vfx["path"]).read_text(encoding="utf-8")
        start = source.index("## 把变化写进镜头")
        self.assertEqual(vfx["content"], source[start:].split("\n## ", 1)[0] + "\n")
        self.assertIn("后态事件", action["content"])
        for term in ("媒介", "遮挡", "光", "持续", "后态"):
            self.assertIn(term, vfx["content"])
        for n in (1, 2, 3):
            self.assertIn(action["id"], ids(task(f"N2D-P11-ACT-T0{n}", context={"action_template": True})))
            self.assertIn(vfx["id"], ids(task(f"N2D-P11-VFX-T0{n}")))
            self.assertNotIn(vfx["id"], ids(task(f"N2D-P11-FIGHT-T0{n}")))

    def test_dir_output_templates_are_canonical_and_assembled_for_all_tasks(self):
        template = resource("n2d-p11-dir-output-templates")
        body = template["content"]
        self.assertIn("局部落镜", body)
        self.assertIn("连续场面", body)
        self.assertNotIn("generation_segment_id", body)
        self.assertNotIn("professional_review", body)
        decisions = (
            "perspective", "audience_information", "dramatic_beats",
            "audience_tension", "narrative_time_space", "visual_rhetoric",
            "genre_medium", "vo_os",
        )
        for number in range(1, 4):
            assembled = task(
                f"N2D-P11-DIR-T{number:02d}",
                context=dict.fromkeys(decisions, False),
            )
            self.assertEqual(assembled["definition_version"], "3")
            loaded = [item for item in assembled["resources"]
                      if item["id"] == "n2d-p11-dir-output-templates"]
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["content"], body)
            self.assertEqual(
                [item["id"] for item in assembled["resources"]].count("n2d-p11-professional-review-evidence"),
                int(number in (2, 3)),
            )

        skill = (ROOT / ".agents/skills/director-narrative-design/SKILL.md").read_text(encoding="utf-8")
        coordinator = (ROOT / ".agents/skills/storyboard-development/references/director-decision-and-beats.md").read_text(encoding="utf-8")
        self.assertIn("output-templates-and-artifact-mapping.md", skill)
        self.assertIn("导演叙事结论引用与版本", resource("n2d-p11-tpl-beat")["content"])

    def test_dir_method_modules_have_positive_negative_cases_and_decision_oracles(self):
        # These are authored-method coverage contracts, not model execution.
        cases = {
            1: ("四层读本", "必要前提", "待证推断", "反证"),
            2: ("限制性聚焦", "感知渠道", "首次", "转换"),
            3: ("事实命题", "证据", "误信", "回收"),
            4: ("行动入口、过程、有效结果和出口", "策略", "障碍", "原文定位"),
            5: ("人物情绪", "等待", "低压", "未验证"),
            6: ("时序", "回忆", "未知时距", "退出依据"),
            7: ("母题", "变奏", "连续性错误", "字面事实"),
            8: ("类型混合", "平静收束", "漂移", "兑现"),
            9: ("可听范围", "呼唤", "误判", "合读"),
            10: ("顺读与反读", "判据", "首因", "非缺陷反证"),
        }
        self.assertEqual(set(cases), set(range(1, 11)))
        for number, (concept, positive, negative, oracle) in cases.items():
            resource_id = f"n2d-p11-dir-m{number:02d}"
            with self.subTest(method=resource_id):
                body = resource(resource_id)["content"]
                self.assertIn(concept, body)
                self.assertIn(positive, body)
                self.assertIn(negative, body)
                self.assertIn(oracle, body)
                self.assertNotIn("N2D-P11-DIR-", body)

    def test_dir_review_distinguishes_access_to_contents_from_purpose(self):
        review = re.sub(r"\s+", "", resource("n2d-p11-dir-m10")["content"])
        # Check the scope and direction of each constraint, independent of the illustration.
        self.assertRegex(review, r"观众[^。]*人物[^。]*分别[^。]*(?:证实|推知)")
        self.assertRegex(review, r"内容[^。]*不(?:等于|代表|能证明)[^。]*用途")
        self.assertRegex(review, r"用途[^。]*(?:不能|不可|不得)[^。]*(?:反推|推断)[^。]*内容")
        self.assertRegex(review, r"(?:未|没有|缺)[^。]*(?:证据|依据)[^。]*(?:不能|不可|不得)[^。]*(?:条件|要求)")
        self.assertRegex(review, r"(?:条件|前提)[^。]*(?:满足|成立)[^。]*(?:生效|完成)")
        self.assertRegex(review, r"(?:不可|不能|不得)提前[^。]*(?:易手|交接|转移)")
        self.assertRegex(review, r"画外[^。]*(?:可闻|听见|听到)[^。]*听者[^。]*可反应")

    def test_dir_review_keeps_readonly_evidence_and_repair_separate(self):
        review = resource("n2d-p11-dir-m10")["content"]
        self.assertIn("诊断与独审只读，不改被审稿", review)
        self.assertIn("核重开权", review)
        self.assertIn("按原判据重查", review)
        tid = "N2D-P11-DIR-T02"
        keys = index(ROOT, "task-definitions.json", "tasks")[tid]["context_choices"]
        parts = task(tid, context=dict.fromkeys(keys, False))["resources"]
        text = "".join(r["content"] for r in parts)
        for term in ("professional_review", "revision", "不作独审登记", "origin_locator", "完成边界"):
            self.assertIn(term, text)

    def test_dir_knowledge_changes_require_evidence_for_each_observer(self):
        focus, info, tension = (re.sub(r"\s+", "", resource(f"n2d-p11-dir-m{n:02d}")["content"])
                                for n in (2, 3, 5))
        self.assertRegex(focus, r"第一人称[^。]*(?:不强制|不要求|不等于)主观镜头")
        self.assertRegex(focus, r"(?:声响|声音|听见)[^。]*(?:不能|不足以|不可)[^。]*(?:身份|是谁)")
        self.assertRegex(focus, r"观众[^。]*(?:先知|先获知|先知道)[^。]*人物[^。]*(?:依据|证据)")
        self.assertRegex(info, r"(?:看见|看到|可见)[^。]*(?:不能|不足以|不可)[^。]*(?:内容|信息)")
        self.assertRegex(info, r"最早可推知[^。]*正式证实[^。]*人物获知")
        self.assertRegex(info, r"(?:没有|未|缺)[^。]*(?:位置|方位)[^。]*(?:不能|不得|不可)[^。]*(?:行动|反应)")
        self.assertRegex(info, r"(?:不要求|不必|无需)每场反转")
        self.assertRegex(tension, r"观众已知危险[^。]*人物平静[^。]*观众[^。]*(?:担忧|担心)")
        self.assertRegex(tension, r"低压[^。]*(?:不强加|不要求|无需)[^。]*反转")
        self.assertRegex(tension, r"无观众实测[^。]*未验证")

    def test_dir_voice_distinguishes_audibility_from_visibility(self):
        voice = re.sub(r"\s+", "", resource("n2d-p11-dir-m09")["content"])
        self.assertRegex(voice, r"内心声[^。]*不让[^。]*开口[^。]*(?:不能|不得|不可)据此反应")
        self.assertRegex(voice, r"真实画外对白(?:不要求|无需|不强制)(?:全员|所有人)闭口")
        self.assertRegex(voice, r"呼唤[^。]*听见[^。]*听者可[^。]*听到后反应")
        self.assertRegex(voice, r"忆述[^。]*(?:不能|不得|不可)[^。]*预知")
        self.assertRegex(voice, r"无声空镜(?:不增|不添|不得新增)话者")
        self.assertRegex(voice, r"(?:不能|不得|不可|禁止)[^。]*(?:独白|内心声)[^。]*(?:未证实|未经证实|无据|缺乏依据)")
        self.assertRegex(voice, r"(?:不得|不能|禁止)擅改原词")
        self.assertRegex(voice, r"先听见呼声再转头.*依据安排反应")

    def test_dir_time_jumps_preserve_state_and_cut_authority(self):
        body = re.sub(r"\s+", "", resource("n2d-p11-dir-m06")["content"])
        self.assertRegex(body, r"(?:没有|缺少)同步证据(?:不得|不能)认定同时")
        self.assertRegex(body, r"(?:不能|不得|不可)(?:略去|省略|跳过)唯一交接证据")
        self.assertRegex(body, r"重述[^。]*不重复结算")
        self.assertRegex(body, r"(?:回切|返回|回到)[^。]*(?:不能|不得|不可|不再)(?=[^。]*(?:易手|位移|交接|状态))[^。]*(?:再算|重复|再次)")
        self.assertRegex(body, r"遮挡(?:不能|不足以)证明易手[^。]*不能[^。]*未变")
        self.assertIn("回切动作提出切点方案", body)
        self.assertRegex(body, r"建议(?:不等于|不能代替|不代表)批准")
        registry = index(ROOT, "resource-registry.json", "resources")
        for key in ("n2d-p11-world-state-contract", "n2d-p11-m07", "n2d-p11-tpl-state"):
            entry = registry[key]
            self.assertNotIn(entry["path"], body)
            loaded = resource(key)
            self.assertEqual(loaded["anchor"], entry["anchor"])
            self.assertIn(entry["heading"], loaded["content"].splitlines()[0])

    def test_dir_motif_and_medium_conditions_keep_their_scope(self):
        motif, medium = (re.sub(r"\s+", "", resource(f"n2d-p11-dir-m{n:02d}")["content"])
                         for n in (7, 8))
        self.assertRegex(motif, r"(?:不能|不得|不可)为母题新增道具")
        self.assertRegex(motif, r"泄漏[^。]*最早可推知")
        self.assertRegex(motif, r"留白[^。]*(?:保留|守住)[^。]*因果")
        self.assertIn("全剧或单集读本核行动链", resource("n2d-entry-p11-dir")["content"])
        self.assertRegex(medium, r"省略[^。]*反查必要前提")
        self.assertRegex(medium, r"画幅[^。]*(?:不能|不得)改写既定关系")
        self.assertRegex(medium, r"竖屏(?:不要求|无需|不强制)尾钩")
        self.assertRegex(medium, r"变更定位[^。]*用户裁定")
        tid = "N2D-P11-DIR-T01"
        keys = index(ROOT, "task-definitions.json", "tasks")[tid]["context_choices"]
        context = dict.fromkeys(keys, False)
        context["visual_rhetoric"] = True
        plain = ids(task(tid, context=context))
        with_risk = ids(task(tid, context=dict(context, audience_information=True)))
        self.assertIn("n2d-p11-dir-m07", plain)
        self.assertEqual(with_risk, plain | {"n2d-p11-dir-m02", "n2d-p11-dir-m03"})
        self.assertEqual(len(with_risk - plain), 2)
        with self.assertRaises(ConfigError) as error:
            task(tid, context=dict(context, world_state=True))
        self.assertEqual(error.exception.code, "INVALID_TASK_CONTEXT")

    def test_dir_entry_slices_keep_permissions_and_repair_contract(self):
        design, diagnosis, review = (re.sub(r"\s+", "", resource(f"n2d-p11-dir-t0{i}")["content"])
                                     for i in (1, 2, 3))
        self.assertEqual(design, diagnosis)
        self.assertEqual(design, review)
        self.assertRegex(design, "无镜号.*原句.*落镜")
        self.assertRegex(diagnosis, "诊断.*独审.*保留原稿")
        self.assertRegex(review, "获准修订.*指定段落.*复查邻镜.*版本与授权")
        tid = "N2D-P11-DIR-T02"
        keys = index(ROOT, "task-definitions.json", "tasks")[tid]["context_choices"]
        contract = "n2d-p11-professional-review-contract"
        for recovery in (False, True):
            context = dict.fromkeys(keys, False)
            context.update(dramatic_beats=True, cross_professional_review=True, upstream_recovery=recovery)
            result = task(tid, context=context)
            loaded = [item["content"] for item in result["resources"] if item["id"] == contract]
            self.assertEqual(loaded, [resource(contract)["content"]])

    def test_dir_reading_and_action_keep_evidence_limits(self):
        reading, action = (re.sub(r"\s+", "", resource(f"n2d-p11-dir-m{n}")["content"])
                           for n in ("01", "04"))
        self.assertRegex(reading, r"(?:后续|后场|结果)[^。]*(?:反查|倒查|反推)[^。]*(?:前提|依据)")
        self.assertRegex(reading, r"(不能|不得|不可)[^。]*动机[^。]*知情")
        self.assertRegex(action, r"策略[^。]*(?:未变|不变)[^。]*(?:一拍|同拍)")
        self.assertRegex(action, r"(?:反馈|信息|条件)[^。]*(?:可选|选择)[^。]*(?:划|分拍)")
        self.assertRegex(action, r"(?:未写|未给|没有)[^。]*(?:不可|不得|不能)[^。]*补")
        self.assertRegex(action, r"未经授权不自行改镜序")

    def test_dir_vertical_coordination_and_direct_local_routing_are_distinct(self):
        definitions = index(ROOT, "task-definitions.json", "tasks")
        vertical = {key: definitions[key] for key in ("N2D-P11-T01", "N2D-P11-T05")}
        self.assertIn("n2d-p11-dir-t01", vertical["N2D-P11-T01"]["required_resources"])
        self.assertEqual(vertical["N2D-P11-T01"]["dependencies"], ["N2D-P10-T05", "N2D-P13-T01"])
        self.assertEqual(vertical["N2D-P11-T05"]["dependencies"], ["N2D-P11-T04"])
        self.assertEqual(vertical["N2D-P11-T05"]["optional_context_choices"]["director_narrative_review"], [True, False])
        conditional = [x for x in vertical["N2D-P11-T05"]["conditional_resources"]
                       if x["resource_id"] == "n2d-p11-dir-t03"]
        self.assertEqual(len(conditional), 1)
        self.assertEqual(
            {key: conditional[0]["condition"][key] for key in ("op", "key", "value")},
            {"op": "eq", "key": "director_narrative_review", "value": True},
        )
        self.assertIs(conditional[0]["condition"].get("optional"), True)

        t01 = resource("n2d-p11-t01")["content"]
        t05 = resource("n2d-p11-t05")["content"]
        mapping = resource("n2d-p11-m01")["content"]
        routing = resource("p11-horizontal-routing")["content"]
        self.assertIn("N2D-P11-DIR-T01", t01)
        self.assertIn("N2D-P11-DIR-T03", t05)
        self.assertIn("局部叙事问题直接交 `director-narrative-design`", routing)
        self.assertIn("不要求先运行整场链", routing)
        self.assertIn("从变化确定观察任务", mapping)
        self.assertIn("揭示时机", mapping)
        review = "director-narrative-design/SKILL.md#N2D-P11-DIR-T03"
        self.assertIn(f"调用 `director-narrative-design`（`{review}`）", t05)
        self.assertNotIn(review, mapping)
        self.assertIn("N2D-P11-M09", t05)
        self.assertIn("汇总九域证据", t05)
        self.assertIn("不得借复验修改独审", t05)

    def test_dir_cross_package_boundary_matrix_routes_by_object_not_keyword(self):
        routing = resource("n2d-p11-dir-m01")["content"]
        horizontal = resource("p11-horizontal-routing")["content"]
        cases = (
            ("观众信息", "director-narrative-design"),
            ("摄影机观察位置", "cinematography-design"),
            ("可见表演", "acting-performance-design"),
            ("真实空间", "scene-blocking-design"),
            ("实际切点", "editing-and-transition-design"),
            ("混合交锋", "fight-scene-director"),
            ("独立特效", "visual-effects-design"),
        )
        rows = [line.split("|") for line in horizontal.splitlines() if "N2D-ENTRY-P11-" in line]
        for subject, owner in cases:
            with self.subTest(subject=subject):
                self.assertEqual([row[2].strip() for row in rows if subject in row[1]], [f"`{owner}`"])
        for subject, owner in (("静态资产", "visual-asset-prompt-design"),
                               ("配音及混音", "audio-editing-design"),
                               ("模型时间映射", "shot-prompt-design")):
            self.assertRegex(horizontal, rf"{subject}归\s*`{owner}`")
        self.assertRegex(horizontal, r"shot-prompt-design[^。]*视频提示词编译")
        self.assertIn("不能按孤立词判专业", horizontal)
        self.assertRegex(horizontal, r"观众跟谁.*叙事.*摄影机从哪里拍.*摄影")
        self.assertNotIn("-design`", routing)
        self.assertIn("用视线和遮挡安排表演", routing)
        self.assertRegex(horizontal, r"成立就沿用.*信息边界未定.*反应缺失.*观察位置不可行")

    def test_dir_fact_source_and_narrative_unit_boundaries_remain_canonical(self):
        beat = resource("n2d-p11-dir-m04")["content"]
        time_space = resource("n2d-p11-dir-m06")["content"]
        mapping = resource("n2d-p11-dir-output-templates")["content"]
        coordinator = resource("n2d-p11-m01")["content"]
        review_contract = resource("n2d-p11-professional-review-contract")["content"]
        self.assertIn("节拍也不是镜头或生成段", beat)
        self.assertIn("视频生成段及后期剪辑的技术时码不同", time_space)
        self.assertIn("节拍不等于镜头、面板、动作相位或生成段", mapping)
        self.assertIn("不授予正式改稿或切点变更权", mapping)
        self.assertIn("导演叙事结论引用与版本", resource("n2d-p11-tpl-beat")["content"])
        self.assertIn("切点", coordinator)
        self.assertIn("N2D-P11-M07", review_contract)
        self.assertIn("已批准的资产 ID、版本和字段", review_contract)
        self.assertIn("投影变化不能覆盖真实位置", review_contract)
        self.assertIn("叙事结论及范围", coordinator)
        self.assertIn("不能把提案写成既定事实", coordinator)
        self.assertNotIn("调用 `director-narrative-design`", coordinator)
        self.assertNotIn("generation_segment_id", mapping)

    def test_dir_i05_manual_harness_matrix_covers_methods_boundaries_and_lifecycle(self):
        matrix = (ROOT / "tests/fixtures/p11-dir-i05-manual-harness-cases.md").read_text(encoding="utf-8")
        for number in range(1, 11):
            self.assertIn(f"DIR-M{number:02d}", matrix)
        for task_id in ("DIR-T01", "DIR-T02", "DIR-T03"):
            self.assertIn(task_id, matrix)
        for owner in ("CAM", "ACT", "BLOCK", "EDIT", "P10", "P12", "P13",
                      "fight-scene-director / visual-effects-design", "DIR information boundary"):
            self.assertIn(owner, matrix)
        self.assertIn("not evidence that a Harness run occurred", matrix)
        self.assertIn("does not execute or validate a model's judgment", matrix)
        self.assertIn("distinct evidence reference", matrix)

    def test_retired_legacy_modules_are_not_registered_or_loadable(self):
        registry = index(ROOT, "resource-registry.json", "resources")
        for number in range(2, 7):
            legacy_id = f"n2d-p11-m{number:02d}"
            self.assertNotIn(legacy_id, registry)
            with self.assertRaises(ConfigError) as error:
                resource(legacy_id)
            self.assertEqual(error.exception.code, "RESOURCE_NOT_FOUND")

    def test_assembled_resources_are_unique_and_dependency_closure_is_resolved(self):
        scenarios = (
            task("N2D-P11-T02", context={"complex_space": True}),
            task("N2D-P11-T03", context={
                "style_fit": True,
            }),
            task("N2D-P11-BLOCK-T01", context={
                "spatial_layout": True, "crowd_behavior": True,
                "acting_dialogue": True, "camera_geometry": True,
                "white_block": True,
            }),
            task("N2D-P11-ACT-T01", context={
                "dialogue_or_listening": True, "world_state": True,
                "crowd_behavior": True, "cross_professional_review": True,
                "action_template": True, "shot_template": True,
            }),
        )
        for assembled in scenarios:
            resource_ids = [item["id"] for item in assembled["resources"]]
            self.assertEqual(len(resource_ids), len(set(resource_ids)))
            for item in assembled["resources"]:
                self.assertTrue(item["content"].strip(), item["id"])
                for dependency in item.get("resolved_dependencies", []):
                    self.assertTrue(dependency["content"].strip(), dependency["id"])

    def test_specialist_task_outputs_do_not_dispatch_sibling_task_execution(self):
        scenarios = (
            task("N2D-P11-FIGHT-T01"),
            task("N2D-P11-VFX-T01"),
        )
        for assembled in scenarios:
            assembled_ids = ids(assembled)
            self.assertFalse(any(re.fullmatch(
                r"n2d-p11-(?:act|block|cam|edit|fight|vfx)-t0[123]",
                item_id,
            ) for item_id in assembled_ids - {assembled["id"].lower()}))


if __name__ == "__main__":
    unittest.main()
