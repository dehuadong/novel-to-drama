"""P11 typed panel files: one selection kind per file, per-cell mapping, confirmed coverage."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
from production_state import Error as ConfigError
from production_records import validate_state_pairs, panel_selection_kind
from test_production_layout_v2 import pair, rec


def board_record():
    shots = []
    for n, phases in ((1, ["PHASE-1"]), (2, ["PHASE-2", "PHASE-3"])):
        shots.append({"shot_id": f"SC000001-SH000{n}", "duration_budget_ms": 3000,
                      "phase_ids": phases, "locator": {"heading": "BOARD", "block": 0},
                      "professional_refs": [], "sound_refs": [], "camera": {
                          "shot_size": "中景", "equivalent_focal_mm": 50, "angle": "平视",
                          "movement": "固定", "purpose": "结构夹具"}})
    return rec("BOARD", "storyboard", {
        "scene_id": "SC000001", "ordered_shots": shots,
        "entry_state": {}, "exit_state": {}, "state_events": [], "style_ref": {},
        "white_block_check": {"trigger_codes": [], "required": False,
                              "evidence_locator": {"heading": "BOARD", "block": 0}},
        "beats": [{"id": "BEAT-1"}, {"id": "BEAT-2"}],
        "phases": [{"id": x} for x in ("PHASE-1", "PHASE-2", "PHASE-3")],
    })


def panel(pid, selection_kind, source_refs, *, shot="SC000001-SH0001", phases=None):
    return rec(pid, "panel", {"panel_id": pid, "selection_kind": selection_kind,
                               "shot_ref": shot, "phase_refs": phases or [],
                               "purpose": "夹具", "shot_size": "中景",
                               "source_refs": source_refs})


def coverage(selection_kind, scope_refs):
    return rec("COVERAGE", "panel_coverage", {
        "selection_kind": selection_kind, "scope_refs": scope_refs,
        "basis": "按本次确认范围", "decision_ref": "测试请求：本次只覆盖声明的范围"})


class TypedPanelFileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.artifacts = [pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board_record()])]

    def add_panels(self, selection_kind, records):
        name = f"panels/SC000001/{selection_kind}.md"
        artifact = pair(self.root, "P11", "storyboard_panels", "panels-" + selection_kind,
                        name, records)
        self.artifacts.append(artifact)
        return artifact

    def rejected(self, code):
        with self.assertRaises(ConfigError) as caught:
            validate_state_pairs(self.root, self.artifacts)
        self.assertEqual(caught.exception.code, code)

    def test_typed_path_detection(self):
        self.assertEqual(panel_selection_kind("P11-storyboards/main/panels/SC000001/line_art.md"), "line_art")
        self.assertIsNone(panel_selection_kind("P11-storyboards/main/panels/SC000001.md"))

    def test_confirmed_subset_of_shots_is_valid(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        self.add_panels("line_art", [coverage("line_art", [shot]),
                                     panel("LA-1", "line_art", [shot])])
        validate_state_pairs(self.root, self.artifacts)

    def test_declared_scope_must_be_fully_covered(self):
        shot1 = {"kind": "shot", "id": "SC000001-SH0001"}
        shot2 = {"kind": "shot", "id": "SC000001-SH0002"}
        self.add_panels("line_art", [coverage("line_art", [shot1, shot2]),
                                     panel("LA-1", "line_art", [shot1])])
        self.rejected("PANEL_COVERAGE_UNMET")

    def test_story_deduction_uses_beats_and_reports_missing(self):
        b1, b2 = {"kind": "beat", "id": "BEAT-1"}, {"kind": "beat", "id": "BEAT-2"}
        self.add_panels("story_deduction", [coverage("story_deduction", [b1, b2]),
                                            panel("SD-1", "story_deduction", [b1])])
        self.rejected("PANEL_COVERAGE_UNMET")

    def test_story_deduction_beats_fully_covered(self):
        b1, b2 = {"kind": "beat", "id": "BEAT-1"}, {"kind": "beat", "id": "BEAT-2"}
        self.add_panels("story_deduction", [coverage("story_deduction", [b1, b2]),
                                            panel("SD-1", "story_deduction", [b1]),
                                            panel("SD-2", "story_deduction", [b2])])
        validate_state_pairs(self.root, self.artifacts)

    def test_action_previs_requires_declared_phase_mapping(self):
        p1, p2 = {"kind": "phase", "id": "PHASE-1"}, {"kind": "phase", "id": "PHASE-2"}
        self.add_panels("action_previs", [coverage("action_previs", [p1]),
                                          panel("AP-1", "action_previs", [p1])])
        validate_state_pairs(self.root, self.artifacts)
        # Rebuild the same path with a declared target that the panel does not reference.
        other = [coverage("action_previs", [p2]), panel("AP-1", "action_previs", [p1])]
        self.artifacts.pop()
        self.add_panels("action_previs", other)
        self.rejected("PANEL_COVERAGE_UNMET")

    def test_panel_cut_and_projection_contract(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        for changes, code in (
            ({"creates_cut": True}, "PANEL_IMPLICIT_CUT"),
            ({"creates_cut": "false"}, "INVALID_PANEL_CUT"),
            ({"projection_ref": None}, "INVALID_PROJECTION_REF"),
            ({"projection_ref": {"kind": "beat", "id": "BEAT-1"}}, "INVALID_PROJECTION_REF"),
            ({"projection_ref": {"kind": "shot", "id": []}}, "INVALID_PROJECTION_REF"),
            ({"projection_ref": {"kind": "phase", "id": " "}}, "INVALID_PROJECTION_REF"),
            ({"projection_ref": {"kind": "shot", "id": "DEAD"}}, "UNRESOLVED_PROJECTION_REF"),
            ({"projection_ref": {"kind": "phase", "id": "DEAD"}}, "UNRESOLVED_PROJECTION_REF"),
        ):
            with self.subTest(changes=changes):
                item = panel("P1", "manual_previs", [shot])
                item["data"].update(changes)
                self.add_panels("manual_previs", [coverage("manual_previs", [shot]), item])
                self.rejected(code)
                self.artifacts.pop()

    def test_projection_does_not_resolve_in_another_scene_or_workline(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        for scene, line in (("SC000002", "line-a"), ("SC000001", "line-b")):
            board = board_record()
            board["data"]["scene_id"] = scene
            for row in board["data"]["ordered_shots"]:
                row["shot_id"] = row["shot_id"].replace("SC000001", scene)
            board["data"]["ordered_shots"][0]["phase_ids"].append(line)
            self.artifacts.append(pair(self.root, "P11", "storyboard", "board-" + line,
                                       scene + ".md", [board], wl=line))
        for phase in ("line-a", "line-b"):
            with self.subTest(phase=phase):
                item = panel("P1", "line_art", [shot])
                item["data"]["projection_ref"] = {"kind": "phase", "id": phase}
                self.add_panels("line_art", [coverage("line_art", [shot]), item])
                self.rejected("UNRESOLVED_PROJECTION_REF")
                self.artifacts.pop()

    def test_each_declared_phase_needs_a_source_shot(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        phase = {"kind": "phase", "id": "PHASE-2"}
        for refs, phases, field in (([shot], ["PHASE-1", "PHASE-2"], "phase_refs[1]"),
                                    ([shot, phase], [], "source_refs[1]")):
            with self.subTest(field=field):
                item = panel("P1", "production", refs, phases=phases)
                item["data"]["projection_ref"] = {"kind": "shot", "id": "SC000001-SH0002"}
                self.add_panels("production", [coverage("production", [shot]), item])
                with self.assertRaises(ConfigError) as error:
                    validate_state_pairs(self.root, self.artifacts)
                self.assertEqual(error.exception.code, "PANEL_PHASE_SHOT_MISMATCH")
                diag = error.exception.diagnostic
                self.assertEqual((diag["field"], diag["actual"], diag["limit"]),
                                 (field, "PHASE-2", [shot["id"]]))
                self.assertEqual(diag["evidence"]["panel_id"], "P1")
                self.assertIn("SC000001-SH0002", diag["reason"])
                self.artifacts.pop()

    def test_orphan_phase_differs_from_unknown_id(self):
        board = board_record()
        board["data"]["phases"].append({"id": "ORPHAN"})
        self.artifacts[0] = pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board])
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        for phase, code in (("ORPHAN", "PANEL_PHASE_OWNER_UNKNOWN"), ("DEAD", "UNRESOLVED_PANEL_PHASE")):
            with self.subTest(phase=phase):
                self.add_panels("production", [coverage("production", [shot]),
                                               panel("P1", "production", [shot], phases=[phase])])
                self.rejected(code)
                self.artifacts.pop()

    def test_multiple_panels_shared_phase_and_explicit_composite_sources(self):
        board = board_record()
        board["data"]["ordered_shots"][1]["phase_ids"].append("PHASE-1")
        self.artifacts[0] = pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board])
        first = {"kind": "shot", "id": "SC000001-SH0001"}
        second = {"kind": "shot", "id": "SC000001-SH0002"}
        phase = {"kind": "phase", "id": "PHASE-2"}
        a = panel("P1", "production", [first], phases=["PHASE-1"])
        a["data"].update(creates_cut=False, projection_ref=first)
        b = panel("P2", "production", [first, second, phase], phases=["PHASE-1", "PHASE-2"])
        b["data"]["projection_ref"] = phase
        c = panel("P3", "production", [second], shot=second["id"], phases=["PHASE-1"])
        self.add_panels("production", [coverage("production", [first, second]), a, b, c])
        validate_state_pairs(self.root, self.artifacts)

    def test_mixed_selection_kind_in_one_typed_file_is_rejected(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        self.add_panels("line_art", [coverage("line_art", [shot]),
                                     panel("LA-1", "production", [shot])])
        self.rejected("PANEL_SELECTION_KIND_MISMATCH")

    def test_missing_or_duplicate_coverage_record_is_rejected(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        self.add_panels("line_art", [panel("LA-1", "line_art", [shot])])
        self.rejected("PANEL_COVERAGE_REQUIRED")

    def test_unknown_source_id_is_rejected(self):
        shot = {"kind": "shot", "id": "SC000001-SH0001"}
        self.add_panels("line_art", [coverage("line_art", [shot]),
                                     panel("LA-1", "line_art", [shot, {"kind": "beat", "id": "BEAT-X"}])])
        self.rejected("UNRESOLVED_PANEL_SOURCE")

    def test_legacy_single_file_path_is_rejected(self):
        a = pair(self.root, "P11", "storyboard_panels", "legacy-panels", "panels/SC000001.md", [
            panel("LEG-1", "production", [{"kind": "shot", "id": "SC000001-SH0001"}]),
        ])
        self.artifacts.append(a)
        self.rejected("INVALID_DELIVERY_PATH")

    def test_all_declared_shots_must_be_covered_when_scope_is_all(self):
        shot1 = {"kind": "shot", "id": "SC000001-SH0001"}
        shot2 = {"kind": "shot", "id": "SC000001-SH0002"}
        self.add_panels("production", [coverage("production", [shot1, shot2]),
                                       panel("PR-1", "production", [shot1]),
                                       panel("PR-2", "production", [shot2], shot="SC000001-SH0002")])
        validate_state_pairs(self.root, self.artifacts)


if __name__ == "__main__":
    unittest.main()