"""Cutover regression. Publication, concurrency and crash recovery use the real engine."""
import shutil

if __package__:
    from .test_screenplay_publication import Project, A, PACKAGE
else:
    from test_screenplay_publication import Project, A, PACKAGE


class DetachedScreenplayTests(Project):
    def setUp(self):
        super().setUp()
        self.cli = shutil.copytree(PACKAGE, self.project / "standalone") / "scripts/screenplay.py"

    def test_creative_sources_without_previous_configuration(self):
        for task, given in (
            ("source", {"idea": "救生员把最后一件救生衣给了逃犯"}),
            ("story", {"sources": [{"text": "小说节选：他把救生衣塞给通缉令上的人。"}]}),
            ("external", {"sources": [{"text": "渡口。小何扔出救生衣。\n小何：抓紧！"}]}),
            ("plan", {"sources": [{"text": "续集前情：他答应送人回去，船却断了油。"}]}),
        ):
            with self.subTest(task=task):
                result = self.call("assemble", task=task, **given)
                self.assertEqual(set(result["methods"]), {task})
                self.assertTrue(result["methods"][task].strip())
                if "sources" in given:
                    self.assertEqual(result["units"][0]["text"], given["sources"][0]["text"])
        self.assertFalse(self.root.exists())

    def test_old_script_selection_needs_no_migration_or_compilation(self):
        old = self.project / "旧稿.md"
        before = "第一集\n水位上涨。\n第二集\n林：救生衣给他！"
        old.write_bytes(before.encode())
        sources = [dict(file=old.name, revision="r2")]
        selected = self.call("resolve", task="external", sources=sources, select=["2"])
        unit, = selected["units"]
        self.assertEqual(unit["text"], "第二集\n林：救生衣给他！")
        self.assertEqual(unit["origins"][0]["revision"], "r2")
        self.assertEqual(old.read_bytes(), before.encode())
        self.assertEqual({p.name for p in self.project.iterdir()}, {"standalone", old.name})

    def test_recovery_rejects_redirected_work_and_restores_exact_version(self):
        self.publish({A: self.source("林抛出救生衣。")})
        saved = self.root.rename(self.project / "saved")
        self.root.symlink_to(saved, target_is_directory=True)
        try:
            result = self.call("recover", 2)
            self.assertIn("链接", str(result["diagnostics"]))
        finally:
            self.root.unlink()
            saved.rename(self.root)
        self.assertEqual(self.current(A), ["林抛出救生衣。"])

    def test_accepted_phase_requires_real_artifacts_and_user_acceptance_gate(self):
        item = self.source("小何：等我。")
        body = self.root / item["file"]
        items = {A: item}
        # Stable #728 audit target. Acceptance now selects a concrete version.
        self.call("publish", 2, items=items, expected=self.rev, apply=True)
        self.assertFalse((self.root / "定稿/当前.json").exists())
        proof = self.proof("确认原件", items)
        request = dict(items=items, decision=proof, expected=self.rev, apply=True)
        original = body.read_bytes()
        body.unlink()
        self.call("publish", 2, **request)
        body.write_bytes("小何：别等了。".encode())
        self.call("publish", 2, **request)
        body.write_bytes(original)
        self.call("publish", **request)
        self.assertEqual(self.current(A), ["小何：等我。"])
        body.write_bytes(b"")
        self.call("resolve", 2, select=[A])
        body.write_bytes(original)
        self.assertEqual(self.current(A), ["小何：等我。"])
