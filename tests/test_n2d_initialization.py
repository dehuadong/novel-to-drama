"""Independent director initialization boundary regression."""
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SKILLS = Path(__file__).resolve().parents[1] / ".agents/skills"
sys.path.insert(0, str(SKILLS / "storyboard-director/scripts"))
import json
import subprocess
import production_state as production


class InitializationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.root = self.base / "项目"
        self.a = self.root / "screenplay-project.json"
        self.b = self.root / "production-project.json"
        self.script = self.base / "剧本.txt"
        self.script.write_text("原稿", encoding="utf-8")
        self.bd = {"schema_version": 2, "production_project_id": "id-b", "title": "项目",
                   "production_root": ".", "scope": {"enabled_phases": ["P10"]},
                   "script_input": {"path": str(self.script), "revision": "v1", "scope": "all",
                                    "external_read_only": True}, "production_spec": {},
                   "output_paths": {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", "state_file": "production-state.json"}

    def read_script(self):
        result = subprocess.run(
            [sys.executable, "-I", str(SKILLS / "screenplay-engine/scripts/screenplay.py"), "resolve", "-"],
            input=json.dumps({"sources": [{"file": self.script.name, "revision": "v1"}]}),
            cwd=self.base, capture_output=True, encoding="utf-8", check=True)
        return json.loads(result.stdout)["units"][0]["text"]

    def test_read_only_screenplay_intake(self):
        self.assertEqual(self.read_script(), "原稿")
        self.assertEqual(list(self.base.iterdir()), [self.script])

    def test_production_only(self):
        production.initialize(self.b, self.bd, apply=True)
        self.assertFalse(self.a.exists())
        self.assertFalse((self.root / "00-project").exists())
        self.assertEqual(self.script.read_text(encoding="utf-8"), "原稿")

    def test_both_independently(self):
        original = self.read_script()
        production.initialize(self.b, self.bd, apply=True)
        self.assertEqual(production.load_config(self.b)[0]["production_project_id"], "id-b")
        before = {f: f.read_bytes() for f in self.root.rglob("*") if f.is_file()}
        self.assertEqual(self.read_script(), original)
        self.assertEqual(before, {f: f.read_bytes() for f in self.root.rglob("*") if f.is_file()})

    def test_independent_initialization_does_not_extend_other_config(self):
        self.root.mkdir()
        state = self.root / "screenplay-state.json"
        state.write_bytes(b"unreadable state")
        production.initialize(self.b, self.bd, apply=True)
        self.assertEqual(state.read_bytes(), b"unreadable state")
        self.assertTrue((self.root / "production-state.json").is_file())

    def test_all_origins_rechecked_during_initialization(self):
        import production_state
        import production  # install production reading modules
        other = self.base / "另一集.md"
        other.write_text("下一集", encoding="utf-8")
        inspected = production_state.inspect_sources(dict(scope="all", revision="v1", sources=[
            dict(path=str(path), unit=str(i), revision="r1")
            for i, path in enumerate([self.script, other], 1)]), self.base)
        choice = dict(source="user", project="id-b", value="use", evidence="采用原文",
                      decision_id="use", selection_sha256=inspected["selection_sha256"])
        self.bd["script_input"] = dict(inspected["script_input"], choice=choice)
        write = production_state.atomic
        def edit(path, data):
            write(path, data)
            if path == self.b:
                other.write_text("被另一写入者修改", encoding="utf-8")
        with patch.object(production_state, "atomic", edit), self.assertRaises(production_state.Error):
            production_state.initialize(self.b, self.bd, apply=True)
        self.assertFalse(self.b.exists())
        self.assertFalse((self.root / "production-state.json").exists())

    def test_no_overwrite(self):
        target = self.root / "production-state.json"
        target.parent.mkdir()
        target.write_text("existing")
        with self.assertRaises(production.Error):
            production.initialize(self.b, self.bd, apply=True)
        self.assertEqual(target.read_text(), "existing")
        self.assertFalse(self.b.exists())

    def test_rollback(self):
        with patch.object(production.json, "dump", side_effect=OSError("failure")):
            with self.assertRaises(OSError):
                production.initialize(self.b, self.bd, apply=True)
        self.assertFalse(self.root.exists())
        self.assertFalse(self.b.exists())

    def test_concurrent_writer_lock(self):
        digest = hashlib.sha256(os.fsencode(self.b.resolve())).hexdigest()
        lock = Path(tempfile.gettempdir()) / ("storyboard-director-" + digest + ".lock")
        lock.write_text("simulated active writer")
        self.addCleanup(lock.unlink, missing_ok=True)
        self.assertFalse(production.initialize(self.b, self.bd)["applied"])
        with self.assertRaises(production.Error) as error:
            production.initialize(self.b, self.bd, apply=True)
        self.assertEqual(error.exception.code, "LOCKED")
        self.assertFalse(self.root.exists())
        self.assertTrue(lock.exists())

    def test_missing_other_state_does_not_block_independent_init(self):
        self.root.mkdir()
        self.a.write_bytes(b"unused old config")
        before = self.a.read_bytes()
        production.initialize(self.b,self.bd,apply=True)
        self.assertEqual(self.a.read_bytes(),before)
        self.assertTrue(self.b.exists())
