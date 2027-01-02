"""I01 physical delivery contract: real CLI, explicit paired fixtures."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
OUTPUTS = dict(assets="P10-assets", storyboards="P11-storyboards", video_prompts="P12-video-prompts",
               audio_prompts="P13-audio-prompts", delivery="P14-delivery")
CATEGORIES = ("protagonists", "recurring-supporting", "episodic-characters", "ensembles",
              "extras", "scenes", "props", "static-vfx", "white-blocks")


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def authority(kind, path="", records=()):
    """Use the producer of the fixture, including the actual reviewer if supplied."""
    visual = "visual-asset-prompt-design"
    board = "storyboard-development"
    video = "shot-prompt-design"
    audio = "audio-editing-design"
    delivery = "ai-production-prompt-development"
    specs = {
        "asset_inventory": (visual, "P10-T01", "image-prompt-delivery", "P10-M01"),
        "style_baseline": (visual, "P10-T02", "visual-style-and-character-assets", "P10-M09"),
        "asset_supplement": ((visual, "P10-T03", "visual-style-and-character-assets", "P10-M02")
                             if "characters/" in path or not path else
                             (visual, "P10-T04", "asset-image-layout-and-purity", "P10-M03")),
        "storyboard": (board, "P11-T01", "director-decision-and-beats", "P11-M01"),
        "storyboard_panels": (board, "P11-T04", "storyboard-and-state-templates", "P11-M07"),
        "generation_segments": (video, "P12-T05", "video-prompt-template", "P12-M05"),
        "reference_plan": (video, "P12-T02", "storyboard-previsualization", "P12-M04"),
        "previs_prompt": (video, "P12-T04", "storyboard-previsualization", "P12-M04"),
        "audio_editing_plan": ((audio, "P13-T01", "voice-sound-music-editing", "P13-M01")
                               if "voice-profiles" in path else
                               (audio, "P13-T03", "voice-sound-music-editing", "P13-M03")),
        "delivery_manifest": (delivery, "P14-T01", "prompt-assembly-and-review", "P14-M01"),
        "delivery_review": (delivery, "P14-T02", "prompt-assembly-and-review", "P14-M02"),
    }
    if kind == "professional_review":
        tid = records[0]["data"].get("task_id", "N2D-P11-ACT-T03") if records else "N2D-P11-ACT-T03"
        owner = {"DIR":"director-narrative-design", "CAM":"cinematography-design"}.get(
            tid.split("-")[2], "acting-performance-design")
        return f"{owner} / {tid} → {board}/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE"
    skill, task, resource, anchor = specs.get(kind, specs["generation_segments"])
    return f"{skill} / N2D-{task} → {skill}/references/{resource}.md#N2D-{anchor}"


def pair(root, phase, kind, artifact, filename, records, revision="r1", wl="line-a", prompt_text=None):
    folder = dict(zip(("P10","P11","P12","P13","P14"), OUTPUTS.values()))[phase]
    md = f"{folder}/{wl}/{filename}"
    rp = f"records/{wl}/{phase}/{filename[:-3]}.json"
    doc = root / md
    doc.parent.mkdir(parents=True, exist_ok=True)
    body = "".join(f"## {record['locator']['heading']}\n\n```text\n{(prompt_text or {}).get(record['id'], '实际提示词 '+record['id'])}\n```\n\n" for record in records)
    if kind == "storyboard" and records and (records[0]["id"] == "BOARD-001" or
                                             records[0]["id"].startswith("BOARD-SC")):
        board = records[0]
        title = board["data"]["scene_id"] + "｜放杯"
        board["locator"] = {"heading": title, "block": 0}
        board["data"]["white_block_check"]["evidence_locator"] = board["locator"]
        body = f"""## {title}
导演意图：交代甲放下杯子后的迟疑。
节拍：放杯，收手。
资产：图1 茶棚，图2 甲，图4 杯。
空间与初始站位：甲站桌左，手握杯。
白模：未触发。
光影基准：左侧窗光。
声线来源：本场无对白。
"""
        for shot, action in zip(board["data"]["ordered_shots"], ("甲放杯到桌上", "甲手指停住再缩回")):
            shot["locator"] = {"heading": shot["shot_id"], "block": 0}
            body += f"""## {shot['shot_id']}
时间预算：3秒，估算，相位{'、'.join(shot['phase_ids'])}
叙事任务：{action}，显出犹豫。
摄影：固定平视中景，50mm。
构图：杯居右下。
调度：甲在桌左。
表演与动作：{action}。
光影：侧窗光照亮杯沿。
声音：室内底噪。
台词：无
剪辑：动作结束切出。
"""
        if board["id"].startswith("BOARD-SC") or board["data"]["ordered_shots"][0]["duration_budget_ms"] == 3000:
            shots = board["data"]["ordered_shots"]
            for shot in shots:
                shot["speech"] = []
            def link(field, excerpt):
                return dict(shot_ref=shots[0]["shot_id"], field=field, excerpt=excerpt, reason="观察放杯的迟疑")
            board["data"].update(model_key="happywan",segment_plan=[dict(
                id="SEG000001",revision=revision,order=1,strategy="硬切",cut="收手后切出",
                entry="持杯",exit="杯留桌面",spans=[dict(shot_ref=s["shot_id"], start_ms=0,
                end_ms=3000,phase_refs=s["phase_ids"]) for s in shots],
                intents={"视角":link("叙事任务","犹豫"),"轴线":link("调度","桌左"),
                         "核心动机":link("摄影","固定"),"声画节奏":link("声音","室内底噪"),
                         "段缝":link("剪辑","切出")})])
        body += "场出口与衔接：杯留桌上。\n"
        if board["data"].get("segment_plan"):
            from test_n2d_p12_integration import with_intents
            body = with_intents(body, board["data"]["segment_plan"])
    if "权威源" not in body:
        body = (f"> 权威源：{authority(kind, md, records)}\n"
                "> 输入来源：storyboard-development SC000001 revision r1；P10 已确认风格与资产\n"
                "> 类型信息：批次/场次范围 剧本版本 取用规则 已有资产复用边界 选型 转译 已选卡 版本 适用媒介 确认来源 例外 模板 方法 设计 继承 母版 变体 参考 状态 WB 触发依据 入口状态 不继承 DIR CAM BLOCK ACT EDIT REAL MARTIAL FANTASY 导演 摄影 调度 表演 剪辑 动作 类型 用途 验证 不能验证 盲区 投喂 被审 对象 判据 证据 结论 责任 复验 生成段 场 镜 相位 模型 画幅 模式 UNIT inventory 上游 范围 不进入 说话身份 覆盖 风格 音频 N2D-P13-T01 N2D-P13-M01 生成声 后期 切点 音乐 听审 冻结 机械 专业 媒体 未决事项\n"
                "> 资产引用：图1 渡口茶棚；图2 林晚；图3 周砚；图4 油纸账簿\n\n" + body)
    doc.write_text(body, encoding="utf-8")
    dump(root / rp, {"schema_version":2, "artifact_id":artifact, "workline":wl, "phase":phase,
                     "kind":kind, "revision":revision, "document":{"path":md,"sha256":digest(doc)}, "records":records})
    return {"artifact_id":artifact,"phase_anchor":"N2D-"+phase,"path":md,"record_path":rp,"kind":kind,
            "revision":revision,"workline":wl,"sha256":digest(doc),"record_sha256":digest(root/rp)}


def rec(ident, kind, data):
    return {"id":ident,"kind":kind,"locator":{"heading":ident,"block":1},"uses":[],"data":data}


def ref(artifact, record, revision="r1", wl="line-a"):
    return {"scope":{"project":"demo","workline":wl},"artifact_id":artifact,"record_id":record,"revision":revision}


def figure_inventory(root, wl, figures, counts, asset_ids):
    data = dict(unit_ids=["SC000001"], scene_ids=["SC000001"], asset_ids=asset_ids,
                category_counts={name: counts.get(name, 0) for name in CATEGORIES},
                image_figures=[dict(figure_number=n, image_target_ref=ref(aid, key, wl=wl), state="active")
                               for n, aid, key in figures],
                white_block_checks=[dict(scene_id="SC000001", trigger_codes=[], required=False,
                                         evidence_locator="INV")])
    return pair(root, "P10", "asset_inventory", "inventory-" + wl, "inventory.md",
                [rec("INV-" + wl, "inventory", data)], wl=wl)


def event_board():
    from test_p11_panel_delivery_files import board_record
    board = board_record()
    board["id"] = "BOARD-001"
    data = board["data"]
    data["entry_state"] = {"scene_ref": ref("scenes", "ROOM"), "geometry_anchors": ["door", "table"],
                           "prop_positions": [{"prop_ref": ref("props", "CUP"), "position": "hand",
                                               "condition": "intact"}], "occupants": []}
    data["state_events"] = [{
        "id": "E1", "story_order": 0, "instance_ref": "CUP",
        "shot_or_phase_ref": {"kind": "shot", "id": "SC000001-SH0001"},
        "changes": {"position": {"from": "hand", "to": "table"}}}]
    return board


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(CLI.parent))
        cls.addClassCleanup(sys.path.remove, str(CLI.parent))
        import production  # Register the installed production modules.


    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "root"
        self.root.mkdir()
        self.staging = self.base / "staging"
        self.staging.mkdir()
        (self.root / "script.md").write_text("庭院。")
        self.config = self.root / "production-project.json"
        self.state = self.root / "production-state.json"
        self.input = self.base / "input.json"
        self.cfg = {"schema_version":2,"production_project_id":"demo","title":"Demo","production_root":".",
                    "scope":{"enabled_phases":["P10","P11","P12","P13","P14"],"workline":"line-a"},
                    "script_input":{"path":"script.md","revision":"script-r1","scope":"all","external_read_only":False},
                    "production_spec":{},"output_paths":OUTPUTS,"records_root":"records","state_file":"production-state.json"}
        dump(self.input,self.cfg)
        self.run_cli("init","--config",self.config,"--input",self.input,"--apply")
    def run_cli(self,*args,expected=0):
        p = subprocess.run([sys.executable,str(CLI),*map(str,args)],capture_output=True,text=True,
                           env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
        self.assertEqual(p.returncode,expected,p.stdout+p.stderr)
        return json.loads(p.stdout)
    def fixtures(self):
        asset = rec("ASSET","asset",{"asset_id":"ASSET","category":"scenes","template_id":"SCENE-MASTER",
                                "reference_roles":["geometry"],"source_refs":[]})
        target = rec("TARGET","image_target",{"asset_id":"ASSET","category":"scenes","template_id":"SCENE-MASTER",
                                 "reference_roles":["geometry"],"source_refs":[],"asset_ref":ref("scenes","ASSET")})
        from test_p12_deliverable_contract import scene_body
        target["locator"]["heading"] = "图1｜渡口茶棚｜场景母版"
        target["uses"] = [ref("scenes","ASSET")]
        inv = rec("INV","inventory",{"unit_ids":["SC000001"],"scene_ids":["SC000001"],
                 "category_counts":{x:int(x=="scenes") for x in CATEGORIES},"asset_ids":["ASSET"],
                 "image_figures":[{"figure_number":1,"image_target_ref":ref("scenes","TARGET"),"state":"active"}],
                 "white_block_checks":[{"scene_id":"SC000001","trigger_codes":[],"required":False,"evidence_locator":"INV"}]})
        return [pair(self.staging,"P10","asset_inventory","inventory","inventory.md",[inv]),
                pair(self.staging,"P10","asset_supplement","scenes","scenes.md",[asset,target],
                     prompt_text={"TARGET": scene_body()})]
    def publish(self,artifacts,apply=True,expected=0):
        state=json.loads(self.state.read_text());state["artifacts"]=artifacts;dump(self.input,state)
        args=["update-state","--config",self.config,"--input",self.input,"--staging-dir",self.staging]
        return self.run_cli(*args,*(["--apply"] if apply else []),expected=expected)
    def test_planning_generations_are_not_interchangeable(self):
        from production_records import check_planning_record
        from production_state import Error, config
        active = json.loads(self.config.read_text())
        self.assertEqual(active["production_spec"]["planning_contract"], "director_segments_v1")
        for marker in ("", "director_segments_v2", None):
            with self.assertRaises(Error):
                config(self.config, dict(active, production_spec={"planning_contract": marker}))
        for historical in ({"source_intents": []}, {"segment_plan": []}):
            check_planning_record(self.cfg, "storyboard", historical, "scene")
        for cfg, kind, payload in (
                (self.cfg, "storyboard", {"planning_contract": "director_segments_v1"}),
                (active, "storyboard", {"segment_plan": []}),
                (active, "generation_segment", {"ordered_spans": []}),
                (self.cfg, "generation_segment", {"director_segment_ref": {}})):
            with self.assertRaises(Error) as raised:
                check_planning_record(cfg, kind, payload, "scene")
            self.assertEqual(raised.exception.code, "BOARD_PLAN_MISMATCH")

    def test_trajectory_draft_without_fabricated_shots(self):
        from production_compile import compile_registered
        from production_records import validate_state_pairs
        from production_state import Error
        artifacts = self.fixtures()
        inv = artifacts[0]
        obj = json.loads((self.staging / inv["record_path"]).read_text())
        drawings = []
        for number, kind in enumerate(("INITIAL_PANORAMA", "PERSON_TRAJECTORY", "DUAL_TRAJECTORY"), 2):
            item = rec(kind, "trajectory_prompt", dict(scene_id="SC000001", representation=kind,
                                                       video_reference=False, shot_refs=[]))
            item["locator"]["heading"] = f"图{number}｜茶棚｜{kind}"
            item["uses"] = [ref("scenes", "TARGET") if number == 2 else ref("board", "INITIAL_PANORAMA")]
            drawings.append(item)
            obj["records"][0]["data"]["image_figures"].append(
                dict(figure_number=number, image_target_ref=ref("board", kind), state="active"))
        artifacts[0] = pair(self.staging, "P10", "asset_inventory", "inventory", "inventory.md", obj["records"])
        artifacts.append(pair(self.staging, "P11", "storyboard", "board", "SC000001.md", drawings))
        self.publish(artifacts)
        for item in drawings:
            result, _ = compile_registered("image", self.config, "line-a", "board", item["id"])
            self.assertEqual(result["prompt"], "实际提示词 " + item["id"])
        state = json.loads(self.state.read_text())
        next(r for r in state["phases"] if r["phase"] == "P11")["lifecycle"] = "ready_for_review"
        with self.assertRaises(Error) as caught:
            validate_state_pairs(self.root, artifacts, state)
        self.assertEqual(caught.exception.code, "INCOMPLETE_PHASE_DELIVERY")

    def test_complete_scene_body(self):
        from test_p12_deliverable_contract import build, board_md
        from production_project import records
        from production_storyboard import storyboard_body
        from production_state import ConfigError
        root = self.base / "scene"
        build(root)
        rows = records(root / "production-project.json", "line-a")[2]
        row = next(r for r in rows if r["kind"] == "storyboard")
        text = board_md()
        self.assertEqual(storyboard_body(text, row), text.strip())
        tail = "## SC000001-SH0002"
        for damage in (text.split("导演意图")[0], text.split("## SC000001-SH")[0],
                       text.split(tail)[0], text.replace(tail, "## SC000002-SH0002"),
                       text.replace("衣料轻响。", "<!--待补-->"),
                       text.replace("5秒", "6秒"), text.replace("PH1、PH2", "PH2、PH1"),
                       text.replace("桌沿压低前景，门口人影由虚转实。", ""),
                       text.replace("周砚垂眼，右手悬停在账簿上方，林晚停住手。", "同上"),
                       text.replace("剪辑：", "声音："), text + tail + "｜重复",
                       text.replace(tail, "~~~text\n" + tail) + "~~~\n"):
            with self.assertRaises(ConfigError) as caught:
                storyboard_body(damage, row)
            self.assertEqual(caught.exception.code, "STORYBOARD_BODY_INVALID")
            self.assertEqual(caught.exception.diagnostic["evidence"]["scene"], "SC000001")
            self.assertEqual(storyboard_body(text, row), text.strip())

        quiet = text.split(tail)[0].split("叙事任务：")[0] + """叙事任务：等候未果，空门外始终无人。
摄影：中景，35毫米，平视固定。
构图：门框压在前景，远处空无一人。
调度：空镜无人，桌椅原位。
表演与动作：门外雨线持续落下。
光影：门槛反光稳定。
声音：雨声不断。
台词：无
剪辑：雨声接下场。
场出口与衔接：空门保持，无人进出。
"""
        row["payload"]["ordered_shots"].pop()
        self.assertIn("空镜无人", storyboard_body(quiet, row))

    def snapshot(self):
        return {str(p.relative_to(self.root)): digest(p) if p.is_file() else None
                for p in self.root.rglob("*")}

    def test_external_relative_publish_uses_single_authorized_input(self):
        script = self.base.parent / (self.base.name + "-script.md")
        self.addCleanup(script.unlink, missing_ok=True)
        (self.root / "script.md").rename(script)
        for file in (self.config, self.state):
            data = json.loads(file.read_text())
            data["script_input"]["path"] = "../../" + script.name
            if file == self.config:
                data["script_input"]["external_read_only"] = True
            dump(file, data)
        before = self.snapshot()
        dry = self.publish([], apply=False)["result"]
        self.assertFalse(dry["applied"])
        self.assertEqual(dry["changed_artifacts"], [])
        self.assertEqual(before, self.snapshot())
        script.write_text("庭外。")
        self.assertEqual(self.publish([], False, 1)["code"], "SCRIPT_CHANGED")
        self.assertEqual(before, self.snapshot())
        script.write_text("庭院。")
        self.publish(self.fixtures())
        self.assertEqual(self.run_cli("recover", "--config", self.config)["result"]["state"]
                         ["script_input"]["path"], "../../" + script.name)
        data = json.loads(self.config.read_text())
        data["script_input"]["external_read_only"] = False
        dump(self.config, data)
        before = self.snapshot()
        self.assertEqual(self.publish([], False, 1)["code"], "EXTERNAL_INPUT_NOT_AUTHORIZED")
        self.assertEqual(before, self.snapshot())

    def test_startup_rejects_same_bytes_through_file_or_directory_link(self):
        folder = self.base / "source"
        folder.mkdir()
        script = folder / "script.md"
        (self.root / "script.md").rename(script)
        for path in (self.config, self.state):
            data = json.loads(path.read_text())
            data["script_input"]["path"] = "../source/script.md"
            if path == self.config:
                data["script_input"]["external_read_only"] = True
            dump(path, data)
        self.assertFalse(self.publish([], apply=False)["result"]["applied"])
        moved = self.base / "original.md"
        script.rename(moved)
        other = self.base / "same.md"
        other.write_bytes(moved.read_bytes())

        def rejected():
            before = self.snapshot()
            self.assertEqual(self.publish([], False, 1)["code"], "SCRIPT_INPUT_SYMLINK")
            self.assertEqual(before, self.snapshot())

        for target in (moved, other):
            script.symlink_to(target)
            rejected()
            script.unlink()
        moved.rename(script)
        real = folder.rename(self.base / "moved")
        folder.symlink_to(real, target_is_directory=True)
        rejected()
        folder.unlink()
        real.rename(folder)
        result = self.publish([], apply=False)["result"]
        self.assertFalse(result["applied"])
        self.assertEqual(result["changed_artifacts"], [])

    def test_basis_interruption_restores_both_files(self):
        from unittest.mock import patch
        from test_task_contract import fixture
        import production_contract as contract
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = fixture(root)
            tid = "N2D-P10-T01"
            job = dict(budget=dict(limit=500000, reserve=100, output=100))
            request = (*args, tid, None, job)
            contract.execute(*request, apply=True, preview_id=contract.execute(*request)["preview_id"])
            preview = contract.switch_basis(*args)
            contract.switch_basis(*args, True, preview["preview_id"])
            job["review"] = "逐场核过原稿"
            token = contract.execute(*request)["preview_id"]
            def snapshot():
                return {p:p.read_bytes() for p in root.rglob("*") if p.is_file()}
            baseline = snapshot()
            replace = os.replace
            def interrupt(src, dst):
                if Path(dst) == root/"production-state.json" and "next" in Path(src).parts:
                    raise OSError("state switch")
                replace(src, dst)
            with patch("os.replace", side_effect=interrupt), self.assertRaises(OSError):
                contract.execute(*request, apply=True, preview_id=token)
            self.assertEqual(snapshot(), baseline)
            contract.execute(*request, apply=True, preview_id=token)
            self.assertNotEqual(snapshot(), baseline)

    def test_publish_rechecks_source_link_and_concurrent_state(self):
        from unittest.mock import patch
        import production_records as records
        from production_state import Error
        script = self.root / "script.md"
        alternate = self.root / "another.md"
        alternate.write_bytes(script.read_bytes())
        new = dict(json.loads(self.state.read_text()), artifacts=self.fixtures())
        original = records.verify_figure_history

        def race(*args):
            original(*args)
            if change == "state":
                self.state.write_bytes(state_bytes + b" ")
            else:
                script.unlink()
                script.symlink_to(alternate)

        state_bytes = self.state.read_bytes()
        for change in ("state", "link"):
            with self.subTest(change=change), patch.object(records, "verify_figure_history", race):
                with self.assertRaises(Error) as caught:
                    records.publish_pairs(self.config, new, self.staging, True)
                self.assertEqual(caught.exception.code, "PUBLICATION_CONFLICT")
                self.assertFalse((self.root / new["artifacts"][0]["path"]).exists())
                if change == "state":
                    self.assertEqual(self.state.read_bytes(), state_bytes + b" ")
                    self.state.write_bytes(state_bytes)

    def test_publish_missing_record_and_protected_source(self):
        artifacts = self.fixtures()
        before = self.snapshot()
        (self.staging / artifacts[0]["record_path"]).unlink()
        self.assertEqual(self.publish(artifacts, expected=1)["code"], "SOURCE_MISSING")
        self.assertEqual(before, self.snapshot())
        artifacts = self.fixtures()
        protected = self.root / artifacts[0]["path"]
        protected.parent.mkdir(parents=True)
        (self.root / "script.md").rename(protected)
        for file in (self.config, self.state):
            data = json.loads(file.read_text())
            data["script_input"]["path"] = artifacts[0]["path"]
            dump(file, data)
        before = self.snapshot()
        self.assertEqual(self.publish(artifacts, expected=1)["code"], "UNREGISTERED_TARGET_EXISTS")
        self.assertEqual(before, self.snapshot())

    def test_failed_first_publication_removes_only_new_outputs(self):
        from unittest.mock import patch
        from production_records import publish_pairs
        new = dict(json.loads(self.state.read_text()), artifacts=self.fixtures())
        (self.root / "records").mkdir()
        before = self.snapshot()
        replace = os.replace

        def interrupt(src, dst):
            if Path(dst) == self.state:
                raise OSError("state switch failed")
            return replace(src, dst)

        with patch.object(os, "replace", interrupt), self.assertRaisesRegex(OSError, "state switch"):
            publish_pairs(self.config, new, self.staging, True)
        self.assertEqual(before, self.snapshot())

    def test_process_death_blocks_reads_then_restores_prior_pair(self):
        fixtures = self.fixtures()
        self.publish(fixtures)
        before = self.snapshot()
        inv = fixtures[0]
        doc = self.staging / inv["path"]
        doc.write_bytes(doc.read_bytes() + b"\n")
        inv.update(revision="r2", sha256=digest(doc))
        record = self.staging / inv["record_path"]
        obj = json.loads(record.read_text())
        obj["revision"] = inv["revision"]
        obj["document"]["sha256"] = inv["sha256"]
        dump(record, obj)
        inv["record_sha256"] = digest(record)
        self.publish(fixtures, apply=False)
        # Kill the actual writer without Python finally/exception cleanup.
        program = """
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import production
real = os.replace
target = Path(sys.argv[2])
def interrupt(src, dst):
    if Path(dst) == target:
        if target.name != "production-state.json":
            real(src, dst)
        os._exit(72)
    real(src, dst)
os.replace = interrupt
sys.exit(production.main(sys.argv[3:]))
"""
        for target in (self.root / inv["path"], self.state):
            with self.subTest(target=target):
                proc = subprocess.run([sys.executable, "-c", program, CLI.parent, target,
                                       "update-state", "--config", self.config, "--input", self.input,
                                       "--staging-dir", self.staging, "--apply"], capture_output=True)
                self.assertEqual(proc.returncode, 72, proc.stderr + proc.stdout[:300])
                self.assertEqual(digest(self.root / inv["path"]), inv["sha256"])
                self.assertEqual(digest(self.state), before[self.state.name])
                self.assertEqual(self.run_cli("recover", "--config", self.config, expected=1)["code"],
                                 "PUBLICATION_INTERRUPTED")
                if target == self.state:
                    backup = self.root / ".production-rollback" / "old" / inv["path"]
                    saved = backup.read_bytes()
                    backup.write_bytes(b"changed")
                    failed = self.run_cli("recover", "--config", self.config,
                                          "--rollback-publication", expected=1)
                    self.assertEqual(failed["code"], "PUBLICATION_BACKUP_CHANGED")
                    self.assertTrue(backup.exists())
                    backup.write_bytes(saved)
                self.run_cli("recover", "--config", self.config, "--rollback-publication")
                self.assertEqual(before, self.snapshot())
        self.publish(fixtures)
        self.assertEqual(digest(self.root / inv["record_path"]), inv["record_sha256"])
        self.run_cli("recover", "--config", self.config)

    def test_publish_dry_run_query_compile_and_tamper(self):
        fixtures=self.fixtures()
        self.publish(fixtures,False)
        self.assertFalse((self.root/fixtures[0]["path"]).exists())
        self.publish(fixtures)
        q=self.run_cli("project","query","--config",self.config,"--workline","line-a","--kind","image_target")
        self.assertEqual(q["result"]["records"][0]["source_locator"]["record_path"],fixtures[1]["record_path"])
        c=self.run_cli("compile","image","--config",self.config,"--workline","line-a","--artifact","scenes","--record","TARGET")
        from test_p12_deliverable_contract import scene_body
        self.assertEqual(c["result"]["prompt"], scene_body())
        self.run_cli("recover","--config",self.config)
        f=self.root/fixtures[1]["record_path"]
        f.write_text("{}")
        self.run_cli("project","context","--config",self.config,"--workline","line-a",expected=1)
    def test_reject_mixed_wrong_digest_and_config(self):
        artifacts=self.fixtures()
        md=self.staging/artifacts[0]["path"]
        md.write_text(md.read_text()+"\n```json\n{}\n```\n")
        self.publish(artifacts,expected=1)
        self.assertEqual(json.loads(self.state.read_text())["artifacts"],[])
        bad=dict(self.cfg,output_paths={"assets":"somewhere"})
        dump(self.config,bad)
        self.run_cli("config","--config",self.config,expected=1)
    def test_legacy_gate_and_empty_migration(self):
        cfg=dict(self.cfg,schema_version=1,output_paths={})
        cfg.pop("records_root")
        state=json.loads(self.state.read_text());state["schema_version"]=1
        dump(self.config,cfg);dump(self.state,state)
        self.run_cli("state","--config",self.config,expected=1)
        plan=self.run_cli("project","migrate-layout","--config",self.config)
        self.assertFalse(plan["result"]["applied"])
        self.run_cli("project","migrate-layout","--config",self.config,"--apply")
        self.assertEqual(json.loads(self.config.read_text())["schema_version"],2)
        self.assertEqual((self.root/"script.md").read_text(),"庭院。")
    def test_nonempty_migration_preserves_md_and_script(self):
        artifacts=self.fixtures()
        old_state=json.loads(self.state.read_text());old_state["schema_version"]=1
        cfg=dict(self.cfg,schema_version=1,output_paths={});cfg.pop("records_root")
        old_artifacts=[]
        for a in artifacts:
            obj=json.loads((self.staging/a["record_path"]).read_text())
            src=(self.staging/a["path"]).read_text()
            old_path=self.root/(a["artifact_id"]+".md")
            old_path.write_text(src+"".join("\n<!-- N2D-RECORD: "+r["id"]+" -->\n\n```json\n"+json.dumps({"id":r["id"],"kind":r["kind"],"locator":r["locator"],"uses":r["uses"],**r["data"]},ensure_ascii=False)+"\n```\n" for r in obj["records"]))
            old_artifacts.append({k:v for k,v in a.items() if k not in ("record_path","record_sha256")} | {"path":old_path.name,"sha256":digest(old_path)})
        old_state["artifacts"]=old_artifacts;dump(self.config,cfg);dump(self.state,old_state)
        before={p.name:digest(p) for p in self.root.iterdir() if p.is_file()}
        result=self.run_cli("project","migrate-layout","--config",self.config)
        self.assertEqual(result["result"]["blockers"],[])
        self.assertEqual({p.name:digest(p) for p in self.root.iterdir() if p.is_file()},before)
        self.run_cli("project","migrate-layout","--config",self.config,"--apply")
        q=self.run_cli("project","query","--config",self.config,"--workline","line-a","--kind","image_target")
        self.assertEqual(q["result"]["records"][0]["id"],"TARGET")
        self.assertEqual((self.root/"script.md").read_text(),"庭院。")
        self.assertEqual(digest(self.base/"root.pre-layout-v2"/"scenes.md"),before["scenes.md"])

    def test_migration_rebinds_verified_old_document_hash_and_refuses_conflict(self):
        from copy import deepcopy
        cfg=dict(self.cfg,schema_version=1,output_paths={});cfg.pop("records_root")
        state=json.loads(self.state.read_text());state["schema_version"]=1
        artifacts=self.fixtures()
        old=[]
        # Write target first so inventory's old ref can contain a verified digest.
        for a in reversed(artifacts):
            obj=json.loads((self.staging/a["record_path"]).read_text())
            md=(self.staging/a["path"]).read_text()
            if a["artifact_id"]=="inventory":
                obj["records"][0]["data"]["image_figures"][0]["image_target_ref"]["sha256"]=old[0]["sha256"]
            path=self.root/(a["artifact_id"]+".md")
            path.write_text(md+"".join("\n<!-- N2D-RECORD: "+r["id"]+" -->\n\n```json\n"+
                json.dumps({"id":r["id"],"kind":r["kind"],"locator":r["locator"],"uses":r["uses"],**r["data"]},
                           ensure_ascii=False)+"\n```\n" for r in obj["records"]))
            old.append({k:v for k,v in a.items() if k not in ("record_path","record_sha256")}|
                {"path":path.name,"sha256":digest(path)})
        state["artifacts"]=old;dump(self.config,cfg);dump(self.state,state)
        conflict=self.root/artifacts[0]["path"]
        conflict.parent.mkdir(parents=True)
        conflict.write_text("existing file")
        before={p:digest(p) for p in self.root.rglob("*") if p.is_file()}
        plan=self.run_cli("project","migrate-layout","--config",self.config,expected=2)
        self.assertEqual(plan["result"]["blockers"][0]["code"],"MIGRATION_PATH_CONFLICT")
        self.run_cli("project","migrate-layout","--config",self.config,"--apply",expected=1)
        self.assertEqual(before,{p:digest(p) for p in self.root.rglob("*") if p.is_file()})
        conflict.unlink()
        self.run_cli("project","migrate-layout","--config",self.config,"--apply")
        inv=json.loads((self.root/artifacts[0]["record_path"]).read_text())
        new_ref=inv["records"][0]["data"]["image_figures"][0]["image_target_ref"]
        self.assertEqual(new_ref["sha256"],digest(self.root/artifacts[1]["path"]))
        self.assertNotEqual(new_ref["sha256"],old[0]["sha256"])

    def test_lookup_publication_history_and_rollback(self):
        artifacts = self.fixtures()
        inv = artifacts[0]
        path = self.staging/inv["record_path"]
        def assign(code, revision):
            doc = json.loads(path.read_text())
            doc["revision"] = revision
            doc["records"][0]["data"]["image_figures"][0]["lookup_code"] = code
            dump(path, doc)
            inv.update(record_sha256=digest(path), revision=revision)
        for code in ("chr/001", "scn/003", "brg/001", "scn/000"):
            assign(code, "r1")
            self.publish(artifacts, expected=1)
            self.assertFalse((self.root/inv["record_path"]).exists())
        assign("scn/001", "r1")
        self.publish(artifacts)
        before = self.snapshot()
        assign("scn/002", "r2")
        self.publish(artifacts, expected=1)
        self.assertEqual(self.snapshot(), before)
        for key in ("图1", "scn/001", "TARGET", "ASSET"):
            result = self.run_cli("project","query","--config",self.config,"--workline","line-a",
                                  "--kind","asset_index","--id",key,expected=2)["result"]
            self.assertEqual(result["records"][0]["source_locator"]["record_id"], "TARGET")
            self.assertEqual(result["records"][0]["lookup_code"], "scn/001")
            self.assertFalse(result["records"][0]["usages"])

    def test_lookup_allocation_is_class_local_and_append_only(self):
        from production_records import propose_lookup_codes, lookup_family, validate_data
        from production_state import Error
        families = {9:"chr", 6:"pos", 2:"scn", 3:"prp", 5:"stb", 7:"chr", 8:None}
        codes = propose_lookup_codes({}, families)
        self.assertEqual(codes, {2:"scn/001", 3:"prp/001", 5:"stb/001", 6:"pos/001", 7:"chr/001", 9:"chr/002"})
        history = {n:dict(lookup_code=c, state="retired" if n==9 else "active") for n,c in codes.items()}
        self.assertEqual(propose_lookup_codes(history, {1:"chr", 7:"chr"}), {**codes, 1:"chr/003"})
        with self.assertRaises(Error):
            propose_lookup_codes(history, {10:"brg"})
        self.assertIsNone(lookup_family(dict(kind="panel", payload=dict(selection_kind="manual_previs"))))
        self.assertEqual(lookup_family(dict(kind="panel", payload=dict(selection_kind="production"))), "stb")
        self.assertIsNone(lookup_family(dict(kind="image_target", payload=dict(template_id="WHITE-EMPTY"))))
        inv = self.fixtures()[0]
        data = json.loads((self.staging/inv["record_path"]).read_text())["records"][0]["data"]
        first = data["image_figures"][0]
        first.update(lookup_code="scn/001", state="retired")
        data["image_figures"].append(dict(first, figure_number=2, state="active",
                                          image_target_ref=ref("scenes", "OTHER")))
        with self.assertRaises(Error) as failure:
            validate_data("inventory", data)
        self.assertEqual(failure.exception.code, "INVALID_LOOKUP_CODE")

    def test_figure_renumbering_is_rejected_without_writes(self):
        artifacts=self.fixtures();self.publish(artifacts)
        prior=digest(self.state)
        p=self.staging/artifacts[0]["record_path"]
        obj=json.loads(p.read_text());obj["records"][0]["data"]["image_figures"][0]["figure_number"]=2
        obj["revision"]="r2";dump(p,obj);artifacts[0].update(record_sha256=digest(p),revision="r2")
        self.publish(artifacts,expected=1)
        self.assertEqual(digest(self.state),prior)

    def test_registered_video_capacity_and_shot_integrity(self):
        # Full I02 delivery: nine-title prompt + wiring table + manual previs.
        from test_n2d_p12_integration import _write_pair, _rec_at
        board = rec("BOARD","storyboard",{"scene_id":"SC000001","ordered_shots":[
            {"shot_id":"SC000001-SH0001","duration_budget_ms":16000,"phase_ids":["PH1"],
             "locator":{"heading":"BOARD","block":0},"professional_refs":[],"sound_refs":[],
             "camera":{"shot_size":"中景","equivalent_focal_mm":50,"angle":"平视","movement":"固定","purpose":"交代位置"}}],
            "entry_state":{},"exit_state":{},"state_events":[],"style_ref":{},
            "white_block_check":{"required":False,"trigger_codes":[],"evidence_locator":{"heading":"BOARD","block":0}}})
        from test_production_acceptance_gates_728 import user_decision
        spec = {"aspect_ratio": "9:16", "medium": "live_action"}
        config = json.loads(self.config.read_text())
        config["production_spec"] = spec
        dump(self.config, config)
        state = json.loads(self.state.read_text())
        state["decisions"] = [user_decision("FRAME", "production_requirements", spec, {"project": "demo"}),
                              user_decision("TEXT", "storyboard_artifact", False,
                                            {"project": "demo", "workline": "line-a", "phase": "P11"})]
        dump(self.state, state)
        style = rec("STYLE", "style", {"style_ref": {
            "id": "01", "version": "1", "branch": "live_action",
            "confirmation_source": "用户确认真人写实风格"}, "slot_decisions": []})
        inv=rec("INV","inventory",{"unit_ids":["SC000001"],"scene_ids":["SC000001"],
            "category_counts":{x:0 for x in CATEGORIES},"asset_ids":[],
            "image_figures":[],"white_block_checks":[{"scene_id":"SC000001","trigger_codes":[],"required":False,"evidence_locator":"INV"}]})
        plan=rec("WIRING","reference_plan",{"segment_ref":ref("video","SEG000001"),
            "reference_plan":[],"reference_bindings":[]})
        plan["locator"]["block"]=0
        segment=rec("SEG000001","generation_segment",{"model_key":"seedance-2.5","planned_generation_duration_ms":6000,
            "entry_state_ref":ref("board","BOARD"),"exit_state_ref":ref("board","BOARD"),
            "reference_plan_ref":ref("wiring","WIRING"),"ordered_spans":[{"span_id":"S1","shot_ref":"SC000001-SH0001",
            "source_domain":"shot:SC000001-SH0001","source_interval":{"domain":"shot:SC000001-SH0001","start_ms":0,"end_ms":6000},
            "local_interval":{"domain":"segment","start_ms":0,"end_ms":6000},"phase_refs":["PH1"]}],
            "white_block_checks":[{"scene_id":"SC000001","entry_span_id":"S1","trigger_codes":[],"required":False,"entry_white_ref":None}],
            "sound_refs":[],"voice_refs":[],"style_ref":ref("style","STYLE"),
            "shot_map":[{"local_shot_number":1,"shot_ref":"SC000001-SH0001",
                "local_interval":{"domain":"segment","start_ms":0,"end_ms":6000},
                "phase_refs":["PH1"],"professional_refs":[]}]})
        # Choose actual registered adapter in this repo.
        segment["data"]["model_key"]="happywan"
        prompt=(
            "【画幅风格】\n9:16真人写实，低饱和自然光。\n"
            "【STYLE｜视觉风格 · 全片锁死】\n"
            "成像与形体：真人摄影，成年人物比例自然，肤色与发丝细节真实。\n"
            "影调：午后柔光，暗部保有层次。\n色彩：低饱和暖灰与木色。\n"
            "空气介质：清晰干净的室内空气。\n光学与构图：中景自然透视。\n"
            "材质：旧木、棉麻与纸张纹理真实。\n特效语言：日常真实物理。\n"
            "视觉例外：室内人物保留自然肤色与真实空间。\n"
            "【场景资产】\n木桌与木椅保持原位。\n"
            "时段光影：主光从西窗斜入 · 柔和散射自然光 · 暖白偏中性 · 午后真实窗光 · 东墙木地反射补光。\n"
            "【核心人物】\n甲坐在桌旁，身份造型沿用设定。\n"
            "【PERFORMANCE｜表演与动作 · 全片锁死】\n"
            "表演幅度与细节：克制观察，抬眼与手指轻收呈现反应。\n"
            "动作动势与物理反馈：自然步幅、重心转换与布料轻微反馈。\n"
            "节奏与运动表现：自然停顿，短句清楚。\n"
            "摄影与表演配合：固定观察让眼神和手势可读。\n"
            "【站位声明】\n甲坐在桌旁，右手持杯。\n"
            "【时间轴分镜】\n"
            "00:00-00:06 [镜头1] 中景 · 50mm等效 · 平视 · 固定（交代位置）。"
            "画面主体：甲坐在桌旁，把杯放向桌面。镜内相位 00:01.000–00:02.000：甲松手。"
            "声音：室内环境声。\n"
            "【音效】\n室内环境声。\n"
            "【强制禁止项】\n不增加额外人物或对白。"
        )
        wiring_md=("## WIRING\n\n| 稳定参考号 | 素材中文名称 | 种类 | 实际来源/目标标题 | 只控制什么 | 不控制什么 | 状态 | 实际平台绑定 |\n"
                   "|---|---|---|---|---|---|---|---|\n")
        previs_rec=_rec_at("PREVIS","previs_prompt","SEG000001｜预演",0,
            {"segment_ref":ref("video","SEG000001"),
             "panels":[{"panel_number":1,"local_shot_number":1,"shot_ref":"SC000001-SH0001",
                        "shot_size":"中景","page_number":1}],
             "style_ref":ref("style","STYLE")})
        fence=chr(96)*3
        previs_md=("## SEG000001｜预演\n\n本段要验什么：杯与手的关系。\n风险提示：镜1杯沿可能被挡。\n预演提示词：\n"
                   "### SEG000001｜第01页\n\n"+fence+"text\n"
                   "生成一张单格人工预演故事板，恰好一格。\n"
                   "第1格：〔镜1 中景〕主体位置：甲在木桌旁；朝向：侧身朝桌；视线：看向杯沿；动作：松手放杯；机位：平视固定；光源：侧窗柔光。\n"
                   "格内不渲染文字、镜号或水印。\n"+fence+"\n看图先查三点：镜1杯在桌上，悬空即错；镜1手在杯旁，穿杯即错；镜1光从侧面来，逆转即错。\n")
        previs_rec["data"]["feed_sha256"]=hashlib.sha256(prompt.encode()).hexdigest()
        video_md="## SEG000001\n\n"+fence+"text\n"+prompt+"\n"+fence+"\n"
        from test_n2d_p12_integration import cup_plan
        board["data"]["ordered_shots"][0]["duration_budget_ms"] = 6000
        planned = cup_plan([0,6000])
        for entry in planned:
            entry["revision"] = "r1"
            entry["spans"][0]["phase_refs"] = ["PH1"]
        board["data"].update(segment_plan=planned,model_key="happywan")
        board["data"]["ordered_shots"][0]["speech"] = []
        segment["data"]["plan_revision"] = "r1"
        fixtures=[pair(self.staging,"P11","storyboard","board","SC000001.md",[board]),
                  _write_pair(self.staging,"P12","reference_plan","wiring","SC000001-wiring.md",[plan],wiring_md),
                  _write_pair(self.staging,"P12","generation_segments","video","SC000001-video.md",[segment],video_md),
                  pair(self.staging,"P10","style_baseline","style","style.md",[style]),
                  pair(self.staging,"P10","asset_inventory","inv","inventory.md",[inv]),
                  _write_pair(self.staging,"P12","previs_prompt","previs","SC000001-previs.md",[previs_rec],previs_md)]
        self.publish(fixtures)
        result=self.run_cli("compile","video","--config",self.config,"--workline","line-a","--artifact","video","--record","SEG000001")
        self.assertEqual(result["result"]["capacity_match"]["model_key"],"happywan")
        self.assertEqual(result["result"]["prompt"],prompt)
        # Exceed confirmed 45-second limit while all other registered structure stays unchanged.
        segment["data"]["planned_generation_duration_ms"]=46000
        plan["data"]["segment_ref"]["revision"]="r2"
        segment["data"]["reference_plan_ref"]["revision"]="r2"
        previs_rec["data"]["segment_ref"]["revision"]="r2"
        fixtures[1]=_write_pair(self.staging,"P12","reference_plan","wiring","SC000001-wiring.md",[plan],wiring_md,revision="r2")
        fixtures[2]=_write_pair(self.staging,"P12","generation_segments","video","SC000001-video.md",[segment],video_md,revision="r2")
        fixtures[5]=_write_pair(self.staging,"P12","previs_prompt","previs","SC000001-previs.md",[previs_rec],previs_md,revision="previs-r2")
        self.publish(fixtures)
        result=self.run_cli("compile","video","--config",self.config,"--workline","line-a","--artifact","video","--record","SEG000001",expected=1)
        self.assertEqual(result["diagnostics"][0]["code"],"MODEL_DURATION_EXCEEDED")

    def test_registered_event_view_and_optional_reverse_links(self):
        from production_records import validate_state_pairs
        from production_state import Error as ConfigError

        def check(board):
            artifact = pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board])
            validate_state_pairs(self.root, [artifact])

        board = event_board()
        data = board["data"]
        check(board)
        data["ordered_shots"][0]["state_event_refs"] = ["E1"]
        check(board)
        data["ordered_shots"][1]["state_event_refs"] = ["E1"]
        with self.assertRaises(ConfigError) as caught:
            check(board)
        self.assertEqual(caught.exception.code, "EVENT_OWNER_MISMATCH")

        board = event_board()
        data = board["data"]
        event = data["state_events"][0]
        event["shot_or_phase_ref"] = {"kind": "phase", "id": "PHASE-1"}
        data["ordered_shots"][1]["phase_ids"].append("PHASE-1")
        data["phases"][0]["state_event_refs"] = ["E1"]
        check(board)
        data["phases"][0]["state_event_refs"] = ["MISSING"]
        with self.assertRaises(ConfigError) as caught:
            check(board)
        self.assertEqual(caught.exception.code, "UNRESOLVED_STATE_EVENT")

    def test_registered_event_needs_a_real_local_owner(self):
        from production_records import validate_state_pairs
        from production_state import Error as ConfigError

        for view, code in (
            (None, "INVALID_EVENT_VIEW_REF"),
            ({"kind": "phase", "id": []}, "INVALID_EVENT_VIEW_REF"),
            ({"kind": "shot", "id": "SC000002-SH0001"}, "UNRESOLVED_EVENT_VIEW_REF"),
            ({"kind": "phase", "id": "ORPHAN"}, "UNRESOLVED_EVENT_VIEW_REF"),
        ):
            with self.subTest(view=view):
                board = event_board()
                board["data"]["phases"].append({"id": "ORPHAN"})
                board["data"]["state_events"][0]["shot_or_phase_ref"] = view
                artifact = pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board])
                with self.assertRaises(ConfigError) as caught:
                    validate_state_pairs(self.root, [artifact])
                self.assertEqual(caught.exception.code, code)
                diag = caught.exception.diagnostic
                self.assertEqual(diag["evidence"]["event_id"], "E1")
                self.assertEqual(diag["field"], "state_events[0].shot_or_phase_ref")
                self.assertEqual(diag["status"], "UNKNOWN" if view is None else "FAIL")

    def test_registered_shot_requires_positive_integer_milliseconds(self):
        from production_records import validate_data
        from production_state import Error

        data = event_board()["data"]
        shot = data["ordered_shots"][0]
        for value in (0, -1, 1.5, True):
            with self.subTest(value=value), self.assertRaises(Error) as caught:
                shot["duration_budget_ms"] = value
                validate_data("storyboard", data)
            self.assertEqual(caught.exception.code, "INVALID_SHOT")
        shot["duration_budget_ms"] = 1
        validate_data("storyboard", data)

    def test_event_preconditions_are_atomic_across_adjacent_shots(self):
        from production_state import Error as ConfigError
        from production_records import validate_data, white_state_at

        data = event_board()["data"]
        data["state_events"].append({
            "id": "E2", "story_order": 1, "instance_ref": "CUP",
            "shot_or_phase_ref": {"kind": "shot", "id": "SC000001-SH0002"},
            "changes": {"condition": {"from": "intact", "to": "broken"},
                        "position": {"from": "hand", "to": "floor"}}})
        original = json.dumps(data)
        with self.assertRaises(ConfigError) as caught:
            validate_data("storyboard", data, "BOARD-001")
        self.assertEqual(caught.exception.code, "STATE_PRECONDITION_CONFLICT")
        diag = caught.exception.diagnostic
        self.assertEqual((diag["actual"], diag["limit"]), ("hand", "table"))
        self.assertEqual(diag["evidence"]["event_id"], "E2")
        self.assertEqual(json.dumps(data), original)
        data["state_events"][1]["changes"]["position"]["from"] = "table"
        validate_data("storyboard", data, "BOARD-001")
        entry = white_state_at(data, {"shot_ref": "SC000001-SH0002", "source_interval": {"start_ms": 0}})
        self.assertEqual(entry["prop_positions"][0]["position"], "table")
        self.assertEqual(entry["prop_positions"][0]["condition"], "intact")

    def test_event_unknown_is_not_confirmation_and_does_not_mask_conflict(self):
        from production_records import validate_data
        from production_state import Error

        data = event_board()["data"]
        data["entry_state"]["prop_positions"][0]["condition"] = None
        event = data["state_events"][0]
        event["changes"] = {"condition": {"from": "intact", "to": "broken"},
                            "position": {"from": "floor", "to": "table"}}
        with self.assertRaises(Error) as caught:
            validate_data("storyboard", data)
        self.assertEqual(caught.exception.code, "STATE_PRECONDITION_CONFLICT")
        event["changes"]["position"]["from"] = "hand"
        with self.assertRaises(Error) as caught:
            validate_data("storyboard", data)
        self.assertEqual(caught.exception.code, "STATE_PRECONDITION_UNVERIFIED")
        self.assertEqual(caught.exception.diagnostic["status"], "UNKNOWN")
        self.assertEqual(data["entry_state"]["prop_positions"][0]["position"], "hand")
        del event["changes"]["condition"]
        del event["id"]
        validate_data("storyboard", data)

    def test_text_only_no_change_unknown_and_offscreen_continuation(self):
        from production_records import validate_state_pairs

        board = event_board()
        data = board["data"]
        data["state_events"] = []
        data["entry_state"] = {"occupants": [{"identity_ref": ref("actors", "A"),
                                              "visibility": "offscreen", "gaze_target": None}]}
        data["exit_state"] = data["entry_state"]
        artifact = pair(self.root, "P11", "storyboard", "board", "SC000001.md", [board])
        validate_state_pairs(self.root, [artifact])
        self.assertEqual(data["state_events"], [])

    def test_white_state_rejects_previous_holder(self):
        from production_records import white_state_at, require_matching_white
        from production_state import Error
        scene=ref("scenes","TARGET")
        actor=ref("actors","ACTOR")
        prop=ref("props","PROP")
        occupant={"identity_ref":actor,"location_anchors":["steps","pillar"],"facing":"north","head_facing":"north",
                  "gaze_target":"door","pose":"stand","held_prop_refs":[prop]}
        held={"prop_ref":prop,"holder_ref":actor,"position":"hand","state":"closed"}
        entry={"scene_ref":scene,"geometry_anchors":["steps","pillar"],"occupants":[occupant],"prop_positions":[held]}
        board={"ordered_shots":[{"shot_id":"SC000001-SH0001","phase_ids":[]},{"shot_id":"SC000001-SH0002","phase_ids":[]}],
               "entry_state":entry,"state_events":[{"id":"E1","instance_ref":"PROP","story_order":1,
                   "shot_or_phase_ref":{"kind":"shot","id":"SC000001-SH0001"},"changes":{"position":{"from":"hand","to":"table"}}}]}
        target={"template_id":"WHITE-BLOCK","white_block":{**entry,"state_key":"entry1","occupants":[dict(occupant,marker_color="blue")]}}
        entry1=white_state_at(board,{"shot_ref":"SC000001-SH0001","source_interval":{"start_ms":0}})
        require_matching_white(entry1,target)
        entry2=white_state_at(board,{"shot_ref":"SC000001-SH0002","source_interval":{"start_ms":0}})
        with self.assertRaises(Error) as error:
            require_matching_white(entry2,target)
        self.assertEqual(error.exception.code,"WHITE_BLOCK_ENTRY_STATE_MISMATCH")

    def test_invalid_figure_target_blocks_publication(self):
        artifacts=self.fixtures()
        p=self.staging/artifacts[0]["record_path"]
        obj=json.loads(p.read_text());obj["records"][0]["data"]["image_figures"][0]["image_target_ref"]["record_id"]="UNKNOWN"
        dump(p,obj);artifacts[0]["record_sha256"]=digest(p)
        self.publish(artifacts,expected=1)
        self.assertEqual(json.loads(self.state.read_text())["artifacts"],[])

if __name__=="__main__":
    unittest.main()
