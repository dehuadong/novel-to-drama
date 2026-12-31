import json
import re
import unittest
from pathlib import Path
from anchor_utils import anchor_count, has_anchor, location_count, mapped_headings, section_by_anchor

ROOT = Path(__file__).resolve().parents[1]
SCREENPLAY_CONTROLLER = ROOT / ".agents/skills/drama-director/SKILL.md"
PRODUCTION_CONTROLLER = ROOT / ".agents/skills/storyboard-director/SKILL.md"
SCREENPLAY_WORKFLOW = ROOT / ".agents/skills/drama-director/references/screenplay-workflow-anchors.md"
WORKFLOW = ROOT / ".agents/skills/storyboard-director/references/production-workflow-anchors.md"
VALIDATION = ROOT / ".agents/skills/storyboard-director/references/production-phase-validation.md"
SKILL_ROOT = ROOT / ".agents" / "skills"

P0_ROUTES = {
    "P0A": ("drama-director", "N2D-ENTRY-P0A"),
    "P0B": ("storyboard-director", "N2D-ENTRY-P0B"),
}
VERTICAL_ROUTES = {
    1: ("original-work-research", "N2D-ENTRY-P1"),
    2: ("original-work-research", "N2D-ENTRY-P2"),
    3: ("story-mining", "N2D-ENTRY-P3"),
    4: ("story-mining", "N2D-ENTRY-P4"),
    5: ("drama-adaptation-development", "N2D-ENTRY-P5"),
    6: ("drama-director", "N2D-ENTRY-P6"),
    7: ("ai-screenplay-development", "N2D-ENTRY-P7"),
    8: ("ai-screenplay-development", "N2D-ENTRY-P8"),
    9: ("ai-screenplay-development", "N2D-ENTRY-P9"),
    10: ("visual-asset-prompt-design", "N2D-ENTRY-P10"),
    11: ("storyboard-development", "N2D-ENTRY-P11"),
    12: ("shot-prompt-design", "N2D-ENTRY-P12"),
    13: ("audio-editing-design", "N2D-ENTRY-P13"),
    14: ("ai-production-prompt-development", "N2D-ENTRY-P14"),
}

P11_HORIZONTAL_SKILLS = {
    "ACT": "acting-performance-design",
    "CAM": "cinematography-design",
    "BLOCK": "scene-blocking-design",
    "EDIT": "editing-and-transition-design",
    "FIGHT": "fight-scene-director",
    "VFX": "visual-effects-design",
    "DIR": "director-narrative-design",
}
P11_HORIZONTAL_TASK = re.compile(
    r"N2D-P11-(ACT|CAM|BLOCK|EDIT|FIGHT|VFX|DIR)-T([0-9]{2})"
)
P11_HORIZONTAL_MODULE = re.compile(
    r"(?m)^(?:<!-- (N2D-P11-(ACT|CAM|BLOCK|EDIT|FIGHT|VFX|DIR)-M[0-9]{2}) -->"
    r"|锚点：\x60(N2D-P11-(ACT|CAM|BLOCK|EDIT|FIGHT|VFX|DIR)-M[0-9]{2})\x60"
    r"|#{1,6} (N2D-P11-(ACT|CAM|BLOCK|EDIT|FIGHT|VFX|DIR)-M[0-9]{2})｜.*)$"
)


class SkillRoutingConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.screenplay_controller = SCREENPLAY_CONTROLLER.read_text(encoding="utf-8")
        cls.production_controller = PRODUCTION_CONTROLLER.read_text(encoding="utf-8")
        cls.screenplay_workflow = SCREENPLAY_WORKFLOW.read_text(encoding="utf-8")
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")
        cls.validation = VALIDATION.read_text(encoding="utf-8")
        cls.agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")

    def _phase_rows(self):
        rows = []
        combined = self.screenplay_workflow + "\n" + self.workflow
        for line in combined.splitlines():
            match = re.match(
                r"^\| (P(\d+)) \| ([a-z0-9-]+) \| (N2D-ENTRY-P\d+) \| "
                r"(N2D-P\d+-T\d+)—(?:N2D-P\d+-)?T(\d+) \|",
                line,
            )
            if match:
                phase, number, slug, entry, first, last_number = match.groups()
                prefix = first.rsplit("T", 1)[0]
                rows.append((number, slug, entry, first, f"{prefix}T{last_number}"))
        return rows

    def test_workflow_and_controller_match_independent_routes(self):
        rows = self._phase_rows()
        self.assertEqual([int(row[0]) for row in rows], list(range(1, 15)))
        self.assertEqual(len({row[0] for row in rows}), 14)
        self.assertEqual({int(p): (s, e) for p, s, e, _, _ in rows}, VERTICAL_ROUTES)
        for phase_key, (slug, entry) in P0_ROUTES.items():
            controller = SCREENPLAY_CONTROLLER if phase_key == "P0A" else PRODUCTION_CONTROLLER
            content = controller.read_text(encoding="utf-8")
            self.assertEqual(anchor_count(content, f"N2D-ENTRY-{phase_key}"), 1)
            for number in range(1, 6):
                self.assertEqual(anchor_count(content, f"N2D-{phase_key}-T{number:02d}"), 1)
        for phase, slug, entry, _, _ in rows:
            with self.subTest(phase=phase):
                skill = SKILL_ROOT / slug / "SKILL.md"
                self.assertTrue(skill.is_file(), f"missing skill for P{phase}: {slug}")
                content = skill.read_text(encoding="utf-8")
                self.assertEqual(location_count(skill, entry), 1)
        self.assertFalse((SKILL_ROOT / "ancient-text-to-drama").exists())

    def test_every_declared_task_anchor_exists_once_in_its_skill(self):
        rows = self._phase_rows()
        for phase, slug, _, first, last in rows:
            start = int(first.rsplit("T", 1)[1])
            end = int(last.rsplit("T", 1)[1])
            skill = SKILL_ROOT / slug / "SKILL.md"
            content = skill.read_text(encoding="utf-8")
            for number in range(start, end + 1):
                anchor = f"N2D-P{phase}-T{number:02d}"
                with self.subTest(anchor=anchor):
                    self.assertEqual(
                        location_count(skill, anchor),
                        1,
                        f"{anchor} must be a unique, real task anchor in {skill}",
                    )

    def test_controller_workflow_and_validation_have_one_way_responsibilities(self):
        self.assertIn("P1—P9", self.screenplay_workflow)
        self.assertIn("P10—P14", self.workflow)
        self.assertIn("production-workflow-anchors.md", self.production_controller)
        self.assertIn("P10—P14", self.validation)
        self.assertIn("机械检查通过不等于内容审查通过或用户验收", self.validation)
        self.assertIn("技能名称用于调用", self.screenplay_controller)
        self.assertIn("锚点只定位，不替代技能调用", self.production_controller)
        self.assertIn("先修专业来源", (SKILL_ROOT / "ai-production-prompt-development/SKILL.md").read_text(encoding="utf-8"))
        self.assertNotIn("P10—P14由 ai-production-prompt-development 统筹", self.screenplay_controller + self.production_controller)
        self.assertIn("只做覆盖、连续性、展开、冲突和交付审查", self.production_controller)

    def test_all_skill_descriptions_are_single_line_and_nonempty(self):
        skill_files = sorted(SKILL_ROOT.glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skill_files), 10)
        expected_horizontal_skills = set(P11_HORIZONTAL_SKILLS.values())
        self.assertTrue(expected_horizontal_skills.issubset({p.parent.name for p in skill_files}))
        for path in skill_files:
            with self.subTest(skill=path.parent.name):
                text = path.read_text(encoding="utf-8")
                match = re.search(r"^description: ([^\n]+)$", text, re.MULTILINE)
                self.assertIsNotNone(match)
                self.assertTrue(match.group(1).strip())

    def test_p11_horizontal_professional_entries_are_distinct_and_complete(self):
        expected = {
            "acting-performance-design": "N2D-ENTRY-P11-ACT",
            "cinematography-design": "N2D-ENTRY-P11-CAM",
            "scene-blocking-design": "N2D-ENTRY-P11-BLOCK",
            "editing-and-transition-design": "N2D-ENTRY-P11-EDIT",
            "fight-scene-director": "N2D-ENTRY-P11-FIGHT",
            "visual-effects-design": "N2D-ENTRY-P11-VFX",
            "director-narrative-design": "N2D-ENTRY-P11-DIR",
        }
        for slug, anchor in expected.items():
            path = SKILL_ROOT / slug / "SKILL.md"
            with self.subTest(skill=slug):
                self.assertTrue(path.is_file(), f"missing horizontal skill entry: {slug}")
                content = path.read_text(encoding="utf-8")
                self.assertRegex(content, rf"(?m)^name: {re.escape(slug)}$")
                self.assertEqual(location_count(path, anchor), 1)
                occurrences = sum(
                    location_count(candidate, anchor)
                    for candidate in SKILL_ROOT.rglob("*.md")
                )
                self.assertEqual(occurrences, 1, f"{anchor} must be unique across the skill tree")
                self.assertEqual(anchor_count(content, "N2D-ENTRY-P11"), 0)
                self.assertIn("独立", content)
                self.assertRegex(content, r"(?m)^description: [^\n]+$")

    def test_p11_horizontal_task_ids_are_full_unique_and_match_their_skill(self):
        for pack, slug in P11_HORIZONTAL_SKILLS.items():
            path = SKILL_ROOT / slug / "SKILL.md"
            content = path.read_text(encoding="utf-8")
            mapped = mapped_headings().get(path, [])
            task_ids = P11_HORIZONTAL_TASK.findall(content)
            task_ids.extend(m.groups() for a in mapped if (m := P11_HORIZONTAL_TASK.fullmatch(a)))
            expected = [(pack, "01"), (pack, "02"), (pack, "03")]
            with self.subTest(pack=pack):
                self.assertEqual(task_ids, expected)
                for suffix in ("01", "02", "03"):
                    task_id = f"N2D-P11-{pack}-T{suffix}"
                    self.assertEqual(content.count(task_id) + mapped.count(task_id), 1, f"{task_id} must appear once in its owning task list")
                    self.assertIsNotNone(P11_HORIZONTAL_TASK.fullmatch(task_id))

    def test_p11_horizontal_module_anchors_are_unique_and_owned_by_their_package(self):
        seen = {}
        for path in SKILL_ROOT.rglob("*.md"):
            content = path.read_text(encoding="utf-8")
            for anchor in mapped_headings().get(path, []):
                if re.fullmatch(r"N2D-P11-[A-Z]+-M[0-9]{2}", anchor):
                    self.assertNotIn(anchor, seen)
                    self.assertEqual(path.relative_to(SKILL_ROOT).parts[0], P11_HORIZONTAL_SKILLS[anchor.split("-")[2]])
                    seen[anchor] = path
            for match in P11_HORIZONTAL_MODULE.finditer(content):
                anchor = match.group(5) or match.group(1) or match.group(3)
                pack = match.group(6) or match.group(2) or match.group(4)
                with self.subTest(anchor=anchor):
                    self.assertNotIn(anchor, seen, f"duplicate module anchor {anchor}: {seen.get(anchor)} and {path}")
                    seen[anchor] = path
                    expected_slug = P11_HORIZONTAL_SKILLS[pack]
                    self.assertIn(
                        f".agents/skills/{expected_slug}/",
                        str(path).replace("\\", "/"),
                        f"{anchor} must be owned by {expected_slug}",
                    )
        for pack, slug in P11_HORIZONTAL_SKILLS.items():
            if pack in ("ACT", "DIR", "CAM", "BLOCK", "EDIT"):
                registry = json.loads((SKILL_ROOT / "storyboard-director/references/resource-registry.json").read_text())
                for number in {"EDIT": range(2, 7), "ACT": (2, 5, 6), "CAM": (6, 7), "BLOCK": (3, 4, 7), "DIR": range(2, 11)}[pack]:
                    key = f"n2d-p11-{pack.lower()}-m{number:02d}"
                    rows = [r for r in registry["resources"] if r["id"] == key]
                    self.assertEqual(len(rows), 1)
                    self.assertNotIn(key.upper(), seen)
                    self.assertTrue(rows[0]["path"].startswith(slug + "/references/"))
                    self.assertTrue((SKILL_ROOT / rows[0]["path"]).is_file())
            self.assertTrue(
                any(f".agents/skills/{slug}/" in str(path) for path in seen.values()),
                f"{pack} must expose at least one actual module anchor",
            )

    def test_every_registered_production_module_anchor_resolves(self):
        registry = json.loads(
            (SKILL_ROOT / "storyboard-director/references/resource-registry.json").read_text(encoding="utf-8")
        )
        modules = [
            item for item in registry["resources"]
            if re.fullmatch(r"n2d-p1[0-4]-m\d{2}", item["id"]) and item.get("anchor")
        ]
        self.assertTrue(modules)
        for item in modules:
            source = SKILL_ROOT / item["path"]
            with self.subTest(anchor=item["anchor"]):
                self.assertTrue(source.is_file(), item["path"])
                self.assertEqual(location_count(source, item["anchor"]), 1)

    def test_agents_keeps_generic_source_guard_without_fixed_length_limit(self):
        self.assertIn("技能执行和修订必须从对应技能入口定位任务、模块和专业资源", self.agents)
        self.assertIn("不凭旧会话摘要推断仓库现状", self.agents)
        self.assertNotIn("P10—P14任务与模块定位", self.agents)

    def test_p12_resource_triggers_and_delivery_template_are_explicit(self):
        p12 = (SKILL_ROOT / "shot-prompt-design/SKILL.md").read_text(encoding="utf-8")
        tasks = p12.split("## 任务入口", 1)[1].split("## 阶段产物归档", 1)[0]
        self.assertIn("storyboard_previsualization", tasks)
        self.assertIn("model_capacity", tasks)
        self.assertIn("segment_boundaries", tasks)
        self.assertIn("reference_mapping", tasks)
        self.assertIn("seven_section_body", tasks)
        self.assertIn("cross_segment_continuity", tasks)
        self.assertIn("audio_dialogue_sync", tasks)
        self.assertIn("N2D-P12-M05", tasks)
        self.assertNotIn("按需", p12)
        self.assertNotIn("高风险", p12)
        self.assertIn("P12-video-prompts/", p12)
        self.assertIn("project query", p12)
        self.assertIn("project affected", p12)
        self.assertIn("生成段重组不自动修改`storyboard-development`", p12)
        preview = (SKILL_ROOT / "shot-prompt-design/references/storyboard-previsualization.md").read_text(encoding="utf-8")
        self.assertIn("N2D-P12-T02", preview)
        self.assertNotIn("按需", preview)

    def test_p11_controller_routes_all_intents_to_registered_sources(self):
        routing = (SKILL_ROOT / "storyboard-director/references/p11-horizontal-routing.md").read_text(encoding="utf-8")
        section = section_by_anchor(routing, "N2D-P11-HORIZONTAL-ROUTING")
        rows = [line.strip("|").replace(chr(96), "").split("|") for line in section.splitlines()
                if line.startswith("|") and "N2D-ENTRY-P11-" in line]
        routed_packs = set(P11_HORIZONTAL_SKILLS)
        self.assertEqual(len(rows), len(routed_packs))
        self.assertEqual({row[2].strip().removeprefix("N2D-ENTRY-P11-") for row in rows}, routed_packs)
        refs = SKILL_ROOT / "storyboard-director/references"
        tasks = {x["id"]: x for x in json.loads((refs / "task-definitions.json").read_text(encoding="utf-8"))["tasks"]}
        resources = {x["id"]: x for x in json.loads((refs / "resource-registry.json").read_text(encoding="utf-8"))["resources"]}
        responsibilities = {"ACT": "表演", "CAM": "摄影机", "BLOCK": "站位", "EDIT": "切点",
                            "FIGHT": "交锋", "VFX": "特效", "DIR": "叙事"}
        seen = set()
        for row in rows:
            example, slug, entry, design, diagnose, review = [x.strip() for x in row]
            pack = entry.removeprefix("N2D-ENTRY-P11-")
            self.assertEqual(slug, P11_HORIZONTAL_SKILLS[pack])
            self.assertIn(responsibilities[pack], example)
            for n, tid in enumerate((design, diagnose, review), 1):
                self.assertEqual(tid, f"N2D-P11-{pack}-T{n:02d}")
                self.assertEqual(tasks[tid]["entry"], entry)
                self.assertEqual(tasks[tid]["dependencies"], [])
                self.assertIn(tid.lower(), tasks[tid]["required_resources"])
                source = resources[tid.lower()]
                self.assertEqual(source["anchor"], tid)
                self.assertEqual(SKILL_ROOT / source["path"], SKILL_ROOT / slug / "SKILL.md")
                seen.add(tid)
        registered = {tid for tid in tasks if P11_HORIZONTAL_TASK.fullmatch(tid)}
        independent_dir = {f"N2D-P11-DIR-T{n:02d}" for n in range(1, 4)}
        self.assertEqual(registered - seen, set())
        self.assertEqual(seen, registered)
        for tid in (f"N2D-P11-DIR-T{n:02d}" for n in range(1, 4)):
            self.assertEqual(tasks[tid]["entry"], "N2D-ENTRY-P11-DIR")
            self.assertEqual(tasks[tid]["dependencies"], [])
            self.assertIn(tid.lower(), tasks[tid]["required_resources"])
            self.assertEqual(resources[tid.lower()]["anchor"], tid)
            self.assertEqual(resources[tid.lower()]["path"], "director-narrative-design/SKILL.md")

    def test_p11_director_description_exposes_diagnosis_review_and_authorized_repair(self):
        director = (SKILL_ROOT / "storyboard-development/SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"^description: (.+)$", director, re.MULTILINE)
        self.assertIsNotNone(match)
        description = match.group(1)

        from test_n2d_resources import resource
        for intent in ("整场协调", "镜头表现与取舍", "整场与分镜诊断", "导演层专业审查",
                       "获授权的局部修订", "修订后复验", "续接许可", "生产故事板", "专项"):
            self.assertIn(intent, description)
        self.assertRegex(description, r"静态资产[^。]*P10")
        self.assertRegex(description, r"视频生成段[^。]*终稿人工预演[^。]*P12")
        independent = next(line for line in description.split("。") if "独立" in line)
        for role in ("导演叙事", "人物表演", "摄影", "场面调度", "剪辑", "动作分镜", "视觉特效"):
            self.assertIn(role, independent)
        entries = {n: resource(f"n2d-p11-t0{n}")["content"] for n in range(1, 6)}
        for n in (2, 3, 4):
            self.assertIn("纯诊断不写回", entries[n])
            self.assertIn("恢复原任务", entries[n])
        self.assertIn("获准返修", entries[5])
        self.assertIn("审查只读", entries[5])
        for code, slug in P11_HORIZONTAL_SKILLS.items():
            locator = f"{slug}/SKILL.md#N2D-P11-{code}-T03"
            self.assertIn(locator, entries[5])
            self.assertIn(f"调用 `{slug}`", entries[5])
            self.assertEqual(location_count(SKILL_ROOT / slug / "SKILL.md", locator.split("#")[1]), 1)

    def test_p11_vertical_tasks_wire_dir_design_and_scoped_review(self):
        refs = SKILL_ROOT / "storyboard-director/references"
        defs = {x["id"]: x for x in json.loads((refs / "task-definitions.json").read_text(encoding="utf-8"))["tasks"]}
        t01, t05 = defs["N2D-P11-T01"], defs["N2D-P11-T05"]
        self.assertIn("n2d-p11-dir-t01", t01["required_resources"])
        self.assertEqual(t01["dependencies"], ["N2D-P10-T05", "N2D-P13-T01"])
        self.assertEqual(t05["dependencies"], ["N2D-P11-T04"])
        self.assertEqual(t05["optional_context_choices"]["director_narrative_review"], [True, False])
        self.assertEqual(t05["conditional_resources"][-1]["resource_id"], "n2d-p11-dir-t03")
        self.assertEqual(t05["conditional_resources"][-1]["condition"]["key"], "director_narrative_review")

    def test_p11_director_dispatch_and_recovery_boundaries(self):
        director = (SKILL_ROOT / "storyboard-development/SKILL.md").read_text(encoding="utf-8")
        routing = (SKILL_ROOT / "storyboard-director/references/p11-horizontal-routing.md").read_text(encoding="utf-8")
        workflow = (SKILL_ROOT / "storyboard-director/references/production-workflow-anchors.md").read_text(encoding="utf-8")
        routing = section_by_anchor(routing, "N2D-P11-HORIZONTAL-ROUTING")
        self.assertIn("storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING", director)
        self.assertIn("不能用概括方法替代专业调用", director)
        self.assertIn("不要求先运行整场链", routing)
        self.assertIn("两者不写回", routing)
        self.assertIn("调整导演源镜与续接许可归`storyboard-development`", routing)
        self.assertIn("调整实际生成段边界与模型时间映射归`shot-prompt-design`", routing)
        self.assertNotIn("调整实际生成段边界归`storyboard-development`", routing)
        self.assertRegex(routing, r"段内同步.*shot-prompt-design.*后期.*配音.*audio-editing-design")
        self.assertIn("只为未解决的独立问题", routing)
        self.assertRegex(routing, r"摄影机.*观察位置.*cinematography-design")
        self.assertRegex(routing, r"观众信息.*director-narrative-design")
        self.assertIn("局部叙事问题直接交 `director-narrative-design`", routing)
        mapping = (ROOT / "docs/implementation/p11-dir-method-source-mapping.md").read_text(encoding="utf-8")
        self.assertIn("DIR-I03 已完成 storyboard-director 横向路由与 P11 T01/T05 协调接线", mapping)
        self.assertNotIn("未提前接线，DIR-I02", mapping)
        self.assertRegex(routing, r"fight-scene-director.*一次完成.*摄影.*动作特效")
        self.assertRegex(routing, r"独立.*visual-effects-design.*独立委托")
        contract = section_by_anchor(workflow, "N2D-P11-HORIZONTAL-CALL-CONTRACT")
        for owner, role in (("scene-blocking-design", "BLOCK"), ("cinematography-design", "CAM")):
            self.assertIn(f"{owner}/SKILL.md#N2D-P11-{role}-T02", contract)
        for term in ("纯诊断与审查", "professional-review-contract.md", "N2D-P11-BLOCK-T02",
                     "N2D-P11-CAM-T02", "仅编译错误留在`shot-prompt-design`", "project affected", "恢复原任务及原位置"):
            self.assertIn(term, contract)

    def test_p11_resource_triggers_are_explicit_and_fail_closed(self):
        from test_n2d_resources import resource, task
        from production_state import Error as ConfigError

        review = resource("n2d-p11-t05")["content"]
        self.assertIn("N2D-P11-M08", review)
        for tid, key, method in (("N2D-P11-T02", "complex_space", "n2d-p10-m08"),
                                 ("N2D-P11-T03", "style_fit", "style-fit")):
            self.assertIn(key, review)
            with self.assertRaises(ConfigError) as missing:
                task(tid, context={})
            self.assertEqual(missing.exception.code, "CONTEXT_REQUIRED")
            for enabled in (False, True):
                rows = task(tid, context={key: enabled})["resources"]
                texts = {r["id"]: r["content"] for r in rows}
                self.assertIn(key, texts[tid.lower()])
                self.assertEqual(method in texts, enabled)
            for obsolete in ("action_complexity", "spell_vfx"):
                self.assertNotIn(obsolete, texts[tid.lower()] + review)
                with self.assertRaises(ConfigError) as invalid:
                    task(tid, context={key: False, obsolete: True})
                self.assertEqual(invalid.exception.code, "INVALID_TASK_CONTEXT")

    def test_p11_vertical_coordinator_and_horizontal_entries_remain_independently_routable(self):
        director = (SKILL_ROOT / "storyboard-development/SKILL.md").read_text(encoding="utf-8")
        definitions = json.loads(
            (SKILL_ROOT / "storyboard-director/references/task-definitions.json").read_text(encoding="utf-8")
        )
        tasks = {item["id"]: item for item in definitions["tasks"]}
        for task_id in ("N2D-P11-T02", "N2D-P11-T03"):
            self.assertIn(task_id, tasks)
            self.assertEqual(location_count(SKILL_ROOT / "storyboard-development/SKILL.md", task_id), 1)

        for pack, slug in P11_HORIZONTAL_SKILLS.items():
            with self.subTest(pack=pack):
                self.assertEqual(location_count(SKILL_ROOT / slug / "SKILL.md", f"N2D-ENTRY-P11-{pack}"), 1)
                for number in range(1, 4):
                    task_id = f"N2D-P11-{pack}-T{number:02d}"
                    self.assertIn(task_id, tasks)
                    self.assertEqual(tasks[task_id]["dependencies"], [])
                    self.assertEqual(tasks[task_id]["entry"], f"N2D-ENTRY-P11-{pack}")

    def test_p10_p11_p12_archive_paths_match_confirmed_design(self):
        p10 = (SKILL_ROOT / "visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        p11 = (SKILL_ROOT / "storyboard-development/SKILL.md").read_text(encoding="utf-8")
        p12 = (SKILL_ROOT / "shot-prompt-design/SKILL.md").read_text(encoding="utf-8")
        for category in ("protagonists", "recurring-supporting", "episodic-characters", "ensembles", "extras"):
            self.assertIn(f"characters/{category}.md", p10)
        self.assertIn("output_paths.storyboards", p11)
        self.assertIn("P11-storyboards", p11)
        self.assertIn("output_paths.video_prompts", p12)
        self.assertIn("P12-video-prompts", p12)
        self.assertIn("project query", p11)
        self.assertIn("project affected", p11)
        self.assertIn("恢复", p11)
        design = (ROOT / "docs/implementation/p10-p12-artifact-routing-design.md").read_text(encoding="utf-8")
        self.assertIn("状态：设计已确认", design)
        self.assertIn("characters/", design)

    def test_p13_optional_professional_subtasks_require_explicit_decisions(self):
        p13 = (SKILL_ROOT / "audio-editing-design/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("music_search", p13)
        self.assertIn("original_music_prompt", p13)
        self.assertIn("segment_audio", p13)
        self.assertIn("music_cue", p13)
        self.assertIn("必须明确填写", p13)
        defs = json.loads((SKILL_ROOT / "storyboard-director/references/task-definitions.json").read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in defs["tasks"]}
        self.assertNotIn("bgm_cue_sheet", by_id["N2D-P13-T03"].get("optional_context_choices", {}))
        self.assertEqual(set(by_id["N2D-P13-T03"]["context_choices"]),
                         {"music_search", "original_music_prompt"})
        self.assertEqual(set(by_id["N2D-P13-T04"]["context_choices"]), {"segment_audio", "music_cue"})
        self.assertNotIn("optional_context_choices", by_id["N2D-P13-T04"])

    def test_confirmed_p10_motherboard_rules_are_preserved(self):
        p10 = (SKILL_ROOT / "visual-asset-prompt-design/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("N2D-P10-M10", p10)
        self.assertIn("人物身份母版默认四格", p10)
        self.assertIn("八格仅在本批需要表现", p10)
        self.assertIn("作为四格身份母版之外的补充细节板", p10)
        self.assertIn("完整差异正文", p10)
        self.assertIn("不重述母版已有", p10)


if __name__ == "__main__":
    unittest.main()
