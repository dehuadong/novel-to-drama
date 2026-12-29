import json
import re
from anchor_utils import location_count, anchor_count, has_anchor, heading_anchors, mapped_headings, section_by_anchor
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/cross_stage_skill_routing_cases.json"

SKILLS = {
    "drama-director": ".agents/skills/drama-director/SKILL.md",
    "storyboard-director": ".agents/skills/storyboard-director/SKILL.md",
    "original-work-research": ".agents/skills/original-work-research/SKILL.md",
    "story-mining": ".agents/skills/story-mining/SKILL.md",
    "drama-adaptation-development": ".agents/skills/drama-adaptation-development/SKILL.md",
    "ai-screenplay-development": ".agents/skills/ai-screenplay-development/SKILL.md",
    "visual-asset-prompt-design": ".agents/skills/visual-asset-prompt-design/SKILL.md",
    "storyboard-development": ".agents/skills/storyboard-development/SKILL.md",
    "scene-blocking-design": ".agents/skills/scene-blocking-design/SKILL.md",
    "acting-performance-design": ".agents/skills/acting-performance-design/SKILL.md",
    "cinematography-design": ".agents/skills/cinematography-design/SKILL.md",
    "editing-and-transition-design": ".agents/skills/editing-and-transition-design/SKILL.md",
    "fight-scene-director": ".agents/skills/fight-scene-director/SKILL.md",
    "visual-effects-design": ".agents/skills/visual-effects-design/SKILL.md",
    "director-narrative-design": ".agents/skills/director-narrative-design/SKILL.md",
    "shot-prompt-design": ".agents/skills/shot-prompt-design/SKILL.md",
    "audio-editing-design": ".agents/skills/audio-editing-design/SKILL.md",
    "ai-production-prompt-development": ".agents/skills/ai-production-prompt-development/SKILL.md",
}


def load_cases():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]


def reference_markers(skill_slug):
    root = ROOT / ".agents/skills" / skill_slug / "references"
    markers = set()
    for path in root.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        markers.update(heading_anchors(text))
        markers.update(mapped_headings().get(path, ()))
        markers.update(
            line.strip()[5:-4].strip()
            for line in text.splitlines()
            if line.strip().startswith("<!-- N2D-") and line.strip().endswith("-->")
        )
    return markers


class CrossStageSkillRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = load_cases()
        cls.by_id = {case["id"]: case for case in cls.cases}
        cls.screenplay_controller = (ROOT / SKILLS["drama-director"]).read_text(encoding="utf-8")
        cls.production_controller = (ROOT / SKILLS["storyboard-director"]).read_text(encoding="utf-8")
        cls.controller = cls.screenplay_controller + "\n" + cls.production_controller
        cls.p11_routing = (ROOT / ".agents/skills/storyboard-director/references/p11-horizontal-routing.md").read_text(encoding="utf-8")
        cls.agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")

    def test_thirty_nine_scenarios_are_present_and_unique(self):
        self.assertEqual(len(self.cases), 39)
        self.assertEqual(len(self.by_id), 39)
        self.assertEqual(
            {f"RT-{i:02d}" for i in range(1, 40)},
            set(self.by_id),
        )

    def test_each_route_resolves_to_a_real_skill_entry_task_and_module(self):
        for case in self.cases:
            for route in case["routes"]:
                with self.subTest(case=case["id"], skill=route["skill"]):
                    self.assertIn(route["skill"], SKILLS)
                    skill_text = (ROOT / SKILLS[route["skill"]]).read_text(encoding="utf-8")
                    self.assertEqual(location_count(ROOT / SKILLS[route["skill"]], route["entry"]), 1)
                    if route["skill"] == "drama-director":
                        active_controller = self.screenplay_controller
                    elif route["skill"] == "storyboard-director":
                        active_controller = self.production_controller
                    elif route["skill"] in {"acting-performance-design", "cinematography-design", "scene-blocking-design", "editing-and-transition-design", "fight-scene-director", "visual-effects-design", "director-narrative-design"}:
                        active_controller = self.p11_routing
                    elif route["entry"] in {f"N2D-ENTRY-P{i}" for i in range(1, 10)}:
                        active_controller = self.screenplay_controller
                    else:
                        active_controller = self.production_controller
                    self.assertIn(route["skill"], active_controller)
                    if route["entry"] in {"N2D-ENTRY-P0A", "N2D-ENTRY-P0B"}:
                        self.assertTrue(has_anchor(skill_text, route["entry"]))
                    else:
                        self.assertIn(f"`{route['entry']}`", active_controller)
                    for task in route["tasks"]:
                        self.assertEqual(location_count(ROOT / SKILLS[route["skill"]], task), 1)
                    if route["skill"] in ("cinematography-design", "scene-blocking-design"):
                        import sys
                        sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
                        from production_resources import task
                        tid, = route["tasks"]
                        context = ({"camera_movement": True} if route["skill"] == "cinematography-design"
                                   else {"spatial_layout": True, "spatial_continuity": True})
                        rows = task(tid, context=context)["resources"]
                        for module in route["modules"]:
                            row, = [r for r in rows if r["id"] == module.lower()]
                            path = ROOT / ".agents/skills" / row["path"]
                            self.assertEqual(path.parent, (ROOT / SKILLS[route["skill"]]).parent / "references")
                            self.assertEqual(row["content"], path.read_text(encoding="utf-8"))
                        continue
                    markers = reference_markers(route["skill"])
                    for module in route["modules"]:
                        self.assertIn(module, skill_text)
                        self.assertIn(module, markers, f"{module} must resolve to a reference anchor")

    def test_selected_routes_load_actual_professional_resources(self):
        import sys
        sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
        from production_resources import task
        cases = [
            ("RT-02", "N2D-P10-T03", {"character_board": "char-4", "group_board": False, "appearance_variant": True}, "n2d-p10-m10"),
            ("RT-05", "N2D-P11-T02", {"complex_space": False}, "n2d-p11-m07"),
            ("RT-05", "N2D-P11-BLOCK-T02", {"spatial_layout": True}, "n2d-p11-block-m02"),
            ("RT-05", "N2D-P11-CAM-T02", {"camera_movement": True, "cross_professional_review": True}, "n2d-p11-cam-m04"),
            ("RT-25", "N2D-P14-T04", {"model_adapter": "seedance25"}, "n2d-p12-m01"),
            ("RT-25", "N2D-P14-T04", {"model_adapter": "happywan"}, "n2d-p12-m01"),
        ]
        for case_id, task_id, context, expected in cases:
            with self.subTest(case=case_id):
                self.assertIn(task_id, [t for route in self.by_id[case_id]["routes"] for t in route["tasks"]])
                result = task(task_id, context=context)
                resources = {r["id"]: r["content"] for r in result["resources"]}
                self.assertTrue(resources[expected].strip())
                if task_id == "N2D-P11-T02":
                    self.assertFalse({"n2d-p11-block-t01", "n2d-p11-act-t01"} & resources.keys())
                if task_id == "N2D-P11-CAM-T02":
                    self.assertTrue(resources["n2d-p11-professional-review-contract"].strip())
                if case_id == "RT-25":
                    self.assertIn("max_duration_seconds", resources[expected])
                    self.assertEqual(result["adapter_selection"]["status"], "registered")
                    self.assertEqual(result["adapter_selection"]["capabilities"]["max_duration_seconds"],
                                     {"seedance25": 30, "happywan": 45}[context["model_adapter"]])

    def test_fixture_covers_natural_language_routing_for_every_phase_p0_to_p14(self):
        covered = set()
        for case in self.cases:
            self.assertTrue(case.get("user_request", "").strip(), case["id"])
            self.assertTrue(case.get("required_preconditions"), case["id"])
            self.assertTrue(case.get("preserve"), case["id"])
            self.assertTrue(case.get("downstream_review"), case["id"])
            self.assertTrue(case.get("forbidden_actions"), case["id"])
            for route in case["routes"]:
                match = __import__("re").fullmatch(r"N2D-ENTRY-P(\d+)(?:[A-Z]+)?(?:-[A-Z]+)?", route["entry"])
                self.assertIsNotNone(match, case["id"])
                covered.add(int(match.group(1)))
        self.assertEqual(set(range(15)), covered)

    def test_route_tasks_belong_to_their_declared_phase(self):
        import re
        for case in self.cases:
            for route in case["routes"]:
                match = re.fullmatch(r"N2D-ENTRY-P(\d+)([A-Z]+)?(?:-([A-Z]+))?", route["entry"])
                phase, p0_suffix, specialist = match.group(1), match.group(2), match.group(3)
                for task in route["tasks"]:
                    phase_prefix = f"N2D-P{phase}{p0_suffix or ''}"
                    task_pattern = (rf"^{phase_prefix}-{specialist}-T\d{{2}}$"
                                    if specialist else rf"^{phase_prefix}-T\d{{2}}$")
                    self.assertRegex(task, task_pattern, case["id"])
            self.assertIn(case["intent"], {
                    "project_initialization", "full_phase_rerun", "local_revision",
                    "upstream_source_revision", "cross_stage_diagnosis",
                    "mixed_cross_stage_revision", "source_recovery",
                    "user_decision_and_handoff",
                })

    def test_task_state_protocol_distinguishes_execution_validation_inheritance_and_revision(self):
        self.assertIn("完整阶段执行", self.screenplay_controller)
        self.assertIn("局部修订只执行必要任务", self.screenplay_controller)
        self.assertIn("既有成果恢复", self.screenplay_controller)
        self.assertIn("局部修订先修专业事实源", self.production_controller)
        self.assertIn("已存在制作项目", self.production_controller)

    def test_local_revision_does_not_escalate_to_full_phase_rerun(self):
        expected = {
            "RT-02": (10, [3]), "RT-03": (10, [4]), "RT-04": (10, [4]),
            "RT-05": (11, [2, 3, 4, 5]), "RT-06": (12, [1, 3]),
            "RT-07": (12, [2]), "RT-08": (13, [1, 2]),
            "RT-09": (13, [3, 4]), "RT-14": (10, [3, 5]),
            "RT-16": (1, [3, 4, 5, 6]), "RT-17": (2, [2]),
            "RT-18": (3, [2, 3, 4]), "RT-19": (4, [2, 3, 5]),
            "RT-20": (5, [2, 7]), "RT-21": (6, [3, 4]),
            "RT-22": (7, [3, 4]), "RT-23": (8, [2, 3]),
            "RT-24": (9, [4]), "RT-28": (9, [3]), "RT-31": (9, [7]),
        }
        local_ids = {c["id"] for c in self.cases if c["intent"] == "local_revision"}
        self.assertTrue(local_ids.issubset(expected))
        for case_id, (phase, numbers) in expected.items():
            with self.subTest(case=case_id):
                route = self.by_id[case_id]["routes"][0]
                self.assertEqual(route["tasks"], [f"N2D-P{phase}-T{n:02d}" for n in numbers])

    def test_p1_p9_navigation_and_editorial_resources_are_owned_by_current_skills(self):
        workflow = (ROOT / ".agents/skills/drama-director/references/screenplay-workflow-anchors.md").read_text(encoding="utf-8")
        self.assertIn("P1", workflow)
        self.assertIn("P9", workflow)
        for case in self.cases:
            for route in case["routes"]:
                if route["entry"] in {f"N2D-ENTRY-P{i}" for i in range(1, 10)}:
                    skill = (ROOT / SKILLS[route["skill"]]).read_text(encoding="utf-8")
                    for task in route["tasks"]:
                        self.assertTrue(has_anchor(skill, task))
        root = ROOT / ".agents/skills/ai-screenplay-development/references"
        skill = (ROOT / SKILLS["ai-screenplay-development"]).read_text(encoding="utf-8")
        editorial = {
            "N2D-EXEC-P9-T04": "p9-editorial-pipeline.md",
            **{f"N2D-P9-T04-M{i:02d}": "screenplay-writing.md" for i in range(1, 4)},
        }
        for anchor, filename in editorial.items():
            self.assertIn(anchor, skill)
            content = (root / filename).read_text(encoding="utf-8")
            self.assertTrue(has_anchor(content, anchor))
        self.assertIn("screenplay-writing.md", skill)

    def test_p9_professional_references_have_distinct_rule_ownership(self):
        root = ROOT / ".agents/skills/ai-screenplay-development/references"
        writing = (root / "screenplay-writing.md").read_text(encoding="utf-8")
        pipeline = (root / "p9-editorial-pipeline.md").read_text(encoding="utf-8")

        # Writing reference owns craft methods, not editorial lifecycle or acceptance.
        for module in ("N2D-P9-T04-M01", "N2D-P9-T04-M02", "N2D-P9-T04-M03"):
            self.assertTrue(has_anchor(writing, module))
        for section in ("## 编辑与修订顺序", "## 连续性与影视可执行性", "## 验收"):
            self.assertNotIn(section, writing)

        # Editorial reference owns diagnosis, revision, continuity, review and handoff.
        for section in (
            "N2D-P9-T02｜3. 初稿编辑诊断（EDITORIAL_DIAGNOSIS）",
            "N2D-P9-T03｜4. 结构与内容修订（SUBSTANTIVE_REVISION）",
            "N2D-P9-T05｜6. 连续性与制作适配审读（SCRIPT_SUPERVISION）",
            "N2D-P9-T06｜7. 多视角独立审稿（EDITORIAL_ROUND）",
            "N2D-P9-T07｜8. 修订复审与关闭",
            "N2D-P9-T08｜9. P9 定稿验收",
            "12. P9产物归档与正式交付",
        ):
            self.assertIn(section, pipeline)
        self.assertNotIn("改编尺度由用户决定", pipeline)
        self.assertIn("底稿/", pipeline)
        self.assertIn("定稿/", pipeline)

    def test_all_p9_professional_tasks_have_explicit_execution_routes(self):
        skill = (ROOT / SKILLS["ai-screenplay-development"]).read_text(encoding="utf-8")
        pipeline = (ROOT / ".agents/skills/ai-screenplay-development/references/p9-editorial-pipeline.md").read_text(encoding="utf-8")
        expected = {
            1: ("剧本初稿创作", "初稿创作"),
            2: ("剧本初稿编辑诊断、问题定位", "初稿编辑诊断"),
            3: ("剧本结构与内容修订", "结构与内容修订"),
            4: ("对白及场景艺术润色", "场景与对白润色"),
            5: ("连续性与制作适配审读", "连续性与制作适配审读"),
            6: ("多视角独立审稿", "多视角独立审稿"),
            7: ("按审稿意见定向修订及复审", "修订复审与关闭"),
            8: ("剧本定稿验收", "P9 定稿验收"),
        }
        for n, (intent, method) in expected.items():
            task = f"N2D-P9-T{n:02d}"
            execution = f"N2D-EXEC-P9-T{n:02d}"
            with self.subTest(task=task):
                self.assertIn(task, skill)
                self.assertIn(execution, skill)
                section = section_by_anchor(skill, task)
                self.assertIn(execution, section)
                marker = f"<!-- {execution} | skill: ai-screenplay-development | task: {task} -->"
                self.assertEqual(pipeline.count(marker), 1)
                body = section_by_anchor(pipeline, task)
                self.assertIn(method, body)
                self.assertGreater(len(body.strip()), 100)
        self.assertIn("诊断请求只交付诊断", skill)
        self.assertIn("局部审查不得冒充全剧验收", skill)
        self.assertIn("不自动重跑初稿", skill)

    def test_p9_t02_diagnosis_is_distinct_from_t06_independent_review(self):
        skill = (ROOT / SKILLS["ai-screenplay-development"]).read_text(encoding="utf-8")
        pipeline = (ROOT / ".agents/skills/ai-screenplay-development/references/p9-editorial-pipeline.md").read_text(encoding="utf-8")
        controller = self.controller

        self.assertIn("N2D-P9-T02：初稿编辑诊断", skill)
        self.assertIn("T02是初稿后的编辑诊断", skill)
        self.assertIn("不要求五岗位、多Agent或独立Agent派发", skill)
        self.assertIn("只诊断、不直接改写正文", skill)
        self.assertIn("N2D-P9-T02｜3. 初稿编辑诊断（EDITORIAL_DIAGNOSIS）", pipeline)
        self.assertNotIn("## 3. 独立编辑诊断", pipeline)

        self.assertIn("T06是针对冻结修订版本的五岗位独立审稿", skill)
        self.assertIn("T02不计入T06五岗位", skill)
        self.assertIn("至少采用五个互相独立的阅读视角", pipeline)
        self.assertIn("T02单一编辑诊断者的阅读不计入五个岗位", pipeline)
        self.assertIn("模拟预审不能自动满足独立审稿门槛", pipeline)
        self.assertIn("N2D-ENTRY-P9", controller)

    def test_p9_main_skill_maps_each_task_to_unique_execution_and_completion(self):
        skill = (ROOT / SKILLS["ai-screenplay-development"]).read_text(encoding="utf-8")
        expected = {
            "T01": ("第2节", "N2D-EXEC-P9-T01", "DRAFT"),
            "T02": ("第3节", "N2D-EXEC-P9-T02", "只诊断、不擅自改稿"),
            "T03": ("第4节", "N2D-EXEC-P9-T03", "实质问题"),
            "T04": ("第5节", "N2D-EXEC-P9-T04", "N2D-P9-T04-M01"),
            "T05": ("第6节", "N2D-EXEC-P9-T05", "连续性"),
            "T06": ("第7节", "N2D-EXEC-P9-T06", "五岗位实际审读"),
            "T07": ("第8节", "N2D-EXEC-P9-T07", "复审"),
            "T08": ("第9—10节", "N2D-EXEC-P9-T08", "READY_FOR_HANDOFF"),
        }
        for task, values in expected.items():
            with self.subTest(task=task):
                row = next(line for line in skill.splitlines() if line.startswith("| " + task))
                for value in values:
                    self.assertIn(value, row)
        self.assertEqual(anchor_count(skill, "N2D-P9-T02"), 1)
        self.assertEqual(anchor_count(skill, "N2D-P9-T06"), 1)

    def test_p9_natural_language_fixtures_cover_each_task_and_handoff_recovery(self):
        expected = {
            "RT-26": ("N2D-P9-T01", "初稿"),
            "RT-27": ("N2D-P9-T02", "只给我诊断清单"),
            "RT-28": ("N2D-P9-T03", "修正这个因果"),
            "RT-24": ("N2D-P9-T04", "对白太平"),
            "RT-29": ("N2D-P9-T05", "信件由谁持有"),
            "RT-30": ("N2D-P9-T06", "五个专业岗位"),
            "RT-31": ("N2D-P9-T07", "复审"),
            "RT-32": ("N2D-P9-T08", "定稿验收"),
        }
        for case_id, (task, phrase) in expected.items():
            with self.subTest(case=case_id):
                case = self.by_id[case_id]
                self.assertIn(phrase, case["user_request"])
                self.assertEqual(len(case["routes"]), 1)
                self.assertEqual(case["routes"][0]["skill"], "ai-screenplay-development")
                self.assertEqual(case["routes"][0]["entry"], "N2D-ENTRY-P9")
                self.assertEqual(case["routes"][0]["tasks"], [task])
                self.assertTrue(case["checks"])
                self.assertTrue(case["forbidden_actions"])

        recovery = self.by_id["RT-33"]
        self.assertEqual(recovery["current_phase"], "P11")
        self.assertEqual(recovery["routes"][0]["tasks"], ["N2D-P9-T03"])
        self.assertTrue(any("返回原P11第2集第7场任务继续" in item for item in recovery["checks"]))
        self.assertIn("不得丢失原P11任务ID、场次范围和已完成边界", recovery["forbidden_actions"])

    def test_routes_follow_declared_stage_skill_mapping(self):
        workflow_paths = (ROOT / ".agents/skills/drama-director/references/screenplay-workflow-anchors.md", ROOT / ".agents/skills/storyboard-director/references/production-workflow-anchors.md")
        workflow = "\\n".join(path.read_text(encoding="utf-8") for path in workflow_paths)
        horizontal = (ROOT / ".agents/skills/storyboard-director/references/p11-horizontal-routing.md").read_text(encoding="utf-8")
        mapping = {}
        for line in workflow.splitlines():
            match = __import__("re").match(r"^\| (P\d+(?:-[A-Z]+)?) \| ([a-z0-9-]+) \| (N2D-ENTRY-P\d+(?:-[A-Z]+)?)", line)
            if match:
                mapping[match.group(3)] = match.group(2)
        for line in horizontal.splitlines():
            columns = [part.strip() for part in line.strip().strip("|").split("|")]
            if len(columns) >= 3:
                skill_id = columns[1].strip("`")
                entry = columns[2].strip("`")
                if entry.startswith("N2D-ENTRY-P11-"):
                    mapping[entry] = skill_id
        mapping["N2D-ENTRY-P0A"] = "drama-director"
        mapping["N2D-ENTRY-P0B"] = "storyboard-director"
        for case in self.cases:
            for route in case["routes"]:
                self.assertEqual(mapping.get(route["entry"]), route["skill"], case["id"])

    def test_current_phase_does_not_override_professional_source(self):
        expected = {
            "RT-02": "visual-asset-prompt-design",
            "RT-03": "visual-asset-prompt-design",
            "RT-04": "visual-asset-prompt-design",
            "RT-05": "storyboard-development",
            "RT-08": "audio-editing-design",
            "RT-09": "audio-editing-design",
            "RT-14": "visual-asset-prompt-design",
        }
        for case_id, skill in expected.items():
            case = self.by_id[case_id]
            self.assertEqual(case["current_phase"], "P12")
            self.assertEqual(case["routes"][0]["skill"], skill)

    def test_new_natural_language_cases_route_back_to_the_source_phase(self):
        expected = {
            "RT-16": "original-work-research",
            "RT-17": "original-work-research",
            "RT-18": "story-mining",
            "RT-19": "story-mining",
            "RT-20": "drama-adaptation-development",
            "RT-22": "ai-screenplay-development",
            "RT-23": "ai-screenplay-development",
            "RT-24": "ai-screenplay-development",
        }
        for case_id, skill in expected.items():
            case = self.by_id[case_id]
            self.assertNotEqual(case["current_phase"], None)
            self.assertEqual(case["routes"][0]["skill"], skill)

    def test_source_repairs_precede_affected_downstream_work(self):
        expected_orders = {
            "RT-10": [
                "visual-asset-prompt-design",
                "storyboard-development",
                "shot-prompt-design",
                "ai-production-prompt-development",
            ],
            "RT-11": [
                "visual-asset-prompt-design",
                "storyboard-development",
                "shot-prompt-design",
            ],
        }
        for case_id, expected in expected_orders.items():
            self.assertEqual(
                [route["skill"] for route in self.by_id[case_id]["routes"]],
                expected,
            )

    def test_full_rerun_and_local_revision_are_distinguished(self):
        rerun = self.by_id["RT-01"]
        self.assertEqual(rerun["intent"], "full_phase_rerun")
        self.assertEqual(
            rerun["routes"][0]["tasks"],
            [f"N2D-P10-T{i:02d}" for i in range(1, 6)],
        )
        self.assertEqual(self.by_id["RT-13"]["intent"], "full_phase_rerun")
        self.assertEqual(
            self.by_id["RT-13"]["routes"][0]["tasks"],
            [f"N2D-P11-T{i:02d}" for i in range(1, 6)],
        )
        local = self.by_id["RT-14"]
        self.assertEqual(local["intent"], "local_revision")
        self.assertNotIn("N2D-P10-T01", local["routes"][0]["tasks"])
        self.assertTrue(any("不机械重跑" in item for item in local["checks"]))

    def test_source_recovery_does_not_guess_from_filename_or_create_ledgers(self):
        case = self.by_id["RT-12"]
        self.assertEqual(case["intent"], "source_recovery")
        checks = " ".join(case["checks"])
        self.assertIn("资产ID", checks)
        self.assertIn("不得凭文件名", checks)
        self.assertIn("不新建重复台账", checks)
        self.assertIn("不扫描项目目录猜测替代剧本", self.production_controller)

    def test_independent_controllers_enforce_their_own_source_routing(self):
        self.assertIn("P1—P9", self.screenplay_controller)
        self.assertIn("P10—P14", self.production_controller)
        self.assertIn("局部修订只执行必要任务", self.screenplay_controller)
        self.assertIn("局部修订先修专业事实源", self.production_controller)
        self.assertIn("技能执行和修订必须从对应技能入口定位任务、模块和专业资源", self.agents)
        self.assertIn("先定位冲突来源并修正", self.agents)

    def test_p14_returns_upstream_design_errors_to_source_skills(self):
        p14 = (ROOT / SKILLS["ai-production-prompt-development"]).read_text(encoding="utf-8")
        for skill in (
            "visual-asset-prompt-design",
            "storyboard-development",
            "shot-prompt-design",
            "audio-editing-design",
        ):
            self.assertIn(skill, p14)
        self.assertIn("不另建第二套路由表", p14)

    def test_skill_descriptions_expose_revision_capabilities(self):
        required = {
            "drama-director": ("P1—P9", "独立初始化", "局部修订"),
            "storyboard-director": ("P10—P14", "独立初始化", "只读剧本"),
            "original-work-research": ("正文缺段", "人物关系", "世界观"),
            "story-mining": ("边界/关联调整", "事件链", "局部修订"),
            "drama-adaptation-development": ("人物影视化", "奇幻视听", "局部修订"),
            "ai-screenplay-development": ("人物弧线", "对白艺术润色", "内容修订", "初稿编辑诊断", "连续性审读", "多视角独立审稿", "定向修订与复审"),
            "visual-asset-prompt-design": ("人物造型", "场景", "修订", "空间白模", "风格转译"),
            "storyboard-development": ("镜头表现", "站位", "修订"),
            "shot-prompt-design": ("生成段", "时间轴", "诊改"),
            "audio-editing-design": ("配音", "音效", "剪辑"),
            "ai-production-prompt-development": ("跨阶段", "连续性", "交付验收"),
        }
        for slug, phrases in required.items():
            text = (ROOT / SKILLS[slug]).read_text(encoding="utf-8").split("---", 2)[1]
            for phrase in phrases:
                self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
