"""Exercise the installed recovery CLI against real paired inventory files."""
import hashlib
import json
import os
import sys
import unittest
from unittest.mock import patch

import test_production_layout_v2 as layout


class InventoryRepair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(layout.CLI.parent))
        cls.addClassCleanup(sys.path.remove, str(layout.CLI.parent))
        import production  # noqa: F401  register the same runtime as the CLI

    run_cli = layout.LayoutTests.run_cli

    def setUp(self):
        layout.LayoutTests.setUp(self)
        layout.LayoutTests.publish(self, layout.LayoutTests.fixtures(self))
        cfg = json.loads(self.config.read_text())
        cfg["scope"]["authorization_note"] = "本测试工程允许制作"
        layout.dump(self.config, cfg)
        self.good = json.loads(self.state.read_text())
        self.good["decisions"] = [dict(key="authorization", value="本测试工程允许制作",
            scope=dict(project="demo"), decision_id="project", source="user", evidence="测试制作授权",
            decided_at="2026-01-01T00:00:00Z", revision="r1")]
        self.good["current_task"] = "N2D-P10-T02"
        self.good["open_questions"] = ["待选型"]
        self.bad = json.loads(json.dumps(self.good))
        self.bad["artifacts"][0]["path"] = "P10-assets/line-a/wrong.md"
        layout.dump(self.state, self.bad)
        self.command = ["recover", "--config", self.config, "--repair-inventory-path",
                        "--workline", "line-a", "--artifact", "inventory"]
        self.proof = self.base / "authorization.json"

    def snapshot(self):
        return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def refuse(self, *args):
        before = self.snapshot()
        reply = self.run_cli(*self.command, *args, expected=1)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(reply["status"], "ERROR")
        self.assertEqual(reply["diagnostics"][0]["gate_id"], "P10-INVENTORY-REPAIR")
        return reply["code"]

    def prepare(self):
        before = self.snapshot()
        report = self.run_cli(*self.command)["result"]
        self.assertFalse(report["applied"])
        self.assertEqual(before, self.snapshot())
        self.assertEqual(report["current_task"], "N2D-P10-T02")
        self.decision = dict(decision_id="fix", key="repair_inventory_path", scope=report["scope"],
            revision="r1", source="user", value=report["value"], evidence="测试授权仅纠正本次路径",
            decided_at="2026-01-02T00:00:00Z")
        layout.dump(self.proof, [self.decision])
        self.apply = ["--apply", "--decisions", self.proof, "--decision-id", "fix",
                      "--expected-state-sha256", report["value"]["state_sha256"]]

    def test_recover_then_return(self):
        self.assertEqual(self.run_cli(*self.command[:3], expected=1)["code"], "INVALID_DELIVERY_PATH")
        self.prepare()
        before = self.snapshot()
        reply = self.run_cli(*self.command, *self.apply)["result"]
        self.assertTrue(reply["applied"])
        self.assertEqual(reply["after_sha256"], hashlib.sha256(self.state.read_bytes()).hexdigest())
        self.assertEqual(self.run_cli(*self.command[:3])["result"]["state"], self.good)
        after = self.snapshot()
        self.assertEqual([k for k in after if before.get(k) != after[k]], [self.state])
        self.assertEqual(self.refuse(*self.apply), "REPAIR_PATH_NOT_ELIGIBLE")
        self.run_cli(*self.command[:3], "--apply", expected=1)

    def test_authority_and_stale_inputs(self):
        self.prepare()
        self.refuse("--apply")
        for change in [dict(source="agent"), dict(scope={"project":"demo"}), dict(value="withdrawn"),
                       dict(revision="r2"), dict(decision_id="other"), dict(key="authorization"),
                       dict(value=dict(self.decision["value"], new_path="other.md"))]:
            layout.dump(self.proof, [dict(self.decision, **change)])
            self.refuse(*self.apply)
        layout.dump(self.proof, [self.decision, dict(self.decision, decision_id="cancel",
                     value="withdrawn", decided_at="2026-01-03T00:00:00Z")])
        self.refuse(*self.apply)
        layout.dump(self.proof, [self.decision])
        self.state.write_bytes(self.state.read_bytes() + b" ")
        self.assertEqual(self.refuse(*self.apply), "STALE_REPAIR")
        for grant in [[], [dict(self.good["decisions"][0], value="withdrawn")]]:
            layout.dump(self.state, dict(self.bad, decisions=grant))
            self.prepare()
            self.assertEqual(self.refuse(*self.apply), "REPAIR_NOT_AUTHORIZED")

    def test_scope_and_paths(self):
        self.refuse("--workline", "line-b")
        self.refuse("--artifact", "scenes")
        for path in ["../wrong.md", "/wrong.md", "P10-assets/line-b/x.md", "P10-assets/line-a/../a",
                     "P10-assets/line-a/scenes.md", "P10-assets/line-a/sub/x.md"]:
            layout.dump(self.state, dict(self.bad, artifacts=[dict(self.bad["artifacts"][0], path=path),
                                                          self.bad["artifacts"][1]]))
            self.refuse()
        layout.dump(self.state, dict(self.bad, open_questions=[json.dumps({"kind":"p11_task_recovery"})]))
        self.assertEqual(self.refuse(), "REPAIR_SCOPE_BLOCKED")
        self.bad["phases"][0].update(lifecycle="accepted", review_status="accepted")
        layout.dump(self.state, self.bad)
        self.assertEqual(self.refuse(), "REPAIR_SCOPE_BLOCKED")

    def test_readonly_and_changed_configuration(self):
        self.prepare()
        self.state.chmod(0o444)
        try:
            self.assertEqual(self.refuse(*self.apply), "REPAIR_NOT_AUTHORIZED")
        finally:
            self.state.chmod(0o600)
        self.config.write_bytes(self.config.read_bytes() + b" ")
        self.assertEqual(self.refuse(*self.apply), "REPAIR_NOT_AUTHORIZED")

    def test_concurrent_state_change(self):
        import production_state as state
        self.prepare()
        original = state.atomic
        changed = self.state.read_bytes() + b" "
        def concurrent(*args, **kwargs):
            self.state.write_bytes(changed)
            return original(*args, **kwargs)
        with patch.object(state, "atomic", concurrent):
            self.assertEqual(state.main(list(map(str, self.command + self.apply))), 1)
        self.assertEqual(self.state.read_bytes(), changed)

    def test_files_and_aliases(self):
        self.prepare()
        wrong = self.root / self.bad["artifacts"][0]["path"]
        wrong.symlink_to(self.input)
        self.refuse(*self.apply)
        wrong.unlink()
        for field in ["path", "record_path"]:
            f = self.root / self.good["artifacts"][0][field]
            raw = f.read_bytes()
            f.unlink()
            self.refuse(*self.apply)
            f.write_bytes(raw + b" ")
            self.refuse(*self.apply)
            f.write_bytes(raw)

    def test_atomic_and_rollback(self):
        import production_state as state
        self.prepare()
        before = self.snapshot()
        with patch.object(os, "replace", side_effect=OSError("write failure")):
            self.assertEqual(state.main(list(map(str, self.command + self.apply))), 1)
        self.assertEqual(before, self.snapshot())
        original = state.read
        def broken(path):
            if path == self.state and self.state.read_bytes() != before[self.state]:
                raise OSError("failed readback")
            return original(path)
        with patch.object(state, "read", broken):
            self.assertEqual(state.main(list(map(str, self.command + self.apply))), 1)
        self.assertEqual(before, self.snapshot())
        with state.lock(self.config):
            self.assertEqual(self.refuse(*self.apply), "LOCKED")
