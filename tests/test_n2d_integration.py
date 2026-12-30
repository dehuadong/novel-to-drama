"""Synthetic end-to-end acceptance for the shared P10-P14 production index."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_record(root, filename, artifact_id, artifact_kind, revision, rows):
    lines = []
    for row in rows:
        lines.extend([f"<!-- N2D-RECORD: {row['id']} -->", "", "```json",
                      json.dumps(row, ensure_ascii=False), "```", ""])
    (root / filename).write_text("\n".join(lines), encoding="utf-8")
    return {"artifact_id": artifact_id, "kind": artifact_kind, "path": filename,
            "revision": revision, "workline": "line-a"}


def indexed_row(ident, kind, **payload):
    return {"id": ident, "kind": kind, **payload}


class ProductionPipelineE2ETests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8")

    def test_script_to_p14_package_through_shared_index(self):
        for external in (False, True):
            with self.subTest(external=external):
                self.run_pipeline(external)

    def run_pipeline(self, external):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "production"
            root.mkdir()
            script = (base if external else root) / "script.md"
            script.write_text("甲在茶室放下瓷杯。\n甲内心声：“请坐。”", encoding="utf-8", newline="\n")
            config = root / "production-project.json"
            init_input = root / "p0-init.json"
            init_input.write_text(json.dumps({
                "schema_version": 2, "production_project_id": "demo", "title": "Synthetic pipeline",
                "production_root": ".", "state_file": "production-state.json",
                "scope": {"enabled_phases": ["P10","P11","P12","P13","P14"],
                          "authorization_note": "test authorization"},
                "script_input": {"path": str(script), "revision": "script-r1", "external_read_only": external, "scope": "all"},
                "production_spec": {"format": "prompt", "aspect_ratio": "9:16", "medium": "live_action"}, "output_paths": {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records",
            }, ensure_ascii=False), encoding="utf-8")
            initialized = self.run_cli("init", "--config", config, 
                                       "--input", init_input, "--apply")
            self.assertEqual(initialized.returncode, 0, initialized.stdout + initialized.stderr)
            self.assertTrue((root / "production-state.json").is_file())
            self.assertTrue(config.is_file())
            self.assertFalse((root / "00-project").exists())

            # The historical pipeline below has a production panel and no director plan.
            self.assertEqual(json.loads(config.read_text())["production_spec"]["planning_contract"],
                             "director_segments_v1")
            config.write_bytes(init_input.read_bytes())
            from test_n2d_p12_integration import P10P11P12IntegrationTests,ref
            from test_production_layout_v2 import pair,rec
            import shutil
            fixture=P10P11P12IntegrationTests()
            fixture.setUp()
            self.addCleanup(fixture.doCleanups)
            stage=base/"staging";stage.mkdir()
            artifacts=[]
            for artifact in fixture.artifacts:
                if artifact["workline"]!="line-a":
                    continue
                artifacts.append(dict(artifact))
                for key in ("path","record_path"):
                    path=stage/artifact[key]
                    path.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(fixture.root/artifact[key],path)
            script_ref={"scope":{"project":"demo"},"artifact_id":"script-input","revision":"script-r1",
                "record_id":"SCRIPT","sha256":digest(script)}
            voice_ref=ref("voices","r1","VOICE1")
            sound_ref=ref("audio","r1","SOUND1")
            from test_p11_panel_delivery_files import production_pair
            from test_p12_deliverable_contract import _mutate_pair
            board = next(a for a in artifacts if a["kind"] == "storyboard")
            wiring = next(a for a in artifacts if a["kind"] == "reference_plan")
            plan = json.loads((stage/board["record_path"]).read_text())["records"][0]["data"]["segment_plan"]
            _mutate_pair(stage,board,lambda obj:obj["records"][0]["data"].update(
                story_deduction=dict(trigger="非触发",reason="单人放杯，无关系转折")))
            plan[0]["spans"][0].pop("handoff")  # handoff stays on the source plan, outside the cell key
            sheet = production_pair(stage,plan,["甲面向西窗，放下杯子后松手抬眼"])
            _mutate_pair(stage,sheet,md_text=(stage/sheet["path"]).read_text().replace(
                "图2甲与图4茶杯","图1甲与唯一瓷杯"))
            link=dict(panel_ref=ref("grids","r1","GRID-1"),span_id="SP1",local_shot_number=1,duty="甲放杯松手")
            _mutate_pair(stage,wiring,lambda obj:obj["records"][0]["data"].update(panel_map=[link]),
                (stage/wiring["path"]).read_text()+"\n逐格承接｜SEG000001｜放杯｜第1格｜镜头1｜甲放杯松手｜无图\n")
            from test_n2d_audio import add_post_line
            add_post_line(stage, artifacts, voice_ref)
            artifacts += [sheet,
                pair(stage,"P13","audio_editing_plan","voices","voice-profiles.md",[rec("VOICE1","voice_profile",{
                    "speaker_id":"甲","speaker_kind":"character","character_ref":ref("p10-assets","asset-r1","CHAR-PARENT"),
                    "script_ref":script_ref,"voice_state":"baseline","audio_refs":[],"description_locator":{"heading":"VOICE1","block":1},
                    "lock_locator":{"heading":"VOICE1","block":1}})],prompt_text={"VOICE1":"甲声线温和低沉"}),
                pair(stage,"P13","audio_editing_plan","audio","SC000001-audio.md",[
                    rec("SOUND1","sound_event",{"owner":"post","source_ref":"SC000001-SH0001",
                         "interval":{"domain":"segment","start_ms":0,"end_ms":6000}}),
                    rec("UTT1","utterance",{"sound_event_ref":ref("p12-segments","segment-r1","POST-LINE"),"speaker_ref":voice_ref,"voice_profile_ref":voice_ref,
                         "script_ref":script_ref,"original_text":"请坐。","interval":{"domain":"segment","start_ms":0,"end_ms":1000},
                         "performance_locator":{"heading":"UTT1","block":1}}),
                    rec("EDIT1","edit_link",{"sound_event_ref":sound_ref,"from_span":"S1","to_span":"S2"})],
                    prompt_text={"UTT1":"温和平静地说。\n朗读原文：请坐。","SOUND1":"室内环境底噪","EDIT1":"环境声连续"})]
            chosen=[("p10-assets","CHAR-001","asset"),("p11-storyboard","BOARD-001","board"),
                ("grids","GRID-1","panel"),("p12-segments","SEG000001","video"),("p12-reference-plan","REFPLAN-001","wiring"),
                ("p12-previs","PREVIS-SEG000001","previs"),("voices","VOICE1","voice"),("audio","UTT1","dialogue"),
                ("audio","SOUND1","sound"),("audio","EDIT1","edit")]
            refs=[script_ref]; targets=["script"]
            for aid,rid,target in chosen:
                artifact=next(a for a in artifacts if a["artifact_id"]==aid)
                refs.append({**ref(aid,artifact["revision"],rid),"sha256":artifact["sha256"]})
                targets.append(target)
            artifacts.append(pair(stage,"P14","delivery_manifest","delivery","delivery.md",[rec("MANIFEST","delivery_manifest",
                {"unit_ids":["SC000001"],"artifact_refs":refs,"coverage":{"expected_target_ids":targets,
                "target_map":{t:[r] for t,r in zip(targets,refs)}},"unverified_items":[]})],
                prompt_text={"MANIFEST":"交付索引：依次引用剧本、人物图、分镜、视频、接线、预演及声音。"}))
            state_path=root/"production-state.json"
            state=json.loads(state_path.read_text())
            from test_production_acceptance_gates_728 import user_decision
            state["decisions"] = [user_decision("FRAME", "production_requirements",
                                                {"aspect_ratio": "9:16", "medium": "live_action"},
                                                {"project": "demo"})]
            state["decisions"].append(user_decision("D","storyboard_artifact",
                dict(storyboard_artifact=True,basis="user_confirmed",selections=[dict(selection_kind="production",
                     scope_refs=[dict(kind="shot",id="SC000001-SH0001")])]),
                dict(project="demo",workline="line-a",phase="P11")))
            from p14_review_fixture import bind_navigation
            bind_navigation(stage, artifacts, artifacts[-1])
            state.update(current_phase="P14",artifacts=artifacts)
            request=base/"publish.json";request.write_text(json.dumps(state))
            publish=self.run_cli("update-state","--config",config,"--input",request,"--staging-dir",stage,"--apply")
            self.assertEqual(publish.returncode,0,publish.stdout+publish.stderr)
            context=self.run_cli("project","context","--config",config,"--workline","line-a")
            self.assertEqual(context.returncode,0,context.stdout+context.stderr)
            self.assertEqual(json.loads(context.stdout)["result"]["script"]["sha256"],digest(script))
            self.assertFalse((root/"05-screenplay-development").exists())
            protected={p:p.read_bytes() for p in [config,state_path,script,
                *[root/a[k] for a in artifacts for k in ("path","record_path")]]}
            def compile_request(kind,artifact,ident):
                run=self.run_cli("compile",kind,"--config",config,"--workline","line-a","--artifact",artifact,"--record",ident)
                self.assertEqual(run.returncode,0,run.stdout+run.stderr)
                return json.loads(run.stdout)
            image=compile_request("image","p10-assets","CHAR-001")
            preview=compile_request("preview","grids","GRID-1")
            video=compile_request("video","p12-segments","SEG000001")
            audio=compile_request("audio","audio","UTT1")
            package=compile_request("package","delivery","MANIFEST")
            self.assertIn("请坐。",audio["result"]["prompt"])
            self.assertEqual(video["result"]["p12_contract"]["panel_feed"]["trace"][0]["panel_ref"],link["panel_ref"])
            self.assertEqual(video["result"]["cross_stage"]["status"],"OK")
            self.assertEqual(package["coverage"]["covered"],len(targets))
            for prompt in (image,preview,video,audio):
                self.assertNotIn(prompt["result"]["prompt"],package["result"]["prompt"])
            self.assertEqual(package["result"]["acceptance_status"],"NOT_ACCEPTED")
            self.assertEqual(package["result"]["semantic_status"],"NEEDS_REVIEW")
            for p,original in protected.items():
                self.assertEqual(p.read_bytes(),original,str(p))


if __name__ == "__main__":
    unittest.main()
