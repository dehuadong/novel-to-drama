"""Delivery initialization runs against temporary projects, including installed-layout CLIs."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

S = Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"
sys.path.insert(0, str(S))
import audit_contract as audit
import production_state as state
from test_production_acceptance_gates_728 import user_decision
from production_records import OUTPUT_PATHS


def roster(wl, ids):
    units = [{"id": uid, "title": "场景" + uid, "range": f"第 {i+1} 场"} for i, uid in enumerate(ids)]
    units[0].update(duration_ms=90001, seam="前段递灯，后段接灯")
    return user_decision("list-" + wl, "delivery_units", {"scope": "all", "units": units},
                         {"project": "demo", "workline": wl, "revision": "v1"})


def legacy_page(path, wl, uid):
    """Create an old seven-section register explicitly for compatibility tests."""
    data, root = state.load_config(path)
    current = state.read(root / data["state_file"])
    units, _ = audit.catalog(data, current, wl)
    basis, _, limit = audit.evidence(data, current, wl)
    refs = [d["decision_id"] for d in basis] + [f"集目见全片 {wl} 工作线"]
    boards = audit.initialize(path, wl, uid)["boards"].get(f"{wl}/{uid}")
    rel = f"{wl}/分集登记/{uid}.md"
    dest = root / "交付" / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    body = audit.unit_page(wl, units[uid], refs, limit, data["scope"]["enabled_phases"], boards, legacy=True)
    dest.write_text(audit.managed(rel, None, body), encoding="utf-8")


class DeliveryInit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.config = self.root / "production-project.json"
        self.delivery = self.root / "交付"
        self.index = self.delivery / audit.INDEX
        self.first = self.delivery / "main/分集登记/EP0001.md"
        self.shared = self.delivery / "main" / audit.SHARED
        self.script = self.root / "剧本.md"
        self.script.write_text("第一场 递灯\n第二场 接灯", encoding="utf-8")
        data = {"schema_version": 2, "production_project_id": "demo", "title": "双集",
                "production_root": ".", "scope": {"enabled_phases": ["P10", "P11", "P12", "P13", "P14"]},
                "script_input": {"path": "剧本.md", "revision": "v1", "scope": "all", "external_read_only": False},
                "production_spec": {"video_model": {"model_key": "seedance25", "source": "confirmed",
                                                     "decision_id": "model"}},
                "output_paths": OUTPUT_PATHS.copy(), "records_root": "records", "state_file": "production-state.json"}
        scope = {"project": "demo"}
        decisions = [user_decision("input", "scope", "all", scope),
                     user_decision("permit", "authorization", "允许制作", scope),
                     user_decision("style", "production_requirements", {"aspect_ratio":"9:16", "medium":"hybrid"}, scope),
                     user_decision("model", "video_model", {"model_key":"seedance25", "source":"confirmed"}, scope),
                     roster("main", ["EP0001", "EP0002"])]
        token = state.initialize(self.config, data, decisions=decisions)["preview_id"]
        state.initialize(self.config, data, True, decisions=decisions, preview_id=token)

        # The original roster cases replay the pre-director configuration.
        archived = state.read(self.config)
        self.assertEqual(archived["production_spec"].pop("planning_contract"), "director_segments_v1")
        state.atomic(self.config, archived, replace=True)

    def revise(self, fn):
        path = self.root / "production-state.json"
        obj = state.read(path)
        fn(obj["decisions"])
        state.atomic(path, obj, replace=True)

    def preview(self, uid="EP0001", wl="main"):
        return audit.initialize(self.config, wl, uid)

    def apply(self, uid="EP0001", wl="main"):
        plan = self.preview(uid, wl)
        return audit.initialize(self.config, wl, uid, True, plan["preview_id"])

    def test_director_init_does_not_invent_user_answers(self):
        data = state.read(self.config)
        data["production_spec"] = {}
        answers = [d for d in state.read(self.root/"production-state.json")["decisions"] if d["key"] != "video_model"]
        root = self.root/"isolated"
        root.mkdir()
        shutil.copy(self.script, root/self.script.name)
        path = root/self.config.name
        preview = state.initialize(path, data, decisions=answers)
        self.assertEqual(preview["readiness"]["status"], "READY")
        self.assertEqual(preview["initial_state"]["open_questions"], [])
        self.assertEqual(preview["initial_state"]["decisions"], answers)
        state.initialize(path, data, True, decisions=answers, preview_id=preview["preview_id"])
        self.assertEqual(state.read(path)["production_spec"]["planning_contract"], "director_segments_v1")
        result = audit.initialize(path, "main", "EP0001")
        self.assertIn("N2D-P11-T06", result["documents"][audit.BRIEF])
        self.assertTrue(result["boards"]["main/EP0001"]["director_previs"])
        self.assertNotIn("main/分集登记/EP0001.md", result["documents"])

    def test_two_units_keep_receipts_and_rebuild(self):
        plan = self.preview()
        self.assertFalse(self.delivery.exists())
        self.assertEqual(plan["documents"][audit.BRIEF].count("\n## "), 7)
        self.assertNotIn("递灯", plan["documents"][audit.BRIEF])
        self.apply()
        self.assertFalse(self.first.exists())
        self.assertEqual(self.index.read_text().count("未制作"), 2)
        self.assertNotIn("分集登记/", self.index.read_text())
        legacy_page(self.config, "main", "EP0001")
        self.assertIn("至少 4 段", self.first.read_text(encoding="utf-8"))
        self.assertNotIn("允许制作", self.first.read_text(encoding="utf-8"))
        with self.first.open("a", encoding="utf-8") as f:
            f.write("专业判断：接灯。历史回执：曾失败。\n")
        before = self.first.read_bytes()
        self.apply("EP0002")
        self.assertNotIn("未建档", self.index.read_text(encoding="utf-8"))
        self.assertFalse(self.first.with_name("EP0002.md").exists())
        self.assertEqual(self.apply()["changes"], [])
        self.index.unlink()
        self.assertEqual(self.apply()["changes"], [audit.INDEX])
        self.assertEqual(self.first.read_bytes(), before)
        self.assertTrue((self.delivery / "main/对外交付/EP0002").is_dir())

    def test_cross_line_and_single_unit(self):
        self.revise(lambda ds: ds.extend([roster("other", ["EP0001"]), roster("movie", ["SC000001"])]))
        self.apply()
        self.apply("EP0001", "other")
        self.apply("SC000001", "movie")
        self.assertFalse((self.delivery / "movie/分集登记/SC000001.md").exists())
        self.assertFalse((self.delivery / "other/分集登记/EP0001.md").exists())
        self.assertRaisesRegex(state.Error, "EP0002", self.apply, "EP0002", "other")
        self.assertFalse((self.delivery / "other/分集登记/EP0002.md").exists())

    def test_variant_addendum_does_not_rewrite_history(self):
        self.apply()
        legacy_page(self.config, "main", "EP0001")
        before = self.first.read_bytes()
        row = "| 外衣一 | 图3 | 斗篷 | EP0002 | 第二段镜3 | 图18 第三块 |\n"
        body = self.shared.read_text(encoding="utf-8")
        marker = "## 跨集入口、出口及复验依据"
        self.shared.write_text(body.replace("\n" + marker, row + "\n" + marker), encoding="utf-8")
        self.apply("EP0002")
        index = self.index.read_text(encoding="utf-8")
        self.assertEqual(index.count("复验变体"), 1)
        self.assertIn("外衣一", index)
        self.assertEqual(self.first.read_bytes(), before)
        body = self.shared.read_text(encoding="utf-8")
        marker = "## 跨集入口、出口及复验依据"
        self.shared.write_text(body.replace("\n" + marker, row + "\n" + marker), encoding="utf-8")
        self.assertRaises(state.Error, self.apply)

    def test_stale_preview_and_lock(self):
        self.apply()
        token = self.preview("EP0002")["preview_id"]
        with self.shared.open("a", encoding="utf-8") as f:
            f.write("人工补注")
        with self.assertRaises(state.Error) as caught:
            audit.initialize(self.config, "main", "EP0002", True, token)
        self.assertEqual(caught.exception.code, "PREVIEW_CHANGED")
        with state.lock(self.config):
            self.assertRaises(state.Error, self.apply)
        self.assertFalse(self.first.with_name("EP0002.md").exists())

    def test_interruption_before_index(self):
        def interrupt(dest, *args, **kw):
            if dest == self.index:
                raise OSError("interrupted")
            state.atomic(dest, *args, **kw)
        with patch.object(audit, "atomic", interrupt):
            self.assertRaises(OSError, self.apply)
        self.assertFalse(self.index.exists())
        self.assertEqual(self.apply()["changes"], [audit.INDEX])

    def test_unsafe_and_unknown_inputs(self):
        for uid, wl in (("../escape", "main"), ("EP0003", "main"), ("EP0001", "../other")):
            self.assertRaises(state.Error, self.apply, uid, wl)
        self.script.write_text("变更", encoding="utf-8")
        self.assertRaises(state.Error, self.apply)
        self.assertFalse(self.delivery.exists())

    def test_symlink_escape(self):
        try:
            self.delivery.symlink_to(self.root.parent, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertRaises(state.Error, self.apply)

    def test_missing_catalog_and_authorized_supplement(self):
        self.revise(lambda ds: ds.pop())
        self.assertRaises(state.Error, self.apply)
        additions = [roster("main", ["EP0001"])]
        preview = state.complete_spec(self.config, additions, False, None)
        state.complete_spec(self.config, additions, True, preview["preview_id"])
        self.apply()
        legacy_page(self.config, "main", "EP0001")
        before = self.first.read_bytes()
        self.assertNotIn("EP0002", self.index.read_text(encoding="utf-8"))
        self.assertRaises(state.Error, self.apply, "EP0002")
        extra = dict(roster("main", ["EP0001", "EP0002"]), decision_id="expanded",
                     decided_at="2026-12-21T00:00:00Z")
        self.revise(lambda ds: ds.append(extra))
        self.apply("EP0002")
        self.assertEqual(before, self.first.read_bytes())

    def test_unknown_limit_no_duration_defaults(self):
        config = state.read(self.config)
        config["production_spec"].pop("video_model")
        state.atomic(self.config, config, replace=True)
        self.revise(lambda ds: ds.pop(-2))
        self.apply()
        legacy_page(self.config, "main", "EP0001")
        self.assertIn("单段能力未核", self.first.read_text(encoding="utf-8"))

    def test_damaged_or_duplicate_rows_do_not_get_overwritten(self):
        self.apply()
        for path in [self.index, self.delivery / audit.BRIEF]:
            body = path.read_text(encoding="utf-8")
            row = [line for line in body.splitlines() if line.startswith("| ")][2]
            duplicate = body.replace(row, row + "\n" + row)
            path.write_text(duplicate, encoding="utf-8")
            self.assertRaises(state.Error, self.apply)
            self.assertEqual(path.read_text(encoding="utf-8"), duplicate)
            path.write_text(body, encoding="utf-8")
        self.first.parent.mkdir(exist_ok=True)
        self.first.write_text("旧稿与回执", encoding="utf-8")
        self.assertRaises(state.Error, self.apply)
        self.assertEqual(self.first.read_text(encoding="utf-8"), "旧稿与回执")

    def test_duplicate_roster(self):
        self.revise(lambda ds: ds[-1]["value"]["units"].append({"id": "EP0001", "range": "重复"}))
        self.assertRaises(state.Error, self.apply)
        self.assertFalse(self.delivery.exists())

    def test_unit_withdrawal_cannot_be_bypassed_by_global_lock(self):
        self.revise(lambda ds: ds.append(user_decision("stop", "authorization", "withdrawn",
                                                      {"project":"demo", "unit":"EP0002"})))
        self.apply()
        self.assertRaises(state.Error, self.apply, "EP0002")
        self.assertFalse(self.first.with_name("EP0002.md").exists())

    def test_conflicting_local_grant_and_missing_evidence(self):
        self.revise(lambda ds: ds.append(user_decision("local", "authorization", "撤销",
                                                      {"project":"demo", "workline":"main"})))
        self.assertRaises(state.Error, self.apply)
        self.revise(lambda ds: ds.clear())
        self.assertRaises(state.Error, self.apply)
        self.assertFalse(self.delivery.exists())

    def test_direct_and_orchestrated_cli_from_installed_skills(self):
        dest = self.root / "installed"
        shutil.copytree(S.parents[1], dest, ignore=shutil.ignore_patterns("__pycache__"))
        scripts = dest / "storyboard-director/scripts"
        def run(args, rc=0):
            p = subprocess.run([sys.executable, *map(str, args)], capture_output=True, cwd=self.root,
                               text=True, encoding="utf-8", env=dict(os.environ, N2D_REPOSITORY_ROOT=str(self.root)))
            self.assertEqual(p.returncode, rc, p.stderr + p.stdout[:250])
            return json.loads(p.stdout)
        args = ["--init", "--config", self.config, "--workline", "main", "--unit", "EP0001"]
        direct = [scripts / "audit_contract.py", *args]
        via = [scripts / "production.py", "audit", *args]
        plan = run(direct)
        self.assertEqual(plan, run(via))
        self.assertEqual(run(direct + ["--apply"], 2)["code"], "PREVIEW_REQUIRED")
        self.assertFalse(self.delivery.exists())
        run(via + ["--apply", "--preview-id", plan["result"]["preview_id"]])
        self.assertEqual(run(direct)["result"]["changes"], [])
        for cli in (direct, via):
            self.assertEqual(run(cli[:-1] + ["EP9999"], 1)["code"], "UNIT_NOT_AUTHORIZED")

    def test_old_document_is_read_only(self):
        path = self.root / "old.md"
        path.write_text("# 锁台账\n## 第02集\n回执 X：通过\n回执 X：失败\n## 跨集变体", encoding="utf-8")
        original = path.read_bytes()
        result = audit.legacy_report(path)
        self.assertEqual(result["sections"][1]["owner"], "EP0002")
        self.assertTrue(any("冲突" in s for s in result["gaps"]))
        self.assertEqual(path.read_bytes(), original)
        self.assertFalse(self.delivery.exists())
