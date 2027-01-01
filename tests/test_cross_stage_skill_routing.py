import json
import subprocess
import sys
import re
from anchor_utils import location_count, anchor_count, has_anchor, heading_anchors, mapped_headings, section_by_anchor
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/cross_stage_skill_routing_cases.json"

SKILLS = {
    "screenplay-engine": ".agents/skills/screenplay-engine/SKILL.md",
    "storyboard-director": ".agents/skills/storyboard-director/SKILL.md",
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
        cls.screenplay_controller = (ROOT / SKILLS["screenplay-engine"]).read_text(encoding="utf-8")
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
                    if route["skill"] == "screenplay-engine":
                        self.assertIn("name: screenplay-engine", skill_text)
                        self.assertTrue(route["method"])
                        continue
                    self.assertEqual(location_count(ROOT / SKILLS[route["skill"]], route["entry"]), 1)
                    if route["skill"] == "storyboard-director":
                        active_controller = self.production_controller
                    elif route["skill"] in {"acting-performance-design", "cinematography-design", "scene-blocking-design", "editing-and-transition-design", "fight-scene-director", "visual-effects-design", "director-narrative-design"}:
                        active_controller = self.p11_routing
                    else:
                        active_controller = self.production_controller
                    self.assertIn(route["skill"], active_controller)
                    if route["entry"] == "N2D-ENTRY-P0B":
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

    def test_fixture_covers_natural_language_routing_for_both_independent_controllers(self):
        covered = set()
        for case in self.cases:
            self.assertTrue(case.get("user_request", "").strip(), case["id"])
            self.assertTrue(case.get("required_preconditions"), case["id"])
            self.assertTrue(case.get("preserve"), case["id"])
            self.assertTrue(case.get("downstream_review"), case["id"])
            self.assertTrue(case.get("forbidden_actions"), case["id"])
            for route in case["routes"]:
                if route["skill"] == "screenplay-engine":
                    continue
                match = __import__("re").fullmatch(r"N2D-ENTRY-P(\d+)(?:[A-Z]+)?(?:-[A-Z]+)?", route["entry"])
                self.assertIsNotNone(match, case["id"])
                covered.add(int(match.group(1)))
        self.assertEqual({0, 10, 11, 12, 13, 14}, covered)

    def test_route_tasks_belong_to_their_declared_phase(self):
        import re
        for case in self.cases:
            for route in case["routes"]:
                if route["skill"] == "screenplay-engine":
                    self.assertNotIn("tasks", route)
                    continue
                match = re.fullmatch(r"N2D-ENTRY-P(\d+)([A-Z]+)?(?:-([A-Z]+))?", route["entry"])
                phase, p0_suffix, specialist = match.group(1), match.group(2), match.group(3)
                for task in route["tasks"]:
                    phase_prefix = f"N2D-P{phase}{p0_suffix or ''}"
                    task_pattern = (rf"^{phase_prefix}-{specialist}-T\d{{2}}$"
                                    if specialist else rf"^{phase_prefix}-T\d{{2}}$")
                    self.assertRegex(task, task_pattern, case["id"])
            self.assertIn(case["intent"], {
                    "direct_request", "project_initialization", "full_phase_rerun", "local_revision",
                    "upstream_source_revision", "cross_stage_diagnosis",
                    "mixed_cross_stage_revision", "source_recovery",
                    "user_decision_and_handoff",
                })

    def test_task_state_protocol_distinguishes_execution_validation_inheritance_and_revision(self):
        # Regression: a restored user question, not an entry ID, controls this answer.
        cli = (ROOT / SKILLS["screenplay-engine"]).parent / "scripts/screenplay.py"
        question = "请告诉我想制作的总集数，例如：60集"
        import hashlib
        req = dict(task="plan", mode="FULL_SCRIPT_PIPELINE", reply="2",
                   resume=dict(unit="全剧", revision="v1", text=question,
                               sha256=hashlib.sha256(question.encode()).hexdigest()))
        proc = subprocess.run([sys.executable, "-I", str(cli), "assemble", "-"],
                              input=json.dumps(req), capture_output=True, encoding="utf-8", check=True)
        answer = json.loads(proc.stdout)
        self.assertEqual(answer["planning"]["user_requested_episode_count"], 2)
        self.assertEqual(answer["resume"]["text"], question)
        self.assertNotIn("write", answer["methods"])
        self.assertIn("局部修订先修专业事实源", self.production_controller)
        self.assertIn("已存在制作项目", self.production_controller)

    def test_local_revision_does_not_escalate_to_full_phase_rerun(self):
        expected = {
            "RT-02": (10, [3]), "RT-03": (10, [4]), "RT-04": (10, [4]),
            "RT-05": (11, [2, 3, 4, 5]), "RT-06": (12, [1, 3]),
            "RT-07": (12, [2]), "RT-08": (13, [1, 2]),
            "RT-09": (13, [3, 4]), "RT-14": (10, [3, 5]),
        }
        local_ids = {c["id"] for c in self.cases if c["intent"] == "local_revision"
                     and c["routes"][0]["skill"] != "screenplay-engine"}
        self.assertTrue(local_ids.issubset(expected))
        for case_id, (phase, numbers) in expected.items():
            with self.subTest(case=case_id):
                route = self.by_id[case_id]["routes"][0]
                self.assertEqual(route["tasks"], [f"N2D-P{phase}-T{n:02d}" for n in numbers])

    def test_screenplay_routes_assemble_exact_method_bodies(self):
        engine = (ROOT / SKILLS["screenplay-engine"]).parent
        files = dict(source="source-development", external="external-script", dialogue="dialogue",
                     character="character-development", story="story-bible", plan="episode-planning",
                     write="script-writing", shootability="shootability",
                     review="roundtable", revision="revision", publish="delivery")
        seen = set()
        for case in self.cases:
            route = case["routes"][0]
            if route["skill"] != "screenplay-engine":
                continue
            task = route["method"]
            entry = {"dialogue": "external", "revision": "review"}.get(task, task)
            self.assertIn("(references/" + files[task] + ".md)", self.screenplay_controller)
            seen.add(entry)
            request = dict(task=task, idea=case["user_request"], episode="standalone")
            proc = subprocess.run([sys.executable, "-I", str(engine / "scripts/screenplay.py"), "assemble", "-"],
                                  input=json.dumps(request), capture_output=True, encoding="utf-8", check=True)
            methods = json.loads(proc.stdout)["methods"]
            keys = {task}
            if task in ("write", "revision"):
                keys.update(("write", "dialogue", "shootability"))
            if task == "dialogue":
                keys.add("external")
            self.assertEqual(methods, {key: (engine / "references" / (files[key] + ".md")).read_text(
                encoding="utf-8") for key in keys}, case["id"])
        self.assertEqual(seen, set("source external character story plan write review publish".split()))

    def test_routes_follow_declared_stage_skill_mapping(self):
        workflow = (ROOT / ".agents/skills/storyboard-director/references/production-workflow-anchors.md").read_text(encoding="utf-8")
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
        mapping["N2D-ENTRY-P0B"] = "storyboard-director"
        for case in self.cases:
            for route in case["routes"]:
                if route["skill"] == "screenplay-engine":
                    self.assertNotIn("entry", route)
                    continue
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

    def test_local_requests_resolve_to_source_methods(self):
        expected = {16: "source", 17: "source", 18: "source", 19: "story", 20: "story",
                    21: "story", 22: "character", 23: "plan", 24: "dialogue", 26: "write",
                    27: "external", 28: "write", 29: "write", 30: "review", 31: "revision",
                    32: "publish", 33: "external"}
        for number, method in expected.items():
            route, = self.by_id[f"RT-{number}"]["routes"]
            self.assertEqual(route["method"], method)
        self.assertIn("只给我诊断清单", self.by_id["RT-27"]["user_request"])
        self.assertEqual(self.by_id["RT-33"]["current_phase"], "P11")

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
        # Compiling an external-script brief must never touch the production controller.
        cli = (ROOT / SKILLS["screenplay-engine"]).parent / "scripts/screenplay.py"
        proc = subprocess.run([sys.executable, "-I", str(cli), "assemble", "-"],
                              input=json.dumps(dict(task="external", sources=[dict(text="甲：别走。")])),
                              capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(set(json.loads(proc.stdout)["methods"]), {"external"})
        self.assertIn("P10—P14", self.production_controller)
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
            "screenplay-engine": ("人物与关系", "独立审稿", "局部修订"),
            "storyboard-director": ("P10—P14", "独立初始化", "只读剧本"),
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
