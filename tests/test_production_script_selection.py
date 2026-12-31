from unittest.mock import patch
from test_production_script_sources import Inputs, state


class Selection(Inputs):
    def setUp(self):
        super().setUp()
        self.a = self.source("1.md", "第一集\n甲进门。")
        self.b = self.source("2.md", "第二集\n乙：等我。")
        self.old = self.chosen(self.inspect([self.a, self.b]))
        self.start(self.old)
        self.new = self.source("新版.md", "第二集\n乙：别走。", kind="revised")
        self.proposal = self.inspect([self.a, self.new], "rev2")

    def test_unsigned_rejected_or_wrong_domain_never_switch(self):
        for value in ("use", "reject", "trial", "pending"):
            ref = self.chosen(self.proposal, value)
            self.cli("select", dict(script_input=ref), code=1)
        ref = self.chosen(self.proposal, "sign")
        for field in ("project", "selection_sha256", "source", "evidence"):
            bad = dict(ref, choice=dict(ref["choice"], **{field: ""}))
            self.cli("select", dict(script_input=bad), code=1)
        self.assertEqual(state.read(self.config)["script_input"], self.old)

    def test_signed_scope_transaction_and_recovery_without_logs(self):
        request = dict(script_input=self.chosen(self.proposal, "sign"))
        preview = self.cli("select", request)["result"]
        self.assertFalse(preview["applied"])
        args = ("--apply", "--preview-id", preview["preview_id"])
        self.cli("select", request, "--apply", code=1)
        self.files[2].write_text("改文", encoding="utf-8")
        self.cli("select", request, *args, code=1)
        self.assertEqual(state.read(self.config)["script_input"], self.old)
        self.files[2].write_text("第二集\n乙：别走。", encoding="utf-8")
        self.assertTrue(self.cli("select", request, *args)["result"]["applied"])
        self.assertEqual(set(self.root.iterdir()), {self.config, self.status})
        self.assertEqual(self.cli("read", dict(select=[2]))["result"]["content"], "第二集\n乙：别走。")
        self.assertEqual(self.files[1].read_text(encoding="utf-8"), "第二集\n乙：等我。")

    def test_missing_nonfirst_source_and_tampering(self):
        before = self.files[1].read_bytes()
        self.files[1].unlink()
        with self.assertRaises(state.Error):
            state.load_config(self.config)
        self.files[1].write_bytes(before+b"changed")
        self.cli("read", dict(select=[2]), code=1)
        self.files[1].write_bytes(before)
        clean = state.read_script(self.root, self.data(self.old))
        self.assertEqual(clean["sha256"], self.old["sha256"])
        self.assertEqual(state.checked_state(self.data(self.old), state.read(self.status), self.root)["status"], "pending")

    def test_guard_and_output_collision_all_files(self):
        guards = state.script_guards(self.root, self.data(self.old))
        self.assertEqual(len(guards), 2)
        self.files[1].write_bytes(b"edit")
        with self.assertRaises(state.Error):
            state.verify_source_guards(guards)
        forbidden = self.source("project/P10-assets/原稿", "第二集\n别走。")
        ref = self.chosen(self.inspect([self.a, forbidden]))
        with self.assertRaisesRegex(state.Error, "P10-assets"):
            state.config(self.config, self.data(ref))

    def test_interrupt_selection_restores_original_pair(self):
        from argparse import Namespace
        from production_project import script_request
        request = dict(script_input=self.chosen(self.proposal, "sign"))
        args = Namespace(config=self.config, workline="line-a", action="select", apply=False, preview_id=None)
        args.preview_id = script_request(args, request)["preview_id"]
        args.apply = True
        replace = state.os.replace
        def interrupt(src, dest):
            if dest == self.status:
                raise OSError("interrupted")
            replace(src, dest)
        with patch.object(state.os, "replace", interrupt), self.assertRaises(OSError):
            script_request(args, request)
        self.assertEqual(state.read(self.config)["script_input"], self.old)
        state.checked_state(self.data(self.old), state.read(self.status), self.root)

    def test_real_registered_compile_and_validation_cover_both_inputs(self):
        from test_production_layout_v2 import LayoutTests
        from production_records import publish_pairs
        from production_compile import compile_registered
        from production_validation import validate_configured
        self.staging = self.base / "staging"
        artifacts = LayoutTests.fixtures(self)
        updated = dict(state.read(self.status), artifacts=artifacts)
        self.assertTrue(publish_pairs(self.config, updated, self.staging, True)["applied"])
        _, guards = compile_registered("image", self.config, "line-a", "scenes", "TARGET")
        self.assertTrue({str(p) for p in self.files[:2]} <= {g["path"] for g in guards})
        report = validate_configured(self.config, "production", "P10", "line-a")
        check, = [c for c in report["checks"] if c["id"] == "SCRIPT_INPUT"]
        self.assertEqual([o["unit"] for o in check["origins"]], ["EP0001", "EP0002"])
        self.files[1].write_bytes(b"changed")
        with self.assertRaises(state.Error):
            state.verify_source_guards(guards)
