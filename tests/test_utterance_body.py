"""Exercise physical post-voice blocks through installed and registered paths."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path

import test_task_contract as tasks
from test_p12_deliverable_contract import _mutate_pair, ref
from production_compile import compile_registered, registered_readings, offline_files
from production_project import records
from production_state import ConfigError
from production_validation import audio_release_checks


class ReadingTests(unittest.TestCase):
    def setUp(self):
        self.t = tasks.TaskContract()
        self.addCleanup(self.t.doCleanups)
        self.t.setUp()
        self.root = self.t.root
        self.config, self.wl, _ = self.t.args
        self.state = json.loads(self.t.path.read_text())
        self.art = next(a for a in self.state["artifacts"] if a["artifact_id"] == "p13-audio")
        self.original = (self.root/self.art["record_path"]).read_text()
        self.text = (self.root/self.art["path"]).read_text()
        self.label = "朗读原文：账册不能给他看。"

    def change(self, replacement, **fields):
        def edit(doc):
            doc["records"][0]["data"].update(fields)
        _mutate_pair(self.root, self.art, edit, self.text.replace(self.label, replacement))
        manifest = next(a for a in self.state["artifacts"] if a["artifact_id"] == "p14-delivery")
        def refresh(obj):
            if isinstance(obj, dict):
                if obj.get("artifact_id") == "p13-audio" and "sha256" in obj:
                    obj["sha256"] = self.art["sha256"]
                for v in obj.values():
                    refresh(v)
            elif isinstance(obj, list):
                for v in obj:
                    refresh(v)
        _mutate_pair(self.root, manifest, refresh)
        self.t.path.write_text(json.dumps(self.state))

    def single(self):
        return compile_registered("audio", self.config, self.wl, "p13-audio", "AUD-OS-1")[0]

    def package(self):
        return compile_registered("package", self.config, self.wl, "p14-delivery", "DELIVERY")[0]

    def offline(self):
        _, _, rows, _ = records(self.config, self.wl)
        return offline_files(self.config, self.wl, self.state, rows, ["AUD-OS-1"])

    def stage(self):
        return audio_release_checks(self.config, json.loads(self.config.read_text()), self.wl, "P13")[0]

    def test_registered_reading(self):
        baseline = self.single()
        proof = baseline["reading_evidence"]
        self.assertEqual((proof["event"], proof["source"]["first_line"]), ("SE-S03", 4))
        self.assertEqual(self.stage()["readings"]["AUD-OS-1"], proof)
        self.assertIn(self.label, json.dumps(self.package(), ensure_ascii=False))
        self.change("演法：账册不能给他看。\n朗读原文：账册给他看。")
        before = {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        for entry in (self.single, self.package, self.offline):
            with self.assertRaises(ConfigError) as caught:
                entry()
            self.assertEqual(caught.exception.diagnostic["field"], "reading_body")
        failed = self.stage()
        self.assertEqual(failed["id"], "P13-UTTERANCE-BODY")
        self.assertEqual(failed["diagnostic"]["evidence"]["event"], "SE-S03")
        report = tasks.audit.audit(*self.t.args, "P13")
        self.assertIn("P13_UTTERANCE_BODY_INVALID", str(report))
        self.assertEqual(before, {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.change(self.label)
        self.assertEqual(self.single()["prompt"], baseline["prompt"])
        self.assertEqual(self.stage()["status"], "PASS")
        self.assertEqual(self.offline()["0001.txt"], baseline["prompt"])
        self.assertEqual(self.t.run_task("N2D-P13-T02", self.t.job)["objects"][0]["status"], "CHECKED")
        self.assertIn(self.label, json.dumps(self.package(), ensure_ascii=False))

    def test_bad_boundary_and_event(self):
        for value in ("演法：账册不能给他看。", "朗读原文：", self.label+" ", self.label+"\n"+self.label,
                      self.label+"账册不能给他看。", self.label[:-1], self.label+"\n停顿"):
            with self.subTest(value=value), self.assertRaises(ConfigError):
                self.change(value)
                self.single()
        for update in (dict(speaker_ref=ref("p13-voice", "VOICE-CHAR-1")),
                       dict(voice_profile_ref=ref("p13-voice", "VOICE-CHAR-1")),
                       dict(sound_event_ref=ref("p12-video", "SE-S01")),
                       dict(performance_locator=dict(heading="CUE-001｜片尾余疑", block=1)),
                       dict(interval=dict(domain="segment", start_ms=7801, end_ms=9600))):
            self.change(self.label, **update)
            with self.assertRaises(ConfigError):
                self.single()
            self.change(self.label, **json.loads(self.original)["records"][0]["data"])

    def test_declared_voice_and_stale_script(self):
        clean = self.text
        self.text = clean.replace("固定声线锁（VOICE-CHAR-2）：", "固定声线锁（VOICE-CHAR-1）：")
        self.change(self.label)
        with self.assertRaises(ConfigError) as caught:
            self.single()
        self.assertEqual(caught.exception.diagnostic["field"], "voice_lock")
        self.text = clean
        self.change("表演：听见林晚的声音后收住话头。\n"+self.label)
        self.assertEqual(self.single()["reading_evidence"]["event"], "SE-S03")
        script = self.root/"script.md"
        original = script.read_bytes()
        script.write_bytes(original.replace("账册".encode(), "书信".encode()))
        with self.assertRaises(ConfigError) as caught:
            self.single()
        self.assertEqual(caught.exception.code, "STALE_REFERENCE")
        script.write_bytes(original)
        self.assertIn(self.label, self.single()["prompt"])

    def test_installed_cli(self):
        skills = Path(__file__).resolve().parents[1]/".agents/skills"
        target = self.root/"isolated"
        shutil.copytree(skills, target, ignore=shutil.ignore_patterns("__pycache__"))
        def run():
            return subprocess.run([sys.executable, str(target/"storyboard-director/scripts/production.py"),
                "compile", "audio", "--config", str(self.config), "--workline", self.wl,
                "--artifact", "p13-audio", "--record", "AUD-OS-1"], cwd=self.root,
                env=dict(os.environ, PYTHONPATH="", N2D_REPOSITORY_ROOT=str(self.root)), capture_output=True, text=True)
        self.change("表演：稍放慢，保留气口。\n"+self.label)
        result = run()
        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
        self.assertEqual(json.loads(result.stdout)["result"]["prompt"], self.single()["prompt"])
        self.change(self.label[:-1])
        result = run()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("P13-UTTERANCE-BODY", result.stdout)

    def test_two_speakers_repeat_multiline_and_silence(self):
        data, root, rows, _ = records(self.config, self.wl)
        rows = [r for r in rows if r["kind"] in ("voice_profile","generation_segment","sound_event","utterance")]
        by_id = {r["id"]:r for r in rows}
        post = by_id["AUD-OS-1"]
        scope = post["scope"]
        original = "等等， 等等。\n别走。"
        script = "".join(name+"内心声：“"+original+"”\n" for name in ("林晚","周砚","周砚"))
        raw = script.encode()
        (root/data["script_input"]["path"]).write_bytes(raw)
        sha = hashlib.sha256(raw).hexdigest()
        self.state["script_input"]["sha256"] = sha
        blocks = []
        for i in range(3):
            event = by_id["SE-S0"+str(i+1)]
            event["payload"].update(owner="post", category="os", original_text=original)
            row = deepcopy(post) if i < 2 else post
            if i < 2:
                rows.append(row)
            row["id"] = f"LINE-{i}"
            locator = dict(heading=row["id"], block=1)
            row["source_locator"]["locator"] = locator
            voice = event["payload"]["voice_profile_ref"]
            row["payload"].update(performance_locator=locator, voice_profile_ref=voice, speaker_ref=voice,
                interval=event["payload"]["interval"], original_text=original,
                sound_event_ref=ref("p12-video", event["id"]))
            row["payload"]["script_ref"]["sha256"] = sha
            prefix = "演法：放慢。\n朗读原文：\n" if i else ""
            blocks.append("## "+row["id"]+"\n```text\n"+prefix+original+"\n```\n")
        def read(text):
            raw = text.replace("\n","\r\n").encode()
            (root/self.art["path"]).write_bytes(raw)
            for r in rows:
                if r["kind"] == "utterance":
                    r["version"]["sha256"] = hashlib.sha256(raw).hexdigest()
            return registered_readings(root, data, self.state, rows, scope)
        clean = "".join(blocks)
        result = read(clean)
        self.assertEqual([v["evidence"]["source"]["speaker"] for v in result.values()], ["林晚","周砚","周砚"])
        for wrong in ("等等，等等。\n别走。", original.replace("\n",""), "等等。\n别走。"):
            with self.assertRaises(ConfigError):
                read(clean.replace(original, wrong, 1))
        post["payload"]["speaker_ref"] = ref("p13-voice","VOICE-CHAR-1")
        with self.assertRaises(ConfigError):
            read(clean)
        rows = [r for r in rows if r["kind"] != "utterance"]
        for r in rows:
            if r["kind"] == "sound_event":
                r["payload"]["owner"] = "generation"
        self.assertEqual(read(""), {})
        self.assertEqual(registered_readings(root, data, self.state, [], scope), {})


    def test_acceptance_never_publishes_wrong_block(self):
        import test_i03_end_to_end as chain
        fixture = chain.SourceCoverageTests()
        self.addCleanup(fixture.doCleanups)
        fixture.project()
        for phase in (10, 11, 12):
            self.assertEqual(fixture.candidate(phase, apply=True)[0], 0)
        fixture.state = json.loads(fixture.path.read_text())
        audio = next(a for a in fixture.state["artifacts"] if a["artifact_id"] == "p13-audio")
        text = (fixture.root/audio["path"]).read_text()
        _mutate_pair(fixture.root, audio, md_text=text.replace(self.label, "朗读原文：错句。"))
        fixture.save()
        before = fixture.path.read_bytes()
        for staged in (False, True):
            code, result = fixture.candidate(13, staged, True)
            self.assertEqual(code, 1)
            self.assertIn("P13-UTTERANCE-BODY", str(result))
            self.assertEqual(before, fixture.path.read_bytes())
        _mutate_pair(fixture.root, audio, md_text=text)
        fixture.save()
        self.assertEqual(fixture.candidate(13, True, True)[0], 0)
