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

    def test_legacy_single_file_path_remains_readable(self):
        a = pair(self.root, "P11", "storyboard_panels", "legacy-panels", "panels/SC000001.md", [
            panel("LEG-1", "production", [{"kind": "shot", "id": "SC000001-SH0001"}]),
            panel("LEG-2", "line_art", [{"kind": "shot", "id": "SC000001-SH0002"}], shot="SC000001-SH0002"),
        ])
        self.artifacts.append(a)
        validate_state_pairs(self.root, self.artifacts)

    def test_all_declared_shots_must_be_covered_when_scope_is_all(self):
        shot1 = {"kind": "shot", "id": "SC000001-SH0001"}
        shot2 = {"kind": "shot", "id": "SC000001-SH0002"}
        self.add_panels("production", [coverage("production", [shot1, shot2]),
                                       panel("PR-1", "production", [shot1]),
                                       panel("PR-2", "production", [shot2], shot="SC000001-SH0002")])
        validate_state_pairs(self.root, self.artifacts)


if __name__ == "__main__":
    unittest.main()