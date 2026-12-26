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


def fixture(root):
    state = build(root)
    augment(root, state)
    path = root / "production-project.json"
    cfg = st.read(path)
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

    def bind_opening_source(self):
        state = st.read(self.path)
        script = self.root / state["script_input"]["path"]
        state["script_input"]["sha256"] = hashlib.sha256(script.read_bytes()).hexdigest()
        st.atomic(self.path, state, replace=True)

    def opening_job(self, tid):
        return dict(self.job, objects=[dict(kind="brief", id=tid, basis="按原集逐项核实")])

    def test_opening_replay(self):
        self.bind_opening_source()
        def check():
            return audit.audit(*self.args, phase="P0-B")
        self.assertEqual(check()["exit"], 2)
        for i in range(1, 6):
            tid = f"N2D-P0B-T0{i}"
            job = self.opening_job(tid)
            estimate = self.run_task(tid, job, estimate=True)
            self.assertEqual(estimate["objects"][0]["status"], "PENDING")
            self.assertNotIn("opening_receipt", estimate)
            preview = self.run_task(tid, job)
            self.assertEqual(preview["professional"], "UNVERIFIED")
            self.assertEqual(preview["objects"][0]["basis"], job["objects"][0]["basis"])
            applied = self.run_task(tid, job, save=True)
            self.assertEqual(applied["objects"][0]["status"], "CHECKED")
            self.assertEqual(applied["index"], "CURRENT")
            with self.assertRaises(st.Error) as stale:
                pc.execute(*self.args, tid, None, job, apply=True, preview_id=preview["preview_id"])
            self.assertEqual(stale.exception.code, "PREVIEW_CHANGED")
        result = check()
        self.assertEqual(result["reports"][0]["issues"], [])
        self.assertEqual(len(result["reports"][0]["tasks"]), 5)
        self.assertEqual(result["reports"][0]["professional"], "UNVERIFIED")
        text = self.ledger.read_text(encoding="utf-8")
        self.ledger.write_text(text.replace("开工依据 · ", "旧依据 · ", 1), encoding="utf-8")
        self.assertEqual(check()["reports"][0]["issues"][0]["code"], "OPENING_REPLAY_REQUIRED")
        tid = "N2D-P0B-T01"
        self.run_task(tid, self.opening_job(tid), save=True)
        self.assertEqual(check()["exit"], 0)

    def test_opening_authority_source_and_index_recovery(self):
        tid = "N2D-P0B-T02"
        job = self.opening_job(tid)
        unbound = self.run_task(tid, job)
        self.assertIn("OPENING_SOURCE_UNVERIFIED", unbound["pending"])
        self.assertEqual(unbound["objects"][0]["status"], "PENDING")
        self.bind_opening_source()
        before = self.ledger.read_bytes()
        with self.assertRaises(st.Error) as denied:
            pc.execute(*self.args[:2], "EP9999", tid, "P0-B", job)
        self.assertEqual(denied.exception.code, "UNIT_NOT_AUTHORIZED")
        state = st.read(self.path)
        with self.assertRaises(st.Error) as revoked:
            st.atomic(self.path, dict(state, decisions=[d for d in state["decisions"]
                                                       if d["key"] != "authorization"]), replace=True)
            self.run_task(tid, job)
        self.assertEqual(revoked.exception.code, "NEEDS_DECISION")
        st.atomic(self.path, state, replace=True)
        script = self.root / st.read(self.args[0])["script_input"]["path"]
        original = script.read_bytes()
        self.assertTrue(script.resolve().is_relative_to(self.root))
        script.write_bytes(original + b"!")
        with self.assertRaises(st.Error) as changed:
            self.run_task(tid, job)
        self.assertEqual(changed.exception.code, "SCRIPT_CHANGED")
        script.write_bytes(original)
        self.assertEqual(self.ledger.read_bytes(), before)

        def interrupt(dest, *args, **kwargs):
            if dest.name == audit.INDEX:
                raise OSError("interrupted")
            st.atomic(dest, *args, **kwargs)
        with patch.object(pc, "atomic", side_effect=interrupt):
            result = self.run_task(tid, job, save=True)
        self.assertEqual((result["status"], result["index"]), ("UNVERIFIED", "REFRESH_REQUIRED"))
        saved = self.ledger.read_bytes()
        self.assertEqual(saved.count(b"### N2D-P0B-T02"), 1)
        plan = audit.initialize(*self.args)
        self.assertEqual(plan["changes"], [audit.INDEX])
        audit.initialize(*self.args, True, plan["preview_id"])
        self.assertEqual(self.ledger.read_bytes(), saved)
        self.assertEqual(audit.initialize(*self.args)["changes"], [])

    def test_opening_refresh(self):
        self.bind_opening_source()
        tid = "N2D-P0B-T04"
        job = self.opening_job(tid)
        brief = self.root / "交付" / audit.BRIEF
        old = brief.read_text(encoding="utf-8")
        token = self.run_task(tid, job)["preview_id"]
        brief.write_text(old + "人工尾注", encoding="utf-8")
        with self.assertRaises(st.Error) as stale:
            pc.execute(*self.args, tid, None, job, apply=True, preview_id=token)
        self.assertEqual(stale.exception.code, "PREVIEW_CHANGED")
        brief.write_text(old.replace("## 一、", "# 一、"), encoding="utf-8")
        failed = self.run_task(tid, job)
        self.assertIn("INVALID_DELIVERY_SECTIONS", failed["failures"][0])
        self.assertEqual(failed["objects"][0]["status"], "PENDING")
        brief.unlink()
        result = self.run_task(tid, job, save=True)
        self.assertIn("REFRESH_INIT", result["pending"])
        self.assertEqual(result["objects"][0]["detail"]["gate_id"], "P0B-OPENING-REPLAY")
        self.assertFalse(brief.exists())
        audit.initialize(*self.args, True, audit.initialize(*self.args)["preview_id"])
        self.assertTrue(brief.exists())
        self.assertEqual(self.run_task(tid, job)["status"], "OBJECTS_CHECKED")
        bad = self.run_task(tid, self.opening_job("N2D-P0B-T03"))
        self.assertEqual(bad["status"], "FAIL")
        small = dict(job, budget=dict(limit=10, reserve=2, output=1))
        self.assertIn("PART_OVER_LIMIT", self.run_task(tid, small, save=True)["failures"])
        self.assertIn("PART_OVER_LIMIT", self.ledger.read_text(encoding="utf-8"))
        self.run_task(tid, job, save=True)
        self.assertEqual(audit.initialize(*self.args)["changes"], [])

    def test_board_selection_and_correction(self):
        tid = "N2D-P10-T03"
        def job(*names):
            return dict(self.image, objects=[dict(id=n, kind="image_target", basis="身份") for n in names])
        wrong = dict(job("CHAR-1-T"), context=dict(self.image["context"], character_board="char-8",
                                                  identity_master_state="planned"))
        refusal = self.run_task(tid, wrong, save=True)
        obj = next(o for o in refusal["objects"] if o["id"] == "CHAR-1-T")
        self.assertEqual(obj["detail"]["gate_id"], "P10-CHARACTER-BOARD-SOURCE")
        self.assertEqual(obj["detail"]["limit"], "char-4")
        self.assertIn("图2", obj["detail"]["reason"])
        self.assertNotIn("MISSING_OBJECT", str(refusal["failures"]))
        self.assertIn(["BOARD_SELECTION_MISMATCH", "FAIL"], self.run_task(tid, self.image)["checks"])
        self.run_task(tid, job("CHAR-1-T"), save=True)
        self.run_task(tid, job("CHAR-2-T"), save=True)
        requests = audit.replay_requests(self.ledger.read_text(), [tid])
        self.assertEqual([o["id"] for req in requests.values() for o in req["objects"]],
                         ["CHAR-1-T", "CHAR-2-T"])
        self.assertNotIn(["BOARD_SELECTION_MISMATCH", "FAIL"], self.run_task(tid, self.image)["checks"])
        stale = next(iter(requests.values()))
        stale["objects"][0]["binding"]["revision"] = "obsolete"
        self.assertIn("BOARD_SOURCE_CHANGED", str(self.run_task(tid, stale)["failures"]))
        self.assertIn("MISSING_OBJECT:absent", str(self.run_task(tid, job("absent"))["failures"]))

    def test_same_condition_replay_retains_other_people(self):
        tid = "N2D-P10-T03"
        def entry(label, ids, board):
            job = dict(context=dict(character_board=board),
                       objects=[dict(id=i, kind="image_target", basis=i) for i in ids])
            return f"\n### {tid} · {label} · FAIL\n复算输入 · " + json.dumps(job)
        text = (entry("复验", ["i1", "i2"], "char-4") + entry("预算", ["i3"], "char-8")
                + entry("复验", ["i1"], "char-8") + entry("复验", ["i4"], "char-4"))
        jobs = audit.replay_requests(text, [tid])
        self.assertEqual([(j["context"]["character_board"], [o["id"] for o in j["objects"]])
                          for j in jobs.values()], [("char-4", ["i2"]), ("char-8", ["i1"]), ("char-4", ["i4"])])

    def test_legacy_board_binding_and_episode_scope(self):
        from production_project import records
        config, wl, uid = self.args
        rows = records(config, wl)[2]
        tid = "N2D-P10-T03"
        target = next(r for r in rows if r["id"] == "CHAR-1-T")
        loc = target["source_locator"]
        job = dict(self.image, objects=[dict(id=target["id"], kind="image_target", basis="身份")])
        block = (f"\n### {tid} · 复验 · OBJECTS_CHECKED\n复算输入 · {json.dumps(job)}\n"
                 f"| {target['id']} | old | {loc['path']}:1 | {loc['record_path']} |\n")
        prior = next(iter(audit.replay_requests(block, [tid]).values()))
        kinds = ["image_target"]
        self.assertFalse(list(pc.request_targets(tid, kinds, rows, prior)))
        prior["objects"][0]["legacy_source"]["revision"] = target["version"]["revision"]
        self.assertEqual(list(pc.request_targets(tid, kinds, rows, prior)), [target])
        for key in ("record_sha256", "sha256", "artifact_id", "template_id"):
            prior["objects"][0]["binding"] = dict(pc.board_binding(target), **{key: "invalid"})
            self.assertFalse(list(pc.request_targets(tid, kinds, rows, prior)))
        target["payload"]["unit_ids"] = ["EP0002"]
        first, _ = pc.select([target], "EP0001", wl, False)
        self.assertFalse(list(pc.request_targets(tid, kinds, first, job)))
        self.assertEqual(self.run_task(tid, job)["status"], "OBJECTS_CHECKED")

    def test_every_definition_assembles_its_actual_body(self):
        config, state = st.read(self.args[0]), st.read(self.path)
        parents = pc.definitions(config["scope"]["enabled_phases"])
        entries = pc.index(pc.ROOT, "task-definitions.json", "tasks")
        self.assertEqual(len(parents), 53)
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
        for v in ("图2身份母版", "复验 · FAIL", "复验 · OBJECTS_CHECKED", "N2D-P10-TPL-CHAR-4"):
            self.assertIn(v, history)
        self.assertEqual(audit.initialize(*self.args)["changes"], [])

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


class FigureUnitContract(unittest.TestCase):

    def test_rebind_blocks_projection_until_publication(self):
        from production_state import RECOVERY_KIND, Error
        import json
        for pending in (["SC000002"], []):
            self.state["open_questions"] = [json.dumps(dict(kind=RECOVERY_KIND,mode="rebind_entry",
                workline=WL,pending=pending,recovery_id="rebind:test"))]
            with self.assertRaises(Error) as caught:
                pc.figure_scope(self.rows,self.units,self.state,WL)
            self.assertEqual(caught.exception.code,"ENTRY_REBIND_REQUIRED")

    def setUp(self):
        self.units = ["EP0001", "EP0002"]
        self.scope = {"project": PROJECT, "workline": WL}
        self.state = dict(production_project_id=PROJECT, phases=[], script_input={"sha256": "v1"})
        self.rows = []
        self.inv = self.add("inventory", "inv", unit_ids=self.units, image_figures=[], white_block_checks=[],
                            scene_ids=["SC000001", "SC000002"],
                            scene_unit_map=dict(zip(["SC000001", "SC000002"], self.units)))
        self.add("asset", "base")
        for number, ident in enumerate(["shared", "first", "second"], 1):
            data = self.add("image_target", ident, asset_ref=self.ref("base"))
            if number > 1:
                data["unit_ids"] = [self.units[number - 2]]
            self.inv["image_figures"].append(dict(state="active", figure_number=number,
                                                  image_target_ref=self.ref(ident)))

    def add(self, kind, ident, **payload):
        self.rows.append(dict(kind=kind, id=ident, scope=self.scope, payload=payload,
                              version={"revision":"r1", "sha256":"doc"}, record_sha256="pair",
                              source_locator={"artifact_id":ident, "path":f"P10-assets/{WL}/{ident}.md"}))
        return payload

    def ref(self, ident):
        return dict(scope=self.scope, artifact_id=ident, record_id=ident, revision="r1")

    def figures(self):
        return pc.figure_scope(self.rows, self.units, self.state, WL)

    def test_shared_and_unit_targets_without_history(self):
        self.add("panel", "production")
        self.inv["image_figures"].extend([
            dict(state="active", figure_number=4, image_target_ref=self.ref("production")),
            dict(state="retired", figure_number=5, image_target_ref=self.ref("retired"))])
        figures = self.figures()
        self.assertEqual(list(figures), ["shared","first","second"])
        for uid, own in zip(self.units, ["first", "second"]):
            rows, _ = pc.select(self.rows, uid, WL, False)
            self.assertEqual({r["id"] for r in rows if r["kind"] == "image_target"}, {"shared", own})
            self.assertEqual({k for k, f in figures.items() if uid in f["units"]}, {"shared", own})
        self.inv["image_figures"].pop(2)
        self.assertRaises(st.Error, self.figures)

    def test_wrong_target_identity_and_revision_before_filtering(self):
        item = self.inv["image_figures"][-1]
        ref = item["image_target_ref"]
        for change in [dict(artifact_id="first"), dict(scope=dict(self.scope, project="other")),
                       dict(scope=dict(self.scope, workline="other")), dict(sha256="wrong"), dict(revision="r2")]:
            item["image_target_ref"] = dict(ref, **change)
            self.assertRaises(st.Error, self.figures)
        item["image_target_ref"] = ref
        self.rows.pop()
        self.assertRaises(st.Error, self.figures)

    def test_source_and_consuming_unit_cannot_be_silently_narrowed(self):
        for ids in [[], ["EP0003"], ["EP0002", "EP0002"]]:
            self.rows[-1]["payload"]["unit_ids"] = ids
            self.assertRaises(st.Error, self.figures)
        self.rows[-1]["payload"]["unit_ids"] = ["EP0002"]
        self.rows[1]["payload"]["unit_ids"] = ["EP0001"]
        self.assertRaises(st.Error, self.figures)
        self.rows[1]["payload"].clear()
        self.inv["white_block_checks"] = [dict(scene_id="SC000001", entry_white_ref=self.ref("second"))]
        self.assertRaises(st.Error, self.figures)
        self.inv["white_block_checks"].clear()
        self.add("reference_plan", "plan", reference_plan=[dict(ref=self.ref("second"))])
        self.rows[-1]["source_locator"]["path"] = f"P12-video-prompts/{WL}/EP0001-wiring.md"
        self.assertRaises(st.Error, self.figures)

    def history(self, tid, objects=()):
        return (f"### {tid} · 复验 · FAIL · 1\n复算输入 · " + json.dumps(dict(objects=objects)) +
                f'\n条件 · {{}}\n| {tid} | 对象 | second | image_target | 图3 | 待交 | 未执行 | MISSING |\n')

    def test_corrections_append_only_and_revision_bound(self):
        tid = "N2D-P10-T05"
        text = self.history(tid)
        result = {}
        def read(t):
            return pc.reconcile(t, tid, self.units[0], self.figures(), self.state)
        self.assertIn("second", read(text))
        pc.reconcile(text, tid, self.units[0], self.figures(), self.state, output=result)
        line = pc.CORRECTION + json.dumps(result["corrections"][0]) + "\n"
        self.assertFalse(read(text + line))
        self.assertRaises(st.Error, read, text + line + line)
        self.assertRaises(st.Error, read, line + text)
        self.rows[-1]["record_sha256"] = "changed"
        self.assertRaises(st.Error, read, text + line)

    def test_explicit_and_t04_require_individual_review(self):
        for tid in pc.FIGURE_TASKS:
            text = self.history(tid, [dict(id="second")])
            output = {}
            def check(**kw):
                return pc.reconcile(text, tid, self.units[0], self.figures(), self.state, **kw)
            self.assertIn("second", check(output=output))
            token = output["review_required"][0]["replaces"]
            self.assertRaises(st.Error, check, output={}, reviews={"other": "no evidence"})
            self.assertFalse(check(output={}, reviews={token: "verified episode two only"}))
            self.state["phases"] = [dict(phase="P10", lifecycle="accepted")]
            self.assertRaises(st.Error, check, output={}, reviews={token: "requires reopen"})
            self.state["phases"] = []
