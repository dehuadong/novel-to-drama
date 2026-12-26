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


def installed_commands(root, config, wl, uid):
    dest = root / "installed"
    shutil.copytree(S.parents[1], dest, ignore=shutil.ignore_patterns("__pycache__"))
    scripts = dest / "storyboard-director/scripts"
    args = ["--init", "--config", config, "--workline", wl, "--unit", uid]
    return ([scripts / "audit_contract.py", *args], [scripts / "production.py", "audit", *args])


def run_installed(root, args, rc=0):
    env = dict(os.environ, N2D_REPOSITORY_ROOT=str(root))
    env.pop("PYTHONPATH", None)
    p = subprocess.run([sys.executable, "-B", *map(str, args)], capture_output=True, cwd=root,
                       text=True, encoding="utf-8", env=env)
    if p.returncode != rc or p.stderr:
        raise AssertionError((p.returncode, p.stderr, p.stdout[:300]))
    return json.loads(p.stdout)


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

    def test_two_units_keep_receipts_and_rebuild(self):
        plan = self.preview()
        self.assertFalse(self.delivery.exists())
        self.assertEqual(plan["documents"][audit.BRIEF].count("\n## "), 7)
        self.assertNotIn("递灯", plan["documents"][audit.BRIEF])
        self.apply()
        self.assertIn("未建档", self.index.read_text(encoding="utf-8"))
        self.assertIn("至少 4 段", self.first.read_text(encoding="utf-8"))
        self.assertNotIn("允许制作", self.first.read_text(encoding="utf-8"))
        with self.first.open("a", encoding="utf-8") as f:
            f.write("专业判断：接灯。历史回执：曾失败。\n")
        before = self.first.read_bytes()
        self.apply("EP0002")
        self.assertNotIn("未建档", self.index.read_text(encoding="utf-8"))
        self.assertIn("未给时长", self.first.with_name("EP0002.md").read_text(encoding="utf-8"))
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
        self.assertTrue((self.delivery / "movie/分集登记/SC000001.md").exists())
        self.assertTrue((self.delivery / "other/分集登记/EP0001.md").exists())
        self.assertRaisesRegex(state.Error, "EP0002", self.apply, "EP0002", "other")
        self.assertFalse((self.delivery / "other/分集登记/EP0002.md").exists())

    def test_variant_addendum_does_not_rewrite_history(self):
        self.apply()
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
        write = state.atomic
        def interrupt(dest, *args, **kw):
            if dest == self.index:
                raise OSError("interrupted")
            write(dest, *args, **kw)
        with patch.object(state, "atomic", interrupt):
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
        direct, via = installed_commands(self.root, self.config, "main", "EP0001")

        def run(args, rc=0):
            return run_installed(self.root, args, rc)

        plan = run(direct)
        self.assertEqual(plan, run(via))
        self.assertEqual(run(direct + ["--apply"], 2)["code"], "PREVIEW_REQUIRED")
        self.assertFalse(self.delivery.exists())
        run(via + ["--apply", "--preview-id", plan["result"]["preview_id"]])
        self.assertEqual(run(direct)["result"]["changes"], [])
        for cli in (direct, via):
            self.assertEqual(run(cli[:-1] + ["EP9999"], 1)["code"], "UNIT_NOT_AUTHORIZED")

    def test_runtime_failure_and_retry(self):
        direct, via = installed_commands(self.root, self.config, "main", "EP0001")
        name = "storyboard-development/scripts/production_storyboard.py"
        module = self.root / "installed" / name
        original = module.read_bytes()
        initial = (self.root / "production-state.json").read_bytes()
        preview = run_installed(self.root, direct)["result"]["preview_id"]
        for change, reason in ((None, "RUNTIME_MODULE_NOT_FOUND"),
                               (b"import missing_first_entry_dependency", "missing_first_entry_dependency"),
                               (b"def broken(:", "SyntaxError")):
            with self.subTest(reason=reason):
                module.unlink(missing_ok=True)
                if change:
                    module.write_bytes(change)
                errors = [run_installed(self.root, cmd + ["--apply", "--preview-id", preview], 1)
                          for cmd in (direct, via)]
                self.assertEqual(*errors)
                blocked = errors[0]
                self.assertEqual(blocked["status"], "BLOCKED")
                self.assertEqual(blocked["code"], "INIT_RUNTIME_UNAVAILABLE")
                diag, = blocked["diagnostics"]
                self.assertEqual(diag["gate_id"], "P0B-INIT-RUNTIME")
                self.assertEqual(diag["limit"], name)
                self.assertIn(reason, str(diag["actual"]))
                self.assertEqual(diag["evidence"]["unit"], "EP0001")
                self.assertEqual(diag["status"], "FAIL")
                self.assertIn("N2D-OPENING-REPLAY", diag["requirement_source"])
                self.assertFalse(self.delivery.exists())
                self.assertEqual((self.root / "production-state.json").read_bytes(), initial)
        legacy = self.root / "legacy.md"
        legacy.write_text("# 旧文", encoding="utf-8")
        for cmd in (direct, via):
            run_installed(self.root, cmd[:cmd.index("--config")] + ["--legacy", legacy], 2)
        module.write_bytes(original)
        token = run_installed(self.root, via)["result"]["preview_id"]
        run_installed(self.root, direct + ["--apply", "--preview-id", token])
        self.assertEqual(run_installed(self.root, via)["result"]["changes"], [])

    def test_broken_early_dependencies_use_the_same_gate(self):
        commands = installed_commands(self.root, self.config, "main", "EP0001")
        for name in ("production_state", "production_records"):
            module = commands[0][0].with_name(name + ".py")
            original = module.read_bytes()
            module.unlink()
            errors = [run_installed(self.root, cmd, 1) for cmd in commands]
            self.assertEqual(*errors)
            self.assertEqual(errors[0]["code"], "INIT_RUNTIME_UNAVAILABLE")
            self.assertEqual(errors[0]["diagnostics"][0]["field"], "runtime." + name)
            self.assertFalse(self.delivery.exists())
            module.write_bytes(original)

    def test_runtime_identity_is_checked_before_planning(self):
        import production_runtime as runtime
        from types import ModuleType
        name = "production_storyboard"
        impostor = ModuleType(name)
        impostor.__file__ = str(self.root / "unrelated.py")
        with patch.dict(sys.modules, {name: impostor}):
            with self.assertRaises(runtime.RegistrationError) as caught:
                self.preview()
            self.assertEqual(caught.exception.diagnostic["code"], "INIT_RUNTIME_UNAVAILABLE")
            self.assertIn("RUNTIME_MODULE_IDENTITY_CONFLICT", str(caught.exception))
            self.assertEqual(caught.exception.diagnostic["actual"]["loaded"], impostor.__file__)
            self.assertIs(sys.modules[name], impostor)
        with patch.dict(runtime._REGISTERED_MODULES, {name: ("storyboard-development", "../outside.py")}):
            with self.assertRaisesRegex(runtime.RegistrationError, "RUNTIME_MODULE_PATH_ESCAPE"):
                self.preview()
        self.assertFalse(self.delivery.exists())
        self.assertTrue(self.preview()["changes"])

    def test_old_document_is_read_only(self):
        path = self.root / "old.md"
        path.write_text("# 锁台账\n## 第02集\n回执 X：通过\n回执 X：失败\n## 跨集变体", encoding="utf-8")
        original = path.read_bytes()
        result = audit.legacy_report(path)
        self.assertEqual(result["sections"][1]["owner"], "EP0002")
        self.assertTrue(any("冲突" in s for s in result["gaps"]))
        self.assertEqual(path.read_bytes(), original)
        self.assertFalse(self.delivery.exists())
