"""P9 per-workline draft/final archive and exact downstream script routing tests."""
import json
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / ".agents/skills/ai-screenplay-development/references/p9-editorial-pipeline.md"
SKILL = ROOT / ".agents/skills/ai-screenplay-development/SKILL.md"


class P9ArtifactDeliveryRoutingTests(unittest.TestCase):
    def test_standalone_p9_entry_preserves_editorial_methods_without_prior_phases(self):
        skill = SKILL.read_text(encoding="utf-8")
        pipeline = PIPELINE.read_text(encoding="utf-8")
        controller = (ROOT / ".agents/skills/drama-director/SKILL.md").read_text(encoding="utf-8")
        writing = (PIPELINE.parent / "screenplay-writing.md").read_text(encoding="utf-8")
        for source in (skill, controller):
            self.assertIn("不要求P0—P8产物或状态", source.replace(" ", ""))
        self.assertIn("`ai-screenplay-development` 的 `N2D-ENTRY-P9`", controller)
        for number in range(2, 9):
            anchor = f"N2D-EXEC-P9-T{number:02}"
            self.assertIn(anchor, skill)
            self.assertEqual(pipeline.count(f"<!-- {anchor} |"), 1)
        self.assertIn("不要求补建P6成果", writing)
        self.assertIn("用户实际授权", pipeline)
        self.assertIn("独立剧本无此依赖时不要求补建", pipeline)
        self.assertIn("只诊断、不直接改写剧本", pipeline)
        self.assertIn("SIMULATED_REVIEW", pipeline)
        self.assertIn("不将专项处理冒充正式定稿验收", controller)

    def test_p9_contract_places_two_directories_inside_each_workline(self):
        pipeline = PIPELINE.read_text(encoding="utf-8")
        skill = SKILL.read_text(encoding="utf-8")

        for phrase in (
            "<项目根>/05-screenplay-development/",
            "<作品或工作线A>/",
            "底稿/",
            "定稿/",
            "├── 剧本/",
            "完整剧本.md",
            "P9定稿验收摘要.md",
            "P9下游交接说明.md",
            "不作为正式剧本交付",
            "当前有效的正式完整剧本入口",
            "不以目录扫描作为兜底",
            "正式剧本登记必须",
        ):
            self.assertIn(phrase, pipeline)
        for phrase in (
            "作品/工作线自己的",
            "定稿/完整剧本.md",
            "P9定稿验收摘要.md",
            "P9下游交接说明.md",
            "正式剧本登记必须",
            "不在本次技能整改中迁移",
        ):
            self.assertIn(phrase, skill)

    def test_production_context_reads_exact_configured_final_script_not_draft_or_other_workline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            final_path = root / "05-screenplay-development/line-a/定稿/完整剧本.md"
            draft_path = root / "05-screenplay-development/line-a/底稿/剧本/01-03集.md"
            other_final = root / "05-screenplay-development/line-b/定稿/完整剧本.md"
            for path, text in (
                (final_path, "# line-a正式定稿\n只允许读取此正文。"),
                (draft_path, "# line-a底稿\n这是未汇编分批稿，不得被下游读取。"),
                (other_final, "# line-b正式定稿\n不得跨工作线读取。"),
            ):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")

            state = root / "production-state.json"
            state.parent.mkdir(parents=True, exist_ok=True)
            asset_record = root / "06-production-prompts/assets.md"
            asset_record.parent.mkdir(parents=True, exist_ok=True)
            consumed = hashlib.sha256(final_path.read_bytes()).hexdigest()
            asset_record.write_text(
                "<!-- N2D-RECORD: CHAR-01 -->\n\n```json\n"
                + json.dumps({"id": "CHAR-01", "kind": "asset", "aliases": ["主角"], "scene_refs": [], "uses": [{"scope": {"project": "p9-routing-sample"}, "artifact_id": "script-input", "record_id": "SCRIPT", "revision": "line-a-final-r1", "sha256": consumed}]}, ensure_ascii=False)
                + "\n```\n", encoding="utf-8"
            )
            state.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'p9-routing-sample', 'script_input': {'path':'05-screenplay-development/line-a/定稿/完整剧本.md','revision':'line-a-final-r1','read_only':True}, 'phases': [{'phase':'P10','lifecycle':'pending','review_status':'not_started'}], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'artifacts': [{'artifact_id': 'sample-assets', 'path': '06-production-prompts/assets.md', 'revision': 'r1', 'kind': 'asset_inventory', 'workline': 'line-a'}], 'open_questions': []}), encoding="utf-8")
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'p9-routing-sample', 'title': 'P9 exact script routing sample', 'production_root': '.', 'scope': {'enabled_phases':['P10']}, 'script_input': {'path':'05-screenplay-development/line-a/定稿/完整剧本.md','revision':'line-a-final-r1','scope':'all','external_read_only':False}, 'state_file': 'production-state.json', 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'production_spec': {}}, ensure_ascii=False), encoding="utf-8")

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
                "scope": {"project": "p9-routing-sample"},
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
            draft = root / "05-screenplay-development/line-a/底稿/剧本/01-03集.md"
            draft.parent.mkdir(parents=True, exist_ok=True)
            draft.write_text("# 底稿仍然存在，但不是正式交付", encoding="utf-8")
            state = root / "production-state.json"
            state.parent.mkdir(parents=True, exist_ok=True)
            state.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'p9-missing-final', 'script_input': {'path':'05-screenplay-development/line-a/定稿/完整剧本.md','revision':'missing-final-r1','read_only':True}, 'phases': [{'phase':'P10','lifecycle':'pending','review_status':'not_started'}], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'artifacts': [], 'open_questions': []}), encoding="utf-8")
            config = root / "production-project.json"
            config.write_text(json.dumps({'schema_version': 2, 'production_project_id': 'p9-missing-final', 'title': 'P9 missing final sample', 'production_root': '.', 'scope': {'enabled_phases':['P10']}, 'script_input': {'path':'05-screenplay-development/line-a/定稿/完整剧本.md','revision':'missing-final-r1','scope':'all','external_read_only':False}, 'state_file': 'production-state.json', 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'production_spec': {}}, ensure_ascii=False), encoding="utf-8")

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
