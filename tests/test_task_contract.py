"""Integration with real task resources and temporary paired production outputs."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_delivery_init import S
from test_p12_deliverable_contract import build, PROJECT, WL, make_record, write_pair
from test_i03_end_to_end import augment
from test_production_acceptance_gates_728 import user_decision
import production_state as st
import audit_contract as audit
import production_contract as pc
from slice_context import parts, pack


def fixture(root, *, director=False):
    state = build(root)
    augment(root, state)
    path = root / "production-project.json"
    cfg = st.read(path)
    if director:
        cfg["production_spec"]["planning_contract"] = "director_segments_v1"
    cfg["scope"]["authorization_note"] = "approved"
    model = {"model_key": "seedance25", "source": "confirmed"}
    cfg["production_spec"]["video_model"] = dict(model, decision_id="video_model")
    st.atomic(path, cfg, replace=True)
    ds = state["decisions"]
    for key, value in [("video_model", model), ("authorization", "approved"), ("scope", "all")]:
        ds.append(user_decision(key, key, value, {"project": PROJECT}))
    ds.append(user_decision("units", "delivery_units",
                            {"scope": "all", "units": [{"id": "SC000001", "range": "all"}]},
                            dict(project=PROJECT, workline=WL, revision="script-r1")))
    st.atomic(root / "production-state.json", state, replace=True)
    args = (path, WL, "SC000001")
    audit.initialize(*args, True, audit.initialize(*args)["preview_id"])
    from test_delivery_init import legacy_page
    legacy_page(*args)
    ledger = root / "交付" / WL / "分集登记/SC000001.md"
    with ledger.open("a", encoding="utf-8") as f:
        f.write("\n## 任务契约与核销历史\n")
    return args


class TaskContract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.args = fixture(self.root)
        self.ledger = self.root / "交付" / WL / "分集登记/SC000001.md"
        self.path = self.root / "production-state.json"
        self.job = {"budget": dict(limit=500000, reserve=100, output=100)}
        self.image = dict(self.job, context=dict(character_board="char-4", group_board=False,
                                                appearance_variant=False))

    def run_task(self, tid, job, *, save=False, estimate=False):
        args = (*self.args, tid, None, job, estimate)
        result = pc.execute(*args)
        if save:
            return pc.execute(*args, True, result["preview_id"])
        return result

    def test_first_commit_without_empty_register(self):
        self.ledger.unlink()
        before = self.path.read_bytes()
        tid = "N2D-P10-T03"
        job = dict(self.image, objects=[dict(id="future", kind="image_target", basis="待制作")])
        self.run_task(tid, self.image, save=True, estimate=True)
        self.assertFalse(self.ledger.exists())
        replace = os.replace
        def interrupt(src, dst):
            if Path(dst) == self.path and "next" in Path(src).parts:
                raise OSError("interrupted")
            return replace(src, dst)
        with patch("os.replace", interrupt), self.assertRaises(OSError):
            self.run_task(tid, job, estimate=True, save=True)
        self.assertEqual(before, self.path.read_bytes())
        self.assertFalse(self.ledger.exists())
        self.run_task(tid, job, estimate=True, save=True)
        self.assertNotIn("复算输入", self.ledger.read_text())
        self.assertIn("MISSING_OBJECT:future", self.run_task(tid, self.image)["failures"])
        committed = self.path.read_bytes()
        self.path.write_bytes(before)
        with self.assertRaises(st.Error) as lost:
            self.run_task(tid, self.image, save=True)
        self.assertEqual(lost.exception.code, "BASIS_INCOMPLETE")
        self.path.write_bytes(committed)
        self.ledger.unlink()
        with self.assertRaises(st.Error):
            self.run_task(tid, self.image, save=True)

    def test_director_assembly_and_decision_receipts(self):
        self.root = self.root/"director"
        self.root.mkdir()
        self.args = fixture(self.root, director=True)
        self.ledger = self.root/"交付"/WL/"分集登记/SC000001.md"
        self.path = self.root/"production-state.json"
        data = st.read(self.args[0])
        for tid in ("N2D-P11-T04", "N2D-P11-T05"):
            result = self.run_task(tid, self.job, estimate=True)
            self.assertIn("NEEDS_DECISION:storyboard_extras", result["pending"])
            self.assertIn("n2d-p11-m08-director", [m["id"] for m in result["methods"]])
            self.assertTrue(result["budget"]["resource_count"])
            self.assertNotIn("storyboard_artifact", result["context"])
        state = st.read(self.path)
        version = next(p for p in state["phases"] if p["phase"] == "P11").get("revision") or data["script_input"]["revision"]
        state["decisions"].append(user_decision("extra","storyboard_extras",[],
            dict(project=PROJECT, phase="P11", workline=WL, revision=version)))
        st.atomic(self.path, state, replace=True)
        result = self.run_task("N2D-P11-T04", self.job, estimate=True, save=True)
        self.assertNotIn("NEEDS_DECISION:storyboard_extras", result["pending"])
        self.assertIn("extra",result["decisions"])
        self.assertIn("N2D-P11-M08-DIRECTOR", [m["anchor"] for m in result["methods"]])
        receipt = self.ledger.read_text(encoding="utf-8")
        self.assertIn("extra", receipt)
        self.assertNotIn("| 实读方法 |", receipt)

    def test_director_review_then_plan_then_reread(self):
        from test_p11_panel_delivery_files import PlannedPanels
        from production_storyboard import DIRECTOR_HEADING, director_footer
        sample = PlannedPanels()
        sample.setUp()
        self.addCleanup(sample.doCleanups)
        data = sample.director_fixture()
        scene = "SC000001"
        self.args = sample.fixture.config, WL, scene
        domain = dict(project="demo",workline=WL)
        sample.state["decisions"].extend([
            user_decision("none","storyboard_extras",[],dict(domain,phase="P11",revision="r2")),
            user_decision("units","delivery_units",dict(scope="all",units=[dict(id=scene,range="all")]),
                          dict(domain,revision=data["script_input"]["revision"]))])
        sample.save()
        audit.initialize(*self.args,True,audit.initialize(*self.args)["preview_id"])
        job = dict(self.job,review="核过全场镜序、逐镜与视点",speakers=[])
        tid = "N2D-P11-T06"
        self.assertIn("REVIEW_REQUIRED:N2D-P11-T05",self.run_task(tid,job,estimate=True)["pending"])
        self.assertEqual(self.run_task("N2D-P11-T05",job,save=True)["phase_status"],"NOT_DUE")
        estimate = self.run_task(tid,job,estimate=True)
        self.assertFalse(any(m["id"].startswith("n2d-p12") for m in estimate["methods"]))
        plan = estimate["director_plan"]
        out = plan["scenes"][scene]
        seg, = out["director_segments"]
        self.assertEqual(len(seg["ordered_spans"]),26)
        seg["review"] = dict(reason="全场在预算内",inherit="原场入口",change="按镜序推进",interface="场末结束",risk="核对末镜")
        body = (sample.root/sample.source["path"]).read_text(encoding="utf-8").rstrip()
        def submit():
            text = body+"\n\n"+DIRECTOR_HEADING+"\n"+director_footer(out)+"\n"
            sample.change(sample.source,lambda obj: obj["records"][0]["data"].update(out),text)
            return self.run_task(tid,job)
        self.assertEqual(submit()["phase_status"],"CHECKED")
        first = seg["ordered_spans"].pop(0)
        bad = submit()
        self.assertEqual(bad["diagnostic"]["gate_id"],"BOARD-PLAN")
        seg["ordered_spans"].insert(0,first)
        seg["ordered_spans"][1]["phase_refs"].append("wrong")
        self.assertTrue(submit()["failures"])
        seg["ordered_spans"][1]["phase_refs"].pop()
        seg["ordered_spans"].append(first)
        self.assertTrue(submit()["failures"])
        seg["ordered_spans"].pop()
        tail = seg["ordered_spans"].pop()
        self.assertTrue(submit()["failures"])
        seg["ordered_spans"].append(tail)
        out["director_revision"] = "stale"
        self.assertTrue(submit()["failures"])
        out["director_revision"] = plan["director_revision"]
        self.assertEqual(submit()["status"],"OBJECTS_CHECKED")
        self.assertEqual(self.run_task(tid,job,save=True)["director_plan"]["director_revision"],plan["director_revision"])

    def test_every_definition_assembles_its_actual_body(self):
        config, state = st.read(self.args[0]), st.read(self.path)
        parents = pc.definitions(config["scope"]["enabled_phases"])
        entries = pc.index(pc.ROOT, "task-definitions.json", "tasks")
        self.assertEqual(len(parents), 51)
        self.assertEqual(set(parents), set(entries))
        for tid, entry in entries.items():
            with self.subTest(task=tid):
                context = {k:v[0] for k,v in entry.get("context_choices", {}).items()}
                if "storyboard_artifact" in context:
                    context["storyboard_artifact"] = False
                methods, _, _ = pc.assemble(tid, context, config, state, WL)
                self.assertTrue(all(m["size"] and m["path"] for m in methods))
                self.assertLessEqual(set(entry["required_resources"]), {m["id"] for m in methods})

    def test_budget_recounts_shared_and_forbids_splitting_a_scene(self):
        item = {"id":"EP0001", "lines":[1,2], "parts":[dict(id="A",kind="scene",end=1),
                                                      dict(id="B",kind="segment",end=2)]}
        one = parts(item, "甲乙\n丙丁\n戊己", False, "all")
        two = parts({"id":"EP0002", "lines":[3,3]}, "甲乙\n丙丁\n戊己", False, "all")
        budget = dict(limit=15, reserve=1, output=1)
        self.assertEqual(pack(one, 10, budget)["total_input"], 26)
        self.assertEqual(pack(two, 10, budget)["total_input"], 12)
        self.assertEqual(pack(one, 11, budget)["oversize"], ["A", "B"])
        self.assertRaises(st.Error, parts, dict(item, parts=item["parts"][:1]), "a\nb", False, "all")
        self.assertRaises(st.Error, parts, {"id":"EP0002"}, "a\nb", False, "all")
        self.assertRaises(st.Error, pack, one, 10, {"limit":100})

    def test_switch_preserves_plans_and_stops_request_log(self):
        tid = "N2D-P10-T03"
        target = dict(id="future", kind="image_target", basis="独立近景承诺")
        self.run_task(tid, dict(self.image, objects=[target]), estimate=True, save=True)
        self.run_task(tid, self.image, save=True)
        old = self.ledger.read_bytes()
        plan = pc.switch_basis(*self.args)
        self.assertFalse(plan["conflicts"])
        self.assertNotIn("budget", str(plan["facts"]))
        pc.switch_basis(*self.args, True, plan["preview_id"])
        self.assertEqual(old, self.ledger.read_bytes())
        self.assertFalse(pc.switch_basis(*self.args)["changed"])
        before = self.path.read_bytes()
        self.assertIn("MISSING_OBJECT:future", self.run_task(tid, self.image)["failures"])
        job = dict(self.image, review="保留缺图定位")
        self.run_task(tid, job, save=True)
        self.assertNotEqual(before, self.path.read_bytes())
        self.assertNotIn("复算输入", self.ledger.read_bytes()[len(old):].decode())
        with patch.object(st, "atomic", side_effect=AssertionError("duplicate")):
            self.run_task(tid, job, save=True)
        state = st.read(self.path)
        with self.assertRaises(st.Error):
            st.protect_managed_context(state, {k:v for k,v in state.items() if k != "task_basis"})
        facts = st.unit_basis(state, WL, self.args[2], self.ledger.read_text())
        self.assertTrue(any(f.get("planned") for f in facts))
        scope = dict(project=PROJECT, workline=WL, unit=self.args[2], task=tid, object_id="future")
        decision = user_decision("exc", "task_obligation", "exempt", scope)
        state["decisions"].append(decision)
        def duties():
            active = st.unit_basis(state, WL, self.args[2], self.ledger.read_text())
            return pc.previous_objects("", tid, facts=active)
        self.assertNotIn("future", duties())
        decision["scope"]["unit"] = "SC000002"
        self.assertIn("future", duties())
        decision["scope"]["unit"] = self.args[2]
        decision["value"] = "withdrawn"
        self.assertIn("future", duties())
        state["task_basis"]["units"][0]["refs"].pop()
        with self.assertRaises(st.Error):
            st.unit_basis(state, WL, self.args[2], self.ledger.read_text())

    def test_switch_rejects_conflicting_legacy_and_stale_preview(self):
        tid = "N2D-P10-T03"
        self.run_task(tid, self.image, save=True)
        preview = pc.switch_basis(*self.args)
        old = self.path.read_bytes()
        with self.ledger.open("a", encoding="utf-8") as f:
            f.write("\\n人工段落\\n")
        with self.assertRaises(st.Error):
            pc.switch_basis(*self.args, True, preview["preview_id"])
        self.run_task(tid, dict(self.image, review="不同复核"), save=True)
        a = pc.switch_basis(*self.args)
        self.assertIn("BASIS_CONFLICT", str(a["conflicts"]))
        with self.assertRaises(st.Error):
            pc.switch_basis(*self.args, True, a["preview_id"])
        self.assertEqual(old, self.path.read_bytes())

    def test_actual_task_payload_and_exact_boundary(self):
        tid = "N2D-P10-T03"
        job = dict(self.image, objects=[dict(id="CHAR-1-T", kind="image_target", basis="图2")])
        result = self.run_task(tid, job, estimate=True)
        budget = result["budget"]
        assembly = budget["assembly"]
        batch, = budget["batches"]
        self.assertEqual(len(assembly["shared"]), batch["shared"])
        self.assertEqual(batch["shared"], budget["context_size"] + budget["method_size"]
                         + sum(budget["upstream"].values()))
        self.assertEqual(batch["input"], len(assembly["shared"] + "".join(
            assembly["parts"][k] for k in batch["parts"])))
        self.assertIn("CHAR-1-T", assembly["shared"])
        self.assertEqual(self.run_task(tid, job)["budget"], budget)
        for n in (batch["input"], batch["input"]-1, batch["shared"]-1):
            request = dict(job, budget=dict(limit=n+3, reserve=1, output=2))
            actual = self.run_task(tid, request, estimate=True)
            self.assertEqual(actual["budget"]["shared_over_limit"], n < batch["shared"])
            self.assertEqual("PART_OVER_LIMIT" in actual["failures"], n < batch["input"])
            self.assertEqual("assembly" in actual["budget"], n == batch["input"])
        self.assertIn("MISSING_INPUT", str(self.run_task(tid, dict(job, inputs=["absent"]))["failures"]))

    def test_selected_blocks_in_one_pair_and_real_new_dependency(self):
        from slice_context import material
        from production_project import task_records
        path = self.root / "sample.md"
        path.write_text("## 主角\n正文🌿\n## 配角\n无关内容", encoding="utf-8")
        def row(key):
            return dict(id=key, scope=dict(project="p", workline="main"), kind="asset",
                        source_locator=dict(artifact_id="a", path=path.name, record_path="sample.json",
                                            locator=dict(heading=key, block=0)),
                        version=dict(revision="1"), payload=dict(id=key, uses=[]))
        a, b = row("主角"), row("配角")
        def sent():
            rows = task_records([a,a], [a,b], ["EP0001"], {}, {"主角"}, set())
            return "".join(text for _, text in material(self.root, rows))
        first = sent()
        self.assertEqual(first.count("正文🌿"), 1)
        self.assertNotIn("配角", first)
        b["payload"]["note"] = "其他字段"
        path.write_text(path.read_text(encoding="utf-8") + "无关追加", encoding="utf-8")
        self.assertEqual(sent(), first)
        a["payload"]["uses"] = [dict(scope=b["scope"], record_id="配角", artifact_id="a", revision="1")]
        self.assertIn("无关追加", sent())
        self.assertIn("其他字段", sent())
        a["payload"]["uses"][0]["revision"] = "2"
        with self.assertRaises(st.Error):
            sent()

    def test_char_four_real_templates_missing_record_and_recovery(self):
        tid = "N2D-P10-T03"
        self.image["objects"] = [{"id":"CHAR-1-T", "kind":"image_target", "basis":"图2身份母版"}]
        plan = self.run_task(tid, self.image, estimate=True, save=True)
        self.assertEqual(plan["status"], "ESTIMATED")
        anchors = {m["anchor"] for m in plan["methods"]}
        self.assertIn("N2D-P10-TPL-CHAR-4", anchors)
        self.assertNotIn("N2D-P10-TPL-CHAR-8", anchors)
        self.assertTrue(plan["budget"]["upstream"])
        obj = next(o for o in plan["objects"] if o["id"]=="CHAR-1-T")
        file = self.root / obj["actual"]["path"]
        backup = file.read_bytes()
        file.unlink()
        error = self.run_task(tid, self.image, save=True)
        self.assertEqual(error["status"], "FAIL")
        file.write_bytes(backup)
        good = self.run_task(tid, self.image, save=True)
        self.assertEqual(good["status"], "OBJECTS_CHECKED")
        self.assertEqual(good["objects"][0]["script"], "production.py compile image")
        history = self.ledger.read_text(encoding="utf-8")
        for v in ("图2身份母版", "复验 · FAIL", "失败摘要 · ", "复验 · OBJECTS_CHECKED", "复算输入 · "):
            self.assertIn(v, history)
        self.assertEqual(audit.initialize(*self.args)["changes"], [])

    def test_compact_receipts_only_write_changed_facts(self):
        tid = "N2D-P10-T03"
        with self.ledger.open("a", encoding="utf-8") as stream:
            stream.write("\n历史回执与人工补充原样保留。\n")
        original = self.ledger.read_bytes()
        index = self.root / "交付" / "总索引.md"
        for planning in (True, False):
            result = self.run_task(tid, self.image, estimate=planning, save=True)
            self.assertTrue(result["methods"] and result["inputs"] and result["budget"]["spans"])
            if not planning:
                self.assertTrue(result["checks"])
            before = self.ledger.read_bytes(), index.read_bytes()
            with patch.object(pc, "atomic", side_effect=AssertionError("duplicate write")):
                self.run_task(tid, self.image, estimate=planning, save=True)
            self.assertEqual(before, (self.ledger.read_bytes(), index.read_bytes()))
        text = self.ledger.read_text(encoding="utf-8")
        self.assertTrue(self.ledger.read_bytes().startswith(original))
        self.assertEqual(text.count("复算输入 · "), 2)
        for label in ("预算报账 ·", "| 分界 |", "| 批内单元 |", "| 实读方法 |", "| 上游对象 |",
                      "阶段检查 ·", "失败 ·", "N2D-P10-TPL-CHAR-4"):
            self.assertNotIn(label, text)
        self.assertIn("CHAR-1-T", pc.previous_objects(text, tid))
        for review in ("认可第一版", "改为复核", "认可第一版"):
            self.run_task(tid, dict(self.image, review=review), save=True)
        self.assertEqual(self.ledger.read_text(encoding="utf-8").count("复验 · OBJECTS_CHECKED"), 4)

    def test_parallel_instances_and_changed_sources_keep_distinct_receipts(self):
        result = self.run_task("N2D-P10-T03", self.image)
        result["request"] = dict(self.image, objects=[dict(id="a", kind="professional_review")])
        history = pc.report(result, {}, self.ledger.read_text(encoding="utf-8"))
        result["request"]["objects"][0]["id"] = "b"
        changed = pc.report(result, {}, history)
        self.assertGreater(len(changed), len(history))
        result["inputs"][0]["record_sha256"] = "a" * 64
        revised = pc.report(result, {}, changed)
        self.assertGreater(len(revised), len(changed))
        result.update(preview_id="fresh", inputs_version="new-register")
        self.assertEqual(pc.report(result, {}, revised), revised)

    def test_missing_upstream_method_and_oversize_are_not_checked(self):
        tid = "N2D-P10-T03"
        self.assertEqual(self.run_task(tid, self.job)["status"], "UNVERIFIED")
        job = dict(self.image, inputs=["ghost"])
        self.assertIn("MISSING_INPUT", str(self.run_task(tid, job)["failures"]))
        job = dict(self.image, budget=dict(limit=20, reserve=1, output=2))
        self.assertEqual(self.run_task(tid, job)["failures"], ["PART_OVER_LIMIT"])
        with patch("production_resources._read_resource", side_effect=st.Error("RESOURCE_UNREADABLE", "missing")):
            self.assertIn("RESOURCE_UNREADABLE", str(self.run_task(tid, self.image)["failures"]))
        self.assertEqual(self.run_task(tid, dict(self.image,budget={}))["status"], "UNVERIFIED")

    def test_parent_and_prior_missing_object_survive_reentry(self):
        self.assertIn("UNEXPANDED", str(self.run_task("N2D-P11-ACT-T03", self.job)["pending"]))
        tid = "N2D-P10-T03"
        request = dict(self.image, objects=[dict(id="MISSING",kind="image_target",basis="图8")])
        self.run_task(tid, request, save=True, estimate=True)
        result = self.run_task(tid, self.image)
        self.assertIn("MISSING_OBJECT:MISSING", result["failures"])
        self.assertIn(["PLANNED_OBJECT_MISSING","FAIL"],result["checks"])
        eight = dict(self.image, context=dict(self.image["context"],character_board="char-8",
                                              identity_master_state="existing"))
        other = self.run_task(tid, eight)
        self.assertNotIn("MISSING_OBJECT:MISSING", other["failures"])
        self.assertIn("UNEXPANDED", str(other["pending"]))
        self.assertIn(["PLANNED_OBJECT_MISSING","FAIL"],other["checks"])

    def test_review_source_rebind(self):
        state = st.read(self.path)
        board = next(a for a in state["artifacts"] if a["kind"]=="storyboard")
        tid = "N2D-P11-ACT-T03"
        data = dict(instance_id="acting-1", task_id=tid, mode="review", definition_version="1",
                    range="shot", target_locator="SC000001-SH0001", script_revision="script-r1",
                    script_sha256=hashlib.sha256((self.root/"script.md").read_bytes()).hexdigest(),
                    conclusion="复核可见反应", findings=[], source_refs=[
                        {k:board[k] for k in ("artifact_id","revision","sha256")}])
        def register():
            record = make_record("REV", "professional_review", "REV", 0, data)
            art = write_pair(self.root,"rev","P11","professional_review",
                             f"P11-storyboards/{WL}/reviews/SC000001.md",[record],"## REV\n\n复核可见反应。\n")
            st.atomic(self.path,dict(state,artifacts=state["artifacts"]+[art]),replace=True)
            return self.run_task(tid, dict(self.job, speakers=["VOICE-CHAR-1","VOICE-CHAR-2"]))
        self.assertEqual(register()["status"], "OBJECTS_CHECKED")
        data["source_refs"][0]["sha256"] = "0"*64
        self.assertEqual(register()["status"], "FAIL")
        data["source_refs"][0]["sha256"] = board["sha256"]
        self.assertEqual(register()["objects"][0]["detail"]["instance_id"], "acting-1")

    def test_segment_routes_and_post_audio(self):
        result = self.run_task("N2D-P12-T03", self.job)
        self.assertIn(["SEG000001", "reference_plan", ["SEG-PLAN"]], result["routes"])
        self.assertIn(["SEG000001", "previs_prompt", ["SEG000001-PREVIS"]], result["routes"])
        self.assertTrue(any(r[1]=="generation" and not r[2] for r in result["routes"]))
        self.assertTrue(any(r[1]=="post" and r[2]==["AUD-OS-1"] for r in result["routes"]))
        self.assertIn(["AUD-EDIT-1","SC000001-SH0001","SC000001-SH0002"], result["routes"])
        self.assertFalse(result["failures"])
        self.assertEqual(self.run_task("N2D-P13-T02",self.job)["objects"][0]["status"],"CHECKED")

    def test_real_speakers_required_before_p11_without_assigning_silent_assets(self):
        result = self.run_task("N2D-P11-T01",dict(self.job,speakers=["VOICE-CHAR-1","unbound"]))
        self.assertIn("VOICE_BEFORE_BOARD:unbound",result["failures"])
        self.assertEqual(self.run_task("N2D-P11-T01",self.job)["status"],"UNVERIFIED")
        self.assertEqual(self.run_task("N2D-P11-T01",dict(self.job,speakers=["VOICE-CHAR-1"]))["status"],
                         "OBJECTS_CHECKED")
        voice = self.run_task("N2D-P13-T01",self.job)
        self.assertFalse(any("P12-" in p for p in voice["budget"]["upstream"]))
        self.assertEqual(voice["objects"][0]["status"],"CHECKED")

    def test_two_segments_missing_previs_and_generated_voice_repair(self):
        from production_project import records
        _, _, rows, _ = records(self.args[0], WL)
        rows.append(dict(id="SEG000002",kind="generation_segment",payload={}))
        rows.append(dict(id="plan2",kind="reference_plan",payload={"segment_ref":{"record_id":"SEG000002"}}))
        rows.append(dict(id="duplicate",kind="utterance",payload={"sound_event_ref":{"record_id":"SE-S01"}}))
        errors, _ = pc.routing(rows,"P13",set(),{})
        self.assertIn("SEGMENT_PAIR:SEG000002:previs_prompt",errors)
        self.assertIn("DUPLICATE_GENERATED_VOICE:SE-S01",errors)
        rows[-1] = dict(id="previs2",kind="previs_prompt",payload={"segment_ref":{"record_id":"SEG000002"}})
        self.assertFalse(pc.routing(rows,"P13",set(),{})[0])

    def test_failure_retry_and_interrupted_index(self):
        with patch.object(pc,"atomic",side_effect=[None,OSError("interrupted")]) as write:
            def interrupted(dest, *args, **kwargs):
                if dest.name == "总索引.md":
                    raise OSError("interrupted")
                st.atomic(dest,*args,**kwargs)
            write.side_effect = interrupted
            result = self.run_task("N2D-P10-T03",self.image,save=True)
        self.assertEqual(result["index"],"REFRESH_REQUIRED")
        before = self.ledger.read_bytes()
        preview = audit.initialize(*self.args)
        self.assertEqual(preview["changes"],["总索引.md"])
        audit.initialize(*self.args,True,preview["preview_id"])
        self.assertEqual(self.ledger.read_bytes(),before)

    def test_installed_entry_parity_and_stale_preview(self):
        installed = self.root / "skills"
        shutil.copytree(S.parents[1], installed, ignore=shutil.ignore_patterns("__pycache__"))
        scripts = installed/"storyboard-director/scripts"
        job = self.root/"job.json"
        st.atomic(job,self.image)
        args = ["--config",str(self.args[0]),"--unit","SC000001","--workline",WL,
                "--input",str(job),"--task","N2D-P10-T03"]
        def run(entry, *params):
            proc = subprocess.run([sys.executable,str(scripts/entry),*params,*args],cwd=self.root,
                                  env=dict(os.environ,N2D_REPOSITORY_ROOT=str(self.root)),
                                  text=True,capture_output=True)
            self.assertEqual(proc.returncode,0,proc.stderr+proc.stdout[:160])
            return json.loads(proc.stdout)
        before = self.ledger.read_bytes()
        result = run("audit_contract.py","--phase","P10")
        self.assertEqual(result,run("production.py","check","--phase","P10"))
        self.assertEqual(run("slice_context.py","--estimate"),run("production.py","audit","--estimate"))
        self.assertEqual(self.ledger.read_bytes(),before)
        self.ledger.write_bytes(before+b"manual\n")
        self.assertRaises(st.Error,pc.execute,*self.args,"N2D-P10-T03","P10",self.image,
                          False,True,result["preview_id"])
        self.assertEqual(self.ledger.read_bytes(),before+b"manual\n")
