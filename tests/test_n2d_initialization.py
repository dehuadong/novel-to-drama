"""Independent director initialization boundary regression."""
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SKILLS = Path(__file__).resolve().parents[1] / ".agents/skills"
sys.path.insert(0, str(SKILLS / "drama-director/scripts"))
sys.path.insert(0, str(SKILLS / "storyboard-director/scripts"))
import drama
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
        self.ad = {"schema_version": 1, "screenplay_project_id": "id-a", "title": "项目",
                   "project_root": ".", "scope": {"enabled_phases": ["P1"]},
                   "inputs": {}, "output_paths": {}, "state_file": "screenplay-state.json"}
        self.bd = {"schema_version": 2, "production_project_id": "id-b", "title": "项目",
                   "production_root": ".", "scope": {"enabled_phases": ["P10"]},
                   "script_input": {"path": str(self.script), "revision": "v1", "scope": "all",
                                    "external_read_only": True}, "production_spec": {},
                   "output_paths": {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", "state_file": "production-state.json"}

    def test_dry_run_and_screenplay_only(self):
        self.assertFalse(drama.initialize(self.a, self.ad)["applied"])
        self.assertFalse(self.root.exists())
        drama.initialize(self.a, self.ad, apply=True)
        self.assertTrue((self.root / "screenplay-state.json").is_file())
        self.assertFalse(self.b.exists())
        with self.assertRaises(drama.Error):
            drama.initialize(self.a, self.ad, apply=True)

    def test_production_only(self):
        production.initialize(self.b, self.bd, apply=True)
        self.assertFalse(self.a.exists())
        self.assertFalse((self.root / "00-project").exists())
        self.assertEqual(self.script.read_text(encoding="utf-8"), "原稿")

    def test_both_independently(self):
        drama.initialize(self.a, self.ad, apply=True)
        production.initialize(self.b, self.bd, apply=True)
        self.assertEqual(production.load_config(self.b)[0]["production_project_id"], "id-b")
        self.assertEqual(drama.read(self.a)["screenplay_project_id"], "id-a")

    def test_independent_initialization_does_not_extend_other_config(self):
        drama.initialize(self.a, self.ad, apply=True)
        state = self.root / "screenplay-state.json"
        before = state.read_bytes()
        production.initialize(self.b, self.bd, apply=True)
        self.assertEqual(state.read_bytes(), before)
        self.assertTrue((self.root / "production-state.json").is_file())

    def test_no_overwrite(self):
        for runtime, config, data, name in ((drama,self.a,self.ad,"screenplay-state.json"),
                                              (production,self.b,self.bd,"production-state.json")):
            with self.subTest(name=name):
                target = self.root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("existing")
                with self.assertRaises(runtime.Error):
                    runtime.initialize(config, data, apply=True)
                self.assertEqual(target.read_text(), "existing")
                self.assertFalse(config.exists())

    def test_rollback(self):
        for runtime, config, data in ((drama,self.a,self.ad),(production,self.b,self.bd)):
            with self.subTest(config=config):
                with patch.object(runtime.json,"dump", side_effect=OSError("failure")):
                    with self.assertRaises(OSError):
                        runtime.initialize(config, data, apply=True)
                self.assertFalse(self.root.exists())
                self.assertFalse(config.exists())

    def test_concurrent_writer_lock(self):
        for runtime, config, data, prefix in ((drama,self.a,self.ad,"drama-director-"),
                                               (production,self.b,self.bd,"storyboard-director-")):
            digest = hashlib.sha256(os.fsencode(config.resolve())).hexdigest()
            lock = Path(tempfile.gettempdir()) / (prefix + digest + ".lock")
            lock.write_text("simulated active writer")
            self.addCleanup(lock.unlink, missing_ok=True)
            self.assertFalse(runtime.initialize(config,data)["applied"])
            with self.assertRaises(runtime.Error) as error:
                runtime.initialize(config,data,apply=True)
            self.assertEqual(error.exception.code,"LOCKED")
            self.assertFalse(self.root.exists())
            self.assertTrue(lock.exists())

    def test_missing_other_state_does_not_block_independent_init(self):
        drama.initialize(self.a,self.ad,apply=True)
        (self.root / "screenplay-state.json").unlink()
        before = self.a.read_bytes()
        production.initialize(self.b,self.bd,apply=True)
        self.assertEqual(self.a.read_bytes(),before)
        self.assertTrue(self.b.exists())
