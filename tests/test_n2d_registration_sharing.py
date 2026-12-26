"""Read-only registration and workline boundaries, using isolated projects."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"
sys.path.insert(0, str(SCRIPTS))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_state import ConfigError, initialize
from production_project import affected, query
from production_validation import validate_configured
from test_production_layout_v2 import pair, rec


class RegistrationSharingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.config = self.root / "production-project.json"
        (self.root / "script.txt").write_text("scene", encoding="utf-8")
        initialize(self.config, {'schema_version': 2, 'production_project_id': 'demo', 'title': 'demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14'], 'authorization_note':'test authorization'}, 'script_input': {'path':'script.txt','revision':'s1','scope':'all','external_read_only':False}, 'production_spec': {'format': 'short', 'aspect_ratio': '9:16', 'medium': 'live_action'}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}, apply=True)
        self.state = json.loads((self.root / "production-state.json").read_text(encoding="utf-8"))
        self.state["decisions"] = [
            {"decision_id": "D-SCOPE", "key": "scope", "value": "all",
             "scope": {"project": "demo"}, "source": "user", "evidence": "用户授权全部范围",
             "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
            {"decision_id": "D-REQ", "key": "production_requirements", "value": {"format": "short", "aspect_ratio": "9:16", "medium": "live_action"},
             "scope": {"project": "demo"}, "source": "user", "evidence": "用户确认制作要求",
             "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
            {"decision_id": "D-AUTH", "key": "authorization", "value": "test authorization",
             "scope": {"project": "demo"}, "source": "user", "evidence": "用户授权说明",
             "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
        ]
        self.asset = {"artifact_id": "assets", "workline": "a", "path": "a.md",
                      "phase_anchor": "N2D-P10", "artifact_type": "visual_asset_prompt_library",
                      "status": "accepted", "version": "published-1", "revision": "file-7",
                      "kind": "asset_supplement"}
        self.board = {"artifact_id": "boards", "workline": "b", "path": "b.md",
                      "kind": "storyboard", "revision": "file-2"}
        self.ref = {"scope": {"project": "demo", "workline": "a"}, "artifact_id": "assets",
                    "record_id": "A", "revision": "file-7"}
        self.state["artifacts"] = [self.asset, self.board]
        self.source("a.md", {"id": "A", "kind": "asset"})
        self.source("b.md", {"id": "B", "kind": "storyboard", "uses": [self.ref]})
        self.save("production-state.json", self.state)

    def save(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding="utf-8")

    def source(self, name, row):
        a = self.asset if name == "a.md" else self.board
        data = {k:v for k,v in row.items() if k not in ("id","kind","uses")}
        if name == "a.md":
            data.update(asset_id=row["id"],category="scenes",template_id="SCENE-MASTER",reference_roles=[],source_refs=[])
            phase, filename = "P10", "scenes.md"
        else:
            data.update(scene_id="SC000001",ordered_shots=[],entry_state={},state_events=[],exit_state={},
                        style_ref={},white_block_check={"trigger_codes":[],"required":False,"evidence_locator":"B"})
            phase, filename = "P11","SC000001.md"
        r = rec(row["id"],row["kind"],data)
        r["uses"] = row.get("uses",[])
        a.update(pair(self.root,phase,a["kind"],a["artifact_id"],filename,[r],revision=a["revision"],wl=a["workline"]))
        self.save("production-state.json",self.state)

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def check(self, *options):
        proc = subprocess.run([sys.executable, str(SCRIPTS / "production.py"), "check", "--config",
                               str(self.config), "--phase", "P10",
                               "--workline", "a", *options], capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def test_explicit_pair_and_recovery_without_synchronization(self):
        from test_multi_episode_layout_717 import inventory_data
        inventory = inventory_data(["SC000001"], ["SC000001"])
        inventory["data"]["category_counts"]["scenes"] = 1
        inventory["data"]["asset_ids"] = ["A"]
        style = rec("STYLE", "style", {"style_ref": {
            "id": "01", "version": "1", "branch": "live_action",
            "confirmation_source": "用户确认真人写实风格"}, "slot_decisions": []})
        from test_production_acceptance_gates_728 import user_decision
        self.state["decisions"].append(user_decision("STYLE", "visual_style", dict(id="01", version="1"),
            dict(project="demo", phase="P10", workline="a", revision="s1")))
        required = [
            pair(self.root, "P10", "asset_inventory", "inventory", "inventory.md", [inventory], wl="a"),
            pair(self.root, "P10", "style_baseline", "style", "style.md", [style], wl="a"),
        ]
        self.save("production-state.json", dict(self.state, artifacts=self.state["artifacts"] + required))
        self.assertEqual(self.check()[0], 0)
        self.assertFalse((self.root / "00-project").exists())
        opts = ("--project-manifest", "project.json", "--paired-artifact", "assets")
        self.save("project.json", {"project_id": "demo", "artifact_manifest": "catalog.json"})
        delivery = {k: v for k, v in self.asset.items() if k not in ("revision", "kind", "workline")}
        for rows, entries, problem in [
            ([self.asset], [], "MANIFEST_MISSING"), ([], [delivery], "STATE_MISSING"),
            ([self.asset], [delivery, delivery], "MANIFEST_DUPLICATE"),
            ([self.asset], [dict(delivery, path="b.md")], "PATH_MISMATCH"),
            ([self.asset], [dict(delivery, version="other")], "MISMATCH_VERSION"),
            ([self.asset], [dict(delivery, workline="b")], "SCOPE_MISMATCH"),
            ([self.asset], [delivery], None),
        ]:
            with self.subTest(problem=problem):
                self.save("production-state.json", dict(self.state, artifacts=rows + required))
                self.save("catalog.json", {"artifacts": entries})
                before = self.snapshot()
                code, data = self.check(*opts)
                self.assertEqual(code, 1 if problem else 0, data)
                issues = next(item["issues"] for item in data["result"]["checks"]
                              if item["id"] == "PAIRED_REGISTRATION")
                self.assertEqual(issues, [problem] if problem else [])
                self.assertEqual(before, self.snapshot())
        (self.root / self.asset["path"]).unlink()
        self.assertEqual(self.check(*opts)[1]["diagnostics"][0]["code"], "SOURCE_MISSING")

    def test_pair_requires_explicit_identity_and_project_boundary(self):
        self.assertEqual(self.check("--paired-artifact", "assets")[0], 1)
        self.assertEqual(self.check("--project-manifest", "project.json")[0], 1)
        for project, path, error in [("other", "catalog.json", "MANIFEST_SCOPE_MISMATCH"),
                                     ("demo", "../outside.json", "PATH_ESCAPE")]:
            self.save("project.json", {"project_id": project, "artifact_manifest": path})
            code, data = self.check("--project-manifest", "project.json", "--paired-artifact", "assets")
            self.assertEqual(code, 1)
            self.assertEqual(data["diagnostics"][0]["code"], error)

    def impact(self, line="b"):
        return affected(self.config, line, "assets", "prior", "old", source_workline="a")

    def panel_impact(self, uses, relations=(), extra=()):
        from test_p11_panel_delivery_files import coverage, panel
        scope = [{"kind": "shot", "id": "SC000001-SH0001"}]
        item = panel("CELL", "production", scope)
        item["uses"] = uses
        item["data"]["relations"] = list(relations)
        panels = pair(self.root, "P11", "storyboard_panels", "panels", "panels/SC000001/production.md",
                      [item, coverage("production", scope), *extra], wl="b")
        self.save("production-state.json", dict(self.state, artifacts=[*self.state["artifacts"], panels]))
        before = self.snapshot()
        result = affected(self.config, "b", "boards", "prior", "old", source_workline="b")
        checks = validate_configured(self.config, "production", "P11", "b")["checks"]
        self.assertEqual(before, self.snapshot())
        issues = [d for d in result["diagnostics"] if d["code"].startswith("PANEL_STORYBOARD_DEPENDENCY")]
        self.assertEqual(issues, [c["diagnostic"] for c in checks if c["status"] == "FAIL"
                                  and c["id"].startswith("PANEL_STORYBOARD_DEPENDENCY")])
        for issue in issues:
            self.assertEqual(issue["evidence"]["record_id"], "CELL")
            self.assertEqual(issue["evidence"]["boards"][0]["record_id"], "BOARD")
            self.assertEqual(issue["responsible_owner"], "storyboard-development")
        self.assertIn("DEPENDENCY_COVERAGE_UNVERIFIED", {d["code"] for d in result["diagnostics"]})
        return {r["id"] for r in result["records"]}, {d["code"] for d in result["diagnostics"]}

    def test_panel_needs_a_current_path_to_its_own_board(self):
        from test_p11_panel_delivery_files import board_record, panel
        from test_production_layout_v2 import ref
        board = board_record()
        self.board.update(pair(self.root, "P11", "storyboard", "boards", "SC000001.md", [board], wl="b"))
        other = json.loads(json.dumps(board).replace("SC000001", "SC000002").replace("BOARD", "OTHER"))
        self.state["artifacts"].append(pair(self.root, "P11", "storyboard", "other", "SC000002.md", [other], wl="b"))
        self.asset["shared_with"] = ["b"]
        twin = pair(self.root, "P11", "storyboard", "boards", "SC000001.md", [board_record()], wl="a")
        self.state["artifacts"].append(dict(twin, shared_with=["b"]))
        target = ref("boards", "BOARD", wl="b")
        missing = "PANEL_STORYBOARD_DEPENDENCY_MISSING"
        invalid = "PANEL_STORYBOARD_DEPENDENCY_INVALID"
        for uses, relations, expected, hit in (
            ([], [], {missing}, False),
            ([dict(self.ref, shared=True)], [], {missing}, False),
            ([dict(ref("boards", "BOARD", wl="a"), shared=True)], [], {missing}, False),
            ([ref("other", "OTHER", wl="b")], [], {missing}, False),
            ([], [{"role": "fact_reference", "to": target}], {missing}, False),
            ([dict(target, revision="old")], [], {invalid, "STALE_REFERENCE"}, True),
            ([dict(target, sha256="0" * 64)], [], {invalid, "STALE_REFERENCE"}, True),
            ([dict(target, artifact_id="other")], [], {invalid, "REFERENCE_ARTIFACT_MISMATCH"}, False),
            ([dict(target, scope={"project": "other", "workline": "b"})], [], {invalid, "UNRESOLVED_REFERENCE"}, False),
            ([target], [], set(), True),
            ([], [{"role": "build_dependency", "to": target}], set(), True),
        ):
            with self.subTest(uses=uses, relations=relations):
                ids, codes = self.panel_impact(uses, relations)
                self.assertEqual("CELL" in ids, hit)
                self.assertEqual(codes - {"DEPENDENCY_COVERAGE_UNVERIFIED"}, expected)
        sibling = panel("SIBLING", "production", [{"kind": "shot", "id": "SC000001-SH0001"}])
        sibling["uses"] = [target]
        ids, codes = self.panel_impact([], extra=[sibling])
        self.assertIn(missing, codes)
        self.assertNotIn("CELL", ids)
        self.assertIn("SIBLING", ids)
        ids, codes = self.panel_impact([ref("panels", "SIBLING", wl="b")], extra=[sibling])
        self.assertIn("CELL", ids)
        self.assertEqual(codes, {"DEPENDENCY_COVERAGE_UNVERIFIED"})

        sibling["uses"].append(ref("panels", "CELL", wl="b"))
        with self.assertRaises(ConfigError) as caught:
            self.panel_impact([ref("panels", "SIBLING", wl="b")], extra=[sibling])
        self.assertEqual(caught.exception.code, "BUILD_DEPENDENCY_CYCLE")
        with self.assertRaises(ConfigError) as caught:
            validate_configured(self.config, "production", "P11", "b")
        self.assertEqual(caught.exception.code, "BUILD_DEPENDENCY_CYCLE")

    def test_panel_indirect_chain_checks_both_workline_grants_and_versions(self):
        from test_p11_panel_delivery_files import board_record
        from test_production_layout_v2 import ref
        self.board.update(pair(self.root, "P11", "storyboard", "boards", "SC000001.md", [board_record()], wl="b"))
        self.asset["shared_with"] = ["b"]
        for grant, declared, revision, error in (
            (False, True, "r1", "CROSS_WORKLINE_REFERENCE"),
            (True, False, "r1", "CROSS_WORKLINE_REFERENCE"),
            (True, True, "old", "STALE_REFERENCE"),
            (True, True, "r1", None),
        ):
            with self.subTest(grant=grant, declared=declared, revision=revision):
                self.board["shared_with"] = ["a"] if grant else []
                self.source("a.md", {"id": "A", "kind": "asset", "relations": [
                    {"role": "build_dependency", "shared": declared,
                     "to": ref("boards", "BOARD", revision, "b")}]})
                ids, codes = self.panel_impact([dict(self.ref, shared=True)])
                self.assertEqual("CELL" in ids, error != "CROSS_WORKLINE_REFERENCE")
                self.assertEqual(codes - {"DEPENDENCY_COVERAGE_UNVERIFIED"},
                                 {error, "PANEL_STORYBOARD_DEPENDENCY_INVALID"} if error else set())

    def test_visibility_does_not_grant_build_permission(self):
        for visible in (False, True):
            for declared in (None, False, 1, True):
                with self.subTest(visible=visible, declared=declared):
                    self.asset["shared_with"] = ["b"] if visible else []
                    self.save("production-state.json", self.state)
                    ref = self.ref if declared is None else dict(self.ref, shared=declared)
                    self.source("b.md", {"id": "B", "kind": "storyboard", "uses": [ref]})
                    result = query(self.config, "b", "asset")
                    self.assertEqual(bool(result["records"]), visible)
                    if visible:
                        self.assertEqual(result["records"][0]["access"], {"requested_workline": "b", "shared": True})
                    self.assertEqual("CROSS_WORKLINE_REFERENCE" in {d["code"] for d in result["diagnostics"]},
                                     visible and declared is not True)
                    impact = self.impact()
                    ids = {r["id"] for r in impact["records"]}
                    self.assertEqual("B" in ids, visible and declared is True)
                    self.assertEqual("A" in ids, visible)

    def test_viewer_cannot_authorize_another_lines_edge(self):
        self.board["shared_with"] = ["c"]
        for grants in (["c"], ["b", "c"]):
            self.asset["shared_with"] = grants
            self.save("production-state.json", self.state)
            for flag, nested, expected in [(True, None, True), (None, True, True),
                                            (True, False, False), (False, True, False), (None, None, False)]:
                ref = dict(self.ref)
                relation = {"role": "build_dependency", "to": ref}
                if nested is not None:
                    ref["shared"] = nested
                if flag is not None:
                    relation["shared"] = flag
                self.source("b.md", {"id": "B", "kind": "storyboard", "relations": [relation]})
                self.assertEqual("B" in {r["id"] for r in self.impact("c")["records"]},
                                 expected and "b" in grants)

    def test_stage_dependencies_require_both_sides(self):
        for grants, flag, status in [([], True, "FAIL"), (["b"], False, "FAIL"), (["b"], True, "PASS")]:
            self.asset["shared_with"] = grants
            self.board["depends_on"] = [{"artifact_id": "assets", "version": "published-1", "shared": flag}]
            self.save("production-state.json", self.state)
            checks = validate_configured(self.config, "production", "P11", "b")["checks"]
            self.assertEqual(next(c["status"] for c in checks if c["id"] == "ARTIFACT_DEPENDENCY"), status)
            self.assertEqual(next(c["status"] for c in checks if c["id"] == "INPUT_P10"),
                             "FAIL")  # A shared file is not acceptance of the entire upstream stage.

    def test_hidden_path_not_opened_and_invalid_grants_rejected(self):
        (self.root / self.asset["path"]).unlink()
        self.assertEqual(query(self.config, "b", "asset")["records"], [])
        for grants in ("b", [1], [" "]):
            self.asset["shared_with"] = grants
            self.save("production-state.json", self.state)
            with self.assertRaises(ConfigError) as error:
                query(self.config, "b", "asset")
            self.assertEqual(error.exception.code, ("SCHEMA_INVALID" if grants != [" "] else "INVALID_SHARED_SCOPE"))
