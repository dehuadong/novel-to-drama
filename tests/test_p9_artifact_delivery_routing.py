"""Independent editorial methods and exact downstream script routing tests."""
import json
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / ".agents/skills/screenplay-engine"


class ArtifactDeliveryRoutingTests(unittest.TestCase):
    def test_standalone_editorial_methods_without_prior_phases(self):
        with tempfile.TemporaryDirectory() as tmp:
            for task, name in (("review", "roundtable.md"), ("revision", "revision.md"),
                               ("publish", "delivery.md")):
                result = subprocess.run(
                    [sys.executable, "-I", str(ENGINE / "scripts/screenplay.py"), "assemble", "-"],
                    cwd=tmp, input=json.dumps(dict(task=task, sources=[dict(text="林：钥匙呢？")])),
                    capture_output=True, encoding="utf-8", check=True)
                self.assertEqual(json.loads(result.stdout)["methods"][task],
                                 (ENGINE / "references" / name).read_text(encoding="utf-8"))
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_production_context_reads_exact_configured_final_script_not_draft_or_other_workline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            final_path = root / "用户指定/line-a/定稿/第三场.md"
            draft_path = root / "用户指定/line-a/底稿/剧本/01-03集.md"
            other_final = root / "用户指定/line-b/定稿/第三场.md"
            for path, text in (
                (final_path, "# line-a正式定稿\n只允许读取此正文。"),
                (draft_path, "# line-a底稿\n这是未汇编分批稿，不得被下游读取。"),
                (other_final, "# line-b正式定稿\n不得跨工作线读取。"),
            ):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")

            state = root / "production-state.json"
            state.parent.mkdir(parents=True, exist_ok=True)
            from test_production_layout_v2 import pair, rec
            consumed=hashlib.sha256(final_path.read_bytes()).hexdigest()
            r=rec("CHAR-01","asset",{"asset_id":"CHAR-01","category":"protagonists","template_id":"CHAR-4","reference_roles":[],"source_refs":[],"aliases":["主角"],"scene_refs":[]})
            r["uses"]=[{"scope":{"project":"external-routing-sample"},"artifact_id":"script-input","record_id":"SCRIPT","revision":"line-a-final-r1","sha256":consumed}]
            a=pair(root,"P10","asset_supplement","sample-assets","characters/protagonists.md",[r])
            asset_record=root/a["path"]
            state.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'external-routing-sample', 'script_input': {'path':'用户指定/line-a/定稿/第三场.md','revision':'line-a-final-r1','read_only':True}, 'phases': [{'phase':'P10','lifecycle':'pending','review_status':'not_started'}], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'artifacts': [a], 'open_questions': []}), encoding="utf-8")
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'external-routing-sample', 'title': 'External exact script routing sample', 'production_root': '.', 'scope': {'enabled_phases':['P10']}, 'script_input': {'path':'用户指定/line-a/定稿/第三场.md','revision':'line-a-final-r1','scope':'all','external_read_only':False}, 'state_file': 'production-state.json', 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'production_spec': {}}, ensure_ascii=False), encoding="utf-8")

            command = subprocess.run(
                [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "project", "context",
                 "--config", str(config), "--workline", "line-a"],
                capture_output=True, text=True, encoding="utf-8"
            )
            self.assertEqual(command.returncode, 0, command.stderr + command.stdout)
            result = json.loads(command.stdout)["result"]
            self.assertEqual(Path(result["script"]["path"]).resolve(), final_path.resolve())
            self.assertEqual(result["script"]["revision"], "line-a-final-r1")
            self.assertIn("只允许读取此正文", result["script"]["content"])
            self.assertNotIn("未汇编分批稿", result["script"]["content"])
            self.assertNotIn("不得跨工作线读取", result["script"]["content"])

            # Simulate a user-confirmed new script input, independent of production rollback.
            protected = {p: p.read_bytes() for p in (draft_path, other_final, asset_record)}
            final_path.write_text("# line-a正式定稿\\n修订人物行动的因果。".replace("\\n", "\n"), encoding="utf-8")
            cfg = json.loads(config.read_text(encoding="utf-8"))
            cfg["script_input"]["revision"] = "line-a-final-r2"
            config.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
            current_state = json.loads(state.read_text())
            current_state["script_input"]["revision"] = "line-a-final-r2"
            state.write_text(json.dumps(current_state), encoding="utf-8")
            protected[state] = state.read_bytes()
            change = root / "change.json"
            change.write_text(json.dumps({
                "scope": {"project": "external-routing-sample"},
                "artifact_id": "script-input", "record_id": "SCRIPT",
                "revision": "line-a-final-r2",
                "sha256": hashlib.sha256(final_path.read_bytes()).hexdigest()
            }), encoding="utf-8")
            affected = subprocess.run(
                [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "project", "affected",
                 "--config", str(config), "--workline", "line-a", "--input", str(change)],
                capture_output=True, text=True, encoding="utf-8"
            )
            self.assertIn("CHAR-01", affected.stdout)
            self.assertNotIn("SCRIPT_SOURCE_VERSION_MISMATCH", affected.stdout)
            for p, before in protected.items():
                self.assertEqual(p.read_bytes(), before)

    def test_missing_final_script_fails_without_falling_back_to_existing_draft(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            draft = root / "用户指定/line-a/底稿/剧本/01-03集.md"
            draft.parent.mkdir(parents=True, exist_ok=True)
            draft.write_text("# 底稿仍然存在，但不是正式交付", encoding="utf-8")
            state = root / "production-state.json"
            state.parent.mkdir(parents=True, exist_ok=True)
            state.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'external-missing-final', 'script_input': {'path':'用户指定/line-a/定稿/第三场.md','revision':'missing-final-r1','read_only':True}, 'phases': [{'phase':'P10','lifecycle':'pending','review_status':'not_started'}], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'artifacts': [], 'open_questions': []}), encoding="utf-8")
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'external-missing-final', 'title': 'External missing final sample', 'production_root': '.', 'scope': {'enabled_phases':['P10']}, 'script_input': {'path':'用户指定/line-a/定稿/第三场.md','revision':'missing-final-r1','scope':'all','external_read_only':False}, 'state_file': 'production-state.json', 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'production_spec': {}}, ensure_ascii=False), encoding="utf-8")

            command = subprocess.run(
                [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "project", "context",
                 "--config", str(config), "--workline", "line-a"],
                capture_output=True, text=True, encoding="utf-8"
            )
            self.assertNotEqual(command.returncode, 0)
            self.assertIn("INPUT_INVALID", command.stdout + command.stderr)
            self.assertNotIn("底稿仍然存在", command.stdout + command.stderr)


if __name__ == "__main__":
    unittest.main()
