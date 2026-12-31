"""Read-only projections over independent temporary production projects."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from test_production_audit import episode_project, WL
from production_state import ConfigError
import production_views as views


def tree(path):
    return {p.relative_to(path): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in path.rglob("*") if p.is_file()}


class ProductionViews(unittest.TestCase):
    def setUp(self):
        self.config, _ = episode_project(self)
        self.root = self.config.parent
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.base = self.out / "查阅" / WL
        self.state = self.root / "production-state.json"

    def generate(self, apply=True):
        return views.generate(self.config, WL, self.out, apply)

    def index(self):
        return json.loads((self.base / "index.json").read_text(encoding="utf8"))

    def test_dry_run_regeneration_and_source_keys(self):
        before = tree(self.root)
        self.assertTrue(self.generate(False)["changed"])
        self.assertFalse(self.base.exists())
        self.generate()
        first = tree(self.base)
        index = self.index()
        self.assertEqual([u["order"] for u in index["units"]], [1, 2])
        t = index["targets"][0]
        self.assertTrue((self.out / t["card"]).is_file())
        self.assertIn(t["source_refs"][0]["record_id"], [s["record_id"] for s in index["sources"]])
        self.assertFalse(any(x["relation"] == "mounted" for x in index["usages"]))
        self.assertFalse(self.generate()["changed"])
        (self.base / "index.json").unlink()
        self.assertEqual(self.generate()["changed"], ["index.json"])
        self.assertEqual(first, tree(self.base))
        shutil.rmtree(self.base)
        self.generate()
        self.assertEqual(first, tree(self.base))
        self.assertEqual(before, tree(self.root))

    def test_edits_foreign_files_and_missing_products(self):
        self.generate()
        manual = self.base / "手记.md"
        manual.write_bytes(b"keep")
        home = self.base / views.HOME
        home.unlink()
        self.assertEqual(self.generate(False)["changed"], [views.HOME])
        self.generate()
        self.assertEqual(manual.read_bytes(), b"keep")
        home.write_bytes(b"edited")
        with self.assertRaises(ConfigError) as err:
            self.generate()
        self.assertEqual(err.exception.code, "VIEW_EDITED")
        self.assertEqual(home.read_bytes(), b"edited")
        (self.base / "index.json").write_text("{}", encoding="utf8")
        with self.assertRaises(ConfigError):
            self.generate()

    def test_failed_switch_restores_previous_edition(self):
        self.generate()
        first = tree(self.base)
        self.state.write_bytes(self.state.read_bytes() + b"\n")
        self.assertIn("index.json", self.generate(False)["changed"])
        replace = os.replace

        def fail(src, dst):
            if Path(src).name == "candidate":
                raise OSError("interrupted")
            replace(src, dst)
        with patch.object(views.os, "replace", fail), self.assertRaises(OSError):
            self.generate()
        self.assertEqual(tree(self.base), first)

    def test_partial_and_missing_authority(self):
        self.generate()
        t = self.index()["targets"][0]
        loc = t["source_locator"]
        md = self.root / loc["path"]
        original = md.read_bytes()
        md.write_bytes(original + b"edited")
        self.assertIn("ARTIFACT_DIGEST_MISMATCH", str(self.generate()["diagnostics"]))
        self.assertFalse((self.out / t["card"]).exists())
        md.write_bytes(original)
        self.generate()
        (self.root / loc["record_path"]).unlink()
        self.assertIn("SOURCE_MISSING", str(self.generate()["diagnostics"]))
        (self.base / "old.html").write_bytes(b"accepted")
        for artifact in json.loads(self.state.read_text(encoding="utf8"))["artifacts"]:
            (self.root / artifact["record_path"]).unlink(missing_ok=True)
        with self.assertRaises(ConfigError):
            self.generate()

    def test_wrong_block_and_open_boundary(self):
        data, root, rows, issues = views.records(self.config, WL)
        state = json.loads(self.state.read_text(encoding="utf8"))
        target = next(r for r in rows if r["kind"] == "image_target")
        target["source_locator"]["locator"]["heading"] = "图2｜另一人｜母版"
        index, blocks = views.project(data, root, state, WL, rows, issues, "fixture")
        self.assertNotIn(1, blocks)
        self.assertIn("TARGET_BLOCK_MISMATCH", str(index["diagnostics"]))
        boards = [r for r in rows if r["kind"] == "storyboard"]
        plans = {}
        for unit, board in zip(index["units"], boards):
            p = board["payload"]
            p["director_revision"] = "r2"
            pairs = plans[unit["id"]] = []
            for i in range(2):
                shot = p["ordered_shots"][0]
                span = dict(shot_ref=shot["shot_id"], phase_refs=shot["phase_ids"], start_ms=0, end_ms=1)
                pairs.append((board, dict(id=str(i), order=i+1, ordered_spans=[span], unit_interval=[i,i+1],
                                          entry={"scene": 1}, exit={"scene": 1}, handoff=dict(from_segment="0", mode="切"))))
        self.assertEqual(len(views.adjacent(index["units"], plans, [])), 3)
        del pairs[0][1]["entry"]
        errors = []
        self.assertEqual(len(views.adjacent(index["units"], plans, errors)), 1)
        self.assertEqual(errors[0]["code"], "MISSING_SEGMENT_ENDPOINT")

    def test_no_source_or_symlink_writes(self):
        with self.assertRaises(ConfigError):
            views.generate(self.config, WL, self.root, True)
        self.base.parent.mkdir()
        self.base.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ConfigError):
            self.generate()


if __name__ == "__main__":
    unittest.main()
