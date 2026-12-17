import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_state import initialize
from production_validation import validate_configured


class ConfiguredValidationTests(unittest.TestCase):
    def test_production_without_frontend(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / "script.txt"
            script.write_text("script")
            config = root / "production-project.json"
            data = {'schema_version': 2, 'production_project_id': 'x', 'title': 'x', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14'], 'authorization_note':'test authorization'}, 'script_input': {'path':'script.txt','revision':'1','scope':'all','external_read_only':False}, 'production_spec': {'format': 'short'}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}
            initialize(config, data, apply=True)
            result = validate_configured(config, "production", "P10")
            self.assertTrue(all(c["status"] == "PASS" for c in result["checks"]))
            self.assertFalse((root / "00-project").exists())
            result = validate_configured(config, "production", "P11", "one")
            self.assertIn("FAIL", [c["status"] for c in result["checks"]])

    def test_complete_production_upstream_without_p9(self):
        from test_n2d_p12_integration import P10P11P12IntegrationTests,ref
        from test_production_layout_v2 import pair,rec,digest
        fixture=P10P11P12IntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        root,config=fixture.root,fixture.config
        data=json.loads(config.read_text())
        data["scope"].update(authorization_note="test authorization")
        data["production_spec"]={"format":"short"}
        config.write_text(json.dumps(data))
        state_path=root/"production-state.json"
        state=json.loads(state_path.read_text())
        state["artifacts"]=[a for a in state["artifacts"] if a["workline"]=="line-a"]
        script_ref={"scope":{"project":"demo"},"artifact_id":"script-input","record_id":"SCRIPT",
            "revision":"script-r1","sha256":digest(root/"script.md")}
        sr=ref("style","r1","STYLE")
        state["artifacts"].extend([
            pair(root,"P10","style_baseline","style","style.md",[rec("STYLE","style",{"style_ref":{},"slot_decisions":[]})]),
            pair(root,"P12","previs_prompt","previs","SC000001-previs.md",[rec("PREVIS","previs_prompt",{
                "segment_ref":ref("p12-segments","segment-r1","SEG000001"),"panels":[],"style_ref":sr})]),
            pair(root,"P13","audio_editing_plan","voices","voice-profiles.md",[rec("SOUNDSCAPE","soundscape",{
                "style_ref":sr,"palette_locator":{"heading":"SOUNDSCAPE","block":1}})]),
            pair(root,"P13","audio_editing_plan","audio","SC000001-audio.md",[rec("SOUND","sound_event",{
                "owner":"post","source_ref":"SC000001-SH0001","interval":{"domain":"segment","start_ms":0,"end_ms":1000}})])])
        for p in state["phases"]:
            if p["phase"]!="P14":
                p.update(lifecycle="accepted",review_status="accepted")
        state_path.write_text(json.dumps(state))
        result=validate_configured(config,"production","P14","line-a")
        self.assertTrue(all(c["status"]=="PASS" for c in result["checks"]),result)
        self.assertFalse((root/"00-project").exists())
        # Same registered machine record supplies selector and version checks.
        board=next(a for a in state["artifacts"] if a["artifact_id"]=="p11-storyboard")
        entries=json.loads((root/board["record_path"]).read_text())["records"]
        entries[0]["uses"]=[dict(ref("style","r1","STYLE"),selector="style")]
        board.update(pair(root,"P11","storyboard","p11-storyboard","SC000001.md",entries,revision="story-r2"))
        state_path.write_text(json.dumps(state))
        result=validate_configured(config,"production","P14","line-a")
        self.assertIn("UNVERIFIED",[c["status"] for c in result["checks"]])
        entries[0]["uses"][0]["revision"]="wrong"
        board.update(pair(root,"P11","storyboard","p11-storyboard","SC000001.md",entries,revision="story-r2"))
        state_path.write_text(json.dumps(state))
        result=validate_configured(config,"production","P14","line-a")
        self.assertIn("FAIL",[c["status"] for c in result["checks"]])
