import json
from anchor_utils import location_count
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / ".agents/skills"
P11_SKILLS = {
    "acting-performance-design",
    "cinematography-design",
    "scene-blocking-design",
    "editing-and-transition-design",
    "fight-scene-director",
    "visual-effects-design",
    "director-narrative-design",
    "storyboard-development",
}
REFERENCE_TARGETS = {path.name for path in SKILL_ROOT.iterdir() if path.is_dir()}
HISTORICAL_SOURCE_NAMESPACES = {"short-drama-director", "sd-combat-engine", "sd-real-engine", "sd-xuanhuan-engine"}
RELATIVE_CROSS_SKILL = re.compile(
    r"(?:\.\./)+(?P<target>[a-z0-9-]+)/(?:references/|SKILL\.md)"
)
PHYSICAL_CROSS_SKILL = re.compile(
    r"\.agents/skills/(?P<target>[a-z0-9-]+)/(?:references/|SKILL\.md)"
)
LOGICAL_REFERENCE = re.compile(
    r"(?<![A-Za-z0-9_./-])(?P<target>[a-z0-9-]+)/"
    r"(?:(?:references/(?P<file>[A-Za-z0-9._-]+\.md))|(?P<skill_file>SKILL\.md))"
    r"(?P<anchor>#[A-Za-z0-9_-]+)?"
)


def path_form_violations(source_skill, line):
    errors = []
    for match in RELATIVE_CROSS_SKILL.finditer(line):
        if match.group("target") != source_skill:
            errors.append("relative cross-skill path")
    for match in PHYSICAL_CROSS_SKILL.finditer(line):
        if match.group("target") != source_skill:
            errors.append("physical cross-skill path")
    return errors


def validate_reference(source_skill, target_skill, target_path, anchor, exists, anchor_count):
    errors = []
    if source_skill != target_skill and not anchor:
        errors.append("cross-skill reference requires an explicit anchor")
    if not exists:
        errors.append("target resource does not exist")
    if anchor and anchor_count != 1:
        errors.append("target anchor must resolve exactly once")
    return errors


def anchor_count(text, anchor):
    escaped = re.escape(anchor)
    return len(re.findall(
        rf"(?m)^(?:<!--\s*{escaped}(?:\s*\||\s*-->)|#{{1,6}}\s+{escaped}(?=$|[｜|:：\s]))",
        text,
    ))


# In the reviewed prose, Chinese characters delimit role names. ASCII identifier
# characters keep registered anchors and machine keys intact.
ROLE_TOKEN = re.compile(
    r"(?<![A-Za-z0-9_-])(?:CAM|BLOCK|ACT|DIR|EDIT|FIGHT|VFX)(?![A-Za-z0-9_-])"
)
METHOD_LINK = re.compile(r"(?P<path>[A-Za-z0-9_./-]+\.md)#(?P<anchor>[A-Za-z0-9_-]+)")


def reviewed_reference_errors(source, body, targets):
    """Check each occurrence, including a bad link next to a correct one."""
    relative = source.relative_to(SKILL_ROOT)
    owner = relative.parts[0]
    registered = {row["anchor"]: row["path"] for row in targets.values() if row.get("anchor")}
    errors = []
    for number, line in enumerate(body.splitlines(), 1):
        location = f"{relative.as_posix()}:{number}"
        for token in ROLE_TOKEN.finditer(line):
            errors.append(f"{location}: standalone role: {token.group()}")
        for link in METHOD_LINK.finditer(line):
            path, anchor = link.group("path", "anchor")
            target = registered.get(anchor)
            if not target:
                # Some entry headings are not registry resources. The existing
                # cross-skill resolver checks them against the actual SKILL.md.
                if "/" not in path and path != "SKILL.md":
                    sibling = source.with_name(path)
                    if not sibling.is_file() or anchor_count(sibling.read_text(encoding="utf-8"), anchor) != 1:
                        errors.append(f"{location}: unresolved local anchor: {link.group()}")
                continue
            expected = target
            if target.startswith(owner + "/"):
                expected = target.removeprefix(owner + "/")
                if source.parent.name == "references":
                    expected = expected.removeprefix("references/")
            if path != expected:
                errors.append(f"{location}: reference path: {link.group()} expected {expected}#{anchor}")
    return errors


class P11CrossSkillReferencePolicyTests(unittest.TestCase):
    def test_reviewed_methods_reject_redundant_paths_and_chinese_role_shorthand(self):
        registry = SKILL_ROOT / "storyboard-director/references/resource-registry.json"
        targets = {r["id"]: r for r in json.loads(registry.read_bytes())["resources"]}
        camera = SKILL_ROOT / targets["n2d-p11-cam-m04"]["path"]
        crowd = SKILL_ROOT / targets["n2d-p11-block-m04"]["path"]
        optics = targets["n2d-p11-cam-m03"]
        full = f"{optics['path']}#{optics['anchor']}"
        local = full.split("/")[-1]
        for source, text, expected in (
            (camera, full, ["reference path"]),
            (camera, "CAM负责摄影投影", ["standalone role"]),
            (camera, f"{full}，CAM负责摄影投影", ["standalone role", "reference path"]),
            (crowd, "ACT负责处理", ["standalone role"]),
            (crowd, "EDIT负责处理", ["standalone role"]),
            (crowd, "BLOCK负责处理", ["standalone role"]),
            (camera, f"读 `{local}`，又读 `{full}`", ["reference path"]),
            (camera, f"references/{local}", ["reference path"]),
            (camera, f"{local}X", ["unresolved local anchor"]),
            (crowd, f"acting-performance-design/references/{local}", ["reference path"]),
            (crowd, "退给ACT处理（EDIT）→CAM/BLOCK", ["standalone role"] * 4),
        ):
            with self.subTest(source=source, text=text):
                issues = reviewed_reference_errors(source, "说明\n" + text, targets)
                prefix = f"{source.relative_to(SKILL_ROOT).as_posix()}:2: "
                self.assertEqual(len(issues), len(expected), issues)
                for issue, category in zip(issues, expected):
                    self.assertTrue(issue.startswith(f"{prefix}{category}:"), issue)

        for source, text in (
            (camera, f"焦点变化时读 `{local}`，由摄影负责。"),
            (camera, "N2D-P11-CAM-M03、n2d-p11-cam-m03、camera_focus、CAM_MODE"),
            (camera.parent.parent / "SKILL.md", f"读 references/{local}"),
            (SKILL_ROOT / "acting-performance-design/SKILL.md", full),
            (crowd, "表演、剪辑与场面调度分别复核，保留 N2D-P11-BLOCK-M04。"),
        ):
            with self.subTest(source=source, text=text):
                self.assertEqual(reviewed_reference_errors(source, text, targets), [])

    def test_editing_references_resolve_in_entry_and_methods(self):
        folder = SKILL_ROOT / "editing-and-transition-design"
        for path in [folder / "SKILL.md", *sorted((folder / "references").glob("*.md"))]:
            with self.subTest(source=path.name):
                body = path.read_text(encoding="utf-8")
                self.assertNotRegex(body, ROLE_TOKEN)
                self.assertNotRegex(body, r"(?<!#)N2D-(?:P1[0-4]-(?!EDIT-)|ENTRY-P11-(?!EDIT))")
                for link in METHOD_LINK.finditer(body):
                    name, anchor = link.group("path", "anchor")
                    if name == "SKILL.md" or name.startswith("references/"):
                        target = folder / name
                    elif "/" not in name:
                        target = path.with_name(name)
                    else:
                        target = SKILL_ROOT / name
                    self.assertTrue(target.is_file(), link.group())
                    self.assertEqual(location_count(target, anchor),
                                     1, link.group())

    def test_block_delivery_binds_the_actual_templates_and_evidence(self):
        folder = SKILL_ROOT / "scene-blocking-design"
        registry = json.loads((SKILL_ROOT / "storyboard-director/references/resource-registry.json")
                              .read_text(encoding="utf-8"))["resources"]
        targets = {r["id"]: r for r in registry}
        common = ("n2d-p11-professional-review-evidence", "n2d-p11-professional-review-contract",
                  "n2d-p11-m09", "n2d-p11-tpl-beat", "n2d-p11-tpl-shot")
        bindings = {
            "SKILL.md": common + ("n2d-p10-white-check", "n2d-p10-tpl-white-block"),
            "references/blocking-templates-and-review.md": common + (
                "n2d-p11-tpl-state", "n2d-p11-tpl-space", "n2d-p11-m07"),
            "references/core.md": ("n2d-p11-world-state-contract", "n2d-p11-m07",
                                   "n2d-p11-act-m03", "n2d-p11-combat-construction-and-load"),
            "references/spatial-layout-and-paths.md": (
                "n2d-p11-tpl-space", "n2d-p11-tpl-state", "n2d-p11-cam-m02",
                "n2d-p10-white-check", "n2d-p10-m08", "n2d-p10-tpl-white-block"),
            "references/power-geometry-and-relationships.md": (
                "n2d-p11-dir-m01", "n2d-p11-world-state-contract", "n2d-p11-tpl-beat",
                "n2d-p11-act-m01", "n2d-p11-act-m03", "n2d-p11-act-m04",
                "n2d-p11-cam-m02", "n2d-p11-cam-m05", "n2d-p11-professional-review-contract"),
            "references/crowd-behavior-direction.md": (
                "n2d-p11-world-state-contract", "n2d-p11-tpl-space", "n2d-p11-tpl-shot",
                "n2d-p11-tpl-state", "n2d-p11-act-m03", "n2d-p11-cam-m02",
                "n2d-p11-cam-m05", "n2d-p11-professional-review-contract"),
            "references/spatial-continuity-and-review.md": (
                "n2d-p11-world-state-contract", "n2d-p11-m07", "n2d-p11-tpl-space",
                "n2d-p11-tpl-state", "n2d-p11-tpl-shot", "n2d-p11-cam-m02",
                "n2d-p10-white-check", "n2d-p12-m06", "n2d-p12-tpl-boundary",
                "n2d-p11-professional-review-contract"),
            "references/prop-interaction-and-state.md": (
                "n2d-p11-world-state-contract", "n2d-p11-m07", "n2d-p11-tpl-state",
                "n2d-p11-tpl-space", "n2d-p11-tpl-shot", "n2d-p11-professional-review-contract"),
        }
        for filename, required in bindings.items():
            path = folder / filename
            body = path.read_text(encoding="utf-8")
            self.assertEqual(reviewed_reference_errors(path, body, targets), [])
            for rid in required:
                target = targets[rid]
                self.assertEqual(location_count(SKILL_ROOT / target["path"], target["anchor"]), 1)
                self.assertIn(f"`{target['path']}#{target['anchor']}`", body)
            self.assertNotRegex(body, r"(?<![A-Za-z0-9_-])(?:DIR|CAM|BLOCK|EDIT|ACT|FIGHT|VFX|[TM]\d\d)\b")
            self.assertNotRegex(body, r"(?<!#)N2D-P(?:10|12)-|(?<!#)N2D-P11-(?!BLOCK-)")

    def test_camera_specialties_bind_related_methods_and_the_shot_template(self):
        folder = SKILL_ROOT / "cinematography-design/references"
        registry = json.loads((SKILL_ROOT / "storyboard-director/references/resource-registry.json")
                              .read_text(encoding="utf-8"))["resources"]
        targets = {r["id"]: r for r in registry}
        links_by_method = {3: (1, 2, 4, 5, 6, 7), 4: (1, 2, 3, 5, 7),
                           5: (1, 2, 3, 4, 6, 7), 6: (2, 3, 5, 7)}
        for number, links in links_by_method.items():
            source = targets[f"n2d-p11-cam-m{number:02d}"]
            body = (SKILL_ROOT / source["path"]).read_text(encoding="utf-8")
            self.assertEqual(reviewed_reference_errors(SKILL_ROOT / source["path"], body, targets), [])
            for key in ["n2d-p11-tpl-shot", *(f"n2d-p11-cam-m{i:02d}" for i in links)]:
                target = targets[key]
                path = SKILL_ROOT / target["path"]
                anchor = target["anchor"]
                self.assertEqual(location_count(path, anchor), 1)
                ref = path.name if path.parent == folder else target["path"]
                self.assertIn(f"{ref}#{anchor}", body)
            self.assertNotRegex(body, r"(?<![-\w])(?:CAM|BLOCK|ACT|DIR|EDIT|FIGHT|VFX)\b")
            self.assertNotRegex(body, r"(?<!#)N2D-P11-(?!CAM-)")

    def test_camera_core_and_geometry_bind_methods_and_formal_records(self):
        folder = SKILL_ROOT / "cinematography-design/references"
        core = (folder / "camera-core.md").read_text(encoding="utf-8")
        geometry = (folder / "camera-geometry-and-axis.md").read_text(encoding="utf-8")
        registry = json.loads((SKILL_ROOT / "storyboard-director/references/resource-registry.json")
                              .read_text(encoding="utf-8"))["resources"]
        targets = {r["id"]: r for r in registry}
        for number, topic in enumerate(("轴线", "变焦", "推拉", "群像", "曝光", "交付"), 2):
            target = targets[f"n2d-p11-cam-m{number:02d}"]
            path = SKILL_ROOT / target["path"]
            self.assertEqual(path.parent, folder)
            anchor = target["anchor"]
            self.assertEqual(anchor_count(path.read_text(encoding="utf-8"), anchor), 1)
            line, = [line for line in core.splitlines() if f"{path.name}#{anchor}" in line]
            self.assertIn(topic, line.split("|")[1])
        for body, key in ((core, "n2d-p11-tpl-shot"), (geometry, "n2d-p11-m07")):
            target = targets[key]
            self.assertIn(target["path"] + "#" + target["anchor"], body)
            self.assertNotRegex(body, r"(?<![-\w])(?:CAM|BLOCK|ACT|DIR|EDIT|FIGHT|VFX)\b")
            self.assertNotRegex(body, r"(?<!#)N2D-P11-(?!CAM-)")

    def test_camera_conditions_bind_the_actual_template_and_evidence_sections(self):
        package = SKILL_ROOT / "cinematography-design"
        entry = (package / "SKILL.md").read_text(encoding="utf-8")
        delivery = (package / "references/templates-and-review.md").read_text(encoding="utf-8")
        registry = json.loads((SKILL_ROOT / "storyboard-director/references/resource-registry.json")
                              .read_text(encoding="utf-8"))["resources"]
        targets = {r["id"]: r["path"] + "#" + r["anchor"] for r in registry if r.get("anchor")}
        for key, suffix in (("world_state", "tpl-state"), ("space_template", "tpl-space"),
                            ("storyboard_previsualization", "tpl-panel"),
                            ("cross_professional_review", "professional-review-contract")):
            row, = [line for line in entry.splitlines() if f"`{key}`" in line]
            self.assertIn(targets["n2d-p11-" + suffix], row)
        self.assertIn(targets["n2d-p11-tpl-shot"], delivery)
        for body in (entry, delivery):
            self.assertIn(targets["n2d-p11-professional-review-evidence"], body)
            self.assertNotRegex(body, r"(?<![-\w])(?:CAM|BLOCK|ACT|DIR|EDIT|[MT]\d\d)\b")
            self.assertNotRegex(body, r"(?<!#)N2D-P11-(?!CAM-)")

    def test_act_dialogue_and_emotion_bind_budget_to_shot_not_parent(self):
        refs = SKILL_ROOT / "storyboard-director/references"
        registry = json.loads((refs / "resource-registry.json").read_text(encoding="utf-8"))
        targets = {r["id"]: r["path"] + "#" + r["anchor"] for r in registry["resources"] if r.get("anchor")}
        prefix = "acting-performance-design/references/"
        for number in (3, 4):
            path = targets[f"n2d-p11-act-m{number:02d}"].split("#")[0]
            text = (SKILL_ROOT / path).read_text(encoding="utf-8")
            for other in set(range(1, 7)) - {number}:
                self.assertIn(targets[f"n2d-p11-act-m{other:02d}"].removeprefix(prefix), text)
            extra = "block-m04" if number == 3 else "tpl-action"
            for key in ("tpl-beat", "tpl-state", "world-state-contract", "m07",
                        "professional-review-contract", extra):
                self.assertIn(targets["n2d-p11-" + key], text)
            budget = [part for part in text.split("\n\n") if "shot_template" in part]
            self.assertEqual(len(budget), 1)
            self.assertIn(targets["n2d-p11-tpl-shot"], budget[0])
            self.assertIn("外部单取", budget[0])
            self.assertNotRegex(text, r"(?<!#)N2D-P11-(?:M\d+|TPL-[A-Z]+)\b")


    def test_act_core_and_profile_link_to_the_registered_methods(self):
        root = SKILL_ROOT / "acting-performance-design/references"
        refs = SKILL_ROOT / "storyboard-director/references"
        registry = json.loads((refs / "resource-registry.json").read_text(encoding="utf-8"))
        targets = {r["id"]: r["path"] + "#" + r["anchor"] for r in registry["resources"] if r.get("anchor")}
        for number in (1, 2):
            path = targets[f"n2d-p11-act-m{number:02d}"].split("#")[0]
            text = (SKILL_ROOT / path).read_text(encoding="utf-8")
            for other in set(range(1, 7)) - {number}:
                target = targets[f"n2d-p11-act-m{other:02d}"].removeprefix("acting-performance-design/references/")
                self.assertIn(target, text)
                filename, anchor = target.split("#")
                self.assertEqual(anchor_count((root / filename).read_text(encoding="utf-8"), anchor), 1)
            extra = ("tpl-beat", "tpl-action", "tpl-shot") if number == 1 else ("block-m04",)
            for suffix in ("world-state-contract", "m07", "tpl-state", "professional-review-contract", *extra):
                self.assertIn(targets["n2d-p11-" + suffix], text)
            self.assertNotRegex(text, r"(?<![\w-])(?:DIR|ACT|CAM|BLOCK|EDIT|FIGHT|VFX)\b")


    def test_act_condition_targets_match_their_registered_owners(self):
        root = SKILL_ROOT / "acting-performance-design"
        refs = SKILL_ROOT / "storyboard-director/references"
        registry = json.loads((refs / "resource-registry.json").read_text(encoding="utf-8"))
        targets = {r["id"]: r["path"] + "#" + r["anchor"] for r in registry["resources"] if r.get("anchor")}
        skill = (root / "SKILL.md").read_text(encoding="utf-8")
        contract = (root / "references/templates-and-review.md").read_text(encoding="utf-8")
        for source in (skill, contract):
            for suffix in ("world-state-contract", "m07", "professional-review-contract",
                           "professional-review-evidence"):
                self.assertIn(targets["n2d-p11-" + suffix], source)
            self.assertNotRegex(source, r"(?<![\w-])(?:DIR|ACT|CAM|BLOCK|EDIT|FIGHT|VFX|[TM]\d{2})\b")
            self.assertNotRegex(source, r"(?<!#)N2D-P11-(?:M\d+|TPL-[A-Z]+)\b")
        rows = dict(re.findall(r"(?m)^\|\s*`([a-z_]+)(?:=true)?`\s*\|([^|]+)\|", skill))
        for key in ("beat", "action", "shot", "state", "space"):
            self.assertIn(targets["n2d-p11-tpl-" + key], rows.get(key + "_template", ""))
        for key, suffix in {"crowd_behavior": "block-m04", "camera_focus": "cam-m03",
                            "camera_movement": "cam-m04"}.items():
            self.assertIn(targets["n2d-p11-" + suffix], rows.get(key, ""))
        for key, suffix in {"character_profile": "m02", "dialogue_or_listening": "m03",
                            "emotional_arc_or_choreography": "m04", "facs_detail": "m05",
                            "au_dictionary_lookup": "au-dictionary",
                            "emotion_recipe_lookup": "emotion-recipes"}.items():
            self.assertIn(targets["n2d-p11-act-" + suffix].removeprefix(root.name + "/"), rows.get(key, ""))

    def test_act_facial_methods_resolve_each_other_and_scene_review(self):
        root = SKILL_ROOT / "acting-performance-design/references"
        targets = {
            "facs-and-micro-expression.md": "N2D-P11-ACT-M05",
            "facs-au-dictionary.md": "N2D-P11-ACT-AU-DICTIONARY",
            "facs-emotion-recipes.md": "N2D-P11-ACT-EMOTION-RECIPES",
        }
        for name, anchor in targets.items():
            source = (root / name).read_text(encoding="utf-8")
            self.assertEqual(anchor_count(source, anchor), 1)
            links = re.findall(r"(facs-[a-z-]+\.md)(?:#([A-Z0-9-]+))?", source)
            self.assertEqual(set(links), {(path, key) for path, key in targets.items() if path != name})
        scene = SKILL_ROOT / "storyboard-development/references/storyboard-and-state-templates.md"
        method = "references/facs-and-micro-expression.md#N2D-P11-ACT-M05"
        self.assertIn(method, (root.parent / "SKILL.md").read_text(encoding="utf-8"))
        self.assertNotIn(method, scene.read_text(encoding="utf-8"))

    def test_director_condition_methods_link_to_their_actual_sources(self):
        root = SKILL_ROOT / "director-narrative-design" / "references"
        required = {
            "narrative-perspective.md": {1, 3, 6},
            "audience-information-and-suspense.md": {1, 2},
            "audience-emotion-and-tension.md": {1, 2, 3, 4},
            "vo-os-narrative-information.md": {1, 2, 3},
            "narrative-time-and-space.md": {1, 2, 3},
            "visual-narrative-and-rhetoric.md": {1, 2, 3, 5, 6},
            "genre-and-medium-strategy.md": {1, 4, 6},
            "narrative-review-and-cases.md": set(range(1, 10)),
        }
        for name, numbers in required.items():
            with self.subTest(source=name):
                text = (root / name).read_text(encoding="utf-8")
                links = re.findall(r"references/([a-z-]+\.md)#(N2D-P11-DIR-M\d+)", text)
                targets = {anchor for _, anchor in links}
                self.assertTrue({f"N2D-P11-DIR-M{n:02d}" for n in numbers} <= targets)
                for filename, anchor in links:
                    source = (root / filename).read_text(encoding="utf-8")
                    self.assertEqual(anchor_count(source, anchor), 1, (filename, anchor))

    def test_all_p11_skill_markdown_uses_logical_cross_skill_paths(self):
        violations = []
        cache = {}
        for source_skill in sorted(P11_SKILLS):
            skill_dir = SKILL_ROOT / source_skill
            for source in sorted([skill_dir / "SKILL.md", *((skill_dir / "references").glob("*.md"))]):
                if not source.is_file():
                    continue
                text = source.read_text(encoding="utf-8")
                for number, line in enumerate(text.splitlines(), 1):
                    for error in path_form_violations(source_skill, line):
                        violations.append(f"{source.relative_to(ROOT)}:{number}: {error}")
                    for match in LOGICAL_REFERENCE.finditer(line):
                        target = match.group("target")
                        if target == source_skill:
                            continue
                        if target in HISTORICAL_SOURCE_NAMESPACES:
                            continue
                        if target not in REFERENCE_TARGETS:
                            violations.append(f"{source.relative_to(ROOT)}:{number}: unknown target skill ID {target}")
                            continue
                        if target == "ancient-text-to-drama":
                            violations.append(f"{source.relative_to(ROOT)}:{number}: retired controller reference")
                            continue
                        filename = match.group("file") or "SKILL.md"
                        target_path = SKILL_ROOT / target / filename if filename == "SKILL.md" else SKILL_ROOT / target / "references" / filename
                        anchor = (match.group("anchor") or "").removeprefix("#")
                        key = (target_path, anchor)
                        if key not in cache:
                            exists = target_path.is_file()
                            cache[key] = (exists, location_count(target_path, anchor) if exists and anchor else 0)
                        exists, count = cache[key]
                        errors = validate_reference(source_skill, target, target_path, anchor, exists, count)
                        for error in errors:
                            violations.append(f"{source.relative_to(ROOT)}:{number}: {target}/{filename}{match.group('anchor') or ''}: {error}")
        self.assertEqual(violations, [], "\\n".join(violations))

    def test_reference_validator_rejects_relative_physical_missing_and_ambiguous_targets(self):
        self.assertEqual(path_form_violations("acting-performance-design", "../cinematography-design/references/camera-core.md"), ["relative cross-skill path"])
        self.assertEqual(path_form_violations("acting-performance-design", ".agents/skills/cinematography-design/references/camera-core.md"), ["physical cross-skill path"])
        self.assertEqual(path_form_violations("acting-performance-design", "cinematography-design/references/camera-core.md#N2D-P11-CAM-M01"), [])
        self.assertEqual(
            validate_reference("acting-performance-design", "cinematography-design",
                               "references/camera-core.md", "", True, 0)[0],
            "cross-skill reference requires an explicit anchor",
        )
        self.assertEqual(
            validate_reference("acting-performance-design", "cinematography-design",
                               "references/missing.md", "N2D-P11-CAM-M01", False, 0)[0],
            "target resource does not exist",
        )
        self.assertEqual(
            validate_reference("acting-performance-design", "cinematography-design",
                               "references/camera-core.md", "N2D-P11-CAM-M01", True, 2)[0],
            "target anchor must resolve exactly once",
        )

    def test_same_skill_internal_reference_and_project_artifact_paths_are_not_cross_skill_violations(self):
        self.assertEqual(
            validate_reference("acting-performance-design", "acting-performance-design",
                               "references/core.md", "", True, 0),
            [],
        )
        project_artifact = "03-storyboard/scene-01.md"
        self.assertFalse(LOGICAL_REFERENCE.search(project_artifact))

    def test_p11_vertical_coordinator_pairs_each_specialist_task_with_canonical_skill_id(self):
        coordinator = (SKILL_ROOT / "storyboard-development/SKILL.md").read_text(encoding="utf-8")
        routing = (SKILL_ROOT / "storyboard-director/references/p11-horizontal-routing.md").read_text(encoding="utf-8")
        specialist_tasks = {
            "acting-performance-design": "ACT",
            "cinematography-design": "CAM",
            "scene-blocking-design": "BLOCK",
            "editing-and-transition-design": "EDIT",
            "fight-scene-director": "FIGHT",
            "visual-effects-design": "VFX",
        }
        for skill_id, code in specialist_tasks.items():
            with self.subTest(skill=skill_id):
                self.assertIn(skill_id, coordinator)
                self.assertIn(f"N2D-P11-{code}-T01", coordinator)
                self.assertIn(skill_id, routing)

    def test_vertical_calls_bind_skill_to_its_actual_task(self):
        import sys
        sys.path.insert(0, str(SKILL_ROOT / "storyboard-director/scripts"))
        from production_resources import resource

        package = SKILL_ROOT / "storyboard-development"
        entry = (package / "SKILL.md").read_text(encoding="utf-8")
        targets = (
            (1, "director-narrative-design", "DIR"),
            (2, "scene-blocking-design", "BLOCK"),
            (2, "acting-performance-design", "ACT"),
            (3, "cinematography-design", "CAM"),
            (3, "fight-scene-director", "FIGHT"),
            (3, "visual-effects-design", "VFX"),
            (4, "editing-and-transition-design", "EDIT"),
        )

        def bound(text, skill, target):
            # A call can name both design and correction in the same parentheses.
            return bool(re.search(
                rf"调用 `{re.escape(skill)}`（[^）\n]*`{re.escape(skill)}/SKILL\.md#{target}`", text
            ))

        for number, skill, code in targets:
            for mode in (1, 2, 3):
                target = f"N2D-P11-{code}-T0{mode}"
                block = resource(f"n2d-p11-t0{5 if mode == 3 else number}")["content"]
                self.assertIn(block, entry)
                if number == 1 and mode == 2:
                    block = resource("n2d-p11-t05")["content"]
                with self.subTest(target=target):
                    self.assertTrue(bound(block, skill, target))
                    self.assertFalse(bound(block.replace(f"调用 `{skill}`", ""), skill, target))
                    misplaced = block.replace(f"{skill}/SKILL.md#", "storyboard-development/SKILL.md#")
                    self.assertFalse(bound(misplaced, skill, target))

    def test_revised_guidance_uses_no_standalone_shorthand_or_external_ids(self):
        package = SKILL_ROOT / "storyboard-development"
        for path in (package / "SKILL.md", package / "references/director-decision-and-beats.md",
                     package / "references/combat-construction-and-load.md"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertNotRegex(text, r"(?<![a-zA-Z0-9_-])(?:DIR|ACT|BLOCK|CAM|EDIT|FIGHT|VFX|[TM]\d\d|TPL-[A-Z]+)(?![a-zA-Z0-9_])")
                self.assertNotRegex(text, r"(?<![#a-zA-Z0-9_-])N2D-(?:P11-[A-Z]+-[TM]\d\d|P1[0234]-|STYLE-TRANSLATE)")

    def test_every_p11_task_resource_resolves_to_its_registered_file_and_anchor(self):
        import json
        task_path = SKILL_ROOT / "storyboard-director/references/task-definitions.json"
        registry_path = SKILL_ROOT / "storyboard-director/references/resource-registry.json"
        tasks = json.loads(task_path.read_text(encoding="utf-8"))["tasks"]
        registry = {item["id"]: item for item in json.loads(registry_path.read_text(encoding="utf-8"))["resources"]}
        p11_tasks = [item for item in tasks if item["id"].startswith("N2D-P11-")]
        self.assertTrue(p11_tasks)
        used = set()
        for task in p11_tasks:
            used.update(task.get("required_resources", []))
            used.update(item["resource_id"] for item in task.get("conditional_resources", []))
        for resource_id in sorted(used):
            with self.subTest(resource=resource_id):
                self.assertIn(resource_id, registry)
                entry = registry[resource_id]
                target = SKILL_ROOT / entry["path"]
                self.assertTrue(target.is_file(), entry["path"])
                anchor = entry.get("anchor")
                if anchor:
                    self.assertEqual(location_count(target, anchor), 1)

    def test_review_calls_and_criteria_belong_to_the_same_specialist(self):
        import sys
        sys.path.insert(0, str(SKILL_ROOT / "storyboard-director/scripts"))
        from production_resources import resource
        root = SKILL_ROOT / "storyboard-development/references"
        scene = resource("n2d-p11-m09")["content"]
        stage = resource("n2d-p11-t05")["content"]
        contract = (root / "professional-review-contract.md").read_text(encoding="utf-8")
        for skill in P11_SKILLS - {"storyboard-development"}:
            self.assertNotIn(f"调用 `{skill}`", contract)
            self.assertNotIn(f"{skill}/references/", contract)
        for text in (scene, contract):
            self.assertNotRegex(text, r"(?<![A-Za-z0-9_-])(?:DIR|ACT|BLOCK|CAM|EDIT|FIGHT|VFX|[TM]\d\d)(?![A-Za-z0-9_-])")
        for skill in sorted(P11_SKILLS - {"storyboard-development"}):
            with self.subTest(skill=skill):
                self.assertNotIn(f"调用 `{skill}`", scene)
                self.assertNotIn(f"{skill}/references/", scene)
                calls = [line for line in stage.splitlines() if f"调用 `{skill}`" in line
                         and any(m["target"] == skill and (m["anchor"] or "").endswith("-T03")
                                 for m in LOGICAL_REFERENCE.finditer(line))]
                self.assertEqual(len(calls), 1)
                refs = [m for m in LOGICAL_REFERENCE.finditer(calls[0]) if m["target"] == skill]
                entries = [m["anchor"] for m in refs if m["skill_file"]]
                self.assertEqual(len(entries), 1)
                self.assertRegex(entries[0] or "", r"^#N2D-P11-[A-Z]+-T03$")
                if skill in ("fight-scene-director", "visual-effects-design"):
                    self.assertIn("核", calls[0])
                else:
                    self.assertIn("独审", stage)
                for ref in refs:
                    target = SKILL_ROOT / skill / ("references/" + ref["file"] if ref["file"] else "SKILL.md")
                    self.assertEqual(location_count(target, ref["anchor"][1:]), 1)

    def test_shared_p11_contracts_are_registered_with_exact_anchors(self):
        import json
        import sys
        sys.path.insert(0, str(SKILL_ROOT / "storyboard-director/scripts"))
        from production_resources import resource
        registry_path = SKILL_ROOT / "storyboard-director/references/resource-registry.json"
        registry = {item["id"]: item for item in json.loads(registry_path.read_text(encoding="utf-8"))["resources"]}
        expected = {
            "n2d-p11-world-state-contract": ("N2D-P11-WORLD-STATE-CONTRACT", "storyboard-development/references/world-state-contract.md"),
            "n2d-p11-professional-review-contract": ("N2D-P11-PROFESSIONAL-REVIEW-CONTRACT", "storyboard-development/references/professional-review-contract.md"),
        }
        for resource_id, (anchor, path) in expected.items():
            with self.subTest(resource=resource_id):
                self.assertEqual(registry[resource_id]["anchor"], anchor)
                self.assertEqual(registry[resource_id]["path"], path)
                target = SKILL_ROOT / path
                self.assertEqual(location_count(target, anchor), 1)
                assembled = resource(resource_id)["content"]
                self.assertIn(registry[resource_id].get("heading", anchor), assembled)


if __name__ == "__main__":
    unittest.main()
