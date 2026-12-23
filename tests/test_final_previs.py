"""Read actual paired files from both ends of a final-feed review."""
import json
import unittest

import test_task_contract as tasks
import test_panel_feed as feeds
from production_compile import compile_registered
from production_state import Error
from production_video import validate_previs_document

SID = "SEG000001"


class FinalPrevis(unittest.TestCase):
    def test_last_segment(self):
        t = feeds.grids.PlannedPanels()
        self.addCleanup(t.doCleanups)
        t.setUp()
        feeds.three_segments(t)
        art = next(a for a in t.state["artifacts"] if a["kind"] == "previs_prompt")
        doc = json.loads((t.root/art["record_path"]).read_text())
        text = (t.root/art["path"]).read_text()
        def inspect():
            return compile_registered("preview", t.fixture.config, feeds.WL, art["artifact_id"],
                                      doc["records"][0]["id"])[0]["previs_evidence"]
        self.assertEqual([d["cells"] for d in inspect().values()], [8, 7, 11])
        t.change(art, lambda o: o["records"].pop(), text.split("## SEG000003")[0])
        with self.assertRaises(Error) as err:
            inspect()
        self.assertEqual(err.exception.code, "P12_PREVIS_REQUIRED")
        t.change(art, lambda o: o.update(records=doc["records"]), text)
        self.assertEqual(inspect()["SEG000003"]["cells"], 11)
        video = next(a for a in t.state["artifacts"] if a["kind"] == "generation_segments")
        original = (t.root/video["path"]).read_text()
        prefix, tail = original.split("## SEG000003")
        for old, new, code in [("中景 ·", "近景 ·", "P12_PREVIS_SHOT_SIZE_MISMATCH"),
                               ("室内持续轻微风声", "室内风声减弱", "P12_PREVIS_STALE")]:
            t.change(video, text=prefix+"## SEG000003"+tail.replace(old, new, 1))
            with self.assertRaises(Error) as err:
                inspect()
            self.assertEqual(err.exception.code, code)
            self.assertIn("SEG000003", str(err.exception))
        t.change(video, text=original)
        self.assertEqual(inspect()["SEG000003"]["image"], "UNASSESSED")

    def test_tasks_exemption_and_read_only(self):
        t = tasks.TaskContract()
        self.addCleanup(t.doCleanups)
        t.setUp()
        def run(n):
            tid = "N2D-P12-T%02d" % n
            task = tasks.pc.index(tasks.pc.ROOT, "task-definitions.json", "tasks")[tid]
            ctx = {k:v[0] for k,v in task.get("context_choices", {}).items()}
            ctx["video_requirements"] = dict(planned_generation_duration_ms=8000,
                reference_counts=dict(image=4, video=0, audio=0), prompt_characters=2500)
            return t.run_task(tid, dict(t.job, context=ctx))
        state = json.loads(t.path.read_text())
        def save():
            t.path.write_text(json.dumps(state))
        prev = next(a for a in state["artifacts"] if a["kind"] == "previs_prompt")
        state["artifacts"].remove(prev)
        state["artifacts"] = [a for a in state["artifacts"] if a["phase_anchor"] != "N2D-P14"]
        save()
        # Before writing, a registered planning block can carry the map without a final prompt.
        import test_p12_deliverable_contract as delivery
        video = next(a for a in state["artifacts"] if a["kind"] == "generation_segments")
        original = (t.root/video["path"]).read_text()
        delivery._mutate_pair(t.root, video, md_text=original.replace(delivery.video_body(), "只登记段界，正文未写"))
        save()
        for n in (1, 2):
            result = run(n)
            self.assertEqual(result["status"], "OBJECTS_CHECKED", (result["pending"], result["failures"]))
        self.assertEqual(run(3)["status"], "FAIL")
        delivery._mutate_pair(t.root, video, md_text=original)
        save()
        for n in (1,2,3):
            result = run(n)
            self.assertEqual(result["status"], "OBJECTS_CHECKED", (result["pending"], result["failures"]))
            self.assertEqual(result["phase_status"], "NOT_DUE")
        for n in (4,5):
            self.assertEqual(run(n)["status"], "FAIL")
        choice = next(d for d in state["decisions"] if d["key"] == "storyboard_artifact")
        choice["value"] = dict(storyboard_artifact=False, final_previs=False)
        save()
        proof = compile_registered("video", t.args[0], feeds.WL, "p12-video", SID)[0]["p12_contract"]
        self.assertEqual(proof["previs_evidence"][SID]["status"], "EXEMPT")
        choice["value"] = False
        state["artifacts"].append(prev)
        save()
        def snapshot():
            return {p:p.read_bytes() for p in t.root.rglob("*") if p.is_file()}
        before = snapshot()
        self.assertEqual(run(4)["status"], "OBJECTS_CHECKED")
        result = run(5)
        self.assertIn(["PREVIS-FEED", "PASS"], result["checks"])
        self.assertEqual(before, snapshot())

    def test_paging_merge_and_structure(self):
        lines = [dict(size="中景", angle="平视") for _ in range(14)]
        shots = [dict(shot_ref=f"s{i}") for i in range(1,15)]
        panels = [dict(panel_number=i, local_shot_number=i, shot_ref=f"s{i}", shot_size="中景",
                       page_number=(i-1)//12+1) for i in range(1,14)]
        reason = "固定侧视同一次伸手，指尖未触杯，手物关系未变"
        panels[-1] = dict(panel_number=13, page_number=2, shot_size="中景", local_shot_numbers=[13,14],
                          shot_refs=["s13","s14"], merge_reason=reason)
        body = f"## {SID}｜茶桌\n本段要验什么：手杯间距？\n风险提示：镜13袖口遮挡。\n合镜13+14：{reason}\n预演提示词：\n"
        for page, layout in [(1,"恰好12格，3×4"),(2,"恰好1格，单格")]:
            body += f"### {SID}｜第{page:02}页\n```text\n{layout}\n"
            for i in range(1,13) if page == 1 else [13]:
                label = i if i < 13 else "13+14"
                body += f"第{i}格：〔镜{label} 中景〕主体位置：甲在桌左；朝向：右；视线：看杯；动作：伸手；机位：平视；光源：西窗。\n"
            body += "```\n"
        body += "看图先查三点：镜1甲在桌左，换边即错；镜13指尖未触杯，重合即错；镜14光从西来，反向即错。"
        def check(text=body):
            return validate_previs_document(text, dict(panels=panels), SID, lines, shots)
        self.assertEqual(check(), {"pages":2, "cells":13})
        for token in ("风险提示：", "视线：看杯", "镜14光从西来，反向即错。", "合镜13+14："+reason,
                      "第02页", "第13格", "13+14 中景"):
            with self.subTest(token=token), self.assertRaises(Error):
                check(body.replace(token, ""))
        for bad in (body.replace("恰好12格", "恰好10格"), body.replace("```text", "```json"),
                    body+"\n已看图，图面一致。", body.replace("镜1甲在桌左", "镜16甲在桌左")):
            with self.assertRaises(Error):
                check(bad)
        lines[-1]["size"] = "近景"
        with self.assertRaises(Error) as err:
            check()
        self.assertEqual(err.exception.code, "P12_PREVIS_SHOT_SIZE_MISMATCH")
        lines[-1]["size"] = "中景"
        self.assertEqual(check()["cells"], 13)
