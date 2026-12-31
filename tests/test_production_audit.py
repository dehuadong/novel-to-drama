"""Two actual paired units, one shared inventory, four prompts and three joins."""
import hashlib
import json
from pathlib import Path
import subprocess
import shutil
import tempfile
import sys
import unittest
from unittest.mock import patch

import test_delivery_init as init
import test_n2d_p12_integration as integration
from test_production_acceptance_gates_728 import user_decision
from test_production_layout_v2 import pair, rec
import audit_contract as audit
from production_project import records
from production_state import read, Error

WL = "line-a"
UNITS = ["EP0001", "EP0002"]


def edge(left, right):
    return dict(id=left["record_id"] + "-cut", from_ref=left, to_ref=right, kinds=["hard_cut"],
                exit="甲松手，杯落桌。", entry="杯留在桌上，甲右手已松开。", allowed_changes=["抬眼"],
                text_evidence="前段放杯，后段抬眼，不重放落杯。", wiring_evidence="两段用图1确定甲的面貌。",
                judgment="passed", sound_bridge={"required": False})


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8", newline="\n")


def episode_project(case, *, partial=False):
    fixture = integration.P10P11P12IntegrationTests()
    fixture.setUp()
    case.addCleanup(fixture.doCleanups)
    root, path = fixture.root, fixture.config
    data, invoke, _ = fixture._delivery_fixture(True)
    state_path = root / "production-state.json"
    invoke()
    fixture.configure_video_model("happywan")
    state, cfg = read(state_path), read(path)
    cfg["scope"]["authorization_note"] = "approved"
    save(path, cfg)
    script = root/"script.md"
    script.write_text("第一场 SC000001：甲放杯后抬眼。\n第二场 SC000002：甲再放杯，抬眼。", encoding="utf-8")
    data["artifact_refs"][0]["sha256"] = hashlib.sha256(script.read_bytes()).hexdigest()
    for stage in state["phases"][:-1]:
        stage.update(lifecycle="accepted",review_status="accepted")
    state["decisions"].extend(user_decision(k, k, v, {"project": "demo"})
                              for k, v in [("authorization", "approved"), ("scope", "all")])
    state["decisions"].append(user_decision("units", "delivery_units", {"scope": "all", "units": [
        dict(id=u, range="第%d场" % i, lines=[i, i]) for i, u in enumerate(UNITS, 1)]},
        dict(project="demo", workline=WL, revision="script-r1")))
    artifacts, state["artifacts"] = state["artifacts"], []
    for a in artifacts:
        phase = a["phase_anchor"][4:]
        if phase == "P14":
            continue
        if phase == "P10":
            if a["kind"] == "asset_inventory":
                obj = read(root / a["record_path"])
                inv = obj["records"][0]["data"]
                inv.update(unit_ids=UNITS, scene_ids=["SC000001", "SC000002"],
                           scene_unit_map={"SC000001": UNITS[0], "SC000002": UNITS[1]})
                inv["white_block_checks"].append(dict(inv["white_block_checks"][0], scene_id="SC000002"))
                save(root / a["record_path"], obj)
                a["record_sha256"] = hashlib.sha256((root / a["record_path"]).read_bytes()).hexdigest()
            state["artifacts"].append(a)
            continue
        for i, unit in enumerate(UNITS):
            def adapt(value):
                if i:
                    for old, new in [("SC000001","SC000002"), ("SEG000001","SEG000003"),
                                     ("SEG000002","SEG000004"), ("REFPLAN-00","REFPLAN-10"),
                                     ("BOARD-001","BOARD-002"), ("SOUND-001","SOUND-002"), ("CUE-001","CUE-002")]:
                        value = value.replace(old, new)
                    for item in artifacts:
                        if item["phase_anchor"] in ("N2D-P11","N2D-P12","N2D-P13"):
                            value = value.replace(item["artifact_id"], item["artifact_id"] + "-b")
                return value
            name = Path(a["path"]).name
            name = unit + "/" + adapt(name) if phase == "P11" else name.replace("SC000001", unit)
            obj = read(root / a["record_path"])
            body = (root/a["path"]).read_text()
            if phase == "P11":
                body = body.replace("甲立于桌侧", "甲坐在桌旁")
                for segment, entry, exit_state in zip(obj["records"][0]["data"]["segment_plan"],
                        ["甲坐在桌旁，右手持杯", "杯留桌面，右手已松开"],
                        ["杯留桌面，右手已松开", "杯留桌面，甲抬眼望向西窗"]):
                    segment.update(entry=entry, exit=exit_state)
            if phase == "P13":
                body = body.replace("实际提示词 SOUND-001", "后期首段六秒只核底声平顺，保留落杯同步声，不再叠加杯响。")
                body = body.replace("实际提示词 CUE-001", "场末收束保持无配乐，抬眼时只留室内环境声。未制作音乐，未听审。")
            state["artifacts"].append(integration._write_pair(root, phase, a["kind"], adapt(a["artifact_id"]),
                name, json.loads(adapt(json.dumps(obj["records"]))), adapt(body),
                revision=a["revision"]))
    if partial:
        from test_p12_deliverable_contract import _mutate_pair
        state["decisions"].append(user_decision("local", "storyboard_artifact",
            dict(storyboard_artifact=False, final_previs=False, overrides="TEXT"),
            dict(project="demo", workline=WL, phase="P11", unit=UNITS[1], segment="SEG000004"),
            "2026-12-21T00:00:00Z"))
        prev = next(a for a in state["artifacts"] if a["artifact_id"] == "p12-previs-b")
        text = (root/prev["path"]).read_text()
        _mutate_pair(root, prev, lambda o:o["records"].pop(), text.split("## SEG000004")[0])
    profile = rec("PALETTE", "soundscape", dict(style_ref={},palette_locator=dict(heading="PALETTE",block=1)))
    state["artifacts"].append(pair(root,"P13","audio_editing_plan","profiles","voice-profiles.md",[profile],
        prompt_text={"PALETTE":"两场无对白，不设配音。室内静底连续，落杯轻响只保留一次。"}))
    save(state_path, state)
    _, _, rows, _ = records(path, WL)
    orders = []
    for i, uid in enumerate(UNITS):
        refs = [data["artifact_refs"][0]]
        for r in rows:
            loc = r["source_locator"]
            if uid not in loc["path"] and r["id"] not in ("CHAR-001","PALETTE"):
                continue
            refs.append(dict(scope=r["scope"], artifact_id=loc["artifact_id"], record_id=r["id"], **r["version"]))
        nodes = [r for r in refs if r["record_id"].startswith("SEG")]
        orders.append(nodes)
        mapping = {f"T{n}":[r] for n,r in enumerate(refs)}
        manifest = dict(unit_ids=[uid], artifact_refs=refs, unverified_items=[],
                        coverage=dict(expected_target_ids=list(mapping), target_map=mapping),
                        continuity_review=dict(ordered_nodes=nodes, pairs=[edge(*nodes)]))
        review = dict(manifest_ref=integration.ref("delivery"+uid, "r1", "M"+uid), review_status="accepted",
                      items=[dict(criterion_id=f"DLV-{j:02d}", status="text_reviewed", evidence="核对原登记文本")
                             for j in range(1,10)])
        from p14_review_fixture import review_sections
        findings = ["放杯与抬眼两拍齐全", "图1四格只定甲的身份与造型", "两段主光均从西窗斜入",
                    "甲坐姿不变，松手后才转眼向窗", "首段落杯，续段不重放杯响",
                    "图1未挂载，两页预演分别查杯位与视线", "无发声角色，保留室内静底",
                    "抬眼时无配乐，留出静底，不叠加杯响", "仅审文字，未验证画面和听感"]
        if partial and uid == UNITS[1]:
            findings[5] = "图1未挂载，第三段核杯位，第四段按局部决定只核文字与视线"
        for item, finding in zip(review["items"], findings):
            item["evidence"] = finding
        report = review_sections(root, state["artifacts"], manifest, review["items"], episode=True)
        report += "相邻段：" + manifest["continuity_review"]["pairs"][0]["id"] + " 放杯后抬眼，硬切。\n"
        for name, kind, record in [("delivery","delivery_manifest",rec("M"+uid,"delivery_manifest",manifest)),
                                   ("review","delivery_review",rec("R"+uid,"delivery_review",review))]:
            if name == "review":
                record["locator"]["block"] = 0
            artifact = pair(root,"P14",kind,name+uid,uid+"/"+name+".md",[record])
            if name == "delivery":
                from p14_review_fixture import bind_navigation
                bind_navigation(root, state["artifacts"], artifact)
            if name == "review":
                from test_p12_deliverable_contract import _mutate_pair
                header = (root/artifact["path"]).read_text().split("```text")[0].replace("## R", "# R")
                _mutate_pair(root, artifact, md_text=header + report)
            state["artifacts"].append(artifact)
    state["decisions"].append(user_decision("sign", "delivery_acceptance",
        dict(target="text_only", records={a["artifact_id"]:a["record_sha256"] for a in state["artifacts"]
                                         if a["phase_anchor"] == "N2D-P14"}),
        dict(project="demo",workline=WL,phase="P14")))
    # Start a new workspace with only the authorized script. Install paired files
    # after the first register has been created, without carrying any fixture ledger.
    tmp = tempfile.TemporaryDirectory()
    case.addCleanup(tmp.cleanup)
    workspace = Path(tmp.name).resolve()
    project = workspace/"production-project.json"
    shutil.copyfile(script, workspace/"script.md")
    decisions = state["decisions"][:-1]
    preview = init.state.initialize(project, cfg, decisions=decisions)
    init.state.initialize(project, cfg, True, decisions=decisions, preview_id=preview["preview_id"])
    # Replay the archived configuration, including its historical model and board decisions.
    save(project, cfg)
    args = project, WL, UNITS[0]
    audit.initialize(*args, True, audit.initialize(*args)["preview_id"])
    from test_delivery_init import legacy_page
    legacy_page(*args)
    for item in state["artifacts"]:
        for key in ("path","record_path"):
            dest = workspace/item[key]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root/item[key], dest)
    state["current_task"] = "N2D-P10-T01"
    state["script_input"]["sha256"] = data["artifact_refs"][0]["sha256"]
    save(workspace/"production-state.json", state)
    return project, orders


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.path, self.orders = episode_project(self)
        self.root = self.path.parent
        self.line = self.root/"交付"/WL
        self.first, self.second = [self.line/"分集登记"/(u+".md") for u in UNITS]

    def test_read_scope_conserves_roster_and_isolates_unit(self):
        from production_project import ReadScope
        from production_validation import check_selection
        state_path = self.root/"production-state.json"
        state = read(state_path)
        second = next(a for a in state["artifacts"] if a["kind"] == "storyboard" and UNITS[1] in a["path"])
        (self.root/second["path"]).unlink()
        before = {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        one = ReadScope(self.path, WL, UNITS[0], "SC000001", "P11")
        self.assertEqual(one.report["roster"]["units"], UNITS)
        self.assertEqual(one.report["selected"]["units"], UNITS[:1])
        self.assertNotIn("第二场", one.script["content"])
        self.assertNotIn("SOURCE_MISSING", str(check_selection(self.path, one)))
        with self.assertRaises(Error):
            ReadScope(self.path, WL, UNITS[0], "SC000002", "P11")
        from production_project import affected
        change = affected(self.path, WL, next(a["artifact_id"] for a in state["artifacts"] if a["kind"] == "storyboard" and UNITS[0] in a["path"]), "changed", "0"*64, selection=one)
        self.assertIn("REVERSE_SCOPE_UNVERIFIED", str(change["diagnostics"]))
        self.assertTrue(any(r["kind"] == "storyboard" for r in change["records"]))
        both = ReadScope(self.path, WL, ",".join(UNITS), phase="P11")
        self.assertIn("SOURCE_MISSING", str(both.issues))
        self.assertTrue(any(i.get("location", {}).get("scene_id") == "SC000002" for i in both.issues))
        code, result = self.cli("audit", "--workline", WL, "--units", UNITS[0], "--phase", "P10")
        self.assertEqual(result["projection"]["selected"]["units"], UNITS[:1])
        self.assertFalse(result["applied"])
        for extra in ("--apply", "--all", "--export=M"):
            self.assertNotEqual(self.cli("audit", "--workline", WL, "--units", UNITS[0], extra)[0], 0)
        self.assertEqual(before, {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_read_scope_dependency_localizes_uncertain_speech(self):
        from production_project import ReadScope, source_view
        state_path = self.root/"production-state.json"
        state = read(state_path)
        def uncertain(*args):
            projection = source_view(*args)
            projection["unresolved"].append(dict(unit="EP0002", scene_id="SC000002",
                                                 reason="SPEECH_UNCERTAIN", first_line=2))
            return projection
        def scope(uid):
            return ReadScope(self.path, WL, uid, phase="P11")
        with patch("production_project.source_view", side_effect=uncertain):
            first = scope(UNITS[0])
            self.assertIn("SPEECH_UNCERTAIN", str(first.report["roster"]))
            self.assertNotIn("SPEECH_UNCERTAIN", str(first.issues))
            self.assertIn("SPEECH_UNCERTAIN", str(scope(UNITS[1]).issues))
            boards = [a for a in state["artifacts"] if a["kind"]=="storyboard"]
            left, right = sorted(boards, key=lambda a:a["path"])
            target = read(self.root/right["record_path"])["records"][0]
            file = self.root/left["record_path"]
            obj = read(file)
            obj["records"][0]["uses"].append(dict(scope=dict(project="demo",workline=WL),
                artifact_id=right["artifact_id"],record_id=target["id"],revision=right["revision"]))
            save(file,obj)
            left["record_sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
            save(state_path,state)
            first = scope(UNITS[0])
            self.assertIn("SPEECH_UNCERTAIN", str(first.issues))
            self.assertIn(right["artifact_id"], str(first.report["dependencies"]))

    def test_scoped_cli_uses_same_projection_and_rejects_writes(self):
        from production_project import ReadScope
        state = read(self.root/"production-state.json")
        unit = UNITS[0]
        phase = state["current_phase"]
        args = ["--workline", WL, "--units", unit]
        def run(*cmd):
            proc = subprocess.run([sys.executable, str(init.S/"production.py"), *cmd,
                                   "--config", str(self.path), *args], capture_output=True, text=True)
            self.assertTrue(proc.stdout, proc.stderr)
            return json.loads(proc.stdout)
        change = self.root/"change.json"
        save(change, dict(artifact_id=next(a["artifact_id"] for a in state["artifacts"] if a["kind"] == "storyboard" and UNITS[0] in a["path"]), revision="changed", sha256="0"*64))
        before = {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        full = run("project", "context")["result"]
        ctx = full["coverage"]["projection"]
        target = next(r["id"] for r in full["records"] if r["kind"] == "image_target")
        focused = run("project", "context", "--id", target)["result"]
        self.assertIn(target, [r["id"] for r in focused["records"]])
        self.assertLess(len(focused["records"]), len(full["records"]))
        self.assertEqual(focused["coverage"]["projection"]["roster"], ctx["roster"])
        self.assertEqual(run("project", "context", "--id", "absent")["status"], "ERROR")
        check = run("check", "--phase", phase)["result"]["projection"]
        impact = run("project", "affected", "--input", str(change))["result"]
        self.assertEqual(ctx, check)
        self.assertEqual(ctx, impact["coverage"]["projection"])
        self.assertEqual(ctx["acceptance"], "NOT_EVALUATED")
        self.assertTrue(ctx["read_only"])
        self.assertEqual(run("project", "context", "--apply")["status"], "ERROR")
        self.assertEqual(run("project", "handoff", "--input", str(change))["status"], "ERROR")
        self.assertEqual(before, {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        state["decisions"].append(user_decision("deny", "authorization", "withdrawn",
            dict(project="demo", workline=WL, unit=unit)))
        save(self.root/"production-state.json", state)
        with self.assertRaises(Error) as caught:
            ReadScope(self.path, WL, unit, phase="P11")
        self.assertEqual(caught.exception.code, "NEEDS_DECISION")

    def test_authorized_switch_rechecks_sources_before_replacing_any_file(self):
        from production_records import publish_pairs, _migration_config, _migration_windows
        from production_state import authorize_accepted_changes
        state = read(self.root / "production-state.json")
        config = read(self.path)
        candidate = dict(config, production_spec=dict(config["production_spec"],
                                                       planning_contract="director_segments_v1"))
        before = {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(len(_migration_windows(self.root, state["artifacts"])), 2)
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            save(stage / self.path.name, candidate)
            with self.assertRaisesRegex(Error, "P11"):
                publish_pairs(self.path, state, stage, True, migrate=True)
            phases = [dict(p, revision="recompiled") if p["phase"] >= "P11"
                      and p["lifecycle"] == "accepted" else p for p in state["phases"]]
            updated = dict(state, phases=phases, decisions=list(state["decisions"]))
            with self.assertRaises(Error):
                authorize_accepted_changes(state, updated)
            for old, new in zip(state["phases"], phases):
                if old != new:
                    phase = old["phase"]
                    updated["decisions"].append(user_decision("open"+phase, "reopen_"+phase,
                        dict(phase=phase, **{"from":old, "to":new}), dict(project="demo", phase=phase)))
            authorize_accepted_changes(state, updated)
            self.assertEqual(_migration_config(config, state, updated, candidate), candidate)
            with self.assertRaises(Error):
                _migration_config(config, state, updated, dict(candidate, production_project_id="other"))
            # Reopening without a rebuilt register cannot release the historical pairs.
            with self.assertRaises(Error) as error:
                publish_pairs(self.path, updated, stage, True, migrate=True)
            self.assertEqual(error.exception.code, "BOARD_PLAN_UNKNOWN", error.exception)
            # Omit the unopened second page. The historical boards still fail
            # their own acceptance gate after migration collects the registers.
            shutil.copytree(self.root / "交付", stage / "交付")
            with self.assertRaises(Error) as invalid:
                publish_pairs(self.path, updated, stage, False, migrate=True)
            self.assertEqual(invalid.exception.code, "ACCEPTANCE_GATE_FAILED")
            self.assertFalse(self.second.exists())
            # Once a real task is recorded, omitting that page is an error.
            (stage / self.first.relative_to(self.root)).unlink()
            with self.first.open("a", encoding="utf-8") as stream:
                stream.write("\n### N2D-P11-T05 · 复验 · UNVERIFIED · t\n")
            with self.assertRaises(Error) as lost:
                publish_pairs(self.path, updated, stage, False, migrate=True)
            self.assertEqual(lost.exception.code, "BOARD_PLAN_UNKNOWN")
            self.assertIn(UNITS[0], str(lost.exception))
            self.first.write_bytes(before[self.first])
        self.assertEqual(before, {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def open_unit(self, uid):
        args = self.path, WL, uid
        audit.initialize(*args, True, audit.initialize(*args)["preview_id"])

    def complete(self):
        import production_contract as pc
        self.open_unit(UNITS[1])
        from test_delivery_init import legacy_page
        legacy_page(self.path, WL, UNITS[1])
        self.cross = dict(edge(self.orders[0][-1], self.orders[1][0]),
                          exit="抬眼，杯留在原处", entry="面向西窗，右手持杯",
                          allowed_changes=["第二场另起，甲重新持杯"],
                          text_evidence="前集放下杯后抬眼，第二场开始时重新持杯。",
                          wiring_evidence="REFPLAN-002 和 REFPLAN-101 以图1保持甲的身份。")
        definitions = pc.index(pc.ROOT, "task-definitions.json", "tasks")
        for ledger in (self.first,self.second):
            with ledger.open("a", encoding="utf-8") as f:
                for tid, entry in definitions.items():
                    if (pc.HORIZONTAL_ID.fullmatch(tid) or entry["phase"]=="P0-B" or
                            tid in ("N2D-P10-T04","N2D-P13-T01","N2D-P13-T02")):
                        continue
                    context = {k:v[0] for k,v in entry.get("context_choices",{}).items()}
                    if "storyboard_artifact" in context:
                        context["storyboard_artifact"] = False
                    if entry["phase"]=="P12" or tid in ("N2D-P14-T03","N2D-P14-T04"):
                        context["video_requirements"] = dict(planned_generation_duration_ms=6000,
                            reference_counts=dict(image=1,video=0,audio=0),prompt_characters=1500)
                    job = dict(speakers=[],context=context,budget=dict(limit=500000,reserve=50,output=500))
                    # No pass values supplied. Only conditions and budget are replayable.
                    f.write(f"\n### {tid} · 复验 · UNVERIFIED · t\n复算输入 · "+json.dumps(job)+"\n")
        self.open_unit(UNITS[1])

    def join(self, value):
        with self.second.open("a", encoding="utf-8") as f:
            f.write("跨集复核 · "+json.dumps(value)+"\n")

    def cli(self, command, *args):
        entry = [str(init.S/"production.py"), command] if command else [str(init.S/"audit_contract.py")]
        run = subprocess.run([sys.executable,*entry,"--config",str(self.path),*args],
                             capture_output=True,text=True,encoding="utf-8")
        self.assertTrue(run.stdout,run.stderr)
        return run.returncode, json.loads(run.stdout)

    def test_previs_partial_and_unit_repair(self):
        from production_compile import compile_registered
        from test_p12_deliverable_contract import _mutate_pair
        self.path, self.orders = episode_project(self, partial=True)
        self.root = self.path.parent
        self.line = self.root/"交付"/WL
        self.first, self.second = [self.line/"分集登记"/(u+".md") for u in UNITS]
        self.complete()
        self.join(self.cross)
        def check():
            return compile_registered("video", self.path, WL, "p12-segments-b", "SEG000003")[0]["p12_contract"]
        proof = check()["previs_evidence"]
        self.assertEqual(proof["SEG000003"]["status"], "CHECKED")
        self.assertEqual(proof["SEG000004"]["basis"], "local")
        state_path = self.root/"production-state.json"
        state = read(state_path)
        art = next(a for a in state["artifacts"] if a["artifact_id"] == "p12-previs")
        src = (self.root/art["path"]).read_text()
        prefix, tail = src.split("## SEG000002", 1)
        def update(body):
            _mutate_pair(self.root, art, md_text=body)
            save(state_path, state)
        update(prefix+"## SEG000002"+tail.replace("镜1 中景", "镜1 远景"))
        def snapshot():
            return {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        before = snapshot()
        bad = audit.audit(self.path, WL, UNITS[0], "P12")
        self.assertIn("P12_PREVIS_SHOT_SIZE_MISMATCH", str(bad))
        self.assertEqual(before, snapshot())
        update(src)
        self.assertEqual(check()["previs_evidence"], proof)
        after = snapshot()
        result = audit.audit(self.path)
        self.assertEqual(result["exit"], 0, [r["issues"] for r in result["reports"]])
        self.assertEqual(after, snapshot())
        self.assertEqual(before[self.second], after[self.second])

    def test_register_and_seams(self):
        with self.first.open("a", encoding="utf-8") as f:
            f.write("已勾，全片通过。\n")
        state_path = self.root/"production-state.json"
        original_state = state_path.read_bytes()
        state = read(state_path)
        state["artifacts"] = [a for a in state["artifacts"] if "EP0002" not in a["path"]]
        for stage in state["phases"]:
            stage.update(lifecycle="pending",review_status="not_started")
        save(state_path,state)
        code, missing = self.cli(None,"--all")
        self.assertEqual(code,1)
        self.assertNotIn("MISSING_UNIT_REGISTER",str(missing["reports"][1]))
        self.assertEqual(missing["reports"][1]["progress"], "未制作")
        self.assertFalse(missing["reports"][1]["tasks"])
        self.assertFalse(self.second.exists())
        self.assertIn("MISSING_SEGMENTS",str(missing["reports"][1]))
        state_path.write_bytes(original_state)
        self.assertIn("MISSING_UNIT_REGISTER", str(audit.audit(self.path)["reports"][1]["issues"]))
        self.complete()
        result = audit.audit(self.path)
        self.assertIn("BOUNDARY_PAIR_MISSING",str(result["reports"][1]["issues"]))
        audit.audit(self.path,apply=True,preview_id=result["preview_id"])
        before = self.first.read_bytes()
        original = self.second.read_bytes()
        self.join(dict(self.cross,entry="右手空着，杯已碎"))
        self.assertIn("BOUNDARY_TEXT_MISMATCH",str(audit.audit(self.path)))
        self.second.write_bytes(original)
        self.join(dict(self.cross,from_ref=self.orders[0][0]))
        self.assertIn("BOUNDARY_PAIR_NOT_ADJACENT",str(audit.audit(self.path)))
        self.second.write_bytes(original)
        self.join(self.cross)
        code, result = self.cli("audit","--all")
        self.assertEqual(code,0,[r["issues"] for r in result["reports"]])
        self.assertEqual([len(r["edges"]) for r in result["reports"]],[1,2])
        self.assertEqual(result["reports"][1]["edges"][-1]["left"]["record_id"],"SEG000002")
        checkpoint = result["reports"][1]["recovery"]
        self.assertEqual((checkpoint["then"],checkpoint["task"],checkpoint["locator"]["record_id"]),
                         ("RETURN_TO_TASK","N2D-P10-T01","INV"))
        self.assertTrue(all(r["user"][0]["decision_id"]=="sign" for r in result["reports"]))
        audit.audit(self.path,apply=True,preview_id=result["preview_id"])
        self.assertEqual(before,self.first.read_bytes())
        self.assertIn("BOUNDARY_PAIR_MISSING",self.second.read_text(encoding="utf-8"))
        self.assertIn("全片 机械检查 0", (self.root/"交付/总索引.md").read_text(encoding="utf-8"))
        self.assertFalse(list((self.line/"对外交付"/UNITS[0]).iterdir()))
        self.assertEqual(audit.initialize(self.path,WL,UNITS[1])["changes"],[])

    def test_variants_and_recovery(self):
        self.complete()
        self.join(self.cross)
        common = self.line/audit.SHARED
        baseline = common.read_text(encoding="utf-8")
        first = self.first.read_bytes()
        for target, expected in [("SEG000001",1),("SEG000003",0)]:
            row = f"| 袖口 | 图1 | 袖口卷起 | EP0002 | {target} | 图1 人物右袖 |\n"
            common.write_text(baseline.replace("\n\n## 跨集入口", "\n"+row+"\n## 跨集入口"), encoding="utf-8")
            self.open_unit(UNITS[1])
            result = audit.audit(self.path)
            self.assertEqual(result["exit"], expected)
            latter = result["reports"][1]
            if expected:
                self.assertIn("VARIANT_WIRING_MISMATCH",str(latter["issues"]))
                self.assertEqual(latter["recovery"]["recheck"], ["P12","P13","P14"])
            self.assertEqual(first,self.first.read_bytes())

    def test_compact_audit_repeated_apply_preserves_index_and_replay(self):
        self.complete()
        args = self.path, WL, UNITS[0], "P10"
        old = self.first.read_bytes()
        index = self.root / "交付/总索引.md"
        preview = audit.audit(*args)
        self.assertEqual(self.first.read_bytes(), old)
        saved = audit.audit(*args, apply=True, preview_id=preview["preview_id"])
        self.assertIsNone(saved["reports"][0]["tasks"][0]["budget"])
        self.assertEqual(saved["reports"], preview["reports"])
        self.assertTrue(self.first.read_bytes().startswith(old))
        note = self.first.read_bytes()[len(old):].decode()
        self.assertIn("复核摘要 · ", note)
        self.assertIn("总审索引 · P10", note)
        self.assertNotIn("核查 · ", note)
        self.assertNotIn('"budget"', note)
        before = self.first.read_bytes(), index.read_bytes()
        again = audit.audit(*args)
        self.assertEqual(again["reports"], preview["reports"])
        with patch.object(audit, "atomic", side_effect=AssertionError("duplicate write")):
            audit.audit(*args, apply=True, preview_id=again["preview_id"])
        self.assertEqual(before, (self.first.read_bytes(), index.read_bytes()))

    def test_partial_handoff_preserves_neighbor_and_current_gates(self):
        import production_contract as pc
        self.complete()
        args = self.path, WL, UNITS[0]
        before = audit.audit(*args, "P10")
        original = self.first.read_bytes(), self.second.read_bytes()
        preview = pc.switch_basis(*args)
        self.assertEqual(preview["conflicts"], [])
        pc.switch_basis(*args, True, preview["preview_id"])
        self.assertEqual(before["reports"], audit.audit(*args, "P10")["reports"])
        self.assertEqual(original, (self.first.read_bytes(), self.second.read_bytes()))
        self.assertIsNone(audit.unit_basis(read(self.root/"production-state.json"), WL,
                                           UNITS[1], self.second.read_text()))
        self.first.write_text(self.first.read_text().replace("500000", "700000"))
        with self.assertRaises(Error):
            pc.switch_basis(*args)

    def test_image_basis_changes_for_actual_overrides_and_unit_decisions(self):
        from production_validation import image_basis
        self.complete()
        state = read(self.root/"production-state.json")
        rows = records(self.path, WL)[2]
        ready = dict(missing=[], unconfirmed_spec=[], confirmed_spec={"medium":"live_action"})
        def key(unit, scene=None):
            return image_basis(self.root, WL, state, unit, scene, rows, ready, read(self.path))
        original = key(UNITS[0])
        self.assertTrue(original)
        self.assertEqual(original, key(UNITS[1]))
        self.assertNotEqual(original, key(UNITS[1], "SC000002"))
        target = next(r for r in rows if r["kind"] == "image_target")
        target["version"]["revision"] += "-changed"
        self.assertNotEqual(original, key(UNITS[1]))
        rows = records(self.path, WL)[2]
        target = next(r for r in rows if r["kind"] == "image_target")
        target["payload"]["entry_state"] = "持杯"
        self.assertNotEqual(original, key(UNITS[1]))
        rows = records(self.path, WL)[2]
        state["decisions"].append(user_decision("limited", "authorization", "limited",
                                               dict(project="p", workline=WL, unit=UNITS[1])))
        self.assertEqual(original, key(UNITS[0]))
        self.assertNotEqual(original, key(UNITS[1]))
        with (self.line/audit.SHARED).open("a", encoding="utf-8") as out:
            out.write(f"| 变体 | 图1 | 持杯 | {UNITS[1]} | 镜1 | 第二场 |\n")
        self.assertIsNone(key(UNITS[1]))

    def test_single_no_neighbor_reads_and_task_budget(self):
        self.complete()
        self.second.unlink()
        (self.root/f"P12-video-prompts/{WL}/EP0002-video.md").unlink()
        args = ["--workline",WL,"--unit",UNITS[0]]
        for entry in (None, "audit","check"):
            code, result = self.cli(entry,*args)
            self.assertEqual(code,2)
            self.assertEqual([i["code"] for i in result["reports"][0]["issues"]],["BOUNDARY_UNVERIFIED"])
        before, original = self.cli(None,*args,"--phase","P10")
        self.assertEqual(before, 0)
        self.first.write_text(self.first.read_text(encoding="utf-8").replace('"limit": 500000','"limit": 5'),
                              encoding="utf-8")
        code, result = self.cli(None,*args,"--phase","P10")
        self.assertEqual(code,0)
        self.assertNotIn("PART_OVER_LIMIT",str(result))
        self.assertEqual(original["reports"], result["reports"])
        self.assertFalse(self.second.exists())

    def test_delivery_recheck_and_publish(self):
        from production_compile import compile_registered
        from test_p12_deliverable_contract import _mutate_pair
        self.complete()
        self.join(self.cross)
        path = self.root/"production-state.json"
        state = read(path)
        request = self.root/"candidate.json"
        manifest, review = [a for a in state["artifacts"] if a["phase_anchor"] == "N2D-P14"
                            and UNITS[1] in a["path"]]
        index = (self.root/manifest["path"]).read_text()
        body = (self.root/review["path"]).read_text()

        def rebind(art, text, grant=True):
            _mutate_pair(self.root, art, md_text=text)
            if grant:
                state["decisions"][-1]["value"]["records"][art["artifact_id"]] = art["record_sha256"]
            save(path, state)

        def attempt(expected=None):
            original = path.read_bytes()
            claim = read(path)
            claim["phases"][-1].update(lifecycle="accepted", review_status="accepted")
            save(request, claim)
            for staged in (False, True):
                with tempfile.TemporaryDirectory() as folder:
                    args = ["--staging-dir", folder] if staged else []
                    code, result = self.cli("update-state", "--input", str(request), "--apply", *args)
                if expected:
                    self.assertNotEqual(code, 0)
                    self.assertIn(expected, str(result), str(result)[:500])
                    self.assertEqual(path.read_bytes(), original)
                else:
                    self.assertEqual(code, 0, str(result)[:500])
                    self.assertEqual(read(path)["phases"][-1]["lifecycle"], "accepted")
                    path.write_bytes(original)

        def compile_unit():
            return compile_registered("package", self.path, WL, manifest["artifact_id"], "M"+UNITS[1])[0]

        for bad in [index.replace("范围：line-a｜EP0002", "范围：line-a｜EP0001"),
                    index.replace("## 6.", "### 6."), index.replace("交付：SEG000004", "缺：SEG000004"),
                    index.replace("EP0002-video.md", "EP0001-video.md")]:
            rebind(manifest, bad)
            with self.assertRaises(Error) as caught:
                compile_unit()
            self.assertEqual(caught.exception.code, "P14_DELIVERY_BODY")
        attempt("P14_DELIVERY_BODY")
        rebind(manifest, index)
        # Reproduce the editorial rejection of a posture mismatch. The script checks
        # the recorded rejection, not the meaning of a hand gesture.
        rejected = body.replace("专业：通过｜甲坐姿不变，松手后才转眼向窗",
                                "专业：失败｜场稿站姿与视频坐姿间缺少坐下动作。\n退回：storyboard-development｜场头与首段")
        rebind(review, rejected)
        issues = audit.audit(self.path)["reports"][1]["issues"]
        failure = next(i["detail"]["diagnostic"] for i in issues if i["code"] == "P14-REVIEW-EVIDENCE")
        self.assertEqual((failure["location"], failure["responsible_owner"]), ("DLV-04", "storyboard-development"))
        rebind(review, body+"\n未执行任何审查。\n")
        self.assertEqual(compile_unit()["acceptance_status"], "NOT_ACCEPTED")
        attempt("P14-REVIEW-BODY")
        full = audit.audit(self.path)
        self.assertEqual([r["exit"] for r in full["reports"]], [0, 1])
        self.assertIn("P14-REVIEW-BODY", str(full["reports"][1]["issues"]))
        rebind(review, body.replace("放杯与抬眼两拍齐全", "先看杯落桌，再核抬眼反应"), grant=False)
        attempt("P14_SIGNOFF")
        rebind(review, (self.root/review["path"]).read_text())
        attempt()
        full = audit.audit(self.path)
        self.assertEqual(full["exit"], 0, str(full["reports"][1]["issues"])[:500])
        self.assertEqual(sum(len(r["edges"]) for r in full["reports"]), 3)
        for uid, report in zip(UNITS, full["reports"]):
            self.assertEqual(report["navigation"], dict(unit=uid, sections=6, locations=13))
            self.assertEqual(report["reviewed_criteria"], [f"DLV-{n:02d}" for n in range(1,10)])
            self.assertEqual(report["media"], "NOT_ASSESSED")
            self.assertFalse(list((self.line/"对外交付"/uid).iterdir()))

    def test_trajectory_export_requires_base_and_preserves_alias(self):
        import test_p12_deliverable_contract as delivery
        from production_compile import offline_files
        t = delivery.P12DeliverableContractTests()
        self.addCleanup(t.doCleanups)
        t.setUp()
        def locate_blocks(obj):
            for row in obj["records"]:
                if row["kind"] == "image_target":
                    row["locator"]["block"] = 1
        for aid in ("p10-scenes", "p10-protagonists", "p10-props"):
            t.rewrite(aid, mutate=locate_blocks)
        delivery.register_drawings(t)
        rows = records(t.config, WL)[2]
        args = (t.config, WL, t.state, rows)
        selected = ["SCENE-1-T", "CHAR-1-T", "CHAR-2-T", "PROP-1-T", "PERSON_TRAJECTORY"]
        with self.assertRaises(Error) as caught:
            offline_files(*args, selected)
        self.assertEqual(caught.exception.code, "EXPORT_DEPENDENCY_REQUIRED")
        files = offline_files(*args, selected + ["INITIAL_PANORAMA"])
        self.assertIn("图6", files["交付索引.md"])
        self.assertIn("实线与停步节点", files["0005.txt"])
        self.assertNotIn("摄影机", files["0005.txt"])

    def test_export_and_old_package_guard(self):
        self.complete()
        selected = ["CHAR-001","SEG000001"]
        args = self.path, WL, UNITS[0], None, selected
        with self.assertRaises(Error) as caught:
            audit.audit(*args)
        self.assertEqual(caught.exception.code,"NEEDS_DECISION")
        state_path = self.root/"production-state.json"
        state = read(state_path)
        rows = records(self.path,WL)[2]
        versions = {r["id"]:r["record_sha256"] for r in rows if r["id"] in selected}
        state["decisions"].append(user_decision("permit","delivery_export",
             dict(records=selected,versions=versions),dict(project="demo",workline=WL,phase="P14",
                                                         revision="script-r1",unit=UNITS[0])))
        save(state_path,state)
        from production_compile import offline_files
        with self.assertRaises(Error) as missing_dep:
            offline_files(self.path,WL,state,rows,["SEG000001"])
        self.assertEqual(missing_dep.exception.code,"EXPORT_DEPENDENCY_REQUIRED")
        preview = audit.audit(*args)
        target = self.line/"对外交付"/UNITS[0]
        self.assertFalse(list(target.iterdir()))
        audit.audit(*args, True, preview["preview_id"])
        before = {p.name:p.read_bytes() for p in target.iterdir()}
        self.assertEqual(set(before), {"0001.txt","0002.txt","交付索引.md"})
        self.assertIn("松手，杯落桌",before["0002.txt"].decode())
        self.assertIn("[CHAR-001](0001.txt)",before["交付索引.md"].decode())
        self.assertNotIn("预算报账", b"".join(before.values()).decode())
        from production_compile import verify_offline
        def broken(stage, files):
            (stage/"0001.txt").unlink()
            verify_offline(stage,files)
        token = audit.audit(*args)["preview_id"]
        with patch("production_compile.verify_offline",side_effect=broken), self.assertRaises(Error):
            audit.audit(*args, True, token)
        video = self.root/f"P12-video-prompts/{WL}/EP0001-video.md"
        video.write_bytes(video.read_bytes()+b"!")
        with self.assertRaises(Error):
            audit.audit(*args, True, token)
        self.assertEqual(before,{p.name:p.read_bytes() for p in target.iterdir()})

    def test_offline_each_unit_reads_frozen_blocks(self):
        from production_compile import compile_registered, verify_offline
        self.complete()
        self.join(self.cross)
        path = self.root/"production-state.json"
        state = read(path)
        rows = {r["id"]:r for r in records(self.path, WL)[2]}
        for uid, pair in zip(UNITS, self.orders):
            selected = ["CHAR-001"]+[r["record_id"] for r in pair]
            versions = {key:rows[key]["record_sha256"] for key in selected}
            state["decisions"].append(user_decision("permit"+uid, "delivery_export",
                dict(records=selected, versions=versions),
                dict(project="demo", workline=WL, phase="P14", revision="script-r1", unit=uid)))
            save(path, state)
            args = self.path, WL, uid, None, selected
            audit.audit(*args, True, audit.audit(*args)["preview_id"])
            with tempfile.TemporaryDirectory() as away:
                copy = shutil.copytree(self.line/"对外交付"/uid, Path(away)/"only")
                files = {"交付索引.md":(copy/"交付索引.md").read_text()}
                for n, key in enumerate(selected, 1):
                    source = rows[key]["source_locator"]
                    kind = "image" if n == 1 else "video"
                    files[f"{n:04d}.txt"] = compile_registered(kind, self.path, WL, source["artifact_id"], key)[0]["prompt"]
                verify_offline(copy, files)
                self.assertNotRegex("".join(files.values()), "N2D-RECORD|机检回执|预算报账|分集登记|review.md|records/")
                last = copy/"0003.txt"
                last.write_text("错段")
                with self.assertRaises(Error) as changed:
                    verify_offline(copy, files)
                self.assertEqual(changed.exception.code, "EXPORT_BROKEN_LINK")
                last.write_bytes(files[last.name].encode())
                verify_offline(copy, files)

    def test_real_task_replay_missing_file_and_preview(self):
        import production_contract as contract
        self.complete()
        self.join(self.cross)
        job = dict(context=dict(continuity_review=True),budget=dict(limit=800000,reserve=1000,output=3000), review="核对原稿行与图号")
        args = self.path,WL,UNITS[1],"N2D-P10-T01","P10",job
        result = contract.execute(*args)
        self.assertEqual(result["status"],"OBJECTS_CHECKED",result["failures"])
        contract.execute(*args,apply=True,preview_id=result["preview_id"])
        view = audit.audit(self.path,WL,UNITS[1],"P10")
        task = next(t for t in view["reports"][0]["tasks"] if t["task"]=="N2D-P10-T01")
        self.assertIsNone(task["budget"])
        self.assertTrue(result["budget"]["batches"])
        self.assertEqual(task["methods"],result["methods"])
        video = self.root/f"P12-video-prompts/{WL}/EP0002-video.md"
        saved = video.read_bytes()
        video.unlink()
        first = self.first.read_bytes()
        missing = audit.audit(self.path,WL,UNITS[1])
        self.assertIn("SOURCE_MISSING",str(missing))
        self.assertIn("p12-segments-b",str(missing))
        whole = audit.audit(self.path)["reports"]
        self.assertNotIn("SOURCE_MISSING",str(whole[0]["issues"]))
        self.assertIn("SOURCE_MISSING",str(whole[1]["issues"]))
        self.assertEqual(audit.audit(self.path,WL,UNITS[1],"P10")["exit"],0)
        video.write_bytes(saved)
        with self.assertRaises(Error) as caught:
            audit.audit(self.path,WL,UNITS[1],apply=True,preview_id=missing["preview_id"])
        self.assertEqual(caught.exception.code,"PREVIEW_CHANGED")
        self.assertEqual(audit.audit(self.path)["exit"],0)
        self.assertEqual(first,self.first.read_bytes())


    def test_local_pair_owner_and_read_only_failure(self):
        self.complete()
        self.join(self.cross)
        state_path = self.root/"production-state.json"
        state = read(state_path)
        item = next(a for a in state["artifacts"] if a["artifact_id"]=="deliveryEP0001")
        machine = self.root/item["record_path"]
        obj = read(machine)
        obj["records"][0]["data"]["continuity_review"]["pairs"] = []
        save(machine,obj)
        item["record_sha256"] = hashlib.sha256(machine.read_bytes()).hexdigest()
        save(state_path,state)
        before = self.first.read_bytes(),state_path.read_bytes()
        code, result = self.cli(None,"--all")
        self.assertEqual(code,1)
        check = next(i for i in result["reports"][0]["issues"] if i["code"]=="P14_DELIVERY_PACKAGE")
        self.assertEqual(check["owner"],"ai-production-prompt-development")
        self.assertIn("BOUNDARY_PAIR_MISSING",str(check["detail"]))
        self.assertEqual((self.first.read_bytes(),state_path.read_bytes()),before)

    def test_source_restores_deleted_episode_without_downstream_edges(self):
        from production_validation import validate_configured, phase_acceptance_failures
        self.complete()
        self.join(self.cross)
        state_path = self.root/"production-state.json"
        state = read(state_path)
        inventory = next(a for a in state["artifacts"] if a["kind"] == "asset_inventory")
        file = self.root/inventory["record_path"]
        original = {p:p.read_bytes() for p in (state_path, file, self.second)}
        self.second.unlink()
        for item in state["artifacts"]:
            if "EP0002" in item["path"]:
                for key in ("path", "record_path"):
                    target = self.root/item[key]
                    original[target] = target.read_bytes()
                    target.unlink()
        state["artifacts"] = [a for a in state["artifacts"] if "EP0002" not in a["path"]]
        obj = read(file)
        inv = obj["records"][0]["data"]
        inv["scene_unit_map"].pop("SC000002")
        for field in ("unit_ids","scene_ids","white_block_checks"):
            inv[field].pop()
        save(file,obj)
        inventory["record_sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
        for phase in state["phases"]:
            phase.update(lifecycle="pending",review_status="not_started")
        save(state_path,state)
        for phase in ("P10","P14"):
            checks = validate_configured(self.path,"production",phase,WL)["checks"]
            gap = next(c["diagnostic"] for c in checks if c["id"]=="PRODUCTION-SOURCE-COVERAGE")
            self.assertEqual(gap["code"],"SOURCE_SCENE_MISSING")
            self.assertEqual(gap["location"]["unit"],"EP0002")
            self.assertEqual(gap["earliest_phase"],"P10")
            self.assertIn("P14",gap["affected"])
        self.assertIn("SOURCE_SCENE_MISSING",str(phase_acceptance_failures(self.path,read(self.path),state,"P10")))
        self.assertIn("SOURCE_SCENE_MISSING",str(audit.audit(self.path)))
        for path, content in original.items():
            path.write_bytes(content)
        for phase in ("P10","P11","P12","P13","P14"):
            checks = validate_configured(self.path,"production",phase,WL)["checks"]
            self.assertEqual([c["status"] for c in checks if c["id"]=="PRODUCTION-SOURCE-COVERAGE"],["PASS"])
        self.assertEqual(audit.audit(self.path)["exit"],0)

    def test_t01_estimate_from_director_without_registered_video(self):
        import production_contract as contract
        from test_p12_deliverable_contract import _mutate_pair
        state_path = self.root/"production-state.json"
        state = read(state_path)
        state["artifacts"] = [a for a in state["artifacts"] if a["phase_anchor"] in ("N2D-P10","N2D-P11")]
        for phase in state["phases"]:
            if phase["phase"] in ("P12","P13","P14"):
                phase.update(lifecycle="pending", review_status="not_started")
        art = next(a for a in state["artifacts"] if a["kind"]=="storyboard" and UNITS[0] in a["path"])
        def change(obj):
            data = obj["records"][0]["data"]
            data["source_intents"] = data.pop("segment_plan")[0]["intents"]
            data["ordered_shots"][0]["resume_ms"] = [6000]
            data.pop("model_key",None)
        text = (self.root/art["path"]).read_text()
        _mutate_pair(self.root, art, change, "\n".join(l for l in text.splitlines()
                     if not l.startswith(("段意图 ", "段落镜 ")))+"\n")
        save(state_path, state)
        before = (self.root/art["record_path"]).read_bytes()
        job = dict(context=dict(video_requirements=dict(planned_generation_duration_ms=6000,
                   reference_counts=dict(image=1,video=0,audio=0),prompt_characters=1500)),
                   budget=dict(limit=500000,reserve=50,output=500))
        result = contract.execute(self.path,WL,UNITS[0],"N2D-P12-T01",None,job,planning=True)
        self.assertIn("generation_plan",result,result.get("failures"))
        draft = result["generation_plan"]
        self.assertTrue(draft["plan_revision"].startswith("exec-"))
        self.assertEqual(draft["groups"][-1][-1]["source_interval"]["end_ms"],12000)
        self.assertEqual((self.root/art["record_path"]).read_bytes(),before)
