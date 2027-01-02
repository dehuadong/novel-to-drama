"""I03 full-chain continuation for the original controlled 文戏 fixture (P13 post audio + P14 delivery)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from test_p12_deliverable_contract import (ROOT as _ROOT, build, build_white, ref, script_ref,
    make_record, write_pair, digest_text, WL)

FENCE = chr(96) * 3


def audio_md():
    return (
        "# P13 后期声音 · SC000001\n\n"
        "## 声音策略与生成/后期归属表\n\n"
        "单位 SC000001 的情绪曲线：等待—迟疑—隐瞒。人声清晰优先；雨声底声连续而克制，不新增画内发声。"
        "P12 生成的两句画内对白保留，不重复配音；AUD-OS-1 为 P12 声明的后期内心声，"
        "只在原 7.8—9.6 秒合成，不配口型；片尾仅一气口式的克制低弦，无歌词。\n\n"
        + FENCE + "text\n" + "雨声连续；林晚与周砚的画内对白由 P12 生成，P13 保留；"
        "周砚内心声 owner=post，保留后期；无其他后期环境音任务。\n" + FENCE + "\n\n"
        "## AUD-OS-1｜周砚内心声\n\n"
        "段镜：SC000001-SH0002，7.8—9.6 秒；P12 已声明 owner=post。"
        "固定声线：VOICE-CHAR-2 周砚的固定声线锁（版本 r1）。"
        "说给周砚自己听，压住音量，句尾短收，停顿在“账册”后；7 个发音字 / 1.8 秒，按每秒 4.5 字估读约 1.56 秒，短停 0.2 秒，未实测。"
        "声学距离近场、贴耳但不贴嘴，无画内口型，闭口。\n\n"
        + FENCE + "text\n"
        + "周砚固定声线锁（VOICE-CHAR-2）：成年男中低音，音色沉稳略带哑质感，胸腔共鸣充足，普通话清晰，短句收束利落。\n"
        + "表演：压低声量，像在心里迅速截住一个念头；“账册”后短停，“不能给他看”逐字压低，语速 4.5字/秒，句末收干。\n"
        + "朗读原文：账册不能给他看。\n"
        + FENCE + "\n\n"
        "## AUD-MUSIC-EVENT｜片尾低弦\n\n"
        "非剧情后期配乐，仅片尾 0.4 秒收束，留白优先，不盖住雨声。\n\n"
        "## CUE-001｜片尾余疑\n\n"
        "CUE-001｜UNIT SC000001 / SC000001-SH0002 尾部｜00:09.600—00:10.000（估算）｜"
        "收住悬念，不解释剧情｜单支低音弦乐泛音，无鼓无人声｜缓起、短收、尾音留空｜"
        "片尾淡入，不到对白｜避让内心声 7.8—9.6 秒，音量只作空气感｜来源策略：原创提示词。\n\n"
        + FENCE + "text\n"
        + "片尾约 0.4 秒的原创悬念配乐：单一低音弦乐泛音从 9.6 秒极轻淡入，无人声无歌词，"
        "不模仿具体歌曲或影视配乐；在 10 秒处收束，留出雨声和室内余响，不遮盖对白或脚步。\n"
        + FENCE + "\n\n"
        "检索中文：悬疑留白、低音弦乐、无鼓、无人声。检索英文：tense minimalist low string drone, no drums, instrumental. "
        "筛选：尾部可截取 0.4 秒短音、纯音乐、无人声、授权待确认。\n\n"
        "## 声音剪辑、声桥与混音\n\n"
        "雨声底声从镜 1 延续到镜 2，切点不重置；周砚内心声在 7.8—9.6 秒后期加入，不要求 P12 生成；"
        "CUE-001 在 9.6 秒淡入至片尾收束，避让对白与内心声。J/L-cut 只作用于声音，不改 P11 画面切点；"
        "未实测响度。\n\n"
        "## AUD-EDIT-1\n\n"
        "雨声底声跨切点延续；片尾低弦在 9.6 秒进入，不对白切点改动作。\n\n"
        "## 声音验收及未验证事项\n\n"
        "原对白两句逐字保留并由 P12 生成，声线锁与 VOICE-CHAR-2 一致；AUD-OS-1 原文逐字保留且不配口型。"
        "无重复生成对白；CUE-001 有明确入出及原创提示词；版权状态 unknown；未生成音频、未实际听审，"
        "听觉与混音效果全部未验证。\n"
    )


def augment(root, state, *, first_only=False):
    audio_records = [
        make_record("AUD-OS-1", "utterance", "AUD-OS-1｜周砚内心声", 1, {
            "sound_event_ref": ref("p12-video", "SE-S03"),
            "speaker_ref": ref("p13-voice", "VOICE-CHAR-2"),
            "voice_profile_ref": ref("p13-voice", "VOICE-CHAR-2"),
            "script_ref": script_ref(), "original_text": "账册不能给他看。",
            "interval": {"domain": "segment", "start_ms": 7800, "end_ms": 9600},
            "performance_locator": {"heading": "AUD-OS-1｜周砚内心声", "block": 1}}),
        make_record("AUD-MUSIC-EVENT", "sound_event", "AUD-MUSIC-EVENT｜片尾低弦", 0, {
            "owner": "post", "category": "music", "source_ref": "SC000001-SH0002",
            "interval": {"domain": "segment", "start_ms": 9600, "end_ms": 10000}}),
        make_record("CUE-001", "bgm_cue", "CUE-001｜片尾余疑", 0, {
            "cue_id": "CUE-001", "cue_version": "1", "scope_ref": {"unit": "SC000001"},
            "narrative_function": "收住悬念", "music_state": "enter", "source_layer": "P13",
            "relation_to_p12": "none", "p12_audio_refs": [], "time_basis": "estimated",
            "cue_design_status": "approved", "audio_asset_status": "not_created",
            "review_status": "text_reviewed", "rights_status": "unknown",
            "original_music_prompt": "见 CUE-001 独立提示词",
            "sound_event_ref": ref("p13-audio", "AUD-MUSIC-EVENT")}),
        make_record("AUD-EDIT-1", "edit_link", "AUD-EDIT-1", 0, {
            "sound_event_ref": ref("p13-audio", "AUD-MUSIC-EVENT"),
            "from_span": "SC000001-SH0001", "to_span": "SC000001-SH0002",
            "sound_bridge": "雨声底声跨切点延续；片尾低弦"}),
    ]
    audio_art = write_pair(root, "p13-audio", "P13", "audio_editing_plan",
                           "P13-audio-prompts/line-a/SC000001-audio.md", audio_records, audio_md())
    state["artifacts"].append(audio_art)

    from test_p12_deliverable_contract import _mutate_pair
    refs = [script_ref()]
    for art in state["artifacts"]:
        if not first_only and art["kind"] == "asset_supplement":
            def locate(obj):
                for item in obj["records"]:
                    if item["kind"] == "image_target":
                        item["locator"]["block"] = 1
            md = (root / art["path"]).read_text(encoding="utf-8")
            if art["artifact_id"] == "p10-white":
                for phrase in ("空间空场白模说明。", "初始站位白模说明。"):
                    md = md.replace(phrase, FENCE + "text\n" + phrase + "\n" + FENCE)
            _mutate_pair(root, art, locate, md)
        items = json.loads((root / art["record_path"]).read_text(encoding="utf-8"))["records"]
        for item in items[:1] if first_only else items:
            if not first_only and item["kind"] in ("asset", "sound_event"):
                continue  # recovered through image, segment, cue and edit references
            r = ref(art["artifact_id"], item["id"], art["revision"])
            r["sha256"] = art["sha256"]
            refs.append(r)
    targets = ["target-%02d" % i for i in range(len(refs))]
    manifest_data = {"unit_ids": ["SC000001"], "artifact_refs": refs,
                     "coverage": {"expected_target_ids": targets,
                                  "target_map": dict(zip(targets, ([r] for r in refs)))},
                     "unverified_items": []}
    from p14_review_fixture import navigation
    delivery_md = navigation(root, state["artifacts"], manifest_data, "P14 交付索引")
    manifest = make_record("DELIVERY", "delivery_manifest", "P14 交付索引", 0, manifest_data)
    delivery_art = write_pair(root, "p14-delivery", "P14", "delivery_manifest",
                              "P14-delivery/line-a/delivery.md", [manifest], delivery_md)
    state["artifacts"].append(delivery_art)
    review_data = {"manifest_ref": ref("p14-delivery", "DELIVERY"), "items": [
        {"criterion_id": "DLV-01", "status": "verified", "evidence": "inventory/style 双文件登记"},
        {"criterion_id": "DLV-02", "status": "text_reviewed", "evidence": "四张图号与中文目标标题"},
        {"criterion_id": "DLV-03", "status": "text_reviewed", "evidence": "style file 八项视觉与四项表演"},
        {"criterion_id": "DLV-04", "status": "text_reviewed", "evidence": "P11 场头与逐镜十字段"},
        {"criterion_id": "DLV-05", "status": "text_reviewed", "evidence": "P12 九标题与声线锁"},
        {"criterion_id": "DLV-06", "status": "text_reviewed", "evidence": "固定图号接线与每镜预演"},
        {"criterion_id": "DLV-07", "status": "text_reviewed", "evidence": "voice-profiles 前置"},
        {"criterion_id": "DLV-08", "status": "text_reviewed", "evidence": "UNIT-audio 六节与 CUE-001"},
        {"criterion_id": "DLV-09", "status": "needs_review", "evidence": "真实媒体验收未验证"}],
        "review_status": "needs_user_review"}
    from p14_review_fixture import review_sections
    report = "覆盖不完整，待补核。" if first_only else review_sections(root, state["artifacts"], manifest_data, review_data["items"])
    review = make_record("REVIEW", "delivery_review", "P14 验收复核", 0, review_data)
    review_art = write_pair(root, "p14-review", "P14", "delivery_review",
                            "P14-delivery/line-a/review.md", [review], "# P14 验收复核\n\n"+report)
    state["artifacts"].append(review_art)
    state["current_phase"] = "P14"
    (root / "production-state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8", newline="\n")
    return audio_art, delivery_art, review_art


class I03WenxiChainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.state = build(self.root)
        self.audio, self.delivery, self.review = augment(self.root, self.state)
        self.config = self.root / "production-project.json"

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), *map(str, args)], capture_output=True, text=True, encoding="utf-8")

    def test_real_p14_check_and_commit_require_current_text_acceptance(self):
        from test_p12_deliverable_contract import _mutate_pair
        from test_production_acceptance_gates_728 import user_decision
        cfg = json.loads(self.config.read_text())
        cfg["scope"]["authorization_note"] = "fixture"
        model = {"model_key": "seedance25", "source": "default_execution_path"}
        cfg["production_spec"]["video_model"] = dict(model, decision_id="model")
        self.config.write_text(json.dumps(cfg))
        scope = {"project": cfg["production_project_id"]}
        self.state["decisions"] = [
            user_decision("scope", "scope", "all", scope),
            user_decision("auth", "authorization", "fixture", scope),
            user_decision("spec", "production_requirements", cfg["production_spec"], scope),
            user_decision("model", "video_model", model, scope),
            user_decision("board", "storyboard_artifact", False, dict(scope, phase="P11", workline=WL))]
        for phase in self.state["phases"][:-1]:
            phase.update(lifecycle="accepted", review_status="accepted")
        for art in self.state["artifacts"]:
            if art["phase_anchor"] == "N2D-P10":
                _mutate_pair(self.root, art, lambda obj: [r["locator"].update(block=1)
                             for r in obj["records"] if r["kind"] == "image_target"])
        state = self.root / "production-state.json"
        request = self.root / "candidate.json"

        def attempt(accepted):
            state.write_text(json.dumps(self.state))
            before = state.read_bytes()
            check = json.loads(self.run_cli("check", "--phase", "P14", "--workline", WL,
                                            "--config", self.config).stdout)
            self.assertEqual(check["status"], "OK" if accepted else "PARTIAL", check)
            self.assertEqual(state.read_bytes(), before)
            candidate = json.loads(before)
            candidate["phases"][-1].update(lifecycle="accepted", review_status="accepted")
            request.write_text(json.dumps(candidate))
            result = json.loads(self.run_cli("update-state", "--config", self.config,
                                             "--apply", "--input", request).stdout)
            if accepted:
                self.assertEqual(result["status"], "OK", result)
                self.assertEqual(json.loads(state.read_bytes())["phases"][-1]["lifecycle"], "accepted")
            else:
                self.assertEqual(result["code"], "ACCEPTANCE_GATE_FAILED", result)
                self.assertIn("P14_SIGNOFF", result["message"])
                self.assertEqual(before, state.read_bytes())

        attempt(False)

        def resolve(obj):
            obj["revision"] = self.review["revision"] = "r2"
            payload = obj["records"][0]["data"]
            payload["review_status"] = "accepted"
            payload["items"][-1].update(status="text_reviewed", evidence="SEG000001@r1｜delivery.md §6 仅文本，未生成媒体")

        _mutate_pair(self.root, self.review, resolve, (self.root/self.review["path"]).read_text().replace(
            "状态：needs_review", "状态：text_reviewed").replace("真实媒体验收未验证", "delivery.md §6 仅文本，未生成媒体"))
        attempt(False)
        frozen = {a["artifact_id"]: a["record_sha256"] for a in (self.delivery, self.review)}
        self.state["decisions"].append(user_decision("sign", "delivery_acceptance",
            {"target": "text_only", "records": frozen}, dict(scope, phase="P14", workline=WL)))
        attempt(True)

    def test_p14_review_and_user_grant_are_independent_of_package_compilation(self):
        from production_project import records
        from production_validation import delivery_review_checks
        from test_production_acceptance_gates_728 import user_decision
        data, _, rows, _ = records(self.config, WL)
        review = next(r for r in rows if r["kind"] == "delivery_review")["payload"]
        frozen = {a["artifact_id"]: a["record_sha256"] for a in (self.delivery, self.review)}
        grant = user_decision("sign", "delivery_acceptance", {"target": "text_only", "records": frozen},
                              {"project": data["production_project_id"], "workline": WL, "phase": "P14"})

        def checks():
            return delivery_review_checks(data, self.state, WL, rows)

        def codes():
            return {c["diagnostic"]["code"] for c in checks() if c["status"] != "PASS"}

        self.assertEqual(codes(), {"USER_DECISION_RECORD_REQUIRED", "P14_REVIEW_PENDING", "P14_ITEM_PENDING"})
        self.state["decisions"].append(grant)
        self.assertIn("P14_REVIEW_PENDING", codes())
        review["review_status"] = "accepted"
        self.assertEqual(codes(), {"P14_ITEM_PENDING"})
        media = review["items"][-1]
        media.update(status="text_reviewed", evidence="delivery.md §6 文本核毕，未生成媒体")
        self.assertEqual(checks()[0]["media"], "not_assessed")
        grant["value"]["target"] = "media"
        self.assertEqual(codes(), {"P14_ITEM_PENDING"})
        media.update(status="verified", evidence="测试样本 r1 已听审，记录 09")
        self.assertEqual(codes(), {"P14_MEDIA_UNVERIFIED"})
        from production_validation import media_evidence
        from production_records import digest
        manifest = next(r for r in rows if r["kind"] == "delivery_manifest")
        video = next(r for r in rows if r["kind"] == "generation_segment")
        ref = next(r for r in manifest["payload"]["artifact_refs"] if r["record_id"] == video["id"])
        path = self.root/"take"
        path.write_bytes(b"synthetic video fixture")
        sha = digest(path.read_bytes())
        video["payload"]["output_media"] = dict(media_type="video", media_id="take", path="take",
                                                duration_ms=3000, sha256=sha)
        proof = dict(segment_ref=ref, media_id="take", sha256=sha, viewing="抬眼后切", listening="杯响一次")
        media["media_refs"] = [proof]
        def checked():
            return media_evidence(self.root, manifest, media, rows)
        self.assertTrue(checked())
        for field, bad in (("segment_ref", dict(ref, revision="old")), ("listening", ""), ("viewing", " "),
                           ("media_id", "other"), ("sha256", "old")):
            original, proof[field] = proof[field], bad
            self.assertFalse(checked())
            proof[field] = original
            self.assertTrue(checked())
        path.write_bytes(b"other take")
        self.assertFalse(checked())
        path.unlink()
        self.assertFalse(checked())
        only_package = [r for r in rows if r["kind"] != "delivery_review"]
        self.assertIn("P14_REVIEW_LINK", [c["diagnostic"]["code"] for c in
                      delivery_review_checks(data, self.state, WL, only_package)])
        grant["value"]["target"] = "text_only"
        grant["scope"]["workline"] = "other"
        self.assertIn("USER_DECISION_RECORD_REQUIRED", codes())
        grant["scope"]["workline"] = WL
        grant["value"]["records"] = dict(frozen, **{"p14-review": "old"})
        self.assertIn("USER_DECISION_RECORD_REQUIRED", codes())
        grant["value"]["records"] = frozen
        review["items"][1]["evidence"] = " "
        self.assertEqual(codes(), {"P14_ITEM_PENDING"})
        review["items"][1]["criterion_id"] = "DLV-01"
        self.assertEqual(codes(), {"P14_REVIEW_COVERAGE"})
        review["manifest_ref"]["revision"] = "old"
        self.assertIn("P14_REVIEW_LINK", codes())

    def test_missing_figure_fails_release_and_recovers(self):
        from production_project import records
        from production_validation import visual_release_checks
        _, _, rows, _ = records(self.config, WL)
        figures = next(r for r in rows if r["kind"] == "inventory")["payload"]["image_figures"]
        target = figures[0]["image_target_ref"]["record_id"]
        next(r for r in rows if r["id"] == target)["source_locator"]["locator"]["block"] = 1

        def gate():
            checks = visual_release_checks(self.root, WL, rows, {"confirmed_spec": {}, "unconfirmed_spec": []})
            return next(c for c in checks if c.get("record_id") == target)

        saved = figures.pop(0)
        self.assertEqual(gate()["diagnostic"]["code"], "IMAGE_FIGURE_MISSING")
        figures.insert(0, saved)
        self.assertEqual(gate()["status"], "PASS")

    def test_registered_audio_join_rejects_changed_text_and_resumes_original_event(self):
        from test_p12_deliverable_contract import _mutate_pair

        def compile_post():
            return self.run_cli("compile", "audio", "--config", self.config, "--workline", WL,
                                "--artifact", "p13-audio", "--record", "AUD-OS-1")

        def update(text):
            _mutate_pair(self.root, self.audio, lambda doc: doc["records"][0]["data"].update(original_text=text))
            (self.root / "production-state.json").write_text(json.dumps(self.state), encoding="utf-8")

        baseline = json.loads(compile_post().stdout)["result"]
        coverage = baseline["audio_validation"]["coverage"]
        self.assertEqual(coverage["linked_records"], 3)
        self.assertEqual(coverage["linked_ids"], ["SE-S01", "SE-S02", "SE-S03"])
        self.assertEqual(coverage["post_utterances"], ["AUD-OS-1"])
        update("换掉台词。")
        snapshot = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        rejected = compile_post()
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn("P13_UTTERANCE_TEXT_MISMATCH", rejected.stdout)
        self.assertEqual(snapshot, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        update("账册不能给他看。")
        self.assertEqual(json.loads(compile_post().stdout)["result"]["prompt"], baseline["prompt"])

    def test_cue_review_compares_sheet_prompt_edit_and_event(self):
        from production_resources import resource
        from test_p12_deliverable_contract import _mutate_pair

        fixed = self.root / self.audio["path"]
        current = fixed.read_text(encoding="utf-8")
        event = json.loads((self.root / self.audio["record_path"]).read_text(encoding="utf-8"))["records"][1]
        self.assertEqual(event["data"]["interval"], {"domain": "segment", "start_ms": 9600, "end_ms": 10000})
        self.assertIn("00:09.600—00:10.000", current)
        self.assertIn("从 9.6 秒极轻淡入", current)
        self.assertIn("CUE-001 在 9.6 秒", current)
        # Historical counterexample: the table and prompt disagree with the edit and event.
        conflict = current.replace("00:09.600—00:10.000", "00:07.800—00:10.000").replace(
            "从 9.6 秒极轻淡入", "从 7.8 秒极轻淡入")
        _mutate_pair(self.root, self.audio, md_text=conflict)
        self.assertIn("00:07.800—00:10.000", fixed.read_text(encoding="utf-8"))
        self.assertIn("CUE-001 在 9.6 秒", conflict)
        method = resource("n2d-p13-m03")["content"]
        self.assertIn("正文相互矛盾也不能交付", method)
        self.assertIn("时间域", method)
        _mutate_pair(self.root, self.audio, md_text=current)
        self.assertEqual(fixed.read_text(encoding="utf-8"), current)

    def test_first_record_per_file_is_not_full_coverage(self):
        state = build(self.root)
        _, manifest, _ = augment(self.root, state, first_only=True)
        data = json.loads((self.root / manifest["record_path"]).read_bytes())["records"][0]["data"]
        self.assertEqual(len(data["coverage"]["target_map"]), 12)
        run = self.run_cli("compile", "package", "--config", self.config, "--workline", WL,
                           "--artifact", "p14-delivery", "--record", "DELIVERY")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("P14_UNMAPPED_DELIVERY_TARGET", run.stdout)
        for key in ("CHAR-2-T", "VOICE-CHAR-2", "CUE-001", "AUD-EDIT-1"):
            self.assertIn(key, run.stdout)

    def test_synchronized_target_deletion_is_blocked_and_same_unit_recovers(self):
        from test_p12_deliverable_contract import _mutate_pair
        from copy import deepcopy
        manifest = self.root / self.delivery["record_path"]
        original = json.loads(manifest.read_bytes())
        state = self.root / "production-state.json"
        output = self.root / "export.json"
        output.write_text("previous")

        def run():
            return self.run_cli("compile", "package", "--config", self.config, "--workline", WL,
                                "--artifact", "p14-delivery", "--record", "DELIVERY", "--output", output)

        for omitted in ("CHAR-2-T", "BOARD", "SEG000001-PREVIS", "VOICE-CHAR-2", "CUE-001", "AUD-EDIT-1"):
            def remove(obj):
                obj.update(deepcopy(original))
                data = obj["records"][0]["data"]
                links = data["coverage"]["target_map"]
                target = next(k for k, refs in links.items() if refs[0]["record_id"] == omitted)
                data["artifact_refs"].remove(links.pop(target)[0])
                data["coverage"]["expected_target_ids"].remove(target)

            _mutate_pair(self.root, self.delivery, remove)
            state.write_text(json.dumps(self.state))
            before = state.read_bytes()
            failed = run()
            self.assertIn("P14_UNMAPPED_DELIVERY_TARGET", failed.stdout)
            self.assertIn(omitted, failed.stdout)
            self.assertEqual(output.read_text(), "previous")
            self.assertEqual(state.read_bytes(), before)
        _mutate_pair(self.root, self.delivery, lambda obj: obj.update(original))
        state.write_text(json.dumps(self.state))
        self.assertEqual(run().returncode, 0)
        self.assertEqual(json.loads(output.read_bytes())["coverage"]["covered"], 16)

    def test_package_reuses_single_image_extraction_gate(self):
        from test_p12_deliverable_contract import _mutate_pair
        art = next(a for a in self.state["artifacts"] if a["artifact_id"] == "p10-protagonists")
        for block, status in ((0, 1), (1, 0)):
            _mutate_pair(self.root, art, lambda obj: obj["records"][3]["locator"].update(block=block))
            (self.root / "production-state.json").write_text(json.dumps(self.state))
            for kind, aid, rid in (("image", "p10-protagonists", "CHAR-2-T"),
                                   ("package", "p14-delivery", "DELIVERY")):
                run = self.run_cli("compile", kind, "--config", self.config, "--workline", WL,
                                   "--artifact", aid, "--record", rid)
                self.assertEqual(run.returncode, status, run.stdout[:500])
                if status:
                    self.assertIn("PROMPT_BLOCK_REQUIRED", run.stdout)

    def test_duplicate_image_block_and_unreadable_voice_evidence(self):
        from test_p12_deliverable_contract import _mutate_pair

        def compile_package():
            return self.run_cli("compile", "package", "--config", self.config, "--workline", WL,
                                "--artifact", "p14-delivery", "--record", "DELIVERY")

        for aid, code in (("p10-protagonists", "P14_DUPLICATE_PROMPT_LOCATOR"),
                          ("p13-voice", "INVALID_LOCATOR")):
            art = next(a for a in self.state["artifacts"] if a["artifact_id"] == aid)
            original = json.loads((self.root / art["record_path"]).read_bytes())

            def misdirect(obj):
                records = obj["records"]
                if aid == "p10-protagonists":
                    records[3]["locator"] = records[1]["locator"]
                else:
                    records[1]["data"]["lock_locator"]["heading"] = "不存在的声线锁"

            _mutate_pair(self.root, art, misdirect)
            (self.root / "production-state.json").write_text(json.dumps(self.state))
            self.assertIn(code, compile_package().stdout)
            _mutate_pair(self.root, art, lambda obj: obj.update(original))
            (self.root / "production-state.json").write_text(json.dumps(self.state))
            self.assertEqual(compile_package().returncode, 0)

    def test_wenxi_full_chain_has_audio_and_delivery_review(self):
        r = self.run_cli("compile", "audio", "--config", str(self.config), "--workline", WL,
                         "--artifact", "p13-audio", "--record", "AUD-OS-1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = json.loads(r.stdout)["result"]
        full_audio = (self.root / self.audio["path"]).read_text(encoding="utf-8")
        self.assertIn("声音策略与生成/后期归属表", full_audio)
        self.assertIn("声音验收及未验证事项", full_audio)
        self.assertIn("账册不能给他看。", out["prompt"])
        p = self.run_cli("compile", "package", "--config", str(self.config), "--workline", WL,
                         "--artifact", "p14-delivery", "--record", "DELIVERY")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        coverage = json.loads(p.stdout)["coverage"]
        self.assertEqual(coverage["covered"], 16)
        audit = coverage["registered"]
        self.assertEqual(len(audit["direct"]), 15)
        self.assertEqual({r["record_id"] for r in audit["dependencies"]},
                         {"CHAR-1", "CHAR-2", "SCENE-1", "PROP-1", "SE-S01", "SE-S02", "SE-S03", "AUD-MUSIC-EVENT"})
        self.assertEqual(sorted(r["figure_number"] for r in audit["direct"] if "figure_number" in r), [1, 2, 3, 4])
        self.assertTrue((self.root / "P14-delivery/line-a/review.md").is_file())


class I03WhiteBlockChainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.state = build_white(self.root)
        self.audio, self.delivery, self.review = augment(self.root, self.state)
        self.config = self.root / "production-project.json"

    def test_white_block_fixture_also_reaches_p14_with_audio(self):
        p = subprocess.run([sys.executable, str(CLI), "compile", "package", "--config", str(self.config),
                            "--workline", WL, "--artifact", "p14-delivery", "--record", "DELIVERY"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(json.loads(p.stdout)["coverage"]["covered"], 18)
        self.assertTrue((self.root / self.audio["path"]).is_file())
        self.assertTrue((self.root / self.delivery["path"]).is_file())
        self.assertTrue((self.root / self.review["path"]).is_file())


if __name__ == "__main__":
    unittest.main()

class SourceCoverageTests(unittest.TestCase):
    """Start with the approved script, then check real pairs, not expected IDs from the manifest."""
    def project(self, text=None, scope="all", external=False):
        from unittest.mock import patch
        import test_p12_deliverable_contract as fixture
        from test_production_acceptance_gates_728 import user_decision
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/"project"
        with patch.object(fixture,"SCRIPT",text if text is not None else fixture.SCRIPT):
            self.state = build(self.root)
            self.audio,self.manifest,self.review = augment(self.root,self.state)
        self.config = self.root/"production-project.json"
        self.path = self.root/"production-state.json"
        self.script = self.root/"script.md"
        self.data = json.loads(self.config.read_text())
        if external:
            self.script = self.script.rename(self.root.parent/"获准原稿.md")
            self.data["script_input"].update(path=str(self.script),external_read_only=True)
            self.state["script_input"]["path"] = str(self.script)
        self.data["scope"]["authorization_note"] = "制作批准"
        self.data["script_input"]["scope"] = scope
        self.state["range"] = scope
        self.state["current_phase"] = "P10"
        model = dict(model_key="seedance25",source="confirmed")
        self.data["production_spec"]["video_model"] = dict(model,decision_id="model")
        project = dict(project=self.data["production_project_id"])
        self.state["decisions"].extend([
            user_decision("scope","scope",scope,dict(project,revision="script-r1")),
            user_decision("permit","authorization","制作批准",project),
            user_decision("model","video_model",model,project)])
        self.config.write_text(json.dumps(self.data))
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.state))

    def checks(self, phase):
        from production_validation import validate_configured
        return [c for c in validate_configured(self.config,"production",phase,WL)["checks"]
                if c["id"]=="PRODUCTION-SOURCE-COVERAGE"]

    def cli(self,*args):
        run = subprocess.run([sys.executable,str(CLI),*map(str,args),"--config",str(self.config)],
                              text=True,capture_output=True,encoding="utf-8")
        self.assertTrue(run.stdout,run.stderr)
        return run.returncode,json.loads(run.stdout)

    def candidate(self, number, staged=False, apply=False):
        candidate = json.loads(self.path.read_text())
        candidate["phases"][number-10].update(lifecycle="accepted",review_status="accepted")
        request = self.root/"request.json"
        request.write_text(json.dumps(candidate))
        with tempfile.TemporaryDirectory() as staging:
            return self.cli("update-state","--input",request,*(["--staging-dir",staging] if staged else []),
                            *(["--apply"] if apply else []))

    def test_source_first_missing_scene_and_scope(self):
        from production_project import context
        from test_p12_deliverable_contract import SCRIPT
        first = "第一场 SC000001："+SCRIPT
        text = first+"第二场 SC000002：天亮，码头。船夫接过林晚的铜钥匙。\n船夫：“明早开船。”"
        self.project(text)
        artifacts, self.state["artifacts"] = self.state["artifacts"], []
        self.save()
        code,result = self.cli("project","context","--workline",WL)
        self.assertEqual(code,2)
        source = result["coverage"]["source"]
        self.assertEqual([s["scene_id"] for s in source["scenes"]],["SC000001","SC000002"])
        self.assertEqual(source["utterances"][-1]["speaker"],"船夫")
        self.assertEqual(source["utterances"][-1]["text"],"明早开船。")
        self.assertEqual(result["result"]["records"],[])
        self.state["artifacts"] = artifacts
        self.save()
        before = self.path.read_bytes()
        for phase in ("P10","P14"):
            gap = self.checks(phase)[0]["diagnostic"]
            self.assertEqual((gap["earliest_phase"],gap["location"]["scene_id"]),("P10","SC000002"))
            self.assertNotIn("record_id",gap)
            self.assertEqual(gap["affected"],["P10","P11","P12","P13","P14"])
        for staged in (False,True):
            code,answer = self.candidate(10,staged,True)
            self.assertEqual(code,1)
            self.assertIn("SOURCE_SCENE_MISSING",str(answer))
            self.assertEqual(self.path.read_bytes(),before)
        self.project(text,"SC000001",True)
        view = context(self.config,WL)
        self.assertNotIn("船夫",view["script"]["content"])
        self.assertEqual(self.checks("P10")[0]["status"],"PASS")
        file = self.root/self.state["artifacts"][0]["record_path"]
        file.write_bytes(b"{}")
        code, broken = self.cli("project","context","--workline",WL)
        self.assertEqual(code,1)
        self.assertEqual(broken["coverage"]["source"]["scenes"][0]["scene_id"],"SC000001")
        self.assertTrue(broken["diagnostics"])

    def test_storyboard_instance_return(self):
        from test_task_contract import fixture
        from test_p12_deliverable_contract import _mutate_pair
        from production_compile import compile_registered
        from production_resources import task
        from production_contract import execute
        from production_state import ConfigError
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "project"
        self.config, _, uid = fixture(self.root)
        self.path = self.root / "production-state.json"
        self.state = json.loads(self.path.read_text())
        board = next(a for a in self.state["artifacts"] if a["kind"] == "storyboard")
        tid = "N2D-P11-BLOCK-T01"
        ctx = {"spatial_layout": True}
        version = task(tid, context=ctx)["definition_version"]
        link = dict(shot_id=uid+"-SH0002", field="调度", excerpt="周砚走到桌前")
        obj = dict(id="BOARD", kind="storyboard", basis="门至桌", instance_id="walk-1",
                   revision="r1", definition_version=version, returns=[link])
        job = dict(context=ctx, objects=[obj], review="保留到桌的动线，让视线回避可见。")
        ledger = self.root / "交付" / WL / "分集登记" / (uid+".md")
        job.update(budget=dict(limit=500000, reserve=100, output=100),
                   speakers=["VOICE-CHAR-1", "VOICE-CHAR-2"])
        def register():
            args = (self.config, WL, uid, tid, "P11", job)
            result = execute(*args)
            return execute(*args, apply=True, preview_id=result["preview_id"])
        def compile_scene():
            return compile_registered("storyboard", self.config, WL, "p11-board", "BOARD")[0]["prompt"]
        def add_ref(record):
            shot = record["records"][0]["data"]["ordered_shots"][1]
            shot["professional_refs"].append(dict(task_id=tid, instance_id=obj["instance_id"],
                                                  field=link["field"], excerpt=link["excerpt"]))
        _mutate_pair(self.root, board, add_ref)
        self.save()
        with self.assertRaises(ConfigError):
            compile_scene()
        first = register()
        self.assertEqual(first["status"], "OBJECTS_CHECKED", first["failures"] + first["pending"])
        expected = compile_scene()
        obj["instance_id"] = "walk-2"
        self.assertEqual(register()["status"], "FAIL")
        with self.assertRaises(ConfigError) as caught:
            compile_scene()
        self.assertEqual(caught.exception.diagnostic["evidence"]["task"], tid)
        _mutate_pair(self.root, board, add_ref)
        self.save()
        self.assertEqual(register()["status"], "OBJECTS_CHECKED")
        self.assertEqual(compile_scene(), expected)
        obj["revision"] = "r0"
        self.assertEqual(register()["status"], "FAIL")
        with self.assertRaises(ConfigError) as caught:
            compile_scene()
        self.assertEqual(caught.exception.code, "STORYBOARD_RETURN_PENDING")
        self.assertEqual(caught.exception.diagnostic["field"], "调度")
        self.assertEqual(caught.exception.diagnostic["evidence"]["shot"], link["shot_id"])
        obj["revision"] = "r1"
        self.assertEqual(register()["status"], "OBJECTS_CHECKED")
        before = ledger.read_bytes()
        self.assertEqual(compile_scene(), expected)
        self.assertEqual(ledger.read_bytes(), before)

    def test_storyboard_last_shot_repair(self):
        from test_p12_deliverable_contract import _mutate_pair
        from production_compile import compile_registered
        from production_validation import validate_configured
        from production_state import ConfigError
        self.project()
        self.assertEqual(self.candidate(10, apply=True)[0], 0)
        self.state = json.loads(self.path.read_text())
        board = next(a for a in self.state["artifacts"] if a["kind"] == "storyboard")
        text = (self.root / board["path"]).read_text(encoding="utf-8")
        def stage():
            checks = validate_configured(self.config, "production", "P11", WL)["checks"]
            return next(c for c in checks if c["id"] == "P11-STORYBOARD-BODY")
        def compile_scene():
            return compile_registered("storyboard", self.config, WL, "p11-board", "BOARD")[0]["prompt"]
        import os
        import shutil
        install = self.root.parent / "installed"
        shutil.copytree(ROOT / ".agents/skills", install, ignore=shutil.ignore_patterns("__pycache__"))
        def isolated():
            return subprocess.run([sys.executable, str(install / "storyboard-director/scripts/production.py"),
                "compile", "storyboard", "--config", str(self.config), "--workline", WL,
                "--artifact", "p11-board", "--record", "BOARD"], cwd=install.parent,
                env=dict(os.environ, PYTHONPATH="", N2D_REPOSITORY_ROOT=str(install.parent)),
                capture_output=True, text=True, encoding="utf-8")
        self.assertIn("场出口与衔接", compile_scene())
        result = isolated()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["result"]["prompt"], compile_scene())
        self.assertEqual(stage()["status"], "PASS")
        _mutate_pair(self.root, board, md_text=text.split("## SC000001-SH0002")[0])
        self.save()
        before = self.path.read_bytes()
        with self.assertRaises(ConfigError) as caught:
            compile_scene()
        self.assertEqual(caught.exception.code, "STORYBOARD_BODY_INVALID")
        invalid = isolated()
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("STORYBOARD_BODY_INVALID", invalid.stdout + invalid.stderr)
        failure = stage()["diagnostic"]
        self.assertEqual(failure["evidence"]["shot"], "SC000001-SH0002")
        self.assertEqual(failure["field"], "镜序")
        for staged in (False, True):
            code, result = self.candidate(11, staged, True)
            self.assertEqual(code, 1)
            self.assertIn("P11-STORYBOARD-BODY", str(result))
            self.assertEqual(self.path.read_bytes(), before)
        self.manifest = next(a for a in self.state["artifacts"] if a["kind"] == "delivery_manifest")
        def refresh_manifest(obj):
            manifest = obj["records"][0]["data"]
            for refs in [manifest["artifact_refs"], *manifest["coverage"]["target_map"].values()]:
                for r in refs:
                    if r["artifact_id"] == "p11-board":
                        r["sha256"] = board["sha256"]
        with self.assertRaises(ConfigError) as stale:
            compile_registered("package", self.config, WL, "p14-delivery", "DELIVERY")
        self.assertEqual(stale.exception.code, "UNVERIFIED_PROJECT_REFERENCES")
        _mutate_pair(self.root, self.manifest, refresh_manifest)
        self.save()
        with self.assertRaises(ConfigError) as caught:
            compile_registered("package", self.config, WL, "p14-delivery", "DELIVERY")
        self.assertEqual(caught.exception.code, "STORYBOARD_BODY_INVALID")
        _mutate_pair(self.root, board, md_text=text.replace("周砚：“船家说今晚有雨。”", "周砚沉默。"))
        self.save()
        with self.assertRaises(ConfigError) as caught:
            compile_scene()
        self.assertTrue(caught.exception.code.startswith("SOURCE_SPEECH"))
        _mutate_pair(self.root, board, md_text=text)
        _mutate_pair(self.root, self.manifest, refresh_manifest)
        self.save()
        self.assertEqual(stage()["status"], "PASS")
        self.assertIn("账册不能给他看", compile_scene())
        self.assertEqual(self.checks("P12")[0]["status"], "PASS")
        self.assertEqual(self.candidate(11, staged=True, apply=True)[0], 0)

    def test_source_speech_multiplicity_and_repair(self):
        from test_p12_deliverable_contract import SCRIPT, _mutate_pair
        from production_compile import compile_registered
        for delta in ("林晚：“快把船票交给我。”", "林晚：“你总算来了。”", "周砚：“你总算来了。”"):
            self.project(SCRIPT+delta)
            self.assertEqual(self.checks("P10")[0]["status"],"PASS")
            for phase in ("P11","P12","P14"):
                diag = self.checks(phase)[0]["diagnostic"]
                self.assertEqual(diag["earliest_phase"],"P11")
                self.assertEqual(diag["location"]["first_line"],5)
            preview,_ = compile_registered("package",self.config,WL,"p14-delivery","DELIVERY")
            self.assertEqual(preview["acceptance_status"],"NOT_ACCEPTED")
            self.assertEqual(preview["coverage"]["source_checks"][0]["status"],"FAIL")
        self.project()
        board = next(a for a in self.state["artifacts"] if a["kind"]=="storyboard")
        content = (self.root/board["path"]).read_text()
        _mutate_pair(self.root,board,md_text=content.replace("周砚：“船家说今晚有雨。”","林晚：“船家说今晚有雨。”"))
        self.save()
        self.assertEqual(self.checks("P11")[0]["status"],"FAIL")
        _mutate_pair(self.root,board,md_text=content)
        self.save()
        self.assertEqual(self.checks("P14")[0]["status"],"PASS")

    def test_phase_transition_repair_without_inventing_source_edges(self):
        from test_p12_deliverable_contract import _mutate_pair
        from test_production_acceptance_gates_728 import user_decision
        self.project()
        self.assertTrue(all(p["lifecycle"]=="pending" and p["review_status"]=="not_started"
                            for p in self.state["phases"]))
        self.assertEqual(self.candidate(10,apply=True)[0],0)
        self.state = json.loads(self.path.read_text())
        board = next(a for a in self.state["artifacts"] if a["kind"]=="storyboard")
        content = (self.root/board["path"]).read_text()
        _mutate_pair(self.root,board,md_text=content.replace("林晚：“你总算来了。”","林晚望向门口。"))
        self.save()
        before = self.path.read_bytes()
        for staged in (False,True):
            code, blocked = self.candidate(11,staged,True)
            self.assertEqual(code,1)
            self.assertIn("PRODUCTION-SOURCE-COVERAGE",str(blocked))
            self.assertEqual(self.path.read_bytes(),before)
        _mutate_pair(self.root,board,md_text=content)
        self.save()
        for phase in (11,12,13):
            code, answer = self.candidate(phase,staged=phase==11,apply=True)
            self.assertEqual(code,0,str(answer)[:650])
        self.state = json.loads(self.path.read_text())
        def resolve(obj):
            review = obj["records"][0]["data"]
            review.update(review_status="accepted")
            review["items"][-1].update(status="text_reviewed",evidence="SEG000001@r1｜第六节仅文本，真实媒体未验")
        review = next(a for a in self.state["artifacts"] if a["kind"]=="delivery_review")
        _mutate_pair(self.root, review, resolve, (self.root/review["path"]).read_text().replace(
            "状态：needs_review", "状态：text_reviewed").replace("真实媒体验收未验证", "第六节仅文本，真实媒体未验"))
        frozen = {a["artifact_id"]:a["record_sha256"] for a in self.state["artifacts"] if a["phase_anchor"]=="N2D-P14"}
        self.state["decisions"].append(user_decision("sign","delivery_acceptance",
            dict(target="text_only",records=frozen),dict(project=self.data["production_project_id"],phase="P14",workline=WL)))
        self.save()
        code, answer = self.candidate(14,apply=True)
        self.assertEqual(code,0,str(answer)[:650])
        self.assertTrue(all(p["lifecycle"]=="accepted" for p in json.loads(self.path.read_text())["phases"]))

    def test_positions_scope_and_ambiguous_evidence(self):
        from production_project import context
        from test_p12_deliverable_contract import _mutate_pair
        from production_records import validate_data
        self.project("\ufeff片前文字\r\n\r\n灯熄。\r\n旁白：明早开船。",external=True)
        source = context(self.config,WL)["coverage"]["source"]
        self.assertEqual([r["first_line"] for r in source["scenes"]],[1,3])
        self.assertEqual(source["utterances"][0]["speaker"],"旁白")
        self.assertEqual(self.checks("P10")[0]["status"],"UNVERIFIED")
        inventory = next(a for a in self.state["artifacts"] if a["kind"]=="asset_inventory")
        original = (self.root/inventory["path"]).read_text()
        def spans(a,b):
            return dict(first_line=a,last_line=b,scene_id="SC000001")
        def bind(items):
            _mutate_pair(self.root,inventory,lambda o:o["records"][0]["data"].update(source_spans=items),
                         original+"\n原稿 L1｜排除｜片前说明不入画｜片前文字\n原稿 L3-4｜归入｜同一渡口，旁白仅声音｜SC000001\n")
            self.save()
        bind([spans(3,4)])
        self.assertEqual(self.checks("P10")[0]["status"],"PASS")
        data=json.loads((self.root/inventory["record_path"]).read_text())["records"][0]["data"]
        for invalid in ([spans(0,1)],[spans(True,1)],[spans(1,2),spans(2,4)],
                        [dict(spans(1,2),scene_id="SC000009")]):
            with self.assertRaises(ValueError):
                validate_data("inventory",dict(data,source_spans=invalid),"INV")
        bind([spans(3,5)])
        self.assertEqual(self.checks("P10")[0]["status"],"FAIL")
        self.project("SC000001 内景。\nSC000002 外景。")
        inventory = next(a for a in self.state["artifacts"] if a["kind"]=="asset_inventory")
        bind([spans(2,2)])
        self.assertIn("SOURCE_SPAN_CONFLICT",str(self.checks("P10")))

    def test_quoted_headings_split_events_and_workline_scope(self):
        from production_project import context
        from production_validation import source_checks
        from production_project import records
        from production_video import speech_candidates
        from copy import deepcopy
        text = "目录：第二场 SC000004\n示例：第三场\n第一场 SC000001 甲：“第二场。”甲：“第二场。”\n画外音：走吧。"
        self.project(text)
        source = context(self.config,WL)["coverage"]["source"]
        self.assertEqual(len(source["scenes"]),1)
        self.assertEqual([x["occurrence"] for x in source["utterances"]],[1,2,1])
        with self.assertRaises(ValueError):
            context(self.config,"line-b")
        self.assertEqual(speech_candidates("船夫接过钥匙，说：“明早开船。”")[0]["text"],"明早开船。")
        self.project()
        source = context(self.config,WL)["coverage"]["source"]
        data,root,rows,_=records(self.config,WL)
        data["scope"]["enabled_phases"]=["P11","P12","P13"]
        rows=[r for r in rows if r["kind"]!="inventory"]
        def check():
            return source_checks(root,data,"P13",source,rows)
        self.assertEqual(check()[0]["status"],"PASS")
        segment=next(r for r in rows if r["kind"]=="generation_segment")
        event=next(r for r in rows if r["id"]=="SE-S01")
        event["payload"]["shot_ref"]="SC000001-SH0002"
        self.assertEqual(check()[0]["diagnostic"]["earliest_phase"],"P12")
        event["payload"]["shot_ref"]="SC000001-SH0001"
        tail=deepcopy(event)
        tail["id"]="PART-B"
        tail["payload"]["original_text"]="来了。"
        event["payload"]["original_text"]="你总算"
        refs=segment["payload"]["sound_refs"]
        refs.insert(1,dict(refs[0],record_id="PART-B"))
        rows.append(tail)
        self.assertEqual(check()[0]["status"],"PASS")
        refs.append(refs[0])
        self.assertEqual(check()[0]["status"],"PASS")
        refs.pop(1)
        self.assertEqual(check()[0]["diagnostic"]["earliest_phase"],"P12")
        refs.insert(1,dict(refs[0],record_id="PART-B"))
        rows.remove(next(r for r in rows if r["kind"]=="utterance"))
        self.assertEqual(check()[0]["diagnostic"]["earliest_phase"],"P13")

    def test_scope_withdrawal_directory_and_silent_action(self):
        from production_project import context
        self.project("合成场景：甲在桌旁放下杯。甲：“请坐（停顿）。”")
        gap = self.checks("P11")[0]["diagnostic"]
        self.assertEqual((gap["earliest_phase"],gap["limit"]),("P11","请坐（停顿）。"))
        self.project("目录\n第一场 SC000001\n第二场 SC000002\n\n正文\n第一集\nSC000001 甲放杯。\n第二集\nSC000002 甲抬眼。","第一集")
        view = context(self.config,WL)
        self.assertEqual([r["first_line"] for r in view["coverage"]["source"]["scenes"]],[7])
        self.assertNotIn("抬眼",view["script"]["content"])
        self.state["decisions"] = [d for d in self.state["decisions"] if d["key"]!="authorization"]
        self.save()
        view = context(self.config,WL)
        self.assertEqual(view["script"]["content"],"")
        self.assertEqual(view["coverage"]["source"]["scenes"],[])
        self.assertEqual(self.checks("P10")[0]["status"],"UNVERIFIED")
        self.project("甲放杯。")
        self.state["decisions"] = []
        self.save()
        preview = context(self.config,WL)
        self.assertEqual(preview["script"]["content"],"甲放杯。")
        self.assertEqual(preview["coverage"]["source"]["status"],"UNVERIFIED")
        self.assertEqual(preview["coverage"]["source"]["scenes"],[])
        self.assertEqual(self.checks("P10")[0]["status"],"UNVERIFIED")
        self.project("甲放杯。","未定位的场次")
        self.assertEqual(self.checks("P10")[0]["status"],"UNVERIFIED")

    def test_merged_fragments_and_wrong_unit(self):
        from test_p12_deliverable_contract import SCRIPT, _mutate_pair
        from production_project import context, records
        from production_validation import source_checks
        self.project(SCRIPT.replace("周砚走到","\n周砚走到"))
        inventory = next(a for a in self.state["artifacts"] if a["kind"]=="asset_inventory")
        text = (self.root/inventory["path"]).read_text()
        def locate(obj):
            obj["records"][0]["data"]["source_spans"] = [
                dict(first_line=a,last_line=b,scene_id="SC000001") for a,b in ((1,2),(4,5))]
        _mutate_pair(self.root,inventory,locate,text+"\n原稿 L1-2｜归入｜茶棚内等候｜SC000001\n原稿 L4-5｜归入｜同场应答与内心声｜SC000001\n")
        self.save()
        source = context(self.config,WL)["coverage"]["source"]
        self.assertEqual(source["unresolved"],[])
        data,root,rows,_ = records(self.config,WL)
        self.assertEqual(source_checks(root,data,"P14",source,rows)[0]["status"],"PASS")
        board = next(r for r in rows if r["kind"]=="storyboard")
        body = (root/board["source_locator"]["path"]).read_bytes()
        board["source_locator"]["path"] = "P11-storyboards/line-a/EP0002/SC000001.md"
        target = root/board["source_locator"]["path"]
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(body)
        gap = source_checks(root,data,"P11",source,rows)[0]["diagnostic"]
        self.assertEqual(gap["earliest_phase"],"P11")
