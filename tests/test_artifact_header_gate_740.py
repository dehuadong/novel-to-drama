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
from production_provenance import artifact_provenance_issues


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
        self.edit_document("p10-style", lambda text: "\n".join(
            "> 类型信息：用户选定第二版水墨方案用于动画，无另行调整。" if line.startswith("> 类型信息") else line
            for line in text.splitlines()))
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
        from test_production_layout_v2 import authority
        cases = [
            ("asset_inventory", "", "第一场沿用旧桌，补画缺角的茶盏。"),
            ("style_baseline", "", "用户选定第七套写实方案第二版用于真人短剧，无例外。"),
            ("asset_supplement", "P10-assets/a/scenes.md", "按场景母版出图，山门见原文，石阶为补设，无外接图。"),
            ("asset_supplement", "P10-assets/a/white-blocks.md", "首镜有高差，沿用图1门洞位置，去掉木纹。"),
            ("storyboard", "", "导演叙事确定揭示顺序，摄影依图2第二版安排反打。"),
            ("storyboard_panels", "", "线稿分镜。首镜供人工看遮挡，无法判断语速，不送入模型。"),
            ("professional_review", "", "复看首镜第二版，视线与反打不接，交表演负责人改后重看。"),
            ("generation_segments", "", "第一段取首镜入门至回头，Seedance 2.5，横屏全能参考。"),
            ("reference_plan", "", "第一段从清单第二版取图1，仅限入门。"),
            ("previs_prompt", "", "首段首镜只供人工看构图，静帧看不出速度，不作视频参考。"),
            ("audio_editing_plan", "P13-audio-prompts/a/voice-profiles.md", "仅旁白，依原文和写实基调试声，尚无录音。"),
            ("audio_editing_plan", "P13-audio-prompts/a/UNIT-audio.md", "首段关门声随画生成，切出后补风声，无配乐，尚未试听。"),
            ("delivery_manifest", "", "第一集第二版已锁，文件与分镜已核，成片待看。"),
            ("delivery_review", "", "复查第一集第二版，清单齐全，镜间衔接合理，实片待验。"),
        ]
        for kind, path, description in cases:
            header = f"> 权威源：{authority(kind, path)}\n> 输入来源：剧本 SC000001 revision r1\n"
            line = "> 类型信息：" + description
            with self.subTest(kind=kind, path=path):
                self.assertEqual(artifact_provenance_issues(header + line, kind, path), [])
                for invalid in ("", "> 类型信息： ", "> 类型信息：待补", line + "\n" + line,
                                "```text\n" + line + "\n```"):
                    problems = artifact_provenance_issues(header + invalid, kind, path)
                    self.assertIn("类型信息", str(problems), (invalid, problems))

    def test_panel_paraphrases_do_not_supply_missing_evidence(self):
        from test_production_layout_v2 import authority
        kind = "storyboard_panels"
        source = "> 权威源：" + authority(kind) + "\n"
        inputs = "> 输入来源：剧本 SC000001 r1\n"
        for description in ("线稿分镜。供人工核对前后遮挡，静帧看不出快慢，不作视频参考。",
                            "线稿分镜。仅供人看谁挡住谁，不能判断速度，不传给模型。"):
            line = "> 类型信息：" + description
            text = source + inputs + line
            self.assertEqual(artifact_provenance_issues(text, kind), [])
            for bad, field in ((inputs + line, "权威源"), (source + line, "输入来源"),
                               (text + "\n@图片1", "资产引用"),
                               ("```text\n" + text + "\n```", "权威源")):
                self.assertIn(field, str(artifact_provenance_issues(bad, kind)))

    def test_prose_never_adds_professional_evidence(self):
        from test_production_layout_v2 import authority
        header = f"权威源：{authority('storyboard')}\n输入来源：剧本 r1\n类型信息："
        for prose in ("action", "导演 摄影 剧本 版本", "导演叙事安排揭示顺序。"):
            evidence = []
            self.assertEqual(artifact_provenance_issues(header + prose, "storyboard", evidence=evidence), [])
            self.assertEqual([claim["task"] for claim in evidence], ["N2D-P11-T01"])
            self.assertTrue(artifact_provenance_issues("输入来源：剧本 r1\n类型信息：" + prose, "storyboard"))

    def test_panel_coverage_cannot_override_registered_kind(self):
        from production_records import Error, _validate_typed_panel_records, panel_selection_kind
        kind = panel_selection_kind("panels/SC000001/line_art.md")
        self.assertEqual(kind, "line_art")
        refs = [{"kind": "shot", "id": "shot-1"}]
        coverage = {"selection_kind": kind, "scope_refs": refs}
        panel = {"selection_kind": kind, "panel_id": "p1", "source_refs": refs}
        records = [{"kind": "panel_coverage", "data": coverage},
                   {"kind": "panel", "id": "p1", "data": panel}]
        _validate_typed_panel_records(records, kind)
        for data, code in ((coverage, "PANEL_COVERAGE_KIND_MISMATCH"),
                           (panel, "PANEL_SELECTION_KIND_MISMATCH")):
            with self.subTest(code=code):
                data["selection_kind"] = "action_previs"
                with self.assertRaises(Error) as caught:
                    _validate_typed_panel_records(records, kind)
                self.assertEqual(caught.exception.code, code)
                data["selection_kind"] = kind
                _validate_typed_panel_records(records, kind)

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


class AuthorityResolutionTests(unittest.TestCase):
    video = "shot-prompt-design / N2D-P12-T05 → shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05"
    space = ("storyboard-development / N2D-P11-T02 → "
             "visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08")
    board = ("storyboard-development / N2D-P11-T01 → "
             "storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01")

    def verify(self, value, kind="video", extra="", **kwargs):
        info = "导演叙事确定揭示顺序。" if kind == "storyboard" else "第一段取首镜入门至回头。"
        text = f"# 场稿\n> 权威源：{value}\n> 输入来源：剧本 r1\n> 类型信息：{info}\n{extra}"
        return artifact_provenance_issues(text, kind, **kwargs)

    def test_every_entry_must_match_its_own_task_file_and_section(self):
        unrelated = ("shot-prompt-design / N2D-P12-T02 → "
                     "shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04")
        wrong = [self.video.replace("video-prompt-template", "invented"),
                 self.video.replace("M05", "M04"), unrelated,
                 self.video.replace("T05", "T02"), self.video.replace("shot-prompt", "storyboard", 1),
                 self.video + " invented.md", "N2D-P12-T05"]
        evidence = []
        issues = self.verify("；".join([self.video, *wrong]), evidence=evidence)
        self.assertEqual(len(issues), len(wrong))
        self.assertEqual(evidence[0]["role"], "primary")
        for n, bad in enumerate(wrong, 2):
            self.assertIn(f"#{n} L2", issues[n-2])
            self.assertIn(bad, issues[n-2])
        self.assertTrue(self.verify(unrelated))
        self.assertTrue(self.verify(self.video, extra="## 镜二\n> 本节权威源：" + wrong[0]))
        self.assertFalse(self.verify(self.video, extra="```text\n> 权威源：虚构\n```"))

    def test_conditional_cross_package_and_horizontal_binding(self):
        evidence = []
        self.assertIn("CONTEXT_REQUIRED", str(self.verify(self.space,"storyboard")))
        contexts = {"N2D-P11-T02":[{"complex_space":False}]}
        self.assertIn("CONDITION_NOT_MET", str(self.verify(self.space,"storyboard",contexts=contexts)))
        contexts["N2D-P11-T02"][0]["complex_space"] = True
        self.assertFalse(self.verify(self.space,"storyboard",contexts=contexts,evidence=evidence))
        self.assertEqual(evidence[0]["source"], "conditional")
        cross = ("storyboard-development / N2D-P11-T01 → "
                 "visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M01")
        dep = ("storyboard-development / N2D-P11-T01 → "
               "storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT")
        self.assertFalse(self.verify(cross+"；"+dep,"storyboard"))
        specialist = ("director-narrative-design / N2D-P11-DIR-T01 → "
                      "director-narrative-design/references/script-interpretation.md#N2D-P11-DIR-M01")
        self.assertTrue(self.verify(specialist,"storyboard"))
        self.assertTrue(self.verify(self.board+"；"+specialist,"storyboard"))
        self.assertFalse(self.verify(self.board+"；"+specialist,"storyboard",
                                     contexts={"N2D-P11-DIR-T01":[{}]}))

    def test_installed_move_missing_ambiguous_and_repaired_section(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            installed = Path(tmp)/"original"
            for name in ("storyboard-director","shot-prompt-design"):
                shutil.copytree(ROOT/".agents/skills"/name, installed/"skills"/name,
                                ignore=shutil.ignore_patterns("__pycache__"))
            def read():
                evidence = []
                return self.verify(self.video,installation=installed,evidence=evidence), evidence
            issues, original = read()
            self.assertEqual(issues, [])
            installed = installed.rename(Path(tmp)/"新安装")
            file = installed/"skills/shot-prompt-design/references/video-prompt-template.md"
            text = file.read_text(encoding="utf-8")
            for body,code in ((text.replace("N2D-P12-M05","N2D-REMOVED"),"ANCHOR_MISSING"),
                              (text+"\n## N2D-P12-M05\n","ANCHOR_AMBIGUOUS"),
                              ("# N2D-P12-M05\n","EMPTY_METHOD")):
                file.write_text(body,encoding="utf-8")
                self.assertIn(code,str(read()[0]))
            file.unlink()
            self.assertIn("RESOURCE_PATH_INVALID",str(read()[0]))
            file.write_text(text,encoding="utf-8")
            self.assertEqual(read(),([], original))

    def test_registered_video_and_stage_reject_same_second_claim_then_recover(self):
        case = ProvenanceHeaderGateTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        from production_validation import validate_configured
        def check():
            result = validate_configured(case.config, "production", "P12", base.WL)
            return next(c for c in result["checks"] if c["id"]=="ARTIFACT_PROVENANCE_HEADER")
        bad = "；"+self.video.replace("video-prompt-template","ghost")
        case.edit_document("p12-video", lambda s:s.replace("§N2D-P12-M05","§N2D-P12-M05"+bad,1))
        before = {p:p.read_bytes() for p in case.root.rglob("*") if p.is_file()}
        result = case.compile_video()
        self.assertEqual(result.returncode,1)
        self.assertIn("#2 L",result.stdout)
        failure = check()
        self.assertEqual(failure["status"],"FAIL")
        finding = failure["diagnostic"]["evidence"][0]
        self.assertEqual(finding["artifact_id"],"p12-video")
        self.assertEqual(finding["claims"][1]["error"],"METHOD_LOCATION_MISMATCH")
        self.assertEqual(before,{p:p.read_bytes() for p in case.root.rglob("*") if p.is_file()})
        case.edit_document("p12-video", lambda s:s.replace(bad,""))
        self.assertEqual(case.compile_video().returncode,0)
        self.assertEqual(check()["status"],"PASS")

    def test_actual_task_replay_uses_bound_context_and_records_consumption(self):
        from test_task_contract import fixture
        from production_contract import execute
        from production_validation import validate_configured
        from test_p12_deliverable_contract import _mutate_pair
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config,wl,uid = fixture(root)
            state_path = root/"production-state.json"
            state = json.loads(state_path.read_text())
            art = next(a for a in state["artifacts"] if a["kind"]=="storyboard")
            body = (root/art["path"]).read_text()
            _mutate_pair(root,art,md_text=body.replace(self.board,self.space))
            state_path.write_text(json.dumps(state))
            def check():
                result = validate_configured(config,"production","P11",wl)
                return next(c for c in result["checks"] if c["id"]=="ARTIFACT_PROVENANCE_HEADER")
            self.assertEqual(check()["status"],"UNVERIFIED")
            job = dict(budget=dict(limit=500000,reserve=100,output=200),speakers=[],
                       context=dict(complex_space=False),objects=[dict(id="BOARD",kind="storyboard",basis="茶棚站位")])
            args = (config,wl,uid,"N2D-P11-T02",None,job)
            before = state_path.read_bytes()
            self.assertEqual(execute(*args)["provenance"]["status"],"FAIL")
            self.assertEqual(state_path.read_bytes(),before)
            job["context"]["complex_space"] = True
            result = execute(*args)
            claim = result["provenance"]["evidence"][0]["claims"][0]
            method = next(m for m in result["methods"] if m["anchor"]=="N2D-P10-M08")
            self.assertEqual((claim["revision"],claim["source"]),(method["revision"],"conditional"))
            execute(*args,apply=True,preview_id=result["preview_id"])
            gate = check()
            self.assertEqual(gate["status"],"PASS",gate)
            self.assertEqual(gate["evidence"][0]["targets"][0]["record_id"],"BOARD")
            self.assertEqual(state_path.read_bytes(),before)


    def test_same_condition_separate_returns_after_switch(self):
        import audit_contract as audit
        from production_contract import import_facts
        tid = "N2D-P11-DIR-T01"
        def receipt(instance):
            obj = dict(id="scene", kind="storyboard", instance_id=instance,
                       revision="r2", basis="逐镜", definition_version="v1",
                       returns=[dict(shot_id="镜1", field="表演", excerpt=instance)])
            return f"\n### {tid} · 复验 · UNVERIFIED · t\n复算输入 · " + json.dumps(
                dict(context={}, objects=[obj], budget=dict(limit=20))) + "\n"
        facts, _, issues = import_facts(receipt("甲")+receipt("乙"), {tid}, [])
        self.assertFalse(issues)
        jobs = audit.replay_requests("", {tid}, facts=facts)
        self.assertEqual({j["objects"][0]["returns"][0]["excerpt"] for j in jobs.values()}, {"甲","乙"})

    def test_wrong_unit_cannot_supply_context_or_horizontal_call(self):
        from test_production_audit import AuditTests, audit, save, read
        from test_p12_deliverable_contract import _mutate_pair
        case = AuditTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.complete()
        case.join(case.cross)
        path = case.root/"production-state.json"
        state = read(path)
        board = next(a for a in state["artifacts"] if a["kind"]=="storyboard" and "EP0002/" in a["path"])
        body = (case.root/board["path"]).read_text()
        # Only the first episode selected complex space. The other episode must fail independently.
        case.first.write_text(case.first.read_text().replace('"complex_space": false','"complex_space": true'))
        case.second.write_text(case.second.read_text().replace('"complex_space": true','"complex_space": false'))
        _mutate_pair(case.root,board,md_text=body.replace(self.board,self.space))
        save(path,state)
        def review():
            return audit.audit(case.path,phase="P11")["reports"]
        first,second = review()
        self.assertNotIn("ARTIFACT_PROVENANCE_HEADER",str(first["issues"]))
        self.assertIn("CONDITION_NOT_MET",str(second["issues"]))
        case.second.write_text(case.second.read_text().replace('"complex_space": false','"complex_space": true'))
        first,second = review()
        self.assertNotIn("ARTIFACT_PROVENANCE_HEADER",str(second["issues"]))
        found = next(a for a in second["provenance"] if a["artifact_id"]==board["artifact_id"])
        self.assertEqual(found["claims"][0]["anchor"],"N2D-P10-M08")
        self.assertEqual(found["sha256"],board["sha256"])
        specialist = ("director-narrative-design / N2D-P11-DIR-T01 → "
                      "director-narrative-design/references/script-interpretation.md#N2D-P11-DIR-M01")
        _mutate_pair(case.root,board,md_text=body.replace(self.board,self.board+"；"+specialist))
        save(path,state)
        keys = ("perspective", "audience_information", "dramatic_beats", "audience_tension",
                "narrative_time_space", "visual_rhetoric", "genre_medium", "vo_os")
        job = dict(context=dict.fromkeys(keys,False),speakers=[],budget=dict(limit=500000,reserve=100,output=100),
                   objects=[dict(id=found["targets"][0]["record_id"],kind="storyboard",basis="视角落点")])
        receipt = "\n### N2D-P11-DIR-T01 · 复验 · UNVERIFIED · t\n复算输入 · "+json.dumps(job)+"\n"
        original = case.first.read_text()
        case.first.write_text(original+receipt)
        self.assertIn("horizontal call not bound",str(review()[1]["issues"]))
        case.first.write_text(original)
        case.second.write_text(case.second.read_text()+receipt)
        second = review()[1]
        self.assertNotIn("ARTIFACT_PROVENANCE_HEADER",str(second["issues"]))
        matched = next(a for a in second["provenance"] if a["artifact_id"]==board["artifact_id"])
        self.assertEqual(matched["claims"][1]["role"],"collaboration")

    def test_ordinary_and_staged_acceptance_recheck_the_original_document(self):
        from test_i03_end_to_end import SourceCoverageTests
        from test_p12_deliverable_contract import _mutate_pair
        case = SourceCoverageTests()
        self.addCleanup(case.doCleanups)
        case.project()
        art = next(a for a in case.state["artifacts"] if a["kind"]=="style_baseline")
        body = (case.root/art["path"]).read_text()
        wrong = "visual-asset-prompt-design / N2D-P10-T01 → visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M01"
        _mutate_pair(case.root,art,md_text=body.replace("N2D-P10-M09","N2D-P10-M09；"+wrong,1))
        case.save()
        before = case.path.read_bytes()
        for staged in (False,True):
            code,result = case.candidate(10,staged,apply=True)
            self.assertEqual(code,1)
            self.assertIn("ARTIFACT_PROVENANCE_HEADER",str(result))
            self.assertEqual(case.path.read_bytes(),before)
        _mutate_pair(case.root,art,md_text=body)
        case.save()
        self.assertEqual(case.candidate(10,True,apply=True)[0],0)


if __name__ == "__main__":
    unittest.main()
