"""Transport and evidence checks. A rendered instruction still needs a human reading."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import test_p12_deliverable_contract as delivery
from test_n2d_resources import task_context
from test_n2d_video import compile_video, payload, ref

STILL = "开场按 @图片2，保留门和案沿，灰片换成来客右手的牛皮信封。"
POSE = "起手按 @图片3，掌柜左掌撑案，双脚着地，眼看信角，右手悬在案沿上方，尚未碰信。"
PREVIS = ("按 @视频1 第2至5秒，黄柱换成来客，白柱换成掌柜，灰片换成牛皮信封，"
          "保留门框和案沿，案面重绘成深棕木纹，来客从南门走到案前递信。")
ACTION = "成片第6至9秒沿用 @视频1 第2至5秒的递信动作"
CONTACT = "掌柜右指夹稳红印下的信角，来客才松开，信留在掌柜手里。"
LOCAL = "，只取其中第4至4.3秒的纸响，从成片第8秒掌柜夹住信角时响起。"


def handover(opening, movement, sound="门外雨声连续。", bed="檐下雨声由远及近。"):
    data = payload()
    segment, body = data["segment"], data["sections"]
    segment["planned_generation_duration_ms"] = 10000
    span, shot = segment["ordered_spans"][0], segment["shot_map"][0]
    segment["ordered_spans"], segment["shot_map"] = [span], [shot]
    for window in (span["source_interval"], span["local_interval"], shot["local_interval"]):
        window["end_ms"] = 10000
    plan = segment["reference_plan"]
    plan[0].update(representation="掌柜身份板", status="planned")
    segment["reference_bindings"] = []
    for token, name, control in (("@图片2", "南门站位", "初始位置"), ("@图片3", "掌柜起手", "姿态"),
                                 ("@视频1", "递信片段", "动作")):
        if token not in opening + movement:
            continue
        movie = token == "@视频1"
        controls = [control]
        if movie:
            if "整轨" in movement:
                controls.append("同期整轨")
            elif movement.endswith(LOCAL):
                controls.append("纸响")
            elif "节奏" in movement:
                controls = ["节奏"]
        plan.append(dict(logical_id=name, ref=ref(artifact=name), representation=name,
                         media_type="video" if movie else "image", necessity="required",
                         roles=[dict(target="handover", controls=controls, excludes=["身份"])],
                         excluded_roles=["身份"], status="planned"))
        if movie:
            segment["reference_bindings"].append(dict(segment_id=segment["id"], logical_id=name,
                                                      local_token=token, order=0))
        else:
            plan[-1]["figure_number"] = int(token[-1])
    body["场景资产"] = "南门内一张木案，案角磨白。\n" + body["场景资产"].split("\n")[1]
    body["核心人物"] = "掌柜面貌参考 @图片1 左格正面与右格背面，本人右耳戴银坠。来客穿青衫。"
    if opening == STILL:
        body["核心人物"] += "\n掌柜在 @图片2 白模中对应白色人偶。\n来客在 @图片2 白模中对应黄色人偶。"
    body["站位声明"] = "来客立在南门内，掌柜在案后朝南，右肘被案沿挡住。" + opening
    body["时间轴分镜"] = (
        "00:00-00:10 [镜头1] 中景 · 50mm等效 · 平视 · 固定（让两双手同框）。"
        "画面主体：一镜到底，掌柜抬眼，来客走到案前，右手将信递到掌柜指下。" + movement +
        "镜内相位 00:08.000–00:09.000：" + CONTACT + "声音：" + sound)
    body["音效"] = bed
    body["强制禁止项"] = "保持信封唯一，红印朝上。"
    return compile_video(data)


class ReferencePreparationTests(unittest.TestCase):
    def test_same_handover(self):
        for opening, move, figures in ((STILL, "", [1, 2]), ("", PREVIS, [1]),
                                      (STILL, PREVIS, [1, 2]), (POSE, "", [1, 3]),
                                      ("", ACTION + "。", [1])):
            with self.subTest(opening=opening, move=move):
                result = handover(opening, move)
                self.assertEqual(result["prompt_structure"]["figure_numbers"], figures)
                self.assertEqual(result["prompt_structure"]["shots"], 1)
                self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")
                self.assertIn(opening + "\n\n【时间轴分镜】", result["prompt"])
                self.assertIn(move + "镜内相位 00:08.000–00:09.000：" + CONTACT, result["prompt"])

    def test_sound_scope_survives_rendering(self):
        for instruction, sound, bed in (
            (ACTION + "。", "门外雨声连续。", "檐下远雷渐近。"),
            (ACTION + "及同期整轨。", "同期声随画面起落。", "第6秒交给同期声，段尾回到远雨。"),
            (ACTION + LOCAL, "檐下细雨。", "雨声贯穿全镜。"),
            ("照 @视频1 第2至5秒的节奏，两步、停半拍、递信。", "鞋底轻擦地面。", "雨声不断。"),
            (ACTION + "。", "第8秒夹住信角时另配干脆的纸响。", "远处持续雨声。"),
        ):
            with self.subTest(instruction=instruction, sound=sound):
                prompt = handover("", instruction, sound, bed)["prompt"]
                self.assertEqual(prompt.count("@视频1"), 1)
                self.assertIn(instruction + "镜内相位", prompt)
                self.assertIn("声音：" + sound + "\n\n【音效】\n" + bed, prompt)
                self.assertNotIn("静音", prompt)

    def test_user_cut_before_detail_and_turn_projection(self):
        data = payload()
        body = data["sections"]
        body["核心人物"] = "甲的外貌参考 @图片1，左格正面、中格右侧面、右格背面，同一人本人右耳戴银坠。"
        body["站位声明"] = "甲站在桌前，右手持信，背向镜头。"
        body["时间轴分镜"] = (
            "00:00-00:03 [镜头1] 全景 · 35mm等效 · 平视 · 固定（看清转身）。"
            "画面主体：甲从背对镜头转向正面，本人右侧经过镜头，银坠从画面右侧转到画面左侧。"
            "镜内相位 00:01.000–00:02.000：甲转身。声音：衣袖轻擦。\n"
            "00:03-00:06 [镜头2] 近景 · 50mm等效 · 平视 · 固定（辨认红印）。"
            "画面主体：甲将信举到脸侧，右拇指移开，第4秒露出牛皮纸面半月形红印。声音：纸面轻响。")
        body["音效"] = "庭院雨声持续。"
        body["强制禁止项"] = "银坠不换耳，信封不翻面。"
        result = compile_video(data)
        self.assertEqual(result["prompt_structure"]["shots"], 2)
        self.assertIn(body["时间轴分镜"], result["prompt"])
        self.assertEqual(result["semantic_status"], "NEEDS_REVIEW")

    def test_isolated_resources(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dest = root / "installed"
            shutil.copytree(delivery.CLI.parents[2], dest, ignore=shutil.ignore_patterns("__pycache__"))
            cli = dest / "storyboard-director/scripts/production.py"
            env = dict(os.environ, PYTHONPATH="", N2D_REPOSITORY_ROOT=folder)
            context = root / "context.json"
            for phase, n in ((11, 3), (11, 4), (12, 2), (12, 3), (12, 4), (12, 5)):
                task = f"N2D-P{phase}-T0{n}"
                flags = dict(reference_mapping=True, audio_dialogue_sync=True) if n == 4 else {}
                if phase == 11:
                    flags = dict(style_fit=False) if n == 3 else dict(storyboard_artifact=False)
                context.write_text(json.dumps(task_context(task, flags)), encoding="utf-8")
                direct = ("import json,production,production_resources as r,sys;"
                          "print(json.dumps(r.task(sys.argv[1],context=json.load(open(sys.argv[2])))))")
                results = []
                command = [str(cli), "task", task, "--context", str(context)]
                if task == "N2D-P11-T04":
                    from test_production_acceptance_gates_728 import user_decision
                    decision = user_decision("TEXT", "storyboard_artifact", False,
                                             dict(project="test", workline="line-a", phase="P11"))
                    (root/"decisions.json").write_text(json.dumps([decision]))
                    command.extend(["--decisions", str(root/"decisions.json")])
                for args in (["-c", direct, task, str(context)], command):
                    proc = subprocess.run([sys.executable, *args], cwd=cli.parent, env=env,
                                          capture_output=True, text=True)
                    self.assertEqual(proc.returncode, 0, (proc.stdout + proc.stderr)[:400])
                    obj = json.loads(proc.stdout)
                    if "result" in obj:
                        obj = obj["result"]
                    results.append({r["id"]: r["content"] for r in obj["resources"]})
                self.assertEqual(*results)
                if phase == 11:
                    if n == 3:
                        self.assertIn("resource n2d-p11-trajectory", results[0]["n2d-p11-t03"])
                        proc = subprocess.run([sys.executable, str(cli), "resource", "n2d-p11-trajectory"],
                                              cwd=cli.parent, env=env, capture_output=True, text=True, check=True)
                        content = json.loads(proc.stdout)["result"]["content"]
                        self.assertIn("DUAL_TRAJECTORY", content)
                        self.assertNotIn("逐镜主模板", content)
                    else:
                        self.assertNotIn("DUAL_TRAJECTORY", results[0]["n2d-p11-m07"])
                    continue
                self.assertIn("同镜并用与取舍", results[0]["n2d-p12-m03"])
                self.assertIn("仅供设计时只转写动作", results[0]["n2d-p12-m03"])
                if n == 3:
                    self.assertIn("摄影机曲线", results[0]["n2d-p12-m05"])
                if n in (4, 5):
                    self.assertIn("人物线不能支配摄影机", results[0]["n2d-p12-m08"])
                    self.assertIn("局部是否扩大为整轨", results[0]["n2d-p12-m08"])

    def test_registered_video_and_receipt_recheck(self):
        t = delivery.WhiteBlockContractTests()
        self.addCleanup(t.doCleanups)
        t.setUp()

        def register(obj):
            plan = obj["records"][0]["data"]
            plan["reference_plan"].append(dict(
                logical_id="WALK", ref=delivery.ref("p10-scenes", "SCENE-1"),
                representation="茶棚走位预演", media_type="video", necessity="optional",
                roles=[dict(target="motion", controls=["走位"], excludes=["外貌"])],
                excluded_roles=["外貌"], status="planned"))
            plan["reference_bindings"].append(dict(
                logical_id="WALK", segment_id="SEG000001", local_token="@视频1", order=0))

        wiring = t.paired_text("p12-wiring") + "| WALK | 茶棚走位预演 | 视频 | 渡口茶棚 | 走位 | 外貌 | 待制作 | 未挂载 |\n"
        t.rewrite("p12-wiring", mutate=register, md_text=wiring)
        move = "走位参考 @视频1 第2至4秒，灰柱换成周砚，青色坐体换成林晚。"
        md = t.paired_text("p12-video").replace("周砚由门内侧", move + "周砚由门内侧", 1)
        t.rewrite("p12-video", md_text=md)
        for claimed in (False, True, False):
            row = wiring.replace("走位 | 外貌 | 待制作 | 未挂载", "走位 | 外貌 | 待制作 | 已挂载 @视频1") if claimed else wiring
            t.rewrite("p12-wiring", md_text=row)
            result = t.compile_video(int(claimed))
            if claimed:
                self.assertIn("P12_UNVERIFIED_MOUNT_CLAIM", str(result))
            else:
                self.assertIn(move, result["result"]["prompt"])
            proc = delivery.run_cli("video-check", "--config", t.config, "--workline", delivery.WL,
                                    "--artifact", "p12-video", "--record", "SEG000001")
            self.assertEqual(proc.returncode == 0, not claimed, proc.stdout[:300])
