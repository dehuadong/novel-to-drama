import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
from production_state import ConfigError, inside, load_config, script_path, read_script, verify_source_guards


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "作品"
        self.root.mkdir()
        self.config = self.root / "production-project.json"
        (self.root / "script.txt").write_text("原稿", encoding="utf-8")
        self.data = {"schema_version": 2, "production_project_id": "stable", "title": "作品",
                     "production_root": ".", "scope": {"enabled_phases": ["P10"]},
                     "script_input": {"path": "script.txt", "revision": "v1", "scope": "all", "external_read_only": False},
                     "output_paths": {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", "production_spec": {},
                     "state_file": "production-state.json"}

    def load(self):
        self.config.write_text(json.dumps(self.data), encoding="utf-8")
        return load_config(self.config)

    def test_explicit_chinese_path_and_scope(self):
        data, root = self.load()
        self.assertEqual(root, self.root)
        self.assertEqual(data["production_project_id"], "stable")
        self.assertEqual(data["state_file"], "production-state.json")
        self.data["scope"]["enabled_phases"] = ["P9"]
        with self.assertRaises(ConfigError):
            self.load()

    def test_escape(self):
        with self.assertRaises(ConfigError):
            inside(self.root, "../outside")
        (self.root / "link").symlink_to(self.base, target_is_directory=True)
        with self.assertRaises(ConfigError):
            inside(self.root, "link/outside")

    def test_config_filename_change_is_not_an_independent_config(self):
        self.load()
        renamed = self.root / "任意新名称.json"
        self.config.rename(renamed)
        with self.assertRaises(ConfigError):
            load_config(renamed)

    def test_external_script(self):
        script = self.base / "剧本.txt"
        script.write_text("原稿", encoding="utf-8")
        self.data["script_input"] = {"path": str(script), "revision": "v1"}
        with self.assertRaises(ConfigError):
            script_path(self.root, self.data)
        self.data["script_input"]["external_read_only"] = True
        self.assertEqual(script_path(self.root, self.data), script)
        self.assertEqual(script.read_text(encoding="utf-8"), "原稿")

    def test_script_revision_and_content_validation(self):
        script = self.root / "script.txt"
        script.write_text("正文", encoding="utf-8")
        ref = {"path": "script.txt", "revision": "v1"}
        self.data["script_input"] = ref
        for invalid in (True, 1, [], " ", None):
            ref["revision"] = invalid
            with self.assertRaises(ConfigError) as caught:
                read_script(self.root, self.data)
            self.assertEqual(caught.exception.code, "SCRIPT_REQUIRED")
        ref["revision"] = "v1"
        self.assertEqual(read_script(self.root, self.data)["sha256"],
                         hashlib.sha256(script.read_bytes()).hexdigest())
        script.write_bytes(bytes([255]))
        with self.assertRaises(ConfigError) as caught:
            read_script(self.root, self.data)
        self.assertEqual(caught.exception.code, "SCRIPT_UNREADABLE")
        script.write_text(" ", encoding="utf-8")
        with self.assertRaises(ConfigError) as caught:
            read_script(self.root, self.data)
        self.assertEqual(caught.exception.code, "SCRIPT_EMPTY")

    def test_state_collision(self):
        self.data["output_paths"]["assets"] = "production-state.json"
        with self.assertRaises(ConfigError):
            self.load()

    def test_missing_config(self):
        with self.assertRaises(ConfigError):
            load_config(self.config)

    def test_read_json_rejects_duplicate_keys(self):
        self.config.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
        with self.assertRaises(ConfigError) as caught:
            load_config(self.config)
        self.assertEqual(caught.exception.code, "DUPLICATE_JSON_KEY")

    def test_read_json_rejects_non_finite_constants(self):
        self.config.write_text('{"schema_version":NaN}', encoding="utf-8")
        with self.assertRaises(ConfigError) as caught:
            load_config(self.config)
        self.assertEqual(caught.exception.code, "INVALID_JSON_CONSTANT")

    def test_project_source_snapshot_detects_concurrent_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source.md"
            path.write_text("version one", encoding="utf-8")
            guard = [{"path": str(path),
                      "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}]
            verify_source_guards(guard)
            path.write_text("version two", encoding="utf-8")
            with self.assertRaises(ConfigError) as caught:
                verify_source_guards(guard)
            self.assertEqual(caught.exception.code, "PROJECT_SOURCE_CHANGED_DURING_COMPILE")

    def test_project_source_snapshot_detects_deleted_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source.md"
            path.write_text("source", encoding="utf-8")
            guard = [{"path": str(path),
                      "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}]
            path.unlink()
            with self.assertRaises(ConfigError) as caught:
                verify_source_guards(guard)
            self.assertEqual(caught.exception.code, "PROJECT_SOURCE_CHANGED_DURING_COMPILE")

    def test_boolean_schema_version_is_not_integer_one(self):
        self.data["schema_version"] = True
        with self.assertRaises(ConfigError):
            self.load()
