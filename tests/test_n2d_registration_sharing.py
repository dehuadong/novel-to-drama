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
        initialize(self.config, {'schema_version': 2, 'production_project_id': 'demo', 'title': 'demo', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14'], 'authorization_note':'test authorization'}, 'script_input': {'path':'script.txt','revision':'s1','scope':'all','external_read_only':False}, 'production_spec': {'format': 'short'}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}, apply=True)
        self.state = json.loads((self.root / "production-state.json").read_text(encoding="utf-8"))
        self.state["decisions"] = [
            {"decision_id": "D-SCOPE", "key": "scope", "value": "all",
             "scope": {"project": "demo"}, "source": "user", "evidence": "用户授权全部范围",
             "decided_at": "2026-12-20T00:00:00Z", "revision": "1"},
            {"decision_id": "D-REQ", "key": "production_requirements", "value": {"format": "short"},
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
                self.save("production-state.json", dict(self.state, artifacts=rows))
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
