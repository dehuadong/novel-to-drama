import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".agents/skills/visual-asset-prompt-design/scripts/style_library.py"
spec = importlib.util.spec_from_file_location("style_library", SCRIPT)
style = importlib.util.module_from_spec(spec)
spec.loader.exec_module(style)


class StyleLibraryTests(unittest.TestCase):
    def test_empty_media_recommendation(self):
        from unittest.mock import patch
        with patch.object(style, "query", return_value={"cards": [], "excluded": []}):
            result = style.recommend(style.LIB, media="live_action")
        status, diagnostics, code = style.recommendation_outcome(result, "live_action")
        self.assertEqual((status, code), ("PARTIAL", 2))
        self.assertFalse(result["decision_required"])
        diag, = json.loads(style.encode({"operation": "recommend", "diagnostics": diagnostics}))["diagnostics"]
        self.assertEqual(diag["status"], status)
        self.assertEqual(diag["gate_id"], "STYLE-RECOMMEND-NO-MEDIA")
        self.assertEqual(diag["actual"]["candidate_count"], 0)
        self.assertIn("live_action", diag["reason"])

    def test_baseline(self):
        cards = style.load_cards()
        self.assertEqual(set(cards), {f"{i:02d}" for i in range(1, 77)} - {"67", "70"})
        full = {"01", "06", "07", "09", "10", "12", "33", "39", "52", "64", "65", "66", "71", "72"}
        self.assertEqual({k for k, v in cards.items() if v["source_type"] == "researched_full_card"}, full)
        self.assertEqual(Counter(c["medium"] for c in cards.values()), {"真人": 56, "二维": 10, "三维": 5, "混合": 2, "分支": 1})
        self.assertEqual(sum(len(c["parameters"]) for c in cards.values()), 814)
        self.assertEqual(style.derive(cards), style.derive(dict(reversed(list(cards.items())))))

    def test_complete_eleven_slot_contract_and_media_index(self):
        expected_slots = {"imaging", "form", "tone", "color", "atmosphere", "optics",
                          "materials", "performance", "vfx", "reference_roles", "negative_constraints"}
        expected_media = {
            "真人": {"01","02","03","04","05","06","07","08","09","10","11","12","13","14","15","16","17","18","19","20","21","22","23","24","25","26","27","32","33","34","35","36","37","38","39","40","41","42","43","44","45","46","48","49","50","51","52","53","54","55","56","57","58","59","60","61"},
            "二维": {"29","30","31","62","63","64","69","74","75","76"},
            "三维": {"65","66","71","72","73"},
            "混合": {"28","68"},
            "分支": {"47"},
        }
        cards = style.load_cards()
        self.assertEqual({k for k,v in cards.items() if v["medium"] == "真人"}, expected_media["真人"])
        for medium, ids in expected_media.items():
            self.assertEqual({k for k,v in cards.items() if v["medium"] == medium}, ids)
        for key, card in cards.items():
            with self.subTest(card=key):
                self.assertEqual(set(card["parameters"]), expected_slots)
                self.assertTrue(card["display_name"])
                self.assertTrue(card["version"])
                self.assertTrue(card["anchor"])
                self.assertTrue(card["source_type"])
                self.assertTrue(card["verification_status"])
                for slot, parameter in card["parameters"].items():
                    self.assertIsInstance(parameter["baseline_candidate"], str)
                    self.assertTrue(parameter["baseline_candidate"].strip(), (key, slot))
                    self.assertIsInstance(parameter["optional_techniques"], list)
                    self.assertIsInstance(parameter["conditions"], list)
                    # Per-slot conditions are optional; an empty list means no extra exception.\n                    self.assertIsInstance(parameter["conditions"], list)
                self.assertTrue(card["conditions"])
                self.assertTrue(card["risks"])
                # Narrative-task tags are optional metadata, not a required slot in every source card.\n                self.assertIsInstance(card["narrative_tasks"], list)

    def test_extension_and_invalid_cards(self):
        with tempfile.TemporaryDirectory() as d:
            lib = Path(d) / "lib"
            shutil.copytree(style.LIB, lib)
            card = style.load_cards(lib)["01"]
            card.update(id="77", anchor="N2D-STYLE-CARD-77")
            path = lib / "style-card-77.json"
            path.write_text(style.encode(card), encoding="utf-8")
            self.assertEqual(len(style.load_cards(lib)), 75)
            del card["parameters"]["imaging"]
            path.write_text(style.encode(card), encoding="utf-8")
            with self.assertRaises(ValueError):
                style.load_cards(lib)
            path.write_text("{", encoding="utf-8")
            with self.assertRaises(json.JSONDecodeError):
                style.load_cards(lib)

    def test_catalog_drift_and_rebuild(self):
        self.assertEqual(style.read(style.LIB / "style-library-catalog.json"), style.derive(style.load_cards()))
        with tempfile.TemporaryDirectory() as d:
            lib = Path(d) / "lib"
            shutil.copytree(style.LIB, lib)
            path = lib / "style-library-catalog.json"
            original = path.read_bytes()
            path.write_text("{}", encoding="utf-8")
            def invoke(op):
                return subprocess.run([sys.executable, str(SCRIPT), op, "--lib", str(lib)],
                                      capture_output=True, text=True)
            result = invoke("validate")
            self.assertEqual(result.returncode, 1)
            self.assertIn("catalog drift", result.stdout)
            self.assertEqual(path.read_text(encoding="utf-8"), "{}")
            for operation in ("list", "search", "filter"):
                with self.subTest(operation=operation):
                    args = [sys.executable, str(SCRIPT), operation, "--lib", str(lib)]
                    if operation == "search":
                        args += ["--query", "张艺谋"]
                    elif operation == "filter":
                        args += ["--media", "live_action"]
                    queried = subprocess.run(args, capture_output=True, text=True)
                    self.assertEqual(queried.returncode, 1, queried.stdout + queried.stderr)
                    self.assertIn("catalog drift", queried.stdout)
                    self.assertEqual(path.read_text(encoding="utf-8"), "{}")
            self.assertEqual(invoke("build-index").returncode, 0)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(invoke("validate").returncode, 0)

    def test_query_interfaces(self):
        self.assertEqual(len(style.query(style.LIB, "list")["cards"]), 74)
        self.assertEqual(style.query(style.LIB, "get", key="09")["card"]["id"], "09")
        self.assertEqual(style.query(style.LIB, "search", term="张艺谋")["cards"][0]["id"], "01")
        self.assertEqual(style.query(style.LIB, "search", term="不存在的风格名称XYZ")["matched"], 0)
        for media in ("live_action", "animation_3d"):
            result = style.query(style.LIB, "filter", media=media)
            branch = next(e for e in result["cards"] if e["id"] == "47")
            self.assertTrue(branch["needs_branch_confirmation"])
            self.assertEqual(len(result["cards"]) + len(result["excluded"]), 74)
        self.assertTrue(all(e["needs_hybrid_roles"] for e in style.query(style.LIB, "filter", media="hybrid")["cards"]))
        for key in ("67", "../01", "9"):
            with self.assertRaises(ValueError):
                style.query(style.LIB, "get", key=key)
        with self.assertRaises(ValueError):
            style.query(style.LIB, "filter", media="unknown")
        with self.assertRaises(ValueError):
            style.query(style.LIB, "search", term=" ")

    def test_recommend(self):
        result = style.recommend(style.LIB, media="live_action", tags=["动作/主观"], limit=100)
        self.assertGreater(result["cards"][0]["score"], 0)
        groups = [e["author_group"] for e in result["cards"] if e["author_group"]]
        self.assertEqual(len(groups), len(set(groups)))
        self.assertFalse(result["decision_required"])
        self.assertEqual(result["recommendation_status"], "RANKED_CANDIDATES")
        self.assertEqual(result["data_validation"]["catalog"], "MATCHED")
        self.assertEqual(result["data_validation"]["card_schema"], "VALIDATED")
        selected = style.recommend(style.LIB, media="live_action", selected_id="44")
        self.assertEqual([e["id"] for e in selected["cards"]], ["44"])
        self.assertFalse(selected["decision_required"])
        conflict = style.recommend(style.LIB, media="animation_2d", selected_id="09")
        self.assertEqual(conflict["reason"], "SELECTED_MEDIA_CONFLICT")
        self.assertEqual(conflict["cards"], [])
        self.assertTrue(conflict["decision_required"])
        hybrid_candidates = style.recommend(style.LIB, media="hybrid", tags=["动画/混合"], limit=100)
        self.assertEqual(len(hybrid_candidates["cards"]), 1)
        self.assertEqual(len(hybrid_candidates["deduplicated"]), 1)
        self.assertFalse(hybrid_candidates["decision_required"])
        self.assertIn("HYBRID_RENDER_ROLES_MUST_BE_ASSIGNED", hybrid_candidates["cards"][0]["professional_requirements"])
        selected_hybrid = style.recommend(style.LIB, media="hybrid", selected_id="28")
        self.assertFalse(selected_hybrid["decision_required"])
        self.assertIn("HYBRID_RENDER_ROLES_MUST_BE_ASSIGNED",
                      selected_hybrid["cards"][0]["professional_requirements"])
        branch_candidates = style.recommend(style.LIB, media="live_action", tags=["史诗尺度"], limit=100)
        branch = next(e for e in branch_candidates["cards"] if e["id"] == "47")
        self.assertEqual(branch["resolved_branch"], "live_action")
        self.assertFalse(branch_candidates["decision_required"])
        selected_branch = style.recommend(style.LIB, media="live_action", selected_id="47")
        self.assertFalse(selected_branch["decision_required"])
        self.assertEqual(selected_branch["cards"][0]["resolved_branch"], "live_action")
        no_preference = style.recommend(style.LIB, media="live_action", tasks=["无打斗仙侠文戏"])
        self.assertEqual(no_preference["cards"], [])
        self.assertEqual(no_preference["recommendation_status"], "UNRANKED")
        self.assertEqual(no_preference["reason"], "NO_EXPLICIT_METADATA_MATCH")
        self.assertGreater(no_preference["candidate_count"], 0)
        self.assertFalse(no_preference["decision_required"])
        with self.assertRaises(ValueError):
            style.recommend(style.LIB, media=None)
    def test_script_visual_profile_produces_explainable_style_candidates(self):
        # Scenario: live-action historical court drama; court confrontation and
        # psychological intrigue are present, while the script does not require
        # combat or fantasy effects. The agent maps these facts to registered
        # library metadata only after reading the script and P10-T01 inventory.
        result = style.recommend(
            style.LIB,
            media="live_action",
            tags=["史诗尺度", "类型/装饰/色彩"],
            tasks=["宫廷权谋大戏", "历史朝堂对峙", "豪门/宫廷心理悬疑"],
            limit=5,
        )
        self.assertEqual(result["recommendation_status"], "RANKED_CANDIDATES")
        self.assertEqual(result["cards"][0]["id"], "01")
        self.assertIn("宫廷权谋大戏", result["cards"][0]["matched_tasks"])
        self.assertIn("历史朝堂对峙", result["cards"][0]["matched_tasks"])
        self.assertIn("史诗尺度", result["cards"][0]["matched_tags"])
        self.assertFalse(result["decision_required"])
        # This is metadata evidence only; the complete card and its risks still
        # require professional review before the agent states a final preference.
        self.assertEqual(result["data_validation"]["card_schema"], "VALIDATED")

    def test_recommend_cli_keeps_unranked_candidates_non_blocking(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "recommend", "--media", "live_action",
             "--task", "无打斗仙侠文戏"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "PARTIAL")
        self.assertEqual(payload["result"]["recommendation_status"], "UNRANKED")
        self.assertFalse(payload["result"]["decision_required"])
        self.assertEqual(payload["diagnostics"][0]["code"], "NO_EXPLICIT_METADATA_MATCH")
        self.assertEqual(payload["diagnostics"][0]["gate_id"], "STYLE-RECOMMEND-UNRANKED")
        self.assertIn("required_method", payload["diagnostics"][0])

    def test_recommend_cli_marks_only_real_selection_conflicts(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "recommend", "--media", "animation_2d",
             "--selected-id", "09"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "NEEDS_DECISION")
        self.assertEqual(payload["result"]["reason"], "SELECTED_MEDIA_CONFLICT")

    def test_shared_cards_have_no_phase_research_shorthand(self):
        for key, card in style.load_cards().items():
            self.assertNotRegex(json.dumps(card, ensure_ascii=False), r"\bM0[1-9]\b", key)

    def test_full_card_specific_reference_roles(self):
        expected = {"01": "建筑规制", "06": "青铜器纹样", "07": "胡茬伤痕",
                    "09": "发型轮廓", "10": "配色倾向", "12": "兵器尺寸",
                    "33": "对称空间几何", "39": "场景结构", "52": "服饰材质",
                    "64": "动漫人设", "65": "发冠", "66": "重甲古建",
                    "71": "水墨衣冠", "72": "华美仙侠服饰"}
        cards = style.load_cards()
        for key, phrase in expected.items():
            role = cards[key]["parameters"]["reference_roles"]
            self.assertIn(phrase, role["baseline_candidate"])
            examples = cards[key]["examples"]
            self.assertEqual({item["kind"] for item in examples}, {"visual", "performance"})
            for item in examples:
                self.assertTrue(item["text"].strip(), key)
                self.assertTrue(item["usage"].strip(), key)
            for phase in ("P10", "P11", "P12"):
                self.assertEqual(style.extract(style.LIB, key=key, phase=phase)["parameters"]["reference_roles"], role)

    def test_all_phase_slots_match_the_selected_source_card(self):
        cards = style.load_cards()
        roles = {"character": "真人", "background": "绘制背景"}
        counts = Counter()
        for key, card in cards.items():
            for branch in (("live_action", "animation_3d") if key == "47" else (None,)):
                hybrid = roles if key in ("28", "68") else None
                for phase in ("P10", "P11", "P12", "P14"):
                    with self.subTest(key=key, branch=branch, phase=phase):
                        result = style.extract(style.LIB, key=key, phase=phase, branch=branch,
                                               hybrid_roles=hybrid, version=card["version"])
                        self.assertIsNone(result["decision_required"])
                        self.assertEqual((result["branch"], result["hybrid_roles"]), (branch, hybrid))
                        for field in ("id", "version", "conditions", "risks", "alternatives", "verification_status"):
                            self.assertEqual(result[field], card[field])
                        expected = card["parameters"].copy()
                        if phase == "P10":
                            expected.pop("performance")
                        self.assertEqual(result["parameters"], expected)
                        self.assertEqual(result["candidate_ranges"], {
                            k: v for k, v in card.get("candidate_ranges", {}).items() if k in expected})
                        counts[phase] += 1
        self.assertEqual(counts, {"P10": 75, "P11": 75, "P12": 75, "P14": 75})

    def test_phase_extract(self):
        static = style.extract(style.LIB, key="09", phase="P10", version="1")
        self.assertNotIn("performance", static["parameters"])
        self.assertEqual(static["omitted_slots"], ["performance"])
        for phase in ("P11", "P12", "P14"):
            result = style.extract(style.LIB, key="09", phase=phase)
            self.assertEqual(len(result["parameters"]), 11)
            self.assertEqual(result["conditions"], static["conditions"])
        self.assertEqual(style.extract(style.LIB, key="47", phase="P11")["decision_required"], "MEDIA_BRANCH_REQUIRED")
        self.assertEqual(style.extract(style.LIB, key="47", phase="P11", branch="live_action")["branch"], "live_action")
        self.assertEqual(style.extract(style.LIB, key="28", phase="P10")["decision_required"], "HYBRID_ROLES_REQUIRED")
        roles = {"character": "真人", "background": "绘制背景"}
        self.assertEqual(style.extract(style.LIB, key="28", phase="P10", hybrid_roles=roles)["hybrid_roles"], roles)
        for kwargs in ({"phase": "P9"}, {"phase": "P10", "version": "99"}, {"phase": "P10", "branch": "animation_2d"}):
            with self.assertRaises(ValueError):
                style.extract(style.LIB, key="09", **kwargs)
