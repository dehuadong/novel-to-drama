"""Small isolated P10-P12 text-production sample for Issue #222 B04."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "b04-sample"
WORKLINE = "line-a"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_block(rows):
    fence = chr(96) * 3
    lines = []
    for row in rows:
        lines.extend([f"<!-- N2D-RECORD: {row['id']} -->", "", fence + "json",
                      json.dumps(row, ensure_ascii=False), fence, ""])
    return "\n".join(lines)


def write_source(root, relative, prose, rows):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(prose.rstrip() + "\n\n" + record_block(rows), encoding="utf-8")
    return path


def ref(root, artifact_id, revision, relative, record_id):
    return {"scope": {"project": PROJECT, "workline": WORKLINE},
            "artifact_id": artifact_id, "revision": revision,
            "sha256": digest(root / relative), "record_id": record_id}


class P10P12ArtifactRoutingAcceptanceTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8")

    def test_archive_lookup_missing_asset_and_original_task_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "production"
            root.mkdir()
            script = base / "user-script.md"
            config = root / "production-project.json"
            state_path = root / "production-state.json"
            script.write_text(
                "第一场：驿站客堂。驿卒递上一封封缄信。女主角接过信件，拆开看完，抬头说：“我知道了。”"
                "店主仍在柜台后；两名巡夜差役进入大堂，旅客短暂停手后继续收拾行李。",
                encoding="utf-8")
            config.write_text(json.dumps({
                "schema_version": 2, "production_project_id": PROJECT, "title": "B04 isolated sample",
                "production_root": ".", "state_file": "production-state.json",
                "output_paths": {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records",
                "scope": {"enabled_phases": ["P10", "P11", "P12"], "workline": WORKLINE},
                "script_input": {"path": str(script), "revision": "script-r1", "external_read_only": True,
                                 "scope": "episode-001"},
                "production_spec": {"format": "prompt"},
            }, ensure_ascii=False), encoding="utf-8")

            # P10: five role levels are separate category files; all prompts are text-only.
            specs = [
                ("P10-assets/characters/protagonists.md", "p10-protagonists", "CHAR-PROTAG-01",
                 "核心主角｜甲", "成年女子，面部略长，眉形平直，黑发低束，穿靛青交领长衫。四格身份母版：面部、正面全身、严格侧面全身、背面全身；浅灰纯净背景、均匀中性照明。"),
                ("P10-assets/characters/recurring-supporting.md", "p10-recurring", "CHAR-RECUR-01",
                 "常驻配角｜店主乙", "成年男子，肩背厚实，方圆脸，短须修整，发髻低束，穿褐色交领布袍。四格身份母版：面部、正面全身、严格侧面全身、背面全身；浅灰纯净背景、均匀中性照明。"),
                ("P10-assets/characters/episodic-characters.md", "p10-episodic", "CHAR-EPISODIC-01",
                 "阶段角色｜驿卒丙", "成年男子，身形清瘦，面部略窄，黑发简洁短髻，穿灰褐短打、绑腿与旧布鞋。四格身份母版：面部、正面全身、严格侧面全身、背面全身；浅灰纯净背景、均匀中性照明。"),
                ("P10-assets/characters/ensembles.md", "p10-ensembles", "GROUP-PATROL-01",
                 "群像｜巡夜差役", "两名成年巡夜差役，统一深青短袍、皮革腰带与布靴；面貌、身形自然不同。三格群像参考表现服装制式、代表成员及整体密度，不复制同一张脸。"),
                ("P10-assets/characters/extras.md", "p10-extras", "EXTRA-POOL-01",
                 "群演｜客堂旅客", "客堂背景旅客使用群演池：成年男女混合，灰褐、土黄与暗蓝便服，体态面貌自然多样；只承担背景密度，不建立个人身份母版。"),
                ("P10-assets/scenes.md", "p10-scenes", "SCENE-INN-01",
                 "场景｜驿站客堂", "架空古代驿站客堂，木梁、夯土地面、灰泥墙。入口在南侧，柜台固定于北墙，三张长桌沿东西排列，中央留通道。木格窗提供白日漫射光，靠窗长桌较亮，柜台区域自然偏暗。无人场景。"),
                ("P10-assets/props.md", "p10-props", "PROP-OTHER-01",
                 "道具｜柜台木算盘", "一只木制算盘，木框完整，算珠排列整齐，边角有使用磨痕；单体居中，浅灰纯净背景、均匀中性照明。"),
                ("P10-assets/style.md", "p10-style", "STYLE-INN-01",
                 "风格｜测试项目明确选定真人写实", "真人写实成像；架空古代衣料、木石与纸张材质自然可信；灰褐、靛青、暗木色为主；人物板均匀中性照明，场景光源来自真实窗户；不使用无来源轮廓光或现代物件。"),
            ]
            artifacts, rows = [], {}
            for relative, artifact_id, ident, heading, prompt in specs:
                row = {"id": ident, "kind": "asset", "aliases": [heading.split("｜", 1)[-1]],
                       "scene_refs": ["SCENE-001"]}
                rows[ident] = row
                write_source(root, relative, "# " + heading + "\n\n" + prompt, [row])
                artifacts.append({"artifact_id": artifact_id, "path": relative,
                                  "revision": "r1", "kind": "asset_inventory", "workline": WORKLINE})

            # The P10 sealed-letter record is absent at first; only an unrelated prop is indexed.
            props_path = "P10-assets/props.md"
            props_v1_sha = digest(root / props_path)
            letter = {"id": "PROP-LETTER-01", "kind": "asset",
                      "aliases": ["封缄信", "信件"], "scene_refs": ["SCENE-001"]}
            props_v2_prose = (
                "# 道具｜柜台木算盘与封缄信\n\n柜台木算盘沿用既有定义。新增封缄信："
                "一封折叠的米白色厚纸信，纸边有自然纤维毛边，封口以暗红圆形火漆固定，"
                "火漆只有压印纹理，不出现可读文字；单体居中，浅灰纯净背景、均匀中性照明。")
            props_v2_text = props_v2_prose + "\n\n" + record_block([rows["PROP-OTHER-01"], letter])
            props_v2_sha = hashlib.sha256(props_v2_text.encode("utf-8")).hexdigest()

            p10_refs = [
                ref(root, "p10-protagonists", "r1", specs[0][0], "CHAR-PROTAG-01"),
                ref(root, "p10-recurring", "r1", specs[1][0], "CHAR-RECUR-01"),
                ref(root, "p10-episodic", "r1", specs[2][0], "CHAR-EPISODIC-01"),
                ref(root, "p10-ensembles", "r1", specs[3][0], "GROUP-PATROL-01"),
                ref(root, "p10-extras", "r1", specs[4][0], "EXTRA-POOL-01"),
                ref(root, "p10-scenes", "r1", specs[5][0], "SCENE-INN-01"),
                ref(root, "p10-style", "r1", specs[7][0], "STYLE-INN-01"),
                {"scope": {"project": PROJECT, "workline": WORKLINE},
                 "artifact_id": "p10-props", "revision": "r2",
                 "sha256": props_v2_sha, "record_id": "PROP-LETTER-01"},
            ]
            board_row = {
                "id": "SB-001", "kind": "storyboard", "schema_version": 1,
                "scope": {"project": PROJECT, "workline": WORKLINE}, "uses": p10_refs,
                "scenes": [{"id": "SCENE-001", "asset_ref": "SCENE-INN-01"}],
                "beats": [{"id": "BEAT-01", "scene_ref": "SCENE-001",
                           "narrative_function": "驿卒递信，主角接信并回应"}],
                "shots": [
                    {"id": "SHOT-01", "scene_ref": "SCENE-001", "beat_refs": ["BEAT-01"],
                     "camera": {"world_direction": "入口朝柜台", "distance": "全景"},
                     "action": "驿卒沿中央通道走向主角。"},
                    {"id": "SHOT-02", "scene_ref": "SCENE-001", "beat_refs": ["BEAT-01"],
                     "camera": {"world_direction": "西侧朝东", "distance": "中景"},
                     "action": "驿卒递信，主角右手接稳后驿卒松手。"},
                    {"id": "SHOT-03", "scene_ref": "SCENE-001", "beat_refs": ["BEAT-01"],
                     "camera": {"world_direction": "主角斜前方", "distance": "近景"},
                     "action": "主角拆信阅读，抬头说“我知道了。”"},
                ],
                "state_events": [{"id": "STATE-01", "entity": "PROP-LETTER-01",
                                  "from": "驿卒持有", "event": "主角右手接稳后驿卒松手",
                                  "to": "主角持有"}],
                "panels": [],
            }
            board_prose = (
                "# 第01集｜P11文字分镜\n\n"
                "## 空间基准\n入口在南侧，柜台在北墙，中央通道连接入口与柜台；主角在中央长桌东侧，店主在柜台后。\n\n"
                "## 逐镜分镜\nSHOT-01：全景建立入口、中央通道、主角、店主及背景旅客。固定机位。\n"
                "SHOT-02：中景，机位在空间西侧朝东。驿卒递出信件，主角右手接稳后驿卒松手。\n"
                "SHOT-03：近景，主角拆信阅读，抬眼平静说：“我知道了。”两名差役进入后景，旅客短暂停手后继续整理行李。\n\n"
                "## 状态出口\n主角持有封缄信；驿卒双手空出；店主仍在柜台后；差役进入客堂，旅客仍在场。")
            board_path = write_source(root, "P11-storyboards/episode-001.md", board_prose, [board_row])
            artifacts.append({"artifact_id": "p11-board", "path": "P11-storyboards/episode-001.md",
                              "revision": "r1", "kind": "storyboard", "workline": WORKLINE})

            segment_row = {
                "id": "SEG-001", "kind": "generation_segment",
                "uses": p10_refs + [ref(root, "p11-board", "r1",
                                         "P11-storyboards/episode-001.md", "SB-001")],
            }
            video_prose = (
                "# 第01集｜P12视频提示词\n\n"
                "## 管理头（不投喂）\n原任务ID：N2D-P12-T03；生成段ID：SEG-001；来源：SB-001/SHOT-01—SHOT-03。\n"
                "待解决：封缄信资产缺失；回退任务：N2D-P10-T04/PROP-LETTER-01；恢复位置：本文件SEG-001。\n\n"
                "## 七段式正文（独立复制投喂）\n"
                "【画幅风格】9:16竖幅，真人写实，灰褐与靛青色彩，人物、木材和纸张保持自然材质。\n\n"
                "【场景资产】沿用SCENE-INN-01固定布局；计划引用PROP-LETTER-01控制同一封信的纸张与火漆外观，尚未实际挂载。\n\n"
                "【核心人物】CHAR-PROTAG-01为主角，CHAR-RECUR-01为柜台后的店主，CHAR-EPISODIC-01为驿卒；GROUP-PATROL-01为两名差役，EXTRA-POOL-01仅作背景旅客。\n\n"
                "【站位声明】00:00主角在中央长桌东侧，店主在北墙柜台后，驿卒位于南侧入口；差役尚在入口外，旅客位于后景长桌旁。\n\n"
                "【时间轴分镜】00:00–00:02：全景固定机位，驿卒沿中央通道走向主角。00:02–00:05：切至中景，驿卒将同一封信递向主角右手，主角接稳后驿卒松手，纸张轻响同步。00:05–00:08：切至主角斜前方近景，主角拆信阅读，抬眼平静说“我知道了。”两名差役进入后景，不遮挡主角。\n\n"
                "【音效】客堂轻微人声底噪、脚步声与纸张摩擦声；无配乐。\n\n"
                "【强制禁止项】不得复制或改变封缄信实例，不得让信件在交接后回到驿卒手中；不改变入口、柜台和中央通道关系；不增加对白或人物。")
            video_path = write_source(root, "P12-video-prompts/episode-001.md", video_prose, [segment_row])
            artifacts.append({"artifact_id": "p12-segments", "path": "P12-video-prompts/episode-001.md",
                              "revision": "r1", "kind": "generation_segments", "workline": WORKLINE})

            state_path.write_text(json.dumps({
                "schema_version": 2, "production_project_id": PROJECT,
                "script_input": {"path": str(script), "revision": "script-r1", "read_only": True},
                "phases": [{"phase": phase, "lifecycle": "pending", "review_status": "not_started"}
                           for phase in ("P10", "P11", "P12")],
                "current_phase": "P12", "current_task": "N2D-P12-T03",
                "workline": WORKLINE, "range": "episode-001", "status": "in_progress",
                "open_questions": [], "artifacts": artifacts,
            }, ensure_ascii=False), encoding="utf-8")

            script_before = script.read_bytes()
            config_before = config.read_bytes()
            # The five category paths and configured P10/P11/P12 roots are actually present.
            for relative, *_ in specs:
                self.assertTrue((root / relative).is_file(), relative)
            self.assertTrue(board_path.is_file())
            self.assertTrue(video_path.is_file())

            def query(kind, ident):
                return self.cli("project", "query", "--config", config, "--workline", WORKLINE,
                                "--kind", kind, "--id", ident)

            char = query("asset", "CHAR-PROTAG-01")
            self.assertIn(char.returncode, (0, 2), char.stdout + char.stderr)
            self.assertEqual(json.loads(char.stdout)["result"]["records"][0]["source_locator"]["path"],
                             "P10-assets/characters/protagonists.md")
            board = query("storyboard", "SB-001")
            self.assertIn(board.returncode, (0, 2), board.stdout + board.stderr)
            self.assertEqual(json.loads(board.stdout)["result"]["records"][0]["source_locator"]["path"],
                             "P11-storyboards/episode-001.md")
            video_body = video_path.read_text(encoding="utf-8").split("<!-- N2D-RECORD:", 1)[0]
            for section in ("【画幅风格】", "【场景资产】", "【核心人物】", "【站位声明】",
                            "【时间轴分镜】", "【音效】", "【强制禁止项】"):
                self.assertIn(section, video_body)
            self.assertNotIn("N2D-RECORD", video_body)
            segment = query("generation_segment", "SEG-001")
            self.assertIn(segment.returncode, (0, 2), segment.stdout + segment.stderr)
            self.assertEqual(json.loads(segment.stdout)["result"]["records"][0]["source_locator"]["path"],
                             "P12-video-prompts/episode-001.md")

            missing = query("asset", "PROP-LETTER-01")
            self.assertEqual(missing.returncode, 2, missing.stdout + missing.stderr)
            self.assertIn("NO_INDEXED_MATCH",
                          [d["code"] for d in json.loads(missing.stdout)["result"]["diagnostics"]])

            # P10-T04 is the correct repair task and loads the prop-specific method/template.
            sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
            from production_resources import task
            p10 = task("N2D-P10-T04", context={
                "scene_master": False, "scene_five": False, "prop_single": True,
                "prop_four": False, "empty_white": False, "scene_design": False,
                "prop_design": True, "static_vfx": False, "continuity_review": False,
                "state_variant": False, "complex_space": False, "derivative_variants": False,
            })
            p10_ids = {r["id"] for r in p10["resources"]}
            self.assertIn("n2d-p10-m05", p10_ids)
            self.assertIn("n2d-p10-tpl-prop-1", p10_ids)

            # Add the new prop to its fixed category file; update the registered revision only.
            board_before_p10_repair = board_path.read_bytes()
            video_before_p10_repair = video_path.read_bytes()
            (root / props_path).write_text(props_v2_text, encoding="utf-8")
            state = json.loads(state_path.read_text(encoding="utf-8"))
            for item in state["artifacts"]:
                if item["artifact_id"] == "p10-props":
                    item["revision"] = "r2"
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            found = query("asset", "PROP-LETTER-01")
            self.assertEqual(found.returncode, 0, found.stdout + found.stderr)
            self.assertEqual(json.loads(found.stdout)["result"]["records"][0]["source_locator"]["path"],
                             "P10-assets/props.md")
            self.assertEqual(board_path.read_bytes(), board_before_p10_repair)
            self.assertEqual(video_path.read_bytes(), video_before_p10_repair)
            self.assertIn("回退任务：N2D-P10-T04/PROP-LETTER-01", video_path.read_text(encoding="utf-8"))

            # Existing project affected reports the P11 and P12 consumers of the repaired asset.
            change = root / "change-p10.json"
            change.write_text(json.dumps({
                "scope": {"project": PROJECT, "workline": WORKLINE},
                "artifact_id": "p10-props", "revision": "r1",
                "sha256": props_v1_sha, "record_id": "PROP-LETTER-01",
            }), encoding="utf-8")
            affected = self.cli("project", "affected", "--config", config,
                                "--workline", WORKLINE, "--input", change)
            self.assertEqual(affected.returncode, 2, affected.stdout + affected.stderr)
            affected_ids = {r["id"] for r in json.loads(affected.stdout)["result"]["records"]}
            self.assertTrue({"PROP-LETTER-01", "SB-001", "SEG-001"} <= affected_ids)

            # A camera-projection problem now performs a real P12 -> P11 -> P12
            # state transition through the project recovery entry points.
            board_v1 = board_path.read_bytes()
            p10_snapshot = {relative: (root / relative).read_bytes() for relative, *_ in specs}
            handoff_request = {
                "original_task": "N2D-P12-T03",
                "segment_id": "SEG-001",
                "source_task": "N2D-P11-T03",
                "upstream_authorized": False,
                "source_record": "SHOT-02",
                "completed_boundary": "SHOT-01",
                "question": "SHOT-02 camera projection conflicts with the established room axis.",
                "return_condition": "P11 camera correction is complete, its registered revision changed, "
                                    "and project affected confirms SEG-001 for review.",
                "p11_task_context": {
                    "real_action": False, "martial_action": False,
                    "fantasy_action": False, "style_fit": False,
                },
                "specialist_task": "N2D-P11-CAM-T02",
                "specialist_task_context": {
                    "camera_geometry": True, "cross_professional_review": True,
                },
                "p12_task_context": {"model_adapter": "seedance25"},
            }
            handoff_input = base / "p11-handoff.json"
            handoff_input.write_text(json.dumps(handoff_request, ensure_ascii=False), encoding="utf-8")
            unauthorized = self.cli("project", "handoff", "--config", config,
                                    "--workline", WORKLINE, "--input", handoff_input)
            self.assertEqual(unauthorized.returncode, 1, unauthorized.stdout + unauthorized.stderr)
            self.assertIn("UPSTREAM_AUTHORIZATION_REQUIRED", unauthorized.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P12-T03")
            self.assertEqual(state["open_questions"], [])
            handoff_request["upstream_authorized"] = True
            original_context = handoff_request["specialist_task_context"]
            before = state_path.read_bytes()
            for context, code in (
                ({"camera_geometry": True, "cross_professional_review": "true"}, "INVALID_CONTEXT"),
                ({"camera_geometry": True, "cross_professional_review": 1}, "INVALID_CONTEXT"),
            ):
                handoff_request["specialist_task_context"] = context
                handoff_input.write_text(json.dumps(handoff_request, ensure_ascii=False), encoding="utf-8")
                rejected = self.cli("project", "handoff", "--config", config,
                                    "--workline", WORKLINE, "--input", handoff_input)
                self.assertEqual(rejected.returncode, 2 if code == "NEEDS_DECISION" else 1,
                                 rejected.stdout + rejected.stderr)
                self.assertIn(code, rejected.stdout)
                self.assertEqual(state_path.read_bytes(), before)
            handoff_request["specialist_task_context"] = original_context
            handoff_input.write_text(json.dumps(handoff_request, ensure_ascii=False), encoding="utf-8")
            handed = self.cli("project", "handoff", "--config", config,
                              "--workline", WORKLINE, "--input", handoff_input)
            self.assertEqual(handed.returncode, 0, handed.stdout + handed.stderr)
            handoff_result = json.loads(handed.stdout)["result"]
            recovery = handoff_result["recovery"]
            self.assertEqual(handoff_result["active_task"],
                             {"phase": "P11", "task": "N2D-P11-T03"})
            assembled = handoff_result["assembled_resources"]
            self.assertIn("n2d-p11-t03", assembled["N2D-P11-T03"])
            self.assertIn("n2d-p11-cam-t02", assembled["N2D-P11-CAM-T02"])
            self.assertIn("n2d-p11-cam-m02", assembled["N2D-P11-CAM-T02"])
            self.assertIn("n2d-p11-professional-review-contract",
                          assembled["N2D-P11-CAM-T02"])
            self.assertIn("n2d-p12-m05", assembled["N2D-P12-T03"])
            self.assertEqual(recovery["completed_boundary"], "SHOT-01")
            self.assertEqual(recovery["source_record"], "SHOT-02")
            self.assertEqual(recovery["path"], "P12-video-prompts/episode-001.md")
            self.assertEqual(recovery["segment_id"], "SEG-001")
            self.assertEqual(recovery["source_revision"], "r1")
            self.assertEqual(root / recovery["path"], video_path)

            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_phase"], "P11")
            self.assertEqual(state["current_task"], "N2D-P11-T03")
            self.assertEqual(state["status"], "in_progress")
            self.assertEqual(len(_recovery_entries := [
                json.loads(value) for value in state["open_questions"]
                if isinstance(value, str) and value.startswith("{")
                and json.loads(value).get("kind") == "p11_task_recovery"
            ]), 1)
            self.assertEqual(_recovery_entries[0], recovery)
            persisted_recovery = state["open_questions"][0]
            # Ordinary full-state writes cannot erase the exact P12 recovery.
            protected_snapshot = state_path.read_bytes()
            overwrite = base / "unsafe-state.json"
            for change in ({"open_questions": []}, {"current_task": "N2D-P11-CAM-T02"}):
                overwrite.write_text(json.dumps(dict(state, **change)), encoding="utf-8")
                denied = self.cli("update-state", "--config", config, "--input", overwrite, "--apply")
                self.assertEqual(denied.returncode, 1, denied.stdout + denied.stderr)
                self.assertIn("MANAGED_TASK_TRANSITION_REQUIRED", denied.stdout)
                self.assertEqual(state_path.read_bytes(), protected_snapshot)
            reused = self.cli("update-state", "--config", config, "--input", handoff_input,
                              "--horizontal-action", "start", "--apply")
            self.assertEqual(reused.returncode, 1, reused.stdout + reused.stderr)
            self.assertIn("RECOVERY_ALREADY_PENDING", reused.stdout)
            self.assertEqual(state_path.read_bytes(), protected_snapshot)

            # A premature resume must fail without changing the active P11 task or recovery context.
            premature = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                 "--id", recovery["recovery_id"], "--upstream-complete",
                                 "--impact-reviewed")
            self.assertEqual(premature.returncode, 1, premature.stdout + premature.stderr)
            self.assertIn("UPSTREAM_NOT_REVISED", premature.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P11-T03")
            self.assertIn(persisted_recovery, state["open_questions"])

            # Simulate the authorized P11 camera correction in the isolated fixture only.
            board_v2_prose = board_prose.replace(
                "机位在空间西侧朝东。", "机位在主角斜前方，保持入口至柜台主轴。")
            board_v2 = dict(board_row)
            board_v2["shots"] = [dict(x) for x in board_row["shots"]]
            board_v2["shots"][1]["camera"] = {
                "world_direction": "主角斜前方", "distance": "中景"}
            write_source(root, "P11-storyboards/episode-001.md", board_v2_prose, [board_v2])
            state = json.loads(state_path.read_text(encoding="utf-8"))
            for item in state["artifacts"]:
                if item["artifact_id"] == "p11-board":
                    item["revision"] = "r2"
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            for relative, contents in p10_snapshot.items():
                self.assertEqual((root / relative).read_bytes(), contents)

            change_p11 = root / "change-p11.json"
            change_p11.write_text(json.dumps({
                "scope": {"project": PROJECT, "workline": WORKLINE},
                "artifact_id": "p11-board", "revision": "r1",
                "sha256": hashlib.sha256(board_v1).hexdigest(), "record_id": "SB-001",
            }), encoding="utf-8")
            affected_p11 = self.cli("project", "affected", "--config", config,
                                    "--workline", WORKLINE, "--input", change_p11)
            self.assertEqual(affected_p11.returncode, 2, affected_p11.stdout + affected_p11.stderr)
            affected_payload = json.loads(affected_p11.stdout)
            self.assertEqual(affected_payload["status"], "PARTIAL")
            affected_codes = {item["code"] for item in affected_payload["diagnostics"]}
            self.assertLessEqual(affected_codes, {
                "STALE_REFERENCE", "DEPENDENCY_COVERAGE_UNVERIFIED", "SELECTOR_SCOPE_DECLARED"})
            p11_affected = {row["id"] for row in affected_payload["result"]["records"]}
            self.assertTrue({"SB-001", "SEG-001"} <= p11_affected)

            # A completed source revision is not enough without explicit P11 completion.
            uncompleted = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                   "--id", recovery["recovery_id"], "--impact-reviewed")
            self.assertEqual(uncompleted.returncode, 1, uncompleted.stdout + uncompleted.stderr)
            self.assertIn("UPSTREAM_COMPLETION_REQUIRED", uncompleted.stdout)

            # Completion attestation alone is insufficient without impact-review acknowledgement.
            unreviewed = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                  "--id", recovery["recovery_id"], "--upstream-complete")
            self.assertEqual(unreviewed.returncode, 1, unreviewed.stdout + unreviewed.stderr)
            self.assertIn("IMPACT_REVIEW_REQUIRED", unreviewed.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P11-T03")
            self.assertIn(persisted_recovery, state["open_questions"])

            # A wrong active P11 task must not consume the recovery record.
            state["current_task"] = "N2D-P11-T02"
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            wrong_task = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                  "--id", recovery["recovery_id"], "--upstream-complete",
                                  "--impact-reviewed")
            self.assertEqual(wrong_task.returncode, 1, wrong_task.stdout + wrong_task.stderr)
            self.assertIn("ACTIVE_TASK_MISMATCH", wrong_task.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P11-T02")
            state["current_task"] = "N2D-P11-T03"
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

            # Incomplete recovery data is rejected and left intact for inspection.
            broken = dict(recovery)
            broken.pop("completed_boundary")
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["open_questions"] = [json.dumps(broken, ensure_ascii=False, sort_keys=True)]
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            incomplete = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                                  "--id", recovery["recovery_id"], "--upstream-complete",
                                  "--impact-reviewed")
            self.assertEqual(incomplete.returncode, 1, incomplete.stdout + incomplete.stderr)
            self.assertIn("RECOVERY_CONTEXT_INCOMPLETE", incomplete.stdout)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_task"], "N2D-P11-T03")
            self.assertEqual(len(state["open_questions"]), 1)

            # Restore the exact handoff-generated record, then resume through the real route.
            state["open_questions"] = [persisted_recovery]
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            resumed = self.cli("project", "resume", "--config", config, "--workline", WORKLINE,
                               "--id", recovery["recovery_id"], "--upstream-complete",
                               "--impact-reviewed")
            self.assertEqual(resumed.returncode, 0, resumed.stdout + resumed.stderr)
            resume_result = json.loads(resumed.stdout)["result"]
            self.assertEqual(resume_result["active_task"],
                             {"phase": "P12", "task": "N2D-P12-T03"})
            self.assertEqual(resume_result["resume_locator"], {
                "path": recovery["path"], "segment_id": "SEG-001",
                "completed_boundary": "SHOT-01"})
            self.assertTrue({"SB-001", "SEG-001"} <= set(resume_result["affected_records"]))
            self.assertIn("n2d-p12-m05", resume_result["assembled_resources"]["N2D-P12-T03"])
            self.assertEqual(resume_result["remaining_open_questions"], 0)

            # Continuing the resumed P12 task updates only the original segment's P11 Ref.
            board_v2_bytes = board_path.read_bytes()
            video_text = video_path.read_text(encoding="utf-8")
            video_text = video_text.replace(
                "原任务ID：N2D-P12-T03；生成段ID：SEG-001；",
                "原任务ID：N2D-P12-T03；生成段ID：SEG-001；恢复源：N2D-P11-T03/SHOT-02；")
            video_text = video_text.replace("西侧朝东", "主角斜前方")
            updated_segment = dict(segment_row)
            updated_segment["uses"] = [
                item for item in segment_row["uses"] if item["artifact_id"] != "p11-board"
            ] + [ref(root, "p11-board", "r2", "P11-storyboards/episode-001.md", "SB-001")]
            body = video_text.split("<!-- N2D-RECORD:", 1)[0].rstrip()
            video_path.write_text(body + "\n\n" + record_block([updated_segment]), encoding="utf-8")
            state = json.loads(state_path.read_text(encoding="utf-8"))
            for item in state["artifacts"]:
                if item["artifact_id"] == "p12-segments":
                    item["revision"] = "r2"
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(board_path.read_bytes(), board_v2_bytes)
            resumed_query = query("generation_segment", "SEG-001")
            self.assertEqual(resumed_query.returncode, 0, resumed_query.stdout + resumed_query.stderr)
            resumed_record = json.loads(resumed_query.stdout)["result"]["records"][0]
            self.assertIn("N2D-P12-T03", video_path.read_text(encoding="utf-8"))
            self.assertIn("恢复源：N2D-P11-T03/SHOT-02", video_path.read_text(encoding="utf-8"))
            self.assertEqual(resumed_record["payload"]["uses"][-1]["revision"], "r2")
            self.assertEqual(resumed_record["payload"]["uses"][-1]["sha256"],
                             hashlib.sha256(board_v2_bytes).hexdigest())
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["current_phase"], "P12")
            self.assertEqual(state["current_task"], "N2D-P12-T03")
            self.assertEqual(state["status"], "in_progress")
            self.assertEqual(state["open_questions"], [])


            self.assertEqual(script.read_bytes(), script_before)
            self.assertEqual(config.read_bytes(), config_before)
            self.assertFalse((root / "05-screenplay-development").exists())
            self.assertFalse((root / "00-project").exists())
            self.assertNotIn("parts", json.loads(config.read_text(encoding="utf-8")))

            # P13 resource reading is checked; no P13 artifact/archive system is added.
            p13_t03 = task("N2D-P13-T03", context={
                "bgm_cue_sheet": False, "music_search": False, "original_music_prompt": False})
            p13_t04 = task("N2D-P13-T04", context={"segment_audio": True, "music_cue": False})
            self.assertIn("n2d-p13-m03", {r["id"] for r in p13_t03["resources"]})
            self.assertIn("n2d-p13-m04", {r["id"] for r in p13_t04["resources"]})
            self.assertIn("n2d-p12-m07", {r["id"] for r in p13_t04["resources"]})

            # Full professional resource preflight for the sample task chain P10-P13.
            p10_t05_context = {
                "character_board": "char-4", "group_board": True, "scene_master": True,
                "scene_five": False, "prop_single": True, "prop_four": False,
                "empty_white": False, "static_vfx": False, "continuity_review": False,
                "state_variant": False, "scene_design": True, "prop_design": True,
                "complex_space": False, "appearance_variant": False, "derivative_variants": False,
            }
            p12_t04_context = {
                "model_adapter": "seedance25", "model_capacity": True, "segment_boundaries": True,
                "reference_mapping": True, "storyboard_previsualization": False,
                "seven_section_body": True, "cross_segment_continuity": True,
                "audio_dialogue_sync": True,
            }
            calls = [
                ("N2D-P10-T01", {"continuity_review": False}, {"n2d-p10-m01"}),
                ("N2D-P10-T02", {}, {"n2d-p10-m09", "n2d-p10-m03", "style-translation"}),
                ("N2D-P10-T03", {"character_board": "char-4", "group_board": True,
                                 "appearance_variant": False},
                 {"n2d-p10-m02", "n2d-p10-m03", "n2d-p10-m06", "n2d-p10-m07",
                  "n2d-p10-m09", "n2d-p10-tpl-char-4", "n2d-p10-tpl-group-3",
                  "style-fit", "style-translation"}),
                ("N2D-P10-T04", {
                    "scene_master": True, "scene_five": False, "prop_single": True,
                    "prop_four": False, "empty_white": False, "scene_design": True,
                    "prop_design": True, "static_vfx": False, "continuity_review": False,
                    "state_variant": False, "complex_space": False, "derivative_variants": False,
                }, {"n2d-p10-m03", "n2d-p10-m04", "n2d-p10-m05", "n2d-p10-m07",
                    "n2d-p10-m09", "n2d-p10-tpl-scene-master", "n2d-p10-tpl-prop-1",
                    "style-fit", "style-translation"}),
                ("N2D-P10-T05", p10_t05_context,
                 {"n2d-p10-m02", "n2d-p10-m03", "n2d-p10-m04", "n2d-p10-m05",
                  "n2d-p10-m06", "n2d-p10-m07", "n2d-p10-m09", "n2d-p10-tpl-char-4",
                  "n2d-p10-tpl-group-3", "n2d-p10-tpl-scene-master", "n2d-p10-tpl-prop-1",
                  "style-translation"}),
                ("N2D-P11-T01", {}, {"n2d-p11-m01", "n2d-p10-m01", "n2d-p10-m09"}),
                ("N2D-P11-T02", {"complex_space": False},
                 {"n2d-p11-block-t01", "n2d-p11-act-t01", "n2d-p11-m07", "n2d-p10-m04", "n2d-p10-m06"}),
                ("N2D-P11-T03", {"real_action": False, "martial_action": False, "fantasy_action": False, "style_fit": False},
                 {"n2d-p11-cam-t01", "style-translation"}),
                ("N2D-P11-T04", {"storyboard_artifact": False},
                 {"n2d-p11-m07", "style-translation"}),
                ("N2D-P11-T05", {}, {"n2d-p11-m09", "style-translation"}),
                ("N2D-P12-T01", {"model_adapter": "seedance25"}, {"n2d-p12-m01", "n2d-p12-m02"}),
                ("N2D-P12-T02", {"model_adapter": "seedance25", "storyboard_previsualization": False},
                 {"n2d-p12-m01", "n2d-p12-m03", "style-translation"}),
                ("N2D-P12-T03", {"model_adapter": "seedance25"},
                 {"n2d-p12-m01", "n2d-p12-m05", "n2d-p12-m06", "n2d-p12-m07", "style-translation"}),
                ("N2D-P12-T04", p12_t04_context,
                 {"n2d-p12-m01", "n2d-p12-m02", "n2d-p12-m03", "n2d-p12-m05",
                  "n2d-p12-m06", "n2d-p12-m07", "n2d-p12-m08", "style-translation"}),
                ("N2D-P12-T05", {"model_adapter": "seedance25"},
                 {"n2d-p12-m01", "n2d-p12-m05", "n2d-p12-m08", "style-translation"}),
                ("N2D-P13-T01", {}, {"n2d-p13-m01"}),
                ("N2D-P13-T02", {}, {"n2d-p13-m02"}),
                ("N2D-P13-T03", {"bgm_cue_sheet": False, "music_search": False,
                                 "original_music_prompt": False}, {"n2d-p13-m03"}),
                ("N2D-P13-T04", {"segment_audio": True, "music_cue": False},
                 {"n2d-p13-m04", "n2d-p12-m07"}),
            ]
            for task_id, context, expected in calls:
                with self.subTest(task=task_id):
                    loaded = {r["id"]: r["content"] for r in task(task_id, context=context)["resources"]}
                    self.assertTrue(expected <= loaded.keys(), task_id)
                    for resource_id in expected:
                        self.assertGreater(len(loaded[resource_id].strip()), 100, resource_id)


if __name__ == "__main__":
    unittest.main()
