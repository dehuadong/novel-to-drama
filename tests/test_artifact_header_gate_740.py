"""#740: formal provenance header is enforced by registered P12 compilation."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
import test_p12_deliverable_contract as base
from production_provenance import artifact_provenance_issues, _TYPE_REQUIREMENTS


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class ProvenanceHeaderGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = base.build(self.root)
        self.config = self.root / "production-project.json"

    def artifact(self, artifact_id):
        return next(a for a in self.state["artifacts"] if a["artifact_id"] == artifact_id)

    def edit_document(self, artifact_id, transform):
        art = self.artifact(artifact_id)
        md_path = self.root / art["path"]
        original = md_path.read_text(encoding="utf-8")
        changed = transform(original)
        self.assertNotEqual(changed, original)
        md_path.write_text(changed, encoding="utf-8", newline="\n")
        record_path = self.root / art["record_path"]
        record = json.loads(record_path.read_text(encoding="utf-8"))
        record["document"]["sha256"] = sha(changed)
        record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8", newline="\n")
        art["sha256"] = sha(changed)
        art["record_sha256"] = sha(record_path.read_text(encoding="utf-8"))
        (self.root / "production-state.json").write_text(
            json.dumps(self.state, ensure_ascii=False), encoding="utf-8", newline="\n")

    def compile_video(self):
        return base.run_cli("compile", "video", "--config", self.config, "--workline", base.WL,
                            "--artifact", "p12-video", "--record", "SEG000001")

    def test_registered_cli_passes_with_header_and_rejects_missing_video_header(self):
        ok = self.compile_video()
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.edit_document("p12-video", lambda text: "\n".join(
            line for line in text.splitlines() if not line.startswith("> 权威源") and not line.startswith("> 输入来源")))
        failed = self.compile_video()
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
        out = json.loads(failed.stdout)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_PROVENANCE_HEADER_INVALID")
        self.assertIn("权威源", out["diagnostics"][0]["message"])

    def test_registered_cli_rejects_missing_wiring_and_previs_headers(self):
        self.edit_document("p12-wiring", lambda text: text.replace("> 权威源", "> 方法"))
        failed = self.compile_video()
        self.assertEqual(failed.returncode, 1)
        self.assertIn("wiring", json.loads(failed.stdout)["diagnostics"][0]["message"])

    def test_unit_check_rejects_prompt_only_or_unresolved_authority(self):
        good = ("> 权威源：shot-prompt-design / N2D-P12-T05 → "
                "shot-prompt-design/references/video-prompt-template.md 的 N2D-P12-M05\n"
                "> 输入来源：storyboard-development SC000001 revision r1\n")
        self.assertEqual(artifact_provenance_issues("# 题\n\n" + good), [])
        inside = "# 题\n\n```text\n" + good + "```\n"
        self.assertTrue(artifact_provenance_issues(inside))
        bad_id = good.replace("N2D-P12-T05", "N2D-P99-T99").replace("N2D-P12-M05", "N2D-P99-M99")
        self.assertTrue(any("unknown task" in issue for issue in artifact_provenance_issues("# 题\n\n" + bad_id)))
        missing_input = "# 题\n\n> 权威源：shot-prompt-design / N2D-P12-T05 → shot-prompt-design/references/video-prompt-template.md 的 N2D-P12-M05\n"
        self.assertTrue(any("输入来源" in issue for issue in artifact_provenance_issues(missing_input)))

    def test_configured_check_enforces_header_on_other_phase_artifacts(self):
        def phase_check():
            proc = base.run_cli("check", "--config", self.config, "--phase", "P10", "--workline", base.WL)
            return json.loads(proc.stdout)["result"]["checks"]
        checks = [c for c in phase_check() if c["id"] == "ARTIFACT_PROVENANCE_HEADER"]
        self.assertEqual(len(checks), 1)
        self.assertEqual(checks[0]["status"], "PASS")
        self.edit_document("p10-style", lambda text: "\n".join(
            line for line in text.splitlines() if not line.startswith("> 权威源") and not line.startswith("> 输入来源")))
        checks = [c for c in phase_check() if c["id"] == "ARTIFACT_PROVENANCE_HEADER"]
        self.assertEqual(checks[0]["status"], "FAIL")
        self.assertEqual(checks[0]["diagnostic"]["code"], "ARTIFACT_PROVENANCE_HEADER_INVALID")
        self.assertIn("p10-style", checks[0]["artifacts"])


class TypedProvenanceRequirementTests(unittest.TestCase):
    def test_every_artifact_category_requires_its_own_type_information(self):
        cases = [
            ("asset_inventory", "", "inventory"),
            ("style_baseline", "", "style"),
            ("asset_supplement", "P10-assets/a/scenes.md", "asset_prompt"),
            ("asset_supplement", "P10-assets/a/white-blocks.md", "white_block"),
            ("storyboard", "", "storyboard"),
            ("storyboard_panels", "", "panels"),
            ("professional_review", "", "review"),
            ("generation_segments", "", "video"),
            ("reference_plan", "", "wiring"),
            ("previs_prompt", "", "previs"),
            ("audio_editing_plan", "P13-audio-prompts/a/voice-profiles.md", "voice"),
            ("audio_editing_plan", "P13-audio-prompts/a/EP0001-audio.md", "unit_audio"),
            ("delivery_manifest", "", "delivery"),
            ("delivery_review", "", "delivery"),
        ]
        base = ("> 权威源：shot-prompt-design / N2D-P12-T05 → "
                "shot-prompt-design/references/video-prompt-template.md 的 N2D-P12-M05\n"
                "> 输入来源：storyboard-development SC000001 revision r1\n")
        for kind, path, category in cases:
            with self.subTest(category=category):
                typed = " ".join(group[0] for group in _TYPE_REQUIREMENTS[category])
                text = base + "> 类型信息：" + typed + "\n"
                self.assertEqual(artifact_provenance_issues("# 题\n\n" + text, kind, path), [])
                issues = artifact_provenance_issues("# 题\n\n" + base, kind, path)
                self.assertTrue(any("类型信息" in issue for issue in issues), issues)
                removed = artifact_provenance_issues("# 题\n\n" + base + "> 类型信息：范围 版本\n", kind, path)
                self.assertTrue(removed, (kind, category))

    def test_cli_check_rejects_missing_type_specific_information(self):
        case = ProvenanceHeaderGateTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.edit_document("p10-style", lambda text: "\n".join(
            line for line in text.splitlines() if not line.startswith("> 类型信息")))
        proc = base.run_cli("check", "--config", case.config, "--phase", "P10", "--workline", base.WL)
        out = json.loads(proc.stdout)
        check = next(c for c in out["result"]["checks"] if c["id"] == "ARTIFACT_PROVENANCE_HEADER")
        self.assertEqual(check["status"], "FAIL")
        self.assertIn("类型信息", check["diagnostic"]["detail"])


if __name__ == "__main__":
    unittest.main()
