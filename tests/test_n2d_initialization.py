import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from n2d_core import ConfigError, initialize, load_config


class InitializationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.config = self.base / "配置.json"
        self.root = self.base / "项目"
        self.script = self.base / "剧本.txt"
        self.script.write_text("原稿", encoding="utf-8")
        self.data = {"schema_version": 1, "project_id": "id", "title": "项目",
                     "root": "项目", "parts": {"screenplay": {"state_path": "前部/状态.json"}},
                     "inputs": {}}

    def production(self):
        self.data["parts"]["production"] = {"state_path": "后部/状态.json"}
        self.data["inputs"]["script_ref"] = {"path": str(self.script), "revision": "v1",
                                               "external_read_only": True}

    def test_dry_run_and_screenplay_only(self):
        self.assertFalse(initialize(self.config, self.data)["applied"])
        self.assertFalse(self.root.exists())
        initialize(self.config, self.data, apply=True)
        self.assertTrue((self.root / "前部/状态.json").is_file())
        self.assertFalse((self.root / "后部").exists())
        with self.assertRaises(ConfigError):
            initialize(self.config, self.data, apply=True)

    def test_production_only(self):
        self.production()
        del self.data["parts"]["screenplay"]
        initialize(self.config, self.data, apply=True)
        self.assertFalse((self.root / "前部").exists())
        self.assertFalse((self.root / "00-project").exists())
        self.assertEqual(self.script.read_text(encoding="utf-8"), "原稿")

    def test_both(self):
        self.production()
        initialize(self.config, self.data, apply=True)
        self.assertEqual(set(load_config(self.config)[0]["parts"]), {"screenplay", "production"})

    def test_extend(self):
        initialize(self.config, self.data, apply=True)
        state = self.root / "前部/状态.json"
        before = state.read_bytes()
        self.production()
        initialize(self.config, self.data, apply=True, extend=True)
        self.assertEqual(state.read_bytes(), before)
        self.assertTrue((self.root / "后部/状态.json").is_file())

    def test_no_overwrite(self):
        target = self.root / "前部/状态.json"
        target.parent.mkdir(parents=True)
        target.write_text("existing")
        with self.assertRaises(ConfigError):
            initialize(self.config, self.data, apply=True)
        self.assertEqual(target.read_text(), "existing")
        self.assertFalse(self.config.exists())

    def test_rollback(self):
        with patch("n2d_core.json.dump", side_effect=OSError("failure")):
            with self.assertRaises(OSError):
                initialize(self.config, self.data, apply=True)
        self.assertFalse(self.root.exists())
        self.assertFalse(self.config.exists())

    def test_concurrent_writer_lock(self):
        import hashlib
        import os
        lock = Path(tempfile.gettempdir()) / ("n2d-init-" + hashlib.sha256(os.fsencode(self.config.resolve())).hexdigest() + ".lock")
        lock.write_text("simulated active or interrupted writer")
        self.addCleanup(lock.unlink, missing_ok=True)
        self.assertFalse(initialize(self.config, self.data)["applied"])
        with self.assertRaises(ConfigError) as error:
            initialize(self.config, self.data, apply=True)
        self.assertEqual(error.exception.code, "INITIALIZATION_LOCKED")
        self.assertFalse(self.root.exists())
        self.assertTrue(lock.exists())

    def test_extension_missing_existing_state(self):
        initialize(self.config, self.data, apply=True)
        (self.root / "前部/状态.json").unlink()
        before = self.config.read_bytes()
        self.production()
        with self.assertRaises(ConfigError):
            initialize(self.config, self.data, apply=True, extend=True)
        self.assertEqual(self.config.read_bytes(), before)
        self.assertFalse((self.root / "后部").exists())
